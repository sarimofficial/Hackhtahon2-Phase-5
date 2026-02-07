"""
Notification Service - Event-driven microservice for task notifications

This service consumes events from Kafka via Dapr and sends notifications to users
via multiple channels (email, push, in-app).
"""
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
import structlog
from prometheus_client import make_asgi_app

from .config import settings
from .logging_config import setup_logging
from .metrics import (
    get_metrics_summary,
    get_metrics_text,
    service_up,
    SERVICE_NAME,
    INSTANCE_ID
)
from .middleware.correlation import CorrelationIdMiddleware
from .middleware.metrics import MetricsMiddleware

# Setup structured logging
setup_logging()
logger = structlog.get_logger()

# Initialize FastAPI app
app = FastAPI(
    title="Notification Service",
    description="Event-driven microservice for task notifications and reminders",
    version="1.0.0"
)

# Add monitoring middleware (order matters: correlation ID first, then metrics)
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(MetricsMiddleware)

# Mount Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


@app.on_event("startup")
async def startup_event():
    """Initialize service on startup"""
    logger.info(
        "notification_service_starting",
        service=SERVICE_NAME,
        instance=INSTANCE_ID,
        redis_url=settings.REDIS_URL,
        database_url=settings.DATABASE_URL[:30] + "..." if settings.DATABASE_URL else None,
        service_port=settings.SERVICE_PORT
    )

    # Set service as up
    service_up.labels(service=SERVICE_NAME, instance=INSTANCE_ID).set(1)
    logger.info("service_up", service=SERVICE_NAME, instance=INSTANCE_ID)


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("notification_service_shutting_down", service=SERVICE_NAME, instance=INSTANCE_ID)

    # Set service as down
    service_up.labels(service=SERVICE_NAME, instance=INSTANCE_ID).set(0)


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "notification-service"}


@app.get("/ready")
async def ready():
    """Readiness check endpoint"""
    # TODO: Add checks for Redis, database connectivity
    return {"status": "ready", "service": "notification-service"}


@app.get("/dapr/subscribe")
async def subscribe():
    """
    Dapr subscription endpoint

    Tells Dapr which topics to subscribe to and which endpoints to call
    """
    subscriptions = [
        {
            "pubsubname": "kafka-pubsub",
            "topic": "task-events",
            "route": "/task-events"
        },
        {
            "pubsubname": "kafka-pubsub",
            "topic": "task-reminders",
            "route": "/task-reminders"
        }
    ]

    logger.info(
        "dapr_subscription_registered",
        subscriptions=subscriptions
    )

    return subscriptions


@app.post("/task-events")
async def handle_task_events(request: Request):
    """
    Handle task events (created, completed, updated, deleted)

    Called by Dapr when events are published to task-events topic
    """
    from .handlers.task_events import handle_task_event

    try:
        event = await request.json()

        logger.info(
            "task_event_received",
            event_type=event.get("data", {}).get("event_type"),
            task_id=event.get("data", {}).get("task_id"),
            correlation_id=event.get("id")
        )

        # Process event
        result = await handle_task_event(event)

        return JSONResponse(content=result, status_code=200)

    except Exception as e:
        logger.error(
            "task_event_processing_failed",
            error=str(e),
            exc_info=True
        )
        # Return 500 to trigger Dapr retry
        return JSONResponse(
            content={"status": "ERROR", "error": str(e)},
            status_code=500
        )


@app.post("/task-reminders")
async def handle_task_reminders(request: Request):
    """
    Handle task reminder events

    Called by Dapr when reminder events are published to task-reminders topic
    """
    from .handlers.reminders import handle_reminder_event

    try:
        event = await request.json()

        logger.info(
            "reminder_event_received",
            task_id=event.get("data", {}).get("task_id"),
            correlation_id=event.get("id")
        )

        # Process reminder event
        result = await handle_reminder_event(event)

        return JSONResponse(content=result, status_code=200)

    except Exception as e:
        logger.error(
            "reminder_event_processing_failed",
            error=str(e),
            exc_info=True
        )
        # Return 500 to trigger Dapr retry
        return JSONResponse(
            content={"status": "ERROR", "error": str(e)},
            status_code=500
        )


@app.get("/metrics")
async def metrics_endpoint(format: str = "json"):
    """
    Metrics endpoint for monitoring

    Supports both JSON and Prometheus formats
    """
    if format == "prometheus":
        metrics_text = get_metrics_text()
        return Response(content=metrics_text, media_type=CONTENT_TYPE_LATEST)
    else:
        return JSONResponse(content=get_metrics_summary())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=settings.SERVICE_PORT,
        reload=True
    )
