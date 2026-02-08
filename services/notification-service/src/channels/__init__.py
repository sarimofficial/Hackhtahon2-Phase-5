"""
Notification channel factory

Provides access to notification channels (email, push, in-app)
"""
from typing import Dict, Optional
from .base import NotificationChannel
from .email import EmailChannel
import structlog

logger = structlog.get_logger()

# Channel registry
_channels: Dict[str, NotificationChannel] = {}


def get_channel(channel_name: str) -> Optional[NotificationChannel]:
    """
    Get notification channel by name

    Args:
        channel_name: Channel name (email, push, in_app)

    Returns:
        NotificationChannel instance or None if not available
    """
    global _channels

    # Lazy initialization
    if channel_name not in _channels:
        if channel_name == "email":
            _channels["email"] = EmailChannel()
        elif channel_name == "push":
            # TODO: Implement PushChannel (Firebase Cloud Messaging)
            logger.warning("push_channel_not_implemented")
            return None
        elif channel_name == "in_app":
            # TODO: Implement InAppChannel (WebSocket or database)
            logger.warning("in_app_channel_not_implemented")
            return None
        else:
            logger.warning("unknown_channel", channel_name=channel_name)
            return None

    return _channels.get(channel_name)


def get_available_channels() -> list[str]:
    """
    Get list of available notification channels

    Returns:
        List of channel names
    """
    # For MVP, only email is implemented
    return ["email"]
