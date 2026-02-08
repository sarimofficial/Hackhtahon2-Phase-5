"""
Example: add_task Tool - AFTER Event Publishing

Updated MCP tool with event publishing integrated.
"""
from mcp.server import Server
from backend.database import get_db_session
from backend.models import Task
from .event_publisher import publish_task_event, create_task_data


async def handle_add_task(arguments: dict) -> dict:
    """
    Add a new task to the database and publish creation event.

    Args:
        arguments: {
            "title": str,
            "description": str (optional),
            "user_email": str
        }

    Returns:
        Success response with task_id
    """
    title = arguments.get("title")
    description = arguments.get("description", "")
    user_email = arguments.get("user_email")

    if not title or not user_email:
        return {
            "success": False,
            "error": "Missing required fields: title and user_email"
        }

    async with get_db_session() as session:
        # Create task
        task = Task(
            title=title,
            description=description,
            user_id=user_email,
            completed=False
        )

        session.add(task)
        await session.commit()
        await session.refresh(task)

        # ✨ NEW: Publish creation event
        await publish_task_event(
            event_type="created",
            task_id=str(task.id),
            user_id=user_email,
            task_data=create_task_data(task)
        )

        # Return success
        return {
            "success": True,
            "task_id": str(task.id),
            "message": f"Task '{title}' created successfully"
        }
