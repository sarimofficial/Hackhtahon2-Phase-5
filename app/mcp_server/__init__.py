"""MCP Server initialization for AI chatbot tools."""

from typing import Dict, Any

# Tool definitions for Cohere API
TOOL_DEFINITIONS = [
    {
        "name": "add_task",
        "description": "Create a new task for the user",
        "parameter_definitions": {
            "title": {
                "description": "Task title (1-500 characters)",
                "type": "string",
                "required": True
            }
        }
    },
    {
        "name": "list_tasks",
        "description": "List all tasks for the user, optionally filtered by status",
        "parameter_definitions": {
            "status": {
                "description": "Filter tasks by completion status (pending, completed, all)",
                "type": "string",
                "required": False
            }
        }
    },
    {
        "name": "complete_task",
        "description": "Mark a task as completed",
        "parameter_definitions": {
            "task_id": {
                "description": "Unique identifier of the task to complete",
                "type": "string",
                "required": True
            }
        }
    },
    {
        "name": "update_task",
        "description": "Update a task's title",
        "parameter_definitions": {
            "task_id": {
                "description": "Unique identifier of the task to update",
                "type": "string",
                "required": True
            },
            "title": {
                "description": "New task title (1-500 characters)",
                "type": "string",
                "required": True
            }
        }
    },
    {
        "name": "delete_task",
        "description": "Delete a task permanently",
        "parameter_definitions": {
            "task_id": {
                "description": "Unique identifier of the task to delete",
                "type": "string",
                "required": True
            }
        }
    },
    {
        "name": "get_current_user",
        "description": "Get current user information",
        "parameter_definitions": {}
    }
]


def get_tool_definitions() -> list[Dict[str, Any]]:
    """Return tool definitions for Cohere API."""
    return TOOL_DEFINITIONS
