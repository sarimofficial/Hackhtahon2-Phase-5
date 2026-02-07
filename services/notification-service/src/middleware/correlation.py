"""
Correlation ID middleware for distributed tracing.

This middleware:
- Extracts X-Correlation-ID from request headers
- Generates new UUID v4 if not present
- Sets correlation_id in context variable for logging
- Adds X-Correlation-ID to response headers
"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import uuid
from typing import Callable

from ..logging_config import set_correlation_id
import structlog

logger = structlog.get_logger()


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """
    Middleware to generate and propagate correlation IDs for distributed tracing.

    Correlation IDs enable tracing requests across multiple services by:
    - Extracting correlation_id from X-Correlation-ID header
    - Generating new UUID v4 if not present
    - Setting correlation_id in context for logging
    - Adding correlation_id to response headers
    """

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and manage correlation ID.

        Args:
            request: Incoming HTTP request
            call_next: Next middleware/handler in chain

        Returns:
            HTTP response with X-Correlation-ID header
        """
        # Extract correlation ID from header or generate new one
        correlation_id = request.headers.get("X-Correlation-ID")

        if not correlation_id:
            # Generate new correlation ID
            correlation_id = str(uuid.uuid4())
            logger.warning(
                "no_correlation_id_provided",
                correlation_id=correlation_id,
                path=request.url.path
            )

        # Set correlation ID in context for logging
        set_correlation_id(correlation_id)

        # Process request
        response = await call_next(request)

        # Add correlation ID to response headers
        response.headers["X-Correlation-ID"] = correlation_id

        return response
