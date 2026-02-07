"""
AuditLog database model.

Stores all task events for compliance and debugging.
"""

from datetime import datetime
from typing import Optional, Dict, Any
from sqlmodel import SQLModel, Field, Column, JSON


class AuditLog(SQLModel, table=True):
    """
    Audit log entry for task events.

    Stores complete event data for compliance, debugging, and analytics.
    """

    __tablename__ = "audit_logs"

    id: Optional[int] = Field(default=None, primary_key=True)

    # Event metadata
    event_type: str = Field(max_length=50, index=True)
    task_id: int = Field(index=True)
    user_id: str = Field(max_length=255, index=True)

    # Event data (full task object as JSON)
    task_data: Dict[str, Any] = Field(sa_column=Column(JSON))

    # Event tracking
    timestamp: datetime = Field(index=True)
    correlation_id: str = Field(max_length=36, index=True)

    # Audit metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "created",
                "task_id": 123,
                "user_id": "user-uuid",
                "task_data": {
                    "title": "Task title",
                    "description": "Task description",
                    "completed": False
                },
                "timestamp": "2026-02-07T10:30:00Z",
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }
