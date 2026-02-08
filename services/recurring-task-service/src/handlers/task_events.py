"""
Task Events Handler for Recurring Task Service.

Processes task completion events and creates next recurring task instances.
"""
import structlog
import time
from datetime import datetime
from typing import Dict, Any

from ..models.task import Task, TaskEvent
from ..storage.idempotency import is_duplicate, mark_processed
from ..parsers.rrule_parser import parse_rrule, calculate_next_occurrence, should_create_next
from ..creators.task_creator import create_task
from ..metrics import (
    record_task_created_success,
    record_task_created_failure,
    record_series_completed,
    record_invalid_rrule,
    record_duplicate_event,
    task_creation_duration
)

logger = structlog.get_logger()


async def handle_task_event(event_data: Dict[str, Any]) -> Dict[str, str]:
    """
    Handle task event from Dapr pub/sub.

    Processes "completed" events for recurring tasks and creates next instances.

    Args:
        event_data: Event data from Dapr (contains event_type, task_id, task_data, etc.)

    Returns:
        {"status": "SUCCESS"} to acknowledge event to Dapr
    """
    try:
        # Parse event data
        event = TaskEvent(**event_data)

        logger.info(
            "event_received",
            event_type=event.event_type,
            task_id=event.task_id,
            user_id=event.user_id,
            correlation_id=event.correlation_id
        )

        # Filter: only process "completed" events
        if event.event_type != "completed":
            logger.debug(
                "event_skipped_not_completed",
                event_type=event.event_type,
                task_id=event.task_id
            )
            return {"status": "SUCCESS"}

        # Check idempotency: prevent duplicate processing
        idempotency_key = f"{event.correlation_id}:{event.task_id}"
        if await is_duplicate(idempotency_key):
            logger.info(
                "event_skipped_duplicate",
                task_id=event.task_id,
                correlation_id=event.correlation_id
            )
            record_duplicate_event()
            return {"status": "SUCCESS"}

        # Extract rrule from task data
        rrule_str = event.task_data.get("rrule")
        if not rrule_str:
            # Non-recurring task, mark processed and return
            await mark_processed(idempotency_key)
            logger.debug(
                "event_skipped_non_recurring",
                task_id=event.task_id
            )
            return {"status": "SUCCESS"}

        # Extract task data
        recurrence_count = event.task_data.get("recurrence_count", 0)
        created_at_str = event.task_data.get("created_at")
        created_at = datetime.fromisoformat(created_at_str) if created_at_str else datetime.utcnow()

        # Parse rrule
        try:
            parsed_rrule = parse_rrule(rrule_str, created_at)
        except ValueError as e:
            # Invalid rrule: log error and acknowledge (no retry)
            logger.error(
                "invalid_rrule_pattern",
                task_id=event.task_id,
                user_id=event.user_id,
                rrule=rrule_str,
                error=str(e)
            )
            record_invalid_rrule()
            await mark_processed(idempotency_key)
            return {"status": "SUCCESS"}

        # Check if next instance should be created (COUNT/UNTIL limits)
        if not should_create_next(parsed_rrule, recurrence_count, event.timestamp):
            logger.info(
                "recurring_series_completed",
                task_id=event.task_id,
                user_id=event.user_id,
                recurrence_count=recurrence_count
            )
            # Determine completion reason for metrics
            if hasattr(parsed_rrule, '_count') and parsed_rrule._count is not None:
                if recurrence_count >= parsed_rrule._count:
                    record_series_completed('count_limit')
            elif hasattr(parsed_rrule, '_until') and parsed_rrule._until is not None:
                record_series_completed('until_limit')

            await mark_processed(idempotency_key)
            return {"status": "SUCCESS"}

        # Calculate next occurrence
        try:
            next_occurrence = calculate_next_occurrence(parsed_rrule, event.timestamp)
        except ValueError as e:
            # No next occurrence (series ended)
            logger.info(
                "no_next_occurrence",
                task_id=event.task_id,
                user_id=event.user_id,
                error=str(e)
            )
            record_series_completed('no_next_occurrence')
            await mark_processed(idempotency_key)
            return {"status": "SUCCESS"}

        # Build new task instance
        new_task = Task(
            title=event.task_data.get("title"),
            description=event.task_data.get("description"),
            rrule=rrule_str,
            priority=event.task_data.get("priority", "medium"),
            tags=event.task_data.get("tags", []),
            due_at=next_occurrence,
            recurrence_count=recurrence_count + 1,
            parent_task_id=event.task_id,
            user_id=event.user_id
        )

        # Create next task instance
        try:
            # Measure task creation duration
            start_time = time.time()
            created_task = await create_task(new_task)
            duration = time.time() - start_time

            # Record metrics
            task_creation_duration.observe(duration)
            record_task_created_success()

            logger.info(
                "next_instance_created",
                original_task_id=event.task_id,
                new_task_id=created_task.id,
                user_id=event.user_id,
                recurrence_count=created_task.recurrence_count,
                due_at=created_task.due_at.isoformat() if created_task.due_at else None,
                creation_duration_seconds=round(duration, 3)
            )

            # Mark event as processed after successful creation
            await mark_processed(idempotency_key)

            return {"status": "SUCCESS"}

        except Exception as e:
            # Task creation failed: log error and raise (triggers Dapr retry)
            record_task_created_failure()
            logger.error(
                "task_creation_failed",
                task_id=event.task_id,
                user_id=event.user_id,
                error=str(e),
                exc_info=True
            )
            # Don't mark as processed - allow Dapr to retry
            raise Exception(f"Failed to create next task instance: {str(e)}") from e

    except Exception as e:
        # Unexpected error: log and raise (triggers Dapr retry)
        logger.error(
            "event_processing_error",
            error=str(e),
            exc_info=True
        )
        raise
