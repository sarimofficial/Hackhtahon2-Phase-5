"""
Example: complete_task Tool - AFTER Event Publishing

Updated MCP tool with completion event publishing.
"""
from mcp.server import Server
from backend.database import get_db_session
from backend.models import Task
from .event_publisher import publish_task_event, create_task_data


async def handle_complete_task(arguments: dict) -> dict:
    """
    Mark a task as completed and publish completion event.

    Args:
        arguments: {
            "task_id": str,
            "user_email": str
        }

    Returns:
        Success response
    """
    task_id = arguments.get("task_id")
    user_email = arguments.get("user_email")

    if not task_id or not user_email:
        return {
            "success": False,
            "error": "Missing required fields: task_id and user_email"
        }

    async with get_db_session() as session:
        # Fetch task
        task = await session.get(Task, task_id)

        if not task:
            return {
                "success": False,
                "error": f"Task {task_id} not found"
            }

        # Verify ownership
        if task.user_id != user_email:
            return {
                "success": False,
                "error": "Task does not belong to this user"
            }

        # Mark as completed
        task.completed = True
        await session.commit()

        # ✨ NEW: Publish completion event
        await publish_task_event(
            event_type="completed",
            task_id=str(task.id),
            user_id=user_email,
            task_data=create_task_data(task)
        )

        # Return success
        return {
            "success": True,
            "message": f"Task '{task.title}' marked as completed"
        }
