"""
Recurring Task Service - Main Application

Event-driven microservice that automatically creates next task instances
for recurring tasks when they are completed.
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, Response
from prometheus_client import make_asgi_app
import structlog
from typing import Dict, Any

from .config import config
from .handlers.task_events import handle_task_event
from .metrics import (
    get_metrics_text,
    get_metrics_summary,
    CONTENT_TYPE_LATEST,
    service_up,
    SERVICE_NAME,
    INSTANCE_ID
)
from .middleware.correlation import CorrelationIdMiddleware
from .middleware.metrics import MetricsMiddleware

# Initialize structured logging
logger = structlog.get_logger()

# Create FastAPI app
app = FastAPI(
    title="Recurring Task Service",
    description="Automatically creates next instances for recurring tasks",
    version="1.0.0"
)

# Add monitoring middleware (order matters: correlation ID first, then metrics)
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(MetricsMiddleware)

# Mount Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


@app.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint for liveness probes."""
    return {"status": "healthy"}


@app.get("/ready")
async def readiness_check() -> Dict[str, str]:
    """Readiness check endpoint for readiness probes."""
    # TODO: Add checks for Redis connection, backend API availability
    return {"status": "ready"}


@app.get("/dapr/subscribe")
async def dapr_subscribe() -> list:
    """
    Dapr subscription endpoint.

    Returns subscription configuration for task-events topic.
    Dapr will automatically subscribe this service to the specified topic.
    """
    return [
        {
            "pubsubname": "kafka-pubsub",
            "topic": "task-events",
            "route": "/task-events"
        }
    ]


@app.post("/task-events")
async def task_events_endpoint(request: Request) -> Dict[str, str]:
    """
    Task events handler endpoint.

    Receives task completion events from Dapr and processes recurring tasks.
    """
    try:
        event_data = await request.json()
        logger.info("received_event", event_data=event_data)

        # Process the event
        result = await handle_task_event(event_data)

        return result
    except Exception as e:
        logger.error("event_processing_failed", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/metrics")
async def metrics_endpoint(format: str = "json") -> Response:
    """
    Metrics endpoint for monitoring.

    Returns Prometheus-compatible metrics for recurring task creation.

    Args:
        format: Response format - "json" for JSON summary, "prometheus" for Prometheus text format

    Returns:
        Metrics in requested format
    """
    if format == "prometheus":
        # Return Prometheus text format for scraping
        metrics_text = get_metrics_text()
        return Response(content=metrics_text, media_type=CONTENT_TYPE_LATEST)
    else:
        # Return JSON summary for human readability
        return JSONResponse(content=get_metrics_summary())


@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    logger.info(
        "service_starting",
        service=SERVICE_NAME,
        instance=INSTANCE_ID,
        config=config.dict()
    )

    # Set service as up
    service_up.labels(service=SERVICE_NAME, instance=INSTANCE_ID).set(1)
    logger.info("service_up", service=SERVICE_NAME, instance=INSTANCE_ID)


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    logger.info("service_shutting_down", service=SERVICE_NAME, instance=INSTANCE_ID)

    # Set service as down
    service_up.labels(service=SERVICE_NAME, instance=INSTANCE_ID).set(0)
