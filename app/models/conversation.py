"""Conversation model for AI chatbot feature."""

from datetime import datetime
from uuid import UUID, uuid4
from sqlmodel import SQLModel, Field


class Conversation(SQLModel, table=True):
    """Database table model for chat conversations."""

    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: str = Field(index=True)  # Managed by Better Auth
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
