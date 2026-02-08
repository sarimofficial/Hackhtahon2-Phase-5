"""
Configuration management for notification service

Uses pydantic-settings for environment variable validation
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Service configuration from environment variables"""

    # Service configuration
    SERVICE_PORT: int = 8003
    LOG_LEVEL: str = "INFO"

    # Redis configuration (for idempotency cache)
    REDIS_URL: str = "redis://localhost:6379/0"

    # Database configuration (for notification history and preferences)
    DATABASE_URL: Optional[str] = None

    # Notification channel API keys
    SENDGRID_API_KEY: Optional[str] = None  # Email notifications
    FCM_API_KEY: Optional[str] = None  # Firebase Cloud Messaging (push notifications)
    SLACK_WEBHOOK_URL: Optional[str] = None  # Slack notifications (optional)

    # Idempotency configuration
    IDEMPOTENCY_TTL_SECONDS: int = 86400  # 24 hours

    # Notification configuration
    MAX_RETRY_ATTEMPTS: int = 3
    RETRY_BACKOFF_SECONDS: int = 1  # Initial backoff, doubles each retry
    NOTIFICATION_TIMEOUT_SECONDS: int = 10

    # Backend API configuration (for fetching task details)
    BACKEND_API_URL: str = "http://localhost:8000"

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
