"""
Event publisher for task events via Dapr pub/sub.

Provides non-blocking event publishing to Kafka/Redpanda through Dapr HTTP API,
enabling asynchronous communication between microservices.
"""

import httpx
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, Optional

from .schema import TaskEvent

logger = logging.getLogger(__name__)

# Dapr configuration
DAPR_HTTP_PORT = 3500
PUBSUB_NAME = "kafka-pubsub"
TOPIC_NAME = "task-events"
PUBLISH_TIMEOUT = 5.0


async def publish_task_event(
    event_type: str,
    task_id: int,
    user_id: str,
    task_data: Dict[str, Any]
) -> bool:
    """
    Publish task event to Kafka via Dapr (non-blocking).

    This function publishes task events to the task-events Kafka topic through
    Dapr's pub/sub HTTP API. Event publishing is non-blocking - failures are
    logged but do not raise exceptions, ensuring user operations are not impacted.

    Args:
        event_type: Type of event (created, updated, completed, deleted, reminder)
        task_id: ID of the task (must be positive integer)
        user_id: ID of the user who owns the task
        task_data: Full task object as dictionary

    Returns:
        bool: True if event published successfully, False otherwise

    Example:
        >>> await publish_task_event(
        ...     event_type="created",
        ...     task_id=123,
        ...     user_id="user-uuid",
        ...     task_data={"title": "New task", "completed": False}
        ... )
        True

    Note:
        - Event publishing failures do NOT raise exceptions
        - All errors are logged with structured logging
        - Correlation IDs enable distributed tracing
        - Events are validated before publishing
    """
    # Generate correlation ID for distributed tracing
    correlation_id = str(uuid.uuid4())

    # Create event payload
    event_payload = {
        "event_type": event_type,
        "task_id": task_id,
        "user_id": user_id,
        "task_data": task_data,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "correlation_id": correlation_id,
        "version": "1.0"
    }

    # Validate event schema before publishing
    try:
        TaskEvent(**event_payload)
    except Exception as e:
        logger.error(
            f"Event schema validation failed: {event_type}",
            extra={
                "error": str(e),
                "event": event_payload,
                "correlation_id": correlation_id
            }
        )
        return False

    # Publish event to Dapr
    dapr_url = f"http://localhost:{DAPR_HTTP_PORT}/v1.0/publish/{PUBSUB_NAME}/{TOPIC_NAME}"

    try:
        async with httpx.AsyncClient(timeout=PUBLISH_TIMEOUT) as client:
            response = await client.post(
                dapr_url,
                json=event_payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()

            logger.info(
                f"Event published: {event_type}",
                extra={
                    "correlation_id": correlation_id,
                    "task_id": task_id,
                    "user_id": user_id,
                    "event_type": event_type
                }
            )
            return True

    except httpx.TimeoutException:
        logger.error(
            f"Event publishing timeout: {event_type}",
            extra={
                "correlation_id": correlation_id,
                "task_id": task_id,
                "user_id": user_id,
                "timeout": PUBLISH_TIMEOUT,
                "dapr_url": dapr_url
            }
        )
        return False

    except httpx.HTTPStatusError as e:
        logger.error(
            f"Event publishing failed: {event_type} - HTTP {e.response.status_code}",
            extra={
                "correlation_id": correlation_id,
                "task_id": task_id,
                "user_id": user_id,
                "status_code": e.response.status_code,
                "response_body": e.response.text,
                "dapr_url": dapr_url
            }
        )
        return False

    except httpx.RequestError as e:
        logger.error(
            f"Event publishing request error: {event_type}",
            extra={
                "correlation_id": correlation_id,
                "task_id": task_id,
                "user_id": user_id,
                "error": str(e),
                "error_type": type(e).__name__,
                "dapr_url": dapr_url
            }
        )
        return False

    except Exception as e:
        logger.error(
            f"Event publishing unexpected error: {event_type}",
            extra={
                "correlation_id": correlation_id,
                "task_id": task_id,
                "user_id": user_id,
                "error": str(e),
                "error_type": type(e).__name__,
                "dapr_url": dapr_url
            }
        )
        return False
