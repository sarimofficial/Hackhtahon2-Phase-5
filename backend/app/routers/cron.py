"""
Cron endpoints for scheduled tasks.

Handles periodic tasks triggered by Dapr cron bindings.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta
import structlog

from ..database import get_session
from ..models.task import Task
from ...src.events.publisher import publish_task_event

logger = structlog.get_logger()

router = APIRouter(prefix="/cron", tags=["cron"])


@router.post("/check-reminders")
async def check_reminders(session: AsyncSession = Depends(get_session)):
    """
    Check for tasks due soon and send reminder notifications.

    Triggered by Dapr cron binding every 5 minutes.
    Queries tasks with due_at within next 15 minutes and publishes reminder events.

    Returns:
        dict: Summary of reminders sent
    """
    try:
        logger.info("cron_reminder_check_started")

        # Calculate time window: now to 15 minutes from now
        now = datetime.utcnow()
        reminder_window = now + timedelta(minutes=15)

        # Query tasks due within the next 15 minutes
        # Conditions:
        # - due_at is not null
        # - due_at is between now and 15 minutes from now
        # - completed is False (only incomplete tasks)
        # - reminder_sent is False (not already reminded)
        query = select(Task).where(
            Task.due_at.isnot(None),
            Task.due_at >= now,
            Task.due_at <= reminder_window,
            Task.completed == False,
            Task.reminder_sent == False
        )

        result = await session.execute(query)
        tasks_due_soon = result.scalars().all()

        logger.info(
            "tasks_due_soon_found",
            count=len(tasks_due_soon),
            window_start=now.isoformat(),
            window_end=reminder_window.isoformat()
        )

        # Publish reminder event for each task
        reminders_sent = 0
        reminders_failed = 0

        for task in tasks_due_soon:
            try:
                # Publish reminder event to task-reminders topic
                success = await publish_task_event(
                    event_type="reminder",
                    task_id=task.id,
                    user_id=task.user_id,
                    task_data={
                        "id": task.id,
                        "title": task.title,
                        "description": task.description,
                        "due_at": task.due_at.isoformat() if task.due_at else None,
                        "priority": task.priority,
                        "rrule": task.rrule,
                        "completed": task.completed,
                        "created_at": task.created_at.isoformat(),
                        "updated_at": task.updated_at.isoformat()
                    }
                )

                if success:
                    # Mark task as reminded
                    task.reminder_sent = True
                    task.updated_at = datetime.utcnow()
                    session.add(task)
                    reminders_sent += 1

                    logger.info(
                        "reminder_event_published",
                        task_id=task.id,
                        user_id=task.user_id,
                        due_at=task.due_at.isoformat() if task.due_at else None
                    )
                else:
                    reminders_failed += 1
                    logger.warning(
                        "reminder_event_publish_failed",
                        task_id=task.id,
                        user_id=task.user_id
                    )

            except Exception as e:
                reminders_failed += 1
                logger.error(
                    "reminder_processing_error",
                    task_id=task.id,
                    user_id=task.user_id,
                    error=str(e),
                    exc_info=True
                )

        # Commit all reminder_sent flag updates
        await session.commit()

        logger.info(
            "cron_reminder_check_completed",
            tasks_checked=len(tasks_due_soon),
            reminders_sent=reminders_sent,
            reminders_failed=reminders_failed
        )

        return {
            "status": "success",
            "tasks_checked": len(tasks_due_soon),
            "reminders_sent": reminders_sent,
            "reminders_failed": reminders_failed,
            "window_start": now.isoformat(),
            "window_end": reminder_window.isoformat()
        }

    except Exception as e:
        logger.error(
            "cron_reminder_check_failed",
            error=str(e),
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail=f"Reminder check failed: {str(e)}"
        )


@router.get("/health")
async def cron_health():
    """Health check for cron endpoints."""
    return {"status": "healthy", "service": "cron"}
