"""
Recurring Service - Kafka Event Consumer

Consumes task completion events and creates next recurring task instances.
"""
import asyncio
import json
from datetime import datetime, timezone
from typing import Dict, Any
from sqlmodel.ext.asyncio.session import AsyncSession
from backend.database import get_session
from backend.models import Task
from .rrule_utils import calculate_next_occurrence


async def consume_task_events():
    """
    Main event consumer loop for the recurring service.

    Listens to task-events topic via Dapr pub/sub subscription.
    When a task is completed, checks if it's recurring and creates the next instance.
    """
    # This would be implemented as a Dapr subscription endpoint
    # POST /dapr/subscribe returns subscription configuration
    # POST /task-events receives events
    pass


async def handle_task_completed_event(event_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle a task completion event.

    Args:
        event_data: Event payload from Kafka
            {
                "event_type": "completed",
                "task_id": "uuid",
                "user_id": "user@example.com",
                "task_data": {"title": "...", "rrule": "..."}
            }

    Returns:
        Response indicating success or failure
    """
    event_type = event_data.get("event_type")

    # Only process completion events
    if event_type != "completed":
        return {"status": "ignored", "reason": "Not a completion event"}

    task_id = event_data.get("task_id")
    user_id = event_data.get("user_id")
    task_data = event_data.get("task_data", {})

    # Check if task is recurring
    rrule_string = task_data.get("rrule")
    if not rrule_string:
        return {"status": "ignored", "reason": "Task is not recurring"}

    # Fetch the completed task from database
    async with get_session() as session:
        completed_task = await session.get(Task, task_id)

        if not completed_task:
            return {"status": "error", "reason": "Task not found"}

        # Calculate next occurrence
        completed_at = datetime.now(timezone.utc)
        next_due_date = calculate_next_occurrence(
            rrule_string=rrule_string,
            completed_at=completed_at,
            original_due_date=completed_task.due_date
        )

        if not next_due_date:
            return {"status": "completed", "reason": "No more occurrences"}

        # Create next recurring task instance
        next_task = Task(
            title=completed_task.title,
            description=completed_task.description,
            user_id=user_id,
            completed=False,
            due_date=next_due_date,
            rrule=rrule_string,  # Preserve rrule for future recurrences
            parent_task_id=task_id  # Optional: link to original task
        )

        session.add(next_task)
        await session.commit()
        await session.refresh(next_task)

        return {
            "status": "success",
            "next_task_id": str(next_task.id),
            "next_due_date": next_due_date.isoformat(),
            "message": f"Created next recurring task instance"
        }


# Dapr subscription configuration
DAPR_SUBSCRIPTION = {
    "pubsubname": "kafka-pubsub",
    "topic": "task-events",
    "route": "/task-events",
    "metadata": {
        "rawPayload": "false"
    }
}
