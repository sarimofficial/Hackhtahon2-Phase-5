"""
Task events handler

Processes task events (created, completed, updated, deleted) from Kafka
"""
import structlog
from typing import Dict, Any
from datetime import datetime

from ..models.notification import Notification, TaskEvent
from ..storage.idempotency import is_duplicate, mark_processed, create_idempotency_key
from ..channels import get_channel, get_available_channels
from ..metrics import (
    record_event_processed,
    record_duplicate_event,
    record_notification_skipped
)

logger = structlog.get_logger()


async def handle_task_event(event: Dict[str, Any]) -> Dict[str, str]:
    """
    Handle task event from Kafka

    Args:
        event: Task event from Dapr (CloudEvents format)

    Returns:
        Response dict with status
    """
    try:
        # Parse event
        task_event = TaskEvent(**event)
        event_type = task_event.get_event_type()
        task_id = task_event.get_task_id()
        user_id = task_event.get_user_id()
        correlation_id = task_event.id

        logger.info(
            "processing_task_event",
            event_type=event_type,
            task_id=task_id,
            user_id=user_id,
            correlation_id=correlation_id
        )

        # Check idempotency
        idempotency_key = create_idempotency_key(correlation_id, task_id)
        if await is_duplicate(idempotency_key):
            logger.info(
                "duplicate_event_detected",
                idempotency_key=idempotency_key,
                event_type=event_type
            )
            record_duplicate_event(event_type)
            return {"status": "SUCCESS", "reason": "duplicate"}

        # Process based on event type
        if event_type == "created":
            await handle_created_event(task_event)
        elif event_type == "completed":
            await handle_completed_event(task_event)
        elif event_type == "updated":
            await handle_updated_event(task_event)
        elif event_type == "deleted":
            await handle_deleted_event(task_event)
        else:
            logger.warning(
                "unknown_event_type",
                event_type=event_type,
                task_id=task_id
            )
            # Still mark as processed to avoid reprocessing
            await mark_processed(idempotency_key)
            return {"status": "SUCCESS", "reason": "unknown_event_type"}

        # Mark event as processed
        await mark_processed(idempotency_key)
        record_event_processed(event_type, "success")

        logger.info(
            "task_event_processed_successfully",
            event_type=event_type,
            task_id=task_id,
            correlation_id=correlation_id
        )

        return {"status": "SUCCESS"}

    except Exception as e:
        logger.error(
            "task_event_processing_failed",
            error=str(e),
            exc_info=True
        )
        record_event_processed(event.get("data", {}).get("event_type", "unknown"), "failed")
        raise  # Re-raise to trigger Dapr retry


async def handle_created_event(task_event: TaskEvent):
    """Handle task created event"""
    task_data = task_event.get_task_data()
    user_id = task_event.get_user_id()
    task_id = task_event.get_task_id()

    # Get user preferences
    preferences = await get_user_preferences(user_id)

    # Check if notifications enabled for "created" events
    if not preferences.is_enabled("created"):
        logger.info(
            "notification_disabled_for_event_type",
            user_id=user_id,
            event_type="created"
        )
        record_notification_skipped("disabled")
        return

    # Check quiet hours
    if preferences.is_in_quiet_hours(datetime.utcnow()):
        logger.info(
            "notification_skipped_quiet_hours",
            user_id=user_id,
            event_type="created"
        )
        record_notification_skipped("quiet_hours")
        # TODO: Queue notification for later delivery
        return

    # Build notification
    notification = Notification(
        user_id=user_id,
        event_type="created",
        task_id=task_id,
        title="New Task Created",
        message=f"New task created: {task_data.get('title', 'Untitled')}",
        data={
            "task_title": task_data.get("title"),
            "task_description": task_data.get("description"),
            "due_at": task_data.get("due_at"),
            "priority": task_data.get("priority"),
            "deep_link": f"/tasks/{task_id}"
        },
        correlation_id=task_event.id
    )

    # Send notification via enabled channels
    await send_notification(user_id, notification, preferences)


async def handle_completed_event(task_event: TaskEvent):
    """Handle task completed event"""
    task_data = task_event.get_task_data()
    user_id = task_event.get_user_id()
    task_id = task_event.get_task_id()

    # Get user preferences
    preferences = await get_user_preferences(user_id)

    # Check if notifications enabled for "completed" events
    if not preferences.is_enabled("completed"):
        logger.info(
            "notification_disabled_for_event_type",
            user_id=user_id,
            event_type="completed"
        )
        record_notification_skipped("disabled")
        return

    # Check quiet hours
    if preferences.is_in_quiet_hours(datetime.utcnow()):
        logger.info(
            "notification_skipped_quiet_hours",
            user_id=user_id,
            event_type="completed"
        )
        record_notification_skipped("quiet_hours")
        return

    # Build notification message
    message = f"Task completed: {task_data.get('title', 'Untitled')}"

    # Add next instance info if recurring
    if task_data.get("rrule"):
        message += " (Next instance will be created automatically)"

    notification = Notification(
        user_id=user_id,
        event_type="completed",
        task_id=task_id,
        title="Task Completed",
        message=message,
        data={
            "task_title": task_data.get("title"),
            "completed_at": task_data.get("completed_at"),
            "is_recurring": bool(task_data.get("rrule")),
            "deep_link": f"/tasks/{task_id}"
        },
        correlation_id=task_event.id
    )

    # Send notification via enabled channels
    await send_notification(user_id, notification, preferences)


async def handle_updated_event(task_event: TaskEvent):
    """Handle task updated event"""
    # TODO: Implement updated event handling
    logger.info("updated_event_handling_not_implemented", task_id=task_event.get_task_id())


async def handle_deleted_event(task_event: TaskEvent):
    """Handle task deleted event"""
    # TODO: Implement deleted event handling
    logger.info("deleted_event_handling_not_implemented", task_id=task_event.get_task_id())


async def send_notification(user_id: str, notification: Notification, preferences):
    """
    Send notification via user's enabled channels

    Args:
        user_id: User ID
        notification: Notification to send
        preferences: User notification preferences
    """
    enabled_channels = preferences.get_enabled_channels()

    if not enabled_channels:
        logger.warning(
            "no_enabled_channels",
            user_id=user_id
        )
        record_notification_skipped("no_channels")
        return

    # Send via each enabled channel
    for channel_name in enabled_channels:
        channel = get_channel(channel_name)
        if not channel:
            logger.warning(
                "channel_not_available",
                channel_name=channel_name,
                user_id=user_id
            )
            continue

        # Send with retry
        success = await channel.send_with_retry(
            user_id,
            notification.dict()
        )

        # TODO: Save to notification_history table
        logger.info(
            "notification_sent",
            user_id=user_id,
            channel=channel_name,
            event_type=notification.event_type,
            success=success
        )


async def get_user_preferences(user_id: str):
    """
    Get user notification preferences

    Args:
        user_id: User ID

    Returns:
        UserNotificationPreferences object
    """
    from ..models.preferences import UserNotificationPreferences

    # TODO: Query database for user preferences
    # For now, return default preferences
    preferences = UserNotificationPreferences(
        user_id=user_id,
        preferences=UserNotificationPreferences.get_default_preferences()
    )

    return preferences
