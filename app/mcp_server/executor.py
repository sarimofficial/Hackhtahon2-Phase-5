"""Tool executor with Pydantic validation for MCP tools."""

from typing import Dict, Any
from pydantic import BaseModel, Field, validator
from sqlalchemy.ext.asyncio import AsyncSession
from . import tools


# Pydantic models for tool parameter validation

class AddTaskParams(BaseModel):
    """Parameters for add_task tool."""
    title: str = Field(..., min_length=1, max_length=500, description="Task title")
    user_id: str = Field(..., description="User ID from JWT")

    @validator('title')
    def validate_title(cls, v):
        if not v.strip():
            raise ValueError("Title cannot be empty or whitespace")
        return v.strip()


class ListTasksParams(BaseModel):
    """Parameters for list_tasks tool."""
    user_id: str = Field(..., description="User ID from JWT")
    status: str = Field(default="all", pattern="^(pending|completed|all)$")


class CompleteTaskParams(BaseModel):
    """Parameters for complete_task tool."""
    task_id: str = Field(..., description="Task ID")
    user_id: str = Field(..., description="User ID from JWT")


class UpdateTaskParams(BaseModel):
    """Parameters for update_task tool."""
    task_id: str = Field(..., description="Task ID")
    title: str = Field(..., min_length=1, max_length=500, description="New task title")
    user_id: str = Field(..., description="User ID from JWT")

    @validator('title')
    def validate_title(cls, v):
        if not v.strip():
            raise ValueError("Title cannot be empty or whitespace")
        return v.strip()


class DeleteTaskParams(BaseModel):
    """Parameters for delete_task tool."""
    task_id: str = Field(..., description="Task ID")
    user_id: str = Field(..., description="User ID from JWT")


class GetCurrentUserParams(BaseModel):
    """Parameters for get_current_user tool."""
    user_id: str = Field(..., description="User ID from JWT")


# Tool registry mapping tool names to functions and validators
TOOL_REGISTRY = {
    "add_task": {
        "function": tools.add_task,
        "validator": AddTaskParams
    },
    "list_tasks": {
        "function": tools.list_tasks,
        "validator": ListTasksParams
    },
    "complete_task": {
        "function": tools.complete_task,
        "validator": CompleteTaskParams
    },
    "update_task": {
        "function": tools.update_task,
        "validator": UpdateTaskParams
    },
    "delete_task": {
        "function": tools.delete_task,
        "validator": DeleteTaskParams
    },
    "get_current_user": {
        "function": tools.get_current_user,
        "validator": GetCurrentUserParams
    }
}


async def execute_tool(
    tool_name: str,
    params: Dict[str, Any],
    session: AsyncSession,
    user_id: str
) -> Dict[str, Any]:
    """
    Execute a tool with parameter validation.

    Args:
        tool_name: Name of the tool to execute
        params: Tool parameters (will be validated)
        session: Database session
        user_id: User ID from JWT (injected for security)

    Returns:
        Tool execution result
    """
    # Check if tool exists
    if tool_name not in TOOL_REGISTRY:
        return {
            "status": "error",
            "message": f"Unknown tool: {tool_name}"
        }

    tool_config = TOOL_REGISTRY[tool_name]
    tool_function = tool_config["function"]
    validator_class = tool_config["validator"]

    # Inject user_id into params for security
    params["user_id"] = user_id

    # Validate parameters
    try:
        validated_params = validator_class(**params)
        params_dict = validated_params.dict()
    except Exception as e:
        return {
            "status": "error",
            "message": f"Invalid parameters: {str(e)}"
        }

    # Execute tool
    try:
        result = await tool_function(params_dict, session)
        return result
    except Exception as e:
        # Log error server-side (would add logging here)
        return {
            "status": "error",
            "message": "Tool execution failed"
        }
