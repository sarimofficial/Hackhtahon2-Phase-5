"""
Logging configuration for Recurring Task Service.

Configures structured logging with structlog for JSON output with correlation ID support.
"""
import structlog
import logging
import sys
import os
from contextvars import ContextVar
from typing import Any, Dict

# Service identification
SERVICE_NAME = "recurring-task-service"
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
    Configure structured logging for the service.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, log_level.upper())
    )

    # Configure structlog
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            add_service_info,
            add_correlation_id,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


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


# Configure logging on module import
from .config import config
configure_logging(config.log_level)
