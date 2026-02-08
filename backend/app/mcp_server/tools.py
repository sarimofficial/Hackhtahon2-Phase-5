"""MCP tools implementation for AI chatbot."""

from datetime import datetime
import json
from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from ..services import task_service
from ..schemas.task import TaskCreate, TaskUpdate
try:
    from src.events.publisher import publish_task_event
except (ImportError, ModuleNotFoundError):
    async def publish_task_event(*args, **kwargs): return True


async def add_task(params: Dict[str, Any], session: AsyncSession) -> Dict[str, Any]:
    """Create a new task with advanced fields."""
    try:
        title = params.get("title", "").strip()
        user_id = params.get("user_id", "")
        description = params.get("description")
        priority = params.get("priority", "medium")
        tags = params.get("tags", [])
        due_at_str = params.get("due_at")

        if not title:
            return {"status": "error", "message": "Title is required"}

        # Parse due_at if provided
        due_at = None
        if due_at_str:
            try:
                due_at = datetime.fromisoformat(due_at_str.replace('Z', '+00:00'))
            except (ValueError, TypeError):
                pass # Silently ignore invalid dates or handle error

        # Create task data
        task_data = TaskCreate(
            title=title,
            description=description,
            priority=priority,
            tags=tags,
            due_at=due_at
        )
        task = await task_service.create_task(session, user_id, task_data)

        # Publish event
        await publish_task_event(
            event_type="created",
            task_id=task.id,
            user_id=user_id,
            task_data={
                "id": task.id,
                "title": task.title,
                "priority": task.priority,
                "tags": task.tags,
                "due_at": task.due_at.isoformat() if task.due_at else None
            }
        )

        return {
            "status": "success",
            "task_id": str(task.id),
            "message": f"Task '{title}' created with priority {priority}"
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to add task: {str(e)}"}


async def list_tasks(params: Dict[str, Any], session: AsyncSession) -> Dict[str, Any]:
    """List tasks with optional filtering."""
    try:
        user_id = params.get("user_id", "")
        status_filter = params.get("status", "all")
        priority_filter = params.get("priority")

        tasks = await task_service.get_tasks(session, user_id)

        # Apply filters
        if status_filter == "pending":
            tasks = [t for t in tasks if not t.completed]
        elif status_filter == "completed":
            tasks = [t for t in tasks if t.completed]
        
        if priority_filter:
            tasks = [t for t in tasks if (t.get('priority') if isinstance(t, dict) else t.priority) == priority_filter]

        # Format for response
        task_list = []
        for t in tasks:
            is_dict = isinstance(t, dict)
            task_list.append({
                "id": str(t["id"] if is_dict else t.id),
                "title": t["title"] if is_dict else t.title,
                "completed": t["completed"] if is_dict else t.completed,
                "priority": t.get("priority") if is_dict else t.priority,
                "tags": t.get("tags") if is_dict else t.tags,
                "due_at": (t.get("due_at").isoformat() if t.get("due_at") else None) if is_dict else (t.due_at.isoformat() if t.due_at else None)
            })

        return {
            "status": "success",
            "tasks": task_list,
            "count": len(task_list)
        }
    except Exception as e:
        return {"status": "error", "message": f"Failed to list tasks: {str(e)}"}


async def update_task(params: Dict[str, Any], session: AsyncSession) -> Dict[str, Any]:
    """Update any field of a task."""
    try:
        task_id = params.get("task_id", "")
        user_id = params.get("user_id", "")
        
        # Clean ID
        try:
            clean_id = str(task_id).strip().lstrip('#')
            task_id_int = int(clean_id)
        except (ValueError, TypeError):
            return {"status": "error", "message": f"Invalid task ID: {task_id}"}

        # Prepare update data
        update_fields = {}
        for field in ["title", "description", "completed", "priority", "tags", "due_at"]:
            if field in params:
                val = params[field]
                if field == "due_at" and val:
                    try:
                        val = datetime.fromisoformat(val.replace('Z', '+00:00'))
                    except (ValueError, TypeError):
                        continue
                update_fields[field] = val

        if not update_fields:
            return {"status": "error", "message": "No fields provided to update"}

        task_data = TaskUpdate(**update_fields)
        task = await task_service.update_task(session, user_id, task_id_int, task_data)

        if not task:
            return {"status": "error", "message": "Task not found"}

        # Publish event
        await publish_task_event(
            event_type="updated",
            task_id=task_id_int,
            user_id=user_id,
            task_data={"updated_fields": list(update_fields.keys())}
        )

        return {"status": "success", "message": f"Task {task_id_int} updated successfully"}
    except Exception as e:
        return {"status": "error", "message": f"Failed to update task: {str(e)}"}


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
