"""
Base notification channel interface

Defines the contract for all notification channels (email, push, in-app)
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
import structlog

logger = structlog.get_logger()


class NotificationChannel(ABC):
    """Abstract base class for notification channels"""

    def __init__(self, channel_name: str):
        self.channel_name = channel_name
        self.logger = logger.bind(channel=channel_name)

    @abstractmethod
    async def send(self, user_id: str, notification: Dict[str, Any]) -> bool:
        """
        Send notification to user via this channel

        Args:
            user_id: User ID to send notification to
            notification: Notification data (title, message, data)

        Returns:
            True if notification sent successfully, False otherwise
        """
        pass

    async def send_with_retry(
        self,
        user_id: str,
        notification: Dict[str, Any],
        max_retries: int = 3,
        backoff_seconds: int = 1
    ) -> bool:
        """
        Send notification with retry logic

        Args:
            user_id: User ID
            notification: Notification data
            max_retries: Maximum retry attempts
            backoff_seconds: Initial backoff time (doubles each retry)

        Returns:
            True if sent successfully, False after all retries exhausted
        """
        import asyncio

        for attempt in range(max_retries):
            try:
                success = await self.send(user_id, notification)
                if success:
                    return True

                # Wait before retry
                if attempt < max_retries - 1:
                    wait_time = backoff_seconds * (2 ** attempt)
                    self.logger.warning(
                        "notification_send_failed_retrying",
                        user_id=user_id,
                        attempt=attempt + 1,
                        max_retries=max_retries,
                        wait_time=wait_time
                    )
                    await asyncio.sleep(wait_time)

            except Exception as e:
                self.logger.error(
                    "notification_send_exception",
                    user_id=user_id,
                    attempt=attempt + 1,
                    error=str(e)
                )
                if attempt < max_retries - 1:
                    wait_time = backoff_seconds * (2 ** attempt)
                    await asyncio.sleep(wait_time)

        self.logger.error(
            "notification_send_failed_all_retries",
            user_id=user_id,
            max_retries=max_retries
        )
        return False
