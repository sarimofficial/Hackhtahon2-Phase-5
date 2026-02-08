"""
Notification history model

Tracks all notification delivery attempts for monitoring and debugging
"""
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class NotificationHistory(SQLModel, table=True):
    """Notification delivery history stored in database"""

    __tablename__ = "notification_history"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True)
    event_type: str = Field(index=True)
    task_id: int = Field(index=True)
    channel: str  # email, push, in_app
    status: str  # success, failed, pending
    error_message: Optional[str] = None
    correlation_id: str = Field(index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    delivered_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user-123",
                "event_type": "created",
                "task_id": 456,
                "channel": "email",
                "status": "success",
                "error_message": None,
                "correlation_id": "evt-abc123",
                "created_at": "2026-02-07T10:00:00Z",
                "delivered_at": "2026-02-07T10:00:01Z"
            }
        }
