"""
Configuration management for Recurring Task Service.

Loads configuration from environment variables with sensible defaults.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Config(BaseSettings):
    """Service configuration loaded from environment variables."""

    # Redis configuration for idempotency cache
    redis_url: str = "redis://localhost:6379/0"

    # Backend API configuration for task creation
    backend_api_url: str = "http://backend:8000"

    # Service configuration
    service_port: int = 8002
    log_level: str = "INFO"

    # Idempotency configuration
    idempotency_ttl_seconds: int = 86400  # 24 hours

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def dict(self):
        """Return configuration as dictionary."""
        return {
            "redis_url": self.redis_url,
            "backend_api_url": self.backend_api_url,
            "service_port": self.service_port,
            "log_level": self.log_level,
            "idempotency_ttl_seconds": self.idempotency_ttl_seconds
        }


# Global configuration instance
config = Config()
