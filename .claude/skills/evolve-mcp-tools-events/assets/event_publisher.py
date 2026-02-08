"""
Event Publisher Utility for MCP Tools

Reusable utility for publishing events from MCP tool handlers.
"""
import httpx
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Dapr configuration
DAPR_HTTP_PORT = 3500
PUBSUB_NAME = "kafka-pubsub"
TOPIC_NAME = "task-events"


async def publish_task_event(
    event_type: str,
    task_id: str,
    user_id: str,
    task_data: Optional[Dict[str, Any]] = None
) -> bool:
    """
    Publish a task event to Kafka via Dapr pub/sub.

    Args:
        event_type: Type of event (created, updated, completed, deleted)
        task_id: ID of the task
        user_id: ID of the user who triggered the event
        task_data: Optional task data payload

    Returns:
        bool: True if published successfully, False otherwise
    """
    url = f"http://localhost:{DAPR_HTTP_PORT}/v1.0/publish/{PUBSUB_NAME}/{TOPIC_NAME}"

    payload = {
        "event_type": event_type,
        "task_id": task_id,
        "user_id": user_id,
        "task_data": task_data or {}
    }

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=5.0)
            response.raise_for_status()
            logger.info(f"Published {event_type} event for task {task_id}")
            return True
    except httpx.HTTPError as e:
        logger.error(f"Failed to publish event: {e}")
        # Don't raise - event publishing failures shouldn't break the tool
        return False


def create_task_data(task) -> Dict[str, Any]:
    """
    Create task data payload for events.

    Args:
        task: Task object from database

    Returns:
        Dictionary with task data
    """
    return {
        "title": task.title,
        "description": task.description,
        "completed": task.completed,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "rrule": task.rrule if hasattr(task, 'rrule') else None,
    }
