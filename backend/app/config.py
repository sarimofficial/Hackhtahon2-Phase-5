"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database (use SQLite for local dev if no DATABASE_URL provided)
    DATABASE_URL: str = "sqlite+aiosqlite:///./todos.db"

    # Authentication
    BETTER_AUTH_SECRET: str

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000"

    # Debug mode
    DEBUG: bool = False

    # Phase III - AI Chatbot
    COHERE_API_KEY: str | None = "zc3ZQsd79htCP1oHU6bYeByNvx2GRenxO3k0Aqfa"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
