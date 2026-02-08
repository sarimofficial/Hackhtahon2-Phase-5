"""
Task Creator Module for Recurring Task Service.

Creates new task instances by calling the backend API.
"""
import structlog
import httpx
from typing import Dict, Any

from ..config import config
from ..models.task import Task

logger = structlog.get_logger()


async def create_task(task: Task) -> Task:
    """
    Create a new task by calling the backend API.

    Args:
        task: Task object to create

    Returns:
        Created Task object with ID assigned

    Raises:
        Exception: If task creation fails (triggers Dapr retry)
    """
    backend_url = config.backend_api_url
    endpoint = f"{backend_url}/api/tasks"

    # Prepare task data for API call
    task_data = {
        "title": task.title,
        "description": task.description,
        "rrule": task.rrule,
        "priority": task.priority,
        "tags": task.tags,
        "due_at": task.due_at.isoformat() if task.due_at else None,
        "recurrence_count": task.recurrence_count,
        "parent_task_id": task.parent_task_id,
        "user_id": task.user_id
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            logger.info(
                "creating_task",
                endpoint=endpoint,
                user_id=task.user_id,
                parent_task_id=task.parent_task_id,
                recurrence_count=task.recurrence_count
            )

            response = await client.post(
                endpoint,
                json=task_data,
                headers={"Content-Type": "application/json"}
            )

            response.raise_for_status()

            # Parse response and create Task object
            created_task_data = response.json()
            created_task = Task(**created_task_data)

            logger.info(
                "task_created_successfully",
                task_id=created_task.id,
                user_id=created_task.user_id,
                recurrence_count=created_task.recurrence_count,
                due_at=created_task.due_at.isoformat() if created_task.due_at else None
            )

            return created_task

    except httpx.TimeoutException as e:
        logger.error(
            "task_creation_timeout",
            endpoint=endpoint,
            user_id=task.user_id,
            error=str(e)
        )
        raise Exception(f"Task creation timeout: {str(e)}") from e

    except httpx.HTTPStatusError as e:
        logger.error(
            "task_creation_http_error",
            endpoint=endpoint,
            user_id=task.user_id,
            status_code=e.response.status_code,
            error=str(e)
        )
        raise Exception(f"Task creation HTTP error: {str(e)}") from e

    except Exception as e:
        logger.error(
            "task_creation_failed",
            endpoint=endpoint,
            user_id=task.user_id,
            error=str(e),
            exc_info=True
        )
        raise Exception(f"Task creation failed: {str(e)}") from e
