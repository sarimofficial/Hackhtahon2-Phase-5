"""
Example: update_task and delete_task Tools - AFTER Event Publishing

Additional examples for update and delete operations.
"""
from backend.database import get_db_session
from backend.models import Task
from .event_publisher import publish_task_event, create_task_data


async def handle_update_task(arguments: dict) -> dict:
    """
    Update a task and publish update event.
    """
    task_id = arguments.get("task_id")
    user_email = arguments.get("user_email")
    title = arguments.get("title")
    description = arguments.get("description")

    async with get_db_session() as session:
        task = await session.get(Task, task_id)

        if not task or task.user_id != user_email:
            return {"success": False, "error": "Task not found"}

        # Update fields
        if title:
            task.title = title
        if description is not None:
            task.description = description

        await session.commit()

        # ✨ Publish update event
        await publish_task_event(
            event_type="updated",
            task_id=str(task.id),
            user_id=user_email,
            task_data=create_task_data(task)
        )

        return {
            "success": True,
            "message": f"Task '{task.title}' updated successfully"
        }


async def handle_delete_task(arguments: dict) -> dict:
    """
    Delete a task and publish deletion event.
    """
    task_id = arguments.get("task_id")
    user_email = arguments.get("user_email")

    async with get_db_session() as session:
        task = await session.get(Task, task_id)

        if not task or task.user_id != user_email:
            return {"success": False, "error": "Task not found"}

        # Store task data before deletion
        task_data = create_task_data(task)

        # Delete task
        await session.delete(task)
        await session.commit()

        # ✨ Publish deletion event
        await publish_task_event(
            event_type="deleted",
            task_id=task_id,
            user_id=user_email,
            task_data=task_data
        )

        return {
            "success": True,
            "message": f"Task deleted successfully"
        }
