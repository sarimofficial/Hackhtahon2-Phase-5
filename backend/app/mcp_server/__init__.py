"""MCP Server initialization for AI chatbot tools."""

from typing import Dict, Any

# Tool definitions for Cohere API
TOOL_DEFINITIONS = [
    {
        "name": "add_task",
        "description": "Create a new task with optional priority, tags, and due date",
        "parameter_definitions": {
            "title": {
                "description": "Task title (1-200 characters)",
                "type": "string",
                "required": True
            },
            "description": {
                "description": "Optional detailed description",
                "type": "string",
                "required": False
            },
            "priority": {
                "description": "Priority level (low, medium, high, urgent)",
                "type": "string",
                "required": False
            },
            "tags": {
                "description": "List of tags (e.g., ['work', 'personal'])",
                "type": "list",
                "required": False
            },
            "due_at": {
                "description": "ISO format date string (e.g., 2026-02-10T15:00:00)",
                "type": "string",
                "required": False
            }
        }
    },
    {
        "name": "list_tasks",
        "description": "List user tasks with optional filters",
        "parameter_definitions": {
            "status": {
                "description": "Filter by 'pending' or 'completed'",
                "type": "string",
                "required": False
            },
            "priority": {
                "description": "Filter by priority",
                "type": "string",
                "required": False
            }
        }
    },
    {
        "name": "update_task",
        "description": "Update any field of an existing task",
        "parameter_definitions": {
            "task_id": {
                "description": "The ID of the task to update",
                "type": "string",
                "required": True
            },
            "title": {
                "description": "Updated title",
                "type": "string",
                "required": False
            },
            "description": {
                "description": "Updated description",
                "type": "string",
                "required": False
            },
            "completed": {
                "description": "Update completion status (true/false)",
                "type": "boolean",
                "required": False
            },
            "priority": {
                "description": "Updated priority (low, medium, high, urgent)",
                "type": "string",
                "required": False
            },
            "tags": {
                "description": "Updated tags list",
                "type": "list",
                "required": False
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
