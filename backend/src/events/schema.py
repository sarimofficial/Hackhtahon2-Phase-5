"""
Event schema definitions for task events.

Defines the standardized event structure for all task CRUD operations,
ensuring consistent event format across all microservices.
"""

from datetime import datetime
from typing import Dict, Any, Literal
from pydantic import BaseModel, Field, field_validator
import re


class TaskEvent(BaseModel):
    """
    Standardized event schema for task operations.

    All task events (created, updated, completed, deleted, reminder) follow
    this schema to ensure consistency and enable reliable event processing.
    """

    event_type: Literal["created", "updated", "completed", "deleted", "reminder"] = Field(
        ...,
        description="Type of task event"
    )

    task_id: int = Field(
        ...,
        gt=0,
        description="ID of the task (must be positive integer)"
    )

    user_id: str = Field(
        ...,
        min_length=1,
        description="ID of the user who owns the task"
    )

    task_data: Dict[str, Any] = Field(
        ...,
        description="Full task object data"
    )

    timestamp: str = Field(
        ...,
        description="Event timestamp in ISO 8601 UTC format"
    )

    correlation_id: str = Field(
        ...,
        description="Unique correlation ID for distributed tracing (UUID v4)"
    )

    version: str = Field(
        default="1.0",
        description="Event schema version"
    )

    @field_validator('event_type')
    @classmethod
    def validate_event_type(cls, v: str) -> str:
        """Validate event_type is one of the allowed values."""
        valid_types = {'created', 'updated', 'completed', 'deleted', 'reminder'}
        if v not in valid_types:
            raise ValueError(f'Invalid event_type: {v}. Must be one of {valid_types}')
        return v

    @field_validator('task_id')
    @classmethod
    def validate_task_id(cls, v: int) -> int:
        """Validate task_id is a positive integer."""
        if v <= 0:
            raise ValueError(f'task_id must be positive, got {v}')
        return v

    @field_validator('correlation_id')
    @classmethod
    def validate_correlation_id(cls, v: str) -> str:
        """Validate correlation_id is in UUID v4 format."""
        # UUID v4 format: 8-4-4-4-12 hexadecimal characters
        uuid_pattern = re.compile(
            r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$',
            re.IGNORECASE
        )
        if not uuid_pattern.match(v):
            raise ValueError(f'Invalid correlation_id format: {v}. Must be UUID v4')
        return v

    @field_validator('timestamp')
    @classmethod
    def validate_timestamp(cls, v: str) -> str:
        """Validate timestamp is in ISO 8601 format."""
        try:
            # Try to parse the timestamp to ensure it's valid ISO 8601
            datetime.fromisoformat(v.replace('Z', '+00:00'))
        except (ValueError, AttributeError) as e:
            raise ValueError(f'Invalid timestamp format: {v}. Must be ISO 8601 UTC format') from e
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "created",
                "task_id": 123,
                "user_id": "user-uuid-here",
                "task_data": {
                    "title": "Complete project documentation",
                    "description": "Write comprehensive docs for Phase V",
                    "completed": False,
                    "priority": "high",
                    "due_at": "2026-02-10T15:00:00Z"
                },
                "timestamp": "2026-02-07T10:30:00Z",
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
                "version": "1.0"
            }
        }
