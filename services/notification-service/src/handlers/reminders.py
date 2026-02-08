"""
Reminders handler

Processes task reminder events from Kafka
"""
import structlog
from typing import Dict, Any
from datetime import datetime

from ..models.notification import Notification, TaskEvent
from ..storage.idempotency import is_duplicate, mark_processed, create_idempotency_key
from ..channels import get_channel
from ..metrics import (
    record_event_processed,
    record_duplicate_event,
    record_notification_skipped
)

logger = structlog.get_logger()


async def handle_reminder_event(event: Dict[str, Any]) -> Dict[str, str]:
    """
    Handle task reminder event from Kafka

    Args:
        event: Reminder event from Dapr (CloudEvents format)

    Returns:
        Response dict with status
    """
    try:
        # Parse event
        task_event = TaskEvent(**event)
        task_id = task_event.get_task_id()
        user_id = task_event.get_user_id()
        correlation_id = task_event.id
        task_data = task_event.get_task_data()

        logger.info(
            "processing_reminder_event",
            task_id=task_id,
            user_id=user_id,
            correlation_id=correlation_id
        )

        # Check idempotency (prevent duplicate reminders)
        idempotency_key = create_idempotency_key(correlation_id, task_id, "reminder")
        if await is_duplicate(idempotency_key):
            logger.info(
                "duplicate_reminder_detected",
                idempotency_key=idempotency_key,
                task_id=task_id
            )
            record_duplicate_event("reminder")
            return {"status": "SUCCESS", "reason": "duplicate"}

        # Check if task is already completed
        if task_data.get("completed", False):
            logger.info(
                "reminder_skipped_task_completed",
                task_id=task_id,
                user_id=user_id
            )
            record_notification_skipped("task_completed")
            await mark_processed(idempotency_key)
            return {"status": "SUCCESS", "reason": "task_completed"}

        # Get user preferences
        preferences = await get_user_preferences(user_id)

        # Check if notifications enabled for "reminder" events
        if not preferences.is_enabled("reminder"):
            logger.info(
                "notification_disabled_for_event_type",
                user_id=user_id,
                event_type="reminder"
            )
            record_notification_skipped("disabled")
            await mark_processed(idempotency_key)
            return {"status": "SUCCESS", "reason": "disabled"}

        # Check quiet hours
        if preferences.is_in_quiet_hours(datetime.utcnow()):
            logger.info(
                "notification_skipped_quiet_hours",
                user_id=user_id,
                event_type="reminder"
            )
            record_notification_skipped("quiet_hours")
            # TODO: Queue notification for later delivery
            await mark_processed(idempotency_key)
            return {"status": "SUCCESS", "reason": "quiet_hours"}

        # Build reminder notification
        due_at = task_data.get("due_at")
        title = task_data.get("title", "Untitled")

        # Format due time
        due_time_str = "soon"
        if due_at:
            try:
                due_datetime = datetime.fromisoformat(due_at.replace("Z", "+00:00"))
                due_time_str = due_datetime.strftime("%I:%M %p")
            except Exception as e:
                logger.warning("failed_to_parse_due_at", due_at=due_at, error=str(e))

        notification = Notification(
            user_id=user_id,
            event_type="reminder",
            task_id=task_id,
            title="Task Reminder",
            message=f"Task due {due_time_str}: {title}",
            data={
                "task_title": title,
                "task_description": task_data.get("description"),
                "due_at": due_at,
                "priority": task_data.get("priority"),
                "deep_link": f"/tasks/{task_id}"
            },
            correlation_id=correlation_id
        )

        # Send notification via enabled channels
        await send_reminder_notification(user_id, notification, preferences)

        # Mark event as processed
        await mark_processed(idempotency_key)
        record_event_processed("reminder", "success")

        logger.info(
            "reminder_event_processed_successfully",
            task_id=task_id,
            user_id=user_id,
            correlation_id=correlation_id
        )

        return {"status": "SUCCESS"}

    except Exception as e:
        logger.error(
            "reminder_event_processing_failed",
            error=str(e),
            exc_info=True
        )
        record_event_processed("reminder", "failed")
        raise  # Re-raise to trigger Dapr retry


async def send_reminder_notification(user_id: str, notification: Notification, preferences):
    """
    Send reminder notification via user's enabled channels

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
        # TODO: Mark task as reminded in database (task.reminder_sent = True)

        logger.info(
            "reminder_notification_sent",
            user_id=user_id,
            channel=channel_name,
            task_id=notification.task_id,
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
