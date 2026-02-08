"""
Email notification channel using SendGrid

Sends email notifications via SendGrid API
"""
import httpx
from typing import Dict, Any
from .base import NotificationChannel
from ..config import settings
from ..metrics import record_notification_sent, record_notification_duration, record_channel_failure
import time


class EmailChannel(NotificationChannel):
    """Email notification channel using SendGrid"""

    def __init__(self):
        super().__init__("email")
        self.api_key = settings.SENDGRID_API_KEY
        self.sendgrid_url = "https://api.sendgrid.com/v3/mail/send"
        self.from_email = "notifications@todo-app.com"  # TODO: Make configurable
        self.timeout = settings.NOTIFICATION_TIMEOUT_SECONDS

    async def send(self, user_id: str, notification: Dict[str, Any]) -> bool:
        """
        Send email notification via SendGrid

        Args:
            user_id: User ID (used to lookup email address)
            notification: Notification data with title, message, data

        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.api_key:
            self.logger.warning(
                "sendgrid_api_key_not_configured",
                user_id=user_id
            )
            record_channel_failure("email", "no_api_key")
            return False

        start_time = time.time()

        try:
            # TODO: Fetch user email from database
            # For now, use user_id as email (placeholder)
            user_email = f"{user_id}@example.com"

            # Build SendGrid payload
            payload = {
                "personalizations": [
                    {
                        "to": [{"email": user_email}],
                        "subject": notification.get("title", "Task Notification")
                    }
                ],
                "from": {"email": self.from_email},
                "content": [
                    {
                        "type": "text/plain",
                        "value": notification.get("message", "")
                    }
                ]
            }

            # Add HTML content if available
            if notification.get("data", {}).get("html_content"):
                payload["content"].append({
                    "type": "text/html",
                    "value": notification["data"]["html_content"]
                })

            # Send email via SendGrid API
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.sendgrid_url,
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    timeout=self.timeout
                )

                duration = time.time() - start_time

                if response.status_code in [200, 202]:
                    self.logger.info(
                        "email_sent_successfully",
                        user_id=user_id,
                        user_email=user_email,
                        event_type=notification.get("event_type"),
                        duration=duration
                    )
                    record_notification_sent("success", "email", notification.get("event_type", "unknown"))
                    record_notification_duration("email", duration)
                    return True
                else:
                    self.logger.error(
                        "email_send_failed",
                        user_id=user_id,
                        status_code=response.status_code,
                        response_body=response.text,
                        duration=duration
                    )
                    record_notification_sent("failed", "email", notification.get("event_type", "unknown"))
                    record_channel_failure("email", f"http_{response.status_code}")
                    return False

        except httpx.TimeoutException as e:
            duration = time.time() - start_time
            self.logger.error(
                "email_send_timeout",
                user_id=user_id,
                error=str(e),
                duration=duration
            )
            record_notification_sent("failed", "email", notification.get("event_type", "unknown"))
            record_channel_failure("email", "timeout")
            return False

        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(
                "email_send_exception",
                user_id=user_id,
                error=str(e),
                duration=duration,
                exc_info=True
            )
            record_notification_sent("failed", "email", notification.get("event_type", "unknown"))
            record_channel_failure("email", "exception")
            return False
