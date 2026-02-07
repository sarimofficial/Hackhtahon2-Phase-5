"""MCP tools implementation for AI chatbot."""

from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from ..services import task_service
from ..schemas.task import TaskCreate, TaskUpdate
from ...src.events.publisher import publish_task_event


async def add_task(params: Dict[str, Any], session: AsyncSession) -> Dict[str, Any]:
    """Create a new task for the user."""
    try:
        title = params.get("title", "").strip()
        user_id = params.get("user_id", "")

        if not title:
            return {
                "status": "error",
                "message": "Title cannot be empty"
            }

        if len(title) > 500:
            return {
                "status": "error",
                "message": "Title cannot exceed 500 characters"
            }

        # Create task using existing service
        task_data = TaskCreate(title=title, description=None)
        task = await task_service.create_task(session, user_id, task_data)

        # Publish "created" event (non-blocking)
        await publish_task_event(
            event_type="created",
            task_id=task.id,
            user_id=user_id,
            task_data={
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat()
            }
        )

        return {
            "status": "success",
            "task_id": str(task.id),
            "message": f"Task '{title}' created"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": "Operation failed"
        }


async def list_tasks(params: Dict[str, Any], session: AsyncSession) -> Dict[str, Any]:
    """List all tasks for the user, optionally filtered by status."""
    try:
        user_id = params.get("user_id", "")
        status_filter = params.get("status", "all")

        # Get all tasks for user
        tasks = await task_service.get_tasks(session, user_id)

        # Filter by status
        if status_filter == "pending":
            tasks = [t for t in tasks if not t.completed]
        elif status_filter == "completed":
            tasks = [t for t in tasks if t.completed]

        # Format tasks for response
        task_list = [
            {
                "id": str(t.id),
                "title": t.title,
                "completed": t.completed,
                "created_at": t.created_at.isoformat()
            }
            for t in tasks
        ]

        return {
            "status": "success",
            "tasks": task_list,
            "count": len(task_list)
        }
    except Exception as e:
        return {
            "status": "error",
            "tasks": [],
            "count": 0,
            "message": "Operation failed"
        }


async def complete_task(params: Dict[str, Any], session: AsyncSession) -> Dict[str, Any]:
    """Mark a task as completed."""
    try:
        task_id = params.get("task_id", "")
        user_id = params.get("user_id", "")

        # Convert task_id to int - handle '#' prefix and whitespace
        try:
            # Strip whitespace and '#' if present
            clean_id = str(task_id).strip().lstrip('#')
            task_id_int = int(clean_id)
        except (ValueError, TypeError):
            return {
                "status": "error",
                "message": f"Invalid task ID: {task_id}. Please use a number like 1 or #1."
            }

        # Get task to check if it exists and belongs to user
        task = await task_service.get_task(session, user_id, task_id_int)
        if not task:
            return {
                "status": "error",
                "message": "Task not found"
            }

        # Mark as complete (set to True, not toggle)
        if not task.completed:
            task = await task_service.toggle_complete(session, user_id, task_id_int)

        # Publish "completed" event (non-blocking)
        await publish_task_event(
            event_type="completed",
            task_id=task.id,
            user_id=user_id,
            task_data={
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat()
            }
        )

        return {
            "status": "success",
            "message": "Task marked as complete"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": "Operation failed"
        }


async def update_task(params: Dict[str, Any], session: AsyncSession) -> Dict[str, Any]:
    """Update a task's title."""
    try:
        task_id = params.get("task_id", "")
        title = params.get("title", "").strip()
        user_id = params.get("user_id", "")

        if not title:
            return {
                "status": "error",
                "message": "Title cannot be empty"
            }

        if len(title) > 500:
            return {
                "status": "error",
                "message": "Title cannot exceed 500 characters"
            }

        # Convert task_id to int - handle '#' prefix and whitespace
        try:
            clean_id = str(task_id).strip().lstrip('#')
            task_id_int = int(clean_id)
        except (ValueError, TypeError):
            return {
                "status": "error",
                "message": f"Invalid task ID: {task_id}"
            }

        # Update task
        task_data = TaskUpdate(title=title, description=None)
        task = await task_service.update_task(session, user_id, task_id_int, task_data)

        if not task:
            return {
                "status": "error",
                "message": "Task not found"
            }

        # Publish "updated" event (non-blocking)
        await publish_task_event(
            event_type="updated",
            task_id=task.id,
            user_id=user_id,
            task_data={
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat()
            }
        )

        return {
            "status": "success",
            "message": "Task updated"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": "Operation failed"
        }


async def delete_task(params: Dict[str, Any], session: AsyncSession) -> Dict[str, Any]:
    """Delete a task permanently."""
    try:
        task_id = params.get("task_id", "")
        user_id = params.get("user_id", "")

        # Convert task_id to int - handle '#' prefix and whitespace
        try:
            clean_id = str(task_id).strip().lstrip('#')
            task_id_int = int(clean_id)
        except (ValueError, TypeError):
            return {
                "status": "error",
                "message": f"Invalid task ID: {task_id}"
            }

        # Get task before deletion to capture data for event
        task = await task_service.get_task(session, user_id, task_id_int)
        if not task:
            return {
                "status": "error",
                "message": "Task not found"
            }

        # Capture task data before deletion
        task_data_snapshot = {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "completed": task.completed,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat()
        }

        # Delete task
        deleted = await task_service.delete_task(session, user_id, task_id_int)

        if not deleted:
            return {
                "status": "error",
                "message": "Task not found"
            }

        # Publish "deleted" event (non-blocking)
        await publish_task_event(
            event_type="deleted",
            task_id=task_id_int,
            user_id=user_id,
            task_data=task_data_snapshot
        )

        return {
            "status": "success",
            "message": "Task deleted"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": "Operation failed"
        }


async def get_current_user(params: Dict[str, Any], session: AsyncSession) -> Dict[str, Any]:
    """Get current user information from JWT token."""
    try:
        user_id = params.get("user_id", "")

        if not user_id:
            return {
                "status": "error",
                "message": "User ID not provided"
            }

        return {
            "user_id": user_id
        }
    except Exception as e:
        return {
            "status": "error",
            "message": "Operation failed"
        }
