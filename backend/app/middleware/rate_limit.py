"""Rate limiting middleware for API endpoints."""

import time
from collections import defaultdict
from typing import Dict
from fastapi import Request, HTTPException, status


class RateLimiter:
    """Token bucket rate limiter for per-user request limiting."""

    def __init__(self, rate: int = 60, per: int = 60):
        """
        Initialize rate limiter.

        Args:
            rate: Number of tokens (requests) allowed
            per: Time period in seconds
        """
        self.rate = rate
        self.per = per
        self.buckets: Dict[str, Dict[str, float]] = defaultdict(
            lambda: {"tokens": rate, "last_update": time.time()}
        )

    def check_rate_limit(self, user_id: str) -> bool:
        """
        Check if request is allowed for user.

        Args:
            user_id: User identifier

        Returns:
            True if request allowed, False if rate limited
        """
        bucket = self.buckets[user_id]
        now = time.time()

        # Refill tokens based on elapsed time
        elapsed = now - bucket["last_update"]
        bucket["tokens"] = min(
            self.rate,
            bucket["tokens"] + elapsed * (self.rate / self.per)
        )
        bucket["last_update"] = now

        # Check if request allowed
        if bucket["tokens"] >= 1:
            bucket["tokens"] -= 1
            return True
        return False


# Global rate limiter instance (60 requests per minute per user)
rate_limiter = RateLimiter(rate=60, per=60)


async def check_rate_limit(user_id: str) -> None:
    """
    Check rate limit for user and raise exception if exceeded.

    Args:
        user_id: User identifier

    Raises:
        HTTPException: 429 if rate limit exceeded
    """
    if not rate_limiter.check_rate_limit(user_id):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please wait a moment."
        )
