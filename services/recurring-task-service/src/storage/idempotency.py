"""
Idempotency storage for Recurring Task Service.

Prevents duplicate processing of events using Redis cache with in-memory fallback.
"""
import structlog
from typing import Optional
from datetime import timedelta

try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

from ..config import config

logger = structlog.get_logger()

# In-memory fallback cache (for development/testing)
_memory_cache = set()

# Redis client (initialized on first use)
_redis_client: Optional[redis.Redis] = None


async def _get_redis_client() -> Optional[redis.Redis]:
    """Get or create Redis client."""
    global _redis_client

    if not REDIS_AVAILABLE:
        logger.warning("redis_not_available", message="Using in-memory fallback")
        return None

    if _redis_client is None:
        try:
            _redis_client = redis.from_url(
                config.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            # Test connection
            await _redis_client.ping()
            logger.info("redis_connected", url=config.redis_url)
        except Exception as e:
            logger.error("redis_connection_failed", error=str(e))
            _redis_client = None

    return _redis_client


async def is_duplicate(key: str) -> bool:
    """
    Check if event has already been processed.

    Args:
        key: Idempotency key (e.g., "correlation_id:task_id")

    Returns:
        True if event was already processed, False otherwise
    """
    redis_client = await _get_redis_client()

    if redis_client:
        try:
            # Check if key exists in Redis
            exists = await redis_client.exists(key)
            return bool(exists)
        except Exception as e:
            logger.error("redis_check_failed", key=key, error=str(e))
            # Fall back to in-memory cache
            return key in _memory_cache
    else:
        # Use in-memory fallback
        return key in _memory_cache


async def mark_processed(key: str) -> None:
    """
    Mark event as processed.

    Args:
        key: Idempotency key (e.g., "correlation_id:task_id")
    """
    redis_client = await _get_redis_client()

    if redis_client:
        try:
            # Set key with TTL (24 hours)
            await redis_client.setex(
                key,
                timedelta(seconds=config.idempotency_ttl_seconds),
                "1"
            )
            logger.debug("marked_processed_redis", key=key)
        except Exception as e:
            logger.error("redis_set_failed", key=key, error=str(e))
            # Fall back to in-memory cache
            _memory_cache.add(key)
            logger.debug("marked_processed_memory", key=key)
    else:
        # Use in-memory fallback
        _memory_cache.add(key)
        logger.debug("marked_processed_memory", key=key)


async def clear_cache() -> None:
    """Clear in-memory cache (for testing)."""
    global _memory_cache
    _memory_cache = set()
    logger.debug("memory_cache_cleared")
