"""Database configuration for SQLite with async SQLModel."""

from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from .config import settings

# Clean DATABASE_URL for asyncpg compatibility
# asyncpg doesn't support 'sslmode' or 'channel_binding' parameters
database_url = settings.DATABASE_URL
if "postgresql+asyncpg://" in database_url:
    # Remove unsupported parameters for asyncpg
    database_url = database_url.replace("sslmode=require", "ssl=require")
    database_url = database_url.replace("&channel_binding=require", "")
    database_url = database_url.replace("?channel_binding=require&", "?")
    database_url = database_url.replace("?channel_binding=require", "")

# Async engine
engine = create_async_engine(
    database_url,
    echo=settings.DEBUG,
    future=True,
)

async_session = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


async def get_session() -> AsyncSession:
    """Dependency for getting database session."""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
