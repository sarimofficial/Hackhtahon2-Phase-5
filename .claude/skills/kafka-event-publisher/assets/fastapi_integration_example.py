# Example: FastAPI Endpoint Integration

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from backend.database import get_session
from backend.auth import get_current_user
from backend.models import Task, User
from backend.events import publish_task_event  # Import the publisher

router = APIRouter()


@router.post("/tasks", response_model=Task)
async def create_task(
    task_data: TaskCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Create a new task and publish event."""
    # Create task in database
    task = Task(
        title=task_data.title,
        description=task_data.description,
        user_id=current_user.id,
        completed=False
    )
    session.add(task)
    await session.commit()
    await session.refresh(task)

    # Publish event to Kafka via Dapr
    await publish_task_event(
        event_type="created",
        task_id=str(task.id),
        user_id=str(current_user.id),
        task_data={
            "title": task.title,
            "description": task.description,
            "completed": task.completed
        }
    )

    return task


@router.patch("/tasks/{task_id}/complete")
async def complete_task(
    task_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Mark task as completed and publish event."""
    # Fetch and update task
    task = await session.get(Task, task_id)
    if not task or task.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")

    task.completed = True
    await session.commit()

    # Publish completion event
    await publish_task_event(
        event_type="completed",
        task_id=str(task.id),
        user_id=str(current_user.id),
        task_data={"title": task.title}
    )

    return {"status": "completed"}
