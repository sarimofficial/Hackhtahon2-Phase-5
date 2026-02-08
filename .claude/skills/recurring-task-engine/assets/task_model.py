"""
Task Model with Recurring Support

Extends the Task model to include rrule field for recurring tasks.
"""
from sqlmodel import Field, SQLModel
from typing import Optional
from datetime import datetime
import uuid


class Task(SQLModel, table=True):
    """
    Task model with recurring task support.

    The rrule field stores RFC 5545 recurrence rules for recurring tasks.
    """
    __tablename__ = "tasks"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str = Field(max_length=255, nullable=False)
    description: Optional[str] = Field(default=None)
    completed: bool = Field(default=False)
    user_id: str = Field(nullable=False, index=True)  # User email or ID

    # Recurring task fields
    rrule: Optional[str] = Field(default=None, max_length=500)
    """
    RFC 5545 recurrence rule string.

    Examples:
        - "FREQ=DAILY;INTERVAL=1" - Every day
        - "FREQ=WEEKLY;BYDAY=MO,WE,FR" - Every Monday, Wednesday, Friday
        - "FREQ=MONTHLY;BYMONTHDAY=1" - First day of every month
        - "FREQ=YEARLY;BYMONTH=1;BYMONTHDAY=1" - Every January 1st

    If None, the task is not recurring.
    """

    due_date: Optional[datetime] = Field(default=None)
    """Due date for the task. For recurring tasks, this is the next occurrence."""

    parent_task_id: Optional[uuid.UUID] = Field(default=None, foreign_key="tasks.id")
    """
    Optional link to the original recurring task.
    Helps track the chain of recurring task instances.
    """

    created_at: datetime = Field(default_factory=lambda: datetime.now())
    updated_at: datetime = Field(default_factory=lambda: datetime.now())

    class Config:
        json_schema_extra = {
            "example": {
                "title": "Weekly team meeting",
                "description": "Discuss project progress",
                "completed": False,
                "user_id": "user@example.com",
                "rrule": "FREQ=WEEKLY;BYDAY=MO",
                "due_date": "2024-01-15T10:00:00Z"
            }
        }


# Database migration note:
# Add rrule column to existing tasks table:
# ALTER TABLE tasks ADD COLUMN rrule VARCHAR(500);
# ALTER TABLE tasks ADD COLUMN parent_task_id UUID REFERENCES tasks(id);
