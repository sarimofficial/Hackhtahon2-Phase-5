"""Task schemas for API request/response validation."""

from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field
from pydantic import validator


class TaskCreate(SQLModel):
    """Schema for creating a task."""

    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    due_at: Optional[datetime] = Field(default=None)
    priority: Optional[str] = Field(default="medium")
    rrule: Optional[str] = Field(default=None)
    tags: Optional[List[str]] = Field(default=None)


class TaskUpdate(SQLModel):
    """Schema for updating a task (all fields optional)."""

    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: Optional[bool] = Field(default=None)
    due_at: Optional[datetime] = Field(default=None)
    priority: Optional[str] = Field(default=None)
    rrule: Optional[str] = Field(default=None)
    tags: Optional[List[str]] = Field(default=None)


class TaskRead(SQLModel):
    """Schema for reading a task."""

    id: int
    user_id: str
    title: str
    description: Optional[str]
    completed: bool
    due_at: Optional[datetime]
    priority: Optional[str]
    rrule: Optional[str]
    tags: Optional[List[str]]
    created_at: datetime
    updated_at: datetime

    @validator("tags", pre=True)
    def split_tags(cls, v):
        if isinstance(v, str):
            return [t.strip() for t in v.split(",") if t.strip()]
        return v or []
