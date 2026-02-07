"""
Audit Service Configuration.

Environment variables and settings for the audit service.
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/audit"

    # Service
    SERVICE_PORT: int = 8003
    SERVICE_NAME: str = "audit-service"

    # Logging
    LOG_LEVEL: str = "INFO"

    # Dapr
    DAPR_HTTP_PORT: int = 3503
    PUBSUB_NAME: str = "kafka-pubsub"
    TOPIC_NAME: str = "task-events"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
