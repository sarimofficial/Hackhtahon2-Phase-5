# Example: MCP Tool Handler Integration

from mcp.server import Server
from backend.events import publish_task_event  # Import the publisher


async def handle_add_task(arguments: dict) -> dict:
    """
    MCP tool handler for adding a task.
    Publishes event after task creation.
    """
    # Extract arguments
    title = arguments.get("title")
    description = arguments.get("description", "")
    user_email = arguments.get("user_email")

    # Create task in database (your existing logic)
    async with get_db_session() as session:
        task = Task(
            title=title,
            description=description,
            user_id=user_email,
            completed=False
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)

        # Publish event to Kafka via Dapr
        await publish_task_event(
            event_type="created",
            task_id=str(task.id),
            user_id=user_email,
            task_data={
                "title": task.title,
                "description": task.description
            }
        )

        return {
            "success": True,
            "task_id": str(task.id),
            "message": f"Task '{title}' created and event published"
        }


async def handle_complete_task(arguments: dict) -> dict:
    """
    MCP tool handler for completing a task.
    Publishes completion event.
    """
    task_id = arguments.get("task_id")
    user_email = arguments.get("user_email")

    async with get_db_session() as session:
        task = await session.get(Task, task_id)
        if not task or task.user_id != user_email:
            return {"success": False, "error": "Task not found"}

        task.completed = True
        await session.commit()

        # Publish completion event
        await publish_task_event(
            event_type="completed",
            task_id=str(task.id),
            user_id=user_email,
            task_data={"title": task.title}
        )

        return {
            "success": True,
            "message": f"Task '{task.title}' completed and event published"
        }
