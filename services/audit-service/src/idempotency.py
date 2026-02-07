"""
Idempotency management for audit service.

Prevents duplicate audit log entries using in-memory cache.
"""

from typing import Set
import structlog

logger = structlog.get_logger()

# In-memory idempotency cache
# In production, use Redis with TTL
processed_events: Set[str] = set()


def create_idempotency_key(correlation_id: str, task_id: int) -> str:
    """
    Create idempotency key from correlation_id and task_id.

    Args:
        correlation_id: Event correlation ID
        task_id: Task ID

    Returns:
        str: Idempotency key
    """
    return f"{correlation_id}:{task_id}"


async def is_duplicate(idempotency_key: str) -> bool:
    """
    Check if event has already been processed.

    Args:
        idempotency_key: Idempotency key

    Returns:
        bool: True if duplicate, False otherwise
    """
    return idempotency_key in processed_events


async def mark_processed(idempotency_key: str):
    """
    Mark event as processed.

    Args:
        idempotency_key: Idempotency key
    """
    processed_events.add(idempotency_key)
    logger.debug("event_marked_processed", idempotency_key=idempotency_key)


async def clear_cache():
    """Clear idempotency cache (for testing)."""
    processed_events.clear()
    logger.info("idempotency_cache_cleared")
