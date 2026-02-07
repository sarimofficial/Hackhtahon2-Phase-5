"""
Metrics middleware for FastAPI request instrumentation.

This middleware collects metrics for all HTTP requests:
- Request count by method, path, and status
- Request latency histogram
- Error count by error type
"""

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import time
from typing import Callable

from ..metrics import (
    http_requests_total,
    http_request_duration_seconds,
    http_request_errors_total,
    SERVICE_NAME
)
import structlog

logger = structlog.get_logger()


class MetricsMiddleware(BaseHTTPMiddleware):
    """
    Middleware to collect Prometheus metrics for HTTP requests.

    Collects:
    - Total request count with labels (service, method, path, status)
    - Request duration histogram with labels (service, method, path)
    - Error count with labels (service, method, path, error_type)
    """

    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and collect metrics.

        Args:
            request: Incoming HTTP request
            call_next: Next middleware/handler in chain

        Returns:
            HTTP response
        """
        # Record start time
        start_time = time.time()

        # Extract request info
        method = request.method
        path = request.url.path

        # Skip metrics endpoint to avoid recursion
        if path == "/metrics":
            return await call_next(request)

        try:
            # Process request
            response = await call_next(request)

            # Calculate duration
            duration = time.time() - start_time

            # Record metrics
            http_requests_total.labels(
                service=SERVICE_NAME,
                method=method,
                path=path,
                status=response.status_code
            ).inc()

            http_request_duration_seconds.labels(
                service=SERVICE_NAME,
                method=method,
                path=path
            ).observe(duration)

            # Log request completion
            logger.info(
                "request_completed",
                method=method,
                path=path,
                status=response.status_code,
                duration_ms=round(duration * 1000, 2)
            )

            return response

        except Exception as e:
            # Calculate duration
            duration = time.time() - start_time

            # Determine error type
            error_type = type(e).__name__

            # Record error metrics
            http_requests_total.labels(
                service=SERVICE_NAME,
                method=method,
                path=path,
                status=500
            ).inc()

            http_request_errors_total.labels(
                service=SERVICE_NAME,
                method=method,
                path=path,
                error_type=error_type
            ).inc()

            http_request_duration_seconds.labels(
                service=SERVICE_NAME,
                method=method,
                path=path
            ).observe(duration)

            # Log error
            logger.error(
                "request_failed",
                method=method,
                path=path,
                error=str(e),
                error_type=error_type,
                duration_ms=round(duration * 1000, 2)
            )

            # Re-raise exception
            raise
