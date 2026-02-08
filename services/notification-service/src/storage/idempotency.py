"""
Idempotency module for duplicate event detection

Uses Redis for distributed idempotency with in-memory fallback
"""
import redis.asyncio as redis
import structlog
from typing import Optional
from datetime import timedelta
from .config import settings

logger = structlog.get_logger()

# Redis client (lazy initialization)
_redis_client: Optional[redis.Redis] = None

# In-memory fallback cache
_memory_cache: set = set()


async def _get_redis_client() -> Optional[redis.Redis]:
    """Get or create Redis client"""
    global _redis_client

    if _redis_client is None:
        try:
            _redis_client = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            # Test connection
            await _redis_client.ping()
            logger.info("redis_connected", redis_url=settings.REDIS_URL)
        except Exception as e:
            logger.warning(
                "redis_connection_failed",
                error=str(e),
                fallback="in_memory"
            )
            _redis_client = None

    return _redis_client


async def is_duplicate(key: str) -> bool:
    """
    Check if event has already been processed

    Args:
        key: Idempotency key (e.g., "correlation_id:task_id")

    Returns:
        True if event is duplicate, False otherwise
    """
    # Try Redis first
    redis_client = await _get_redis_client()
    if redis_client:
        try:
            exists = await redis_client.exists(key)
            return bool(exists)
        except Exception as e:
            logger.warning(
                "redis_check_failed",
                key=key,
                error=str(e),
                fallback="in_memory"
            )

    # Fallback to in-memory cache
    return key in _memory_cache


async def mark_processed(key: str) -> None:
    """
    Mark event as processed

    Args:
        key: Idempotency key (e.g., "correlation_id:task_id")
    """
    # Try Redis first
    redis_client = await _get_redis_client()
    if redis_client:
        try:
            await redis_client.setex(
                key,
                timedelta(seconds=settings.IDEMPOTENCY_TTL_SECONDS),
                "1"
            )
            logger.debug("idempotency_key_set", key=key, backend="redis")
            return
        except Exception as e:
            logger.warning(
                "redis_set_failed",
                key=key,
                error=str(e),
                fallback="in_memory"
            )

    # Fallback to in-memory cache
    _memory_cache.add(key)
    logger.debug("idempotency_key_set", key=key, backend="memory")

    # Limit in-memory cache size (simple LRU)
    if len(_memory_cache) > 10000:
        # Remove oldest 1000 entries (approximate LRU)
        for _ in range(1000):
            _memory_cache.pop()


def create_idempotency_key(correlation_id: str, task_id: int, suffix: str = "") -> str:
    """
    Create idempotency key from event data

    Args:
        correlation_id: Event correlation ID
        task_id: Task ID
        suffix: Optional suffix (e.g., "reminder")

    Returns:
        Idempotency key string
    """
    if suffix:
        return f"{correlation_id}:{task_id}:{suffix}"
    return f"{correlation_id}:{task_id}"
