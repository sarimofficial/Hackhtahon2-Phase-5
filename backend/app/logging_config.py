"""
Structured logging configuration using structlog.

This module configures structured JSON logging for the backend service:
- JSON output format for log aggregation
- Timestamp in ISO format
- Log level (ERROR, WARN, INFO, DEBUG)
- Service and instance identification
- Correlation ID injection for distributed tracing
- Context variables for request-specific data
"""

import structlog
import logging
import sys
import os
from contextvars import ContextVar
from typing import Any, Dict

# Service identification
SERVICE_NAME = "backend"
INSTANCE_ID = os.getenv("HOSTNAME", "unknown")

# Context variable for correlation ID (async-safe)
correlation_id_var: ContextVar[str] = ContextVar("correlation_id", default=None)


def add_correlation_id(logger: Any, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Add correlation ID to log entries from context variable.

    Args:
        logger: Logger instance
        method_name: Method name being called
        event_dict: Event dictionary to modify

    Returns:
        Modified event dictionary with correlation_id
    """
    correlation_id = correlation_id_var.get()
    if correlation_id:
        event_dict["correlation_id"] = correlation_id
    return event_dict


def add_service_info(logger: Any, method_name: str, event_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Add service and instance information to log entries.

    Args:
        logger: Logger instance
        method_name: Method name being called
        event_dict: Event dictionary to modify

    Returns:
        Modified event dictionary with service and instance
    """
    event_dict["service"] = SERVICE_NAME
    event_dict["instance"] = INSTANCE_ID
    return event_dict


def configure_logging(log_level: str = "INFO") -> None:
    """
    Configure structured logging with JSON output.

    Args:
        log_level: Logging level (DEBUG, INFO, WARN, ERROR)
    """
    # Convert log level string to logging constant
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)

    # Configure structlog
    structlog.configure(
        processors=[
            # Add contextvars (for additional context)
            structlog.contextvars.merge_contextvars,
            # Add log level
            structlog.processors.add_log_level,
            # Add timestamp in ISO format
            structlog.processors.TimeStamper(fmt="iso"),
            # Add service and instance info
            add_service_info,
            # Add correlation ID
            add_correlation_id,
            # Render as JSON
            structlog.processors.JSONRenderer()
        ],
        # Filter by log level
        wrapper_class=structlog.make_filtering_bound_logger(numeric_level),
        # Use dict for context
        context_class=dict,
        # Print to stdout
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        # Cache logger on first use for performance
        cache_logger_on_first_use=True,
    )


# Configure logging on module import
# Log level can be overridden via environment variable
log_level = os.getenv("LOG_LEVEL", "INFO")
configure_logging(log_level)

# Get logger instance
logger = structlog.get_logger()


def set_correlation_id(correlation_id: str) -> None:
    """
    Set correlation ID in context variable.

    Args:
        correlation_id: Correlation ID to set
    """
    correlation_id_var.set(correlation_id)


def get_correlation_id() -> str:
    """
    Get correlation ID from context variable.

    Returns:
        Current correlation ID or None
    """
    return correlation_id_var.get()
