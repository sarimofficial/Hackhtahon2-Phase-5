"""
Notification data model

Represents a notification to be sent to a user
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class Notification(BaseModel):
    """Notification message to be sent to user"""

    user_id: str
    event_type: str  # created, completed, updated, deleted, reminder
    task_id: int
    title: str
    message: str
    data: Optional[Dict[str, Any]] = None  # Additional data (task details, deep links, etc.)
    correlation_id: str  # For idempotency and tracing
    timestamp: datetime = datetime.utcnow()

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user-123",
                "event_type": "created",
                "task_id": 456,
                "title": "New Task Created",
                "message": "New task created: Buy groceries",
                "data": {
                    "task_title": "Buy groceries",
                    "task_description": "Get milk, eggs, bread",
                    "due_at": "2026-02-08T10:00:00Z",
                    "deep_link": "/tasks/456"
                },
                "correlation_id": "evt-abc123",
                "timestamp": "2026-02-07T10:00:00Z"
            }
        }


class TaskEvent(BaseModel):
    """Task event from Kafka (via Dapr)"""

    id: str  # Correlation ID
    source: str
    type: str
    datacontenttype: str
    data: Dict[str, Any]

    def get_event_type(self) -> str:
        """Extract event type from data"""
        return self.data.get("event_type", "")

    def get_task_id(self) -> int:
        """Extract task ID from data"""
        return self.data.get("task_id", 0)

    def get_user_id(self) -> str:
        """Extract user ID from data"""
        return self.data.get("user_id", "")

    def get_task_data(self) -> Dict[str, Any]:
        """Extract task data from event"""
        return self.data.get("task_data", {})
