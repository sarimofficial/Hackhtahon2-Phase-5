"""
Example: add_task Tool - BEFORE Event Publishing

Original MCP tool without event publishing.
"""
from mcp.server import Server
from backend.database import get_db_session
from backend.models import Task


async def handle_add_task(arguments: dict) -> dict:
    """
    Add a new task to the database.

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

        # Return success
        return {
            "success": True,
            "task_id": str(task.id),
            "message": f"Task '{title}' created successfully"
        }
