"""
Reminder Checker - Cron Handler

Periodically checks for tasks that are due soon and publishes reminder events.
"""
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
from fastapi import Request
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from backend.database import get_session
from backend.models import Task
import httpx
import logging

logger = logging.getLogger(__name__)

# Configuration
REMINDER_THRESHOLD_MINUTES = 15  # Send reminders for tasks due within 15 minutes
DAPR_HTTP_PORT = 3500
PUBSUB_NAME = "kafka-pubsub"
REMINDER_TOPIC = "task-reminders"


async def check_due_tasks() -> List[Task]:
    """
    Query database for tasks that are due within the reminder threshold.

    Returns:
        List of tasks that need reminders
    """
    now = datetime.now(timezone.utc)
    threshold = now + timedelta(minutes=REMINDER_THRESHOLD_MINUTES)

    async with get_session() as session:
        # Query for incomplete tasks with due_date within threshold
        statement = select(Task).where(
            Task.completed == False,
            Task.due_date.isnot(None),
            Task.due_date <= threshold,
            Task.due_date > now  # Only future tasks, not overdue
        )

        result = await session.execute(statement)
        tasks = result.scalars().all()

        return list(tasks)


async def publish_reminder(task: Task) -> bool:
    """
    Publish a reminder event to Kafka via Dapr pub/sub.

    Args:
        task: Task that needs a reminder

    Returns:
        True if published successfully, False otherwise
    """
    url = f"http://localhost:{DAPR_HTTP_PORT}/v1.0/publish/{PUBSUB_NAME}/{REMINDER_TOPIC}"

    payload = {
        "event_type": "reminder",
        "task_id": str(task.id),
        "user_id": task.user_id,
        "task_data": {
            "title": task.title,
            "description": task.description,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "minutes_until_due": int((task.due_date - datetime.now(timezone.utc)).total_seconds() / 60)
        }
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=5.0)
            response.raise_for_status()
            logger.info(f"Published reminder for task {task.id} ({task.title})")
            return True
    except httpx.HTTPError as e:
        logger.error(f"Failed to publish reminder: {e}")
        return False


async def handle_reminder_cron(request: Request) -> Dict[str, Any]:
    """
    Handle cron trigger from Dapr.

    This function is called every 5 minutes by the Dapr cron binding.
    It checks for tasks due soon and publishes reminder events.

    Args:
        request: FastAPI request object (contains cron trigger data)

    Returns:
        Response indicating how many reminders were sent
    """
    try:
        logger.info("Reminder cron triggered - checking for due tasks")

        # Find tasks that need reminders
        due_tasks = await check_due_tasks()

        if not due_tasks:
            logger.info("No tasks due within reminder threshold")
            return {
                "status": "success",
                "reminders_sent": 0,
                "message": "No tasks due soon"
            }

        # Publish reminder for each task
        reminders_sent = 0
        for task in due_tasks:
            success = await publish_reminder(task)
            if success:
                reminders_sent += 1

        logger.info(f"Sent {reminders_sent} reminders out of {len(due_tasks)} due tasks")

        return {
            "status": "success",
            "reminders_sent": reminders_sent,
            "total_due_tasks": len(due_tasks),
            "message": f"Sent {reminders_sent} reminders"
        }

    except Exception as e:
        logger.error(f"Error in reminder cron handler: {e}")
        return {
            "status": "error",
            "message": str(e)
        }
