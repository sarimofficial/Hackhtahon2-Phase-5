"""
Data models for Recurring Task Service.

Defines Task and TaskEvent models for event processing.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class Task(BaseModel):
    """Task data model matching backend Task schema."""

    id: Optional[int] = None
    title: str
    description: Optional[str] = None
    rrule: Optional[str] = None
    priority: str = "medium"
    tags: List[str] = Field(default_factory=list)
    due_at: Optional[datetime] = None
    recurrence_count: int = 0
    parent_task_id: Optional[int] = None
    user_id: str
    completed: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class TaskEvent(BaseModel):
    """
    Task event model for Dapr pub/sub events.

    Represents events published to task-events topic.
    """

    event_type: str  # "created", "updated", "completed", "deleted"
    task_id: int
    user_id: str
    task_data: dict  # Full task data including rrule, recurrence_count, etc.
    timestamp: datetime
    correlation_id: str
    version: str = "1.0"

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
