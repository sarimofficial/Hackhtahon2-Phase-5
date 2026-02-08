"""
User notification preferences model

Stores user preferences for notification channels and event types
"""
from sqlmodel import SQLModel, Field, Column, JSON
from typing import Optional, Dict, Any, List
from datetime import datetime


class UserNotificationPreferences(SQLModel, table=True):
    """User notification preferences stored in database"""

    __tablename__ = "user_notification_preferences"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str = Field(index=True, unique=True)
    preferences: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def is_enabled(self, event_type: str) -> bool:
        """Check if notifications are enabled for this event type"""
        event_types = self.preferences.get("event_types", {})
        return event_types.get(event_type, True)  # Default: enabled

    def get_enabled_channels(self) -> List[str]:
        """Get list of enabled notification channels"""
        channels = self.preferences.get("channels", {})
        return [ch for ch, enabled in channels.items() if enabled]

    def is_in_quiet_hours(self, current_time: datetime) -> bool:
        """Check if current time is within user's quiet hours"""
        quiet_hours = self.preferences.get("quiet_hours", {})
        if not quiet_hours.get("enabled", False):
            return False

        start_hour = quiet_hours.get("start_hour", 22)  # 10 PM
        end_hour = quiet_hours.get("end_hour", 8)  # 8 AM

        current_hour = current_time.hour

        # Handle quiet hours that span midnight
        if start_hour > end_hour:
            return current_hour >= start_hour or current_hour < end_hour
        else:
            return start_hour <= current_hour < end_hour

    @staticmethod
    def get_default_preferences() -> Dict[str, Any]:
        """Get default preferences for new users"""
        return {
            "event_types": {
                "created": True,
                "completed": True,
                "updated": True,
                "deleted": True,
                "reminder": True
            },
            "channels": {
                "email": True,
                "push": False,
                "in_app": True
            },
            "quiet_hours": {
                "enabled": False,
                "start_hour": 22,  # 10 PM
                "end_hour": 8  # 8 AM
            }
        }
