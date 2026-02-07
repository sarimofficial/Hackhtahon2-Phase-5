"""
Audit Service - Main Application

Event-driven microservice for audit logging and compliance.
Consumes all task events from Kafka and logs them to PostgreSQL.
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from datetime import datetime
import structlog

from .config import settings
from .database import init_db, get_session
from .models import AuditLog
from .idempotency import create_idempotency_key, is_duplicate, mark_processed

# Setup structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("audit_service_starting", config=settings.dict())
    await init_db()
    yield
    # Shutdown
    logger.info("audit_service_shutting_down")


# Create FastAPI app
app = FastAPI(
    title="Audit Service",
    description="Event-driven microservice for audit logging and compliance",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
async def health():
    """Health check endpoint for liveness probes."""
    return {"status": "healthy", "service": "audit-service"}


@app.get("/ready")
async def ready():
    """Readiness check endpoint for readiness probes."""
    # TODO: Add database connectivity check
    return {"status": "ready", "service": "audit-service"}


@app.get("/dapr/subscribe")
async def subscribe():
    """
    Dapr subscription endpoint.

    Tells Dapr which topics to subscribe to and which endpoints to call.
    """
    subscriptions = [
        {
            "pubsubname": settings.PUBSUB_NAME,
            "topic": settings.TOPIC_NAME,
            "route": "/task-events"
        }
    ]

    logger.info("dapr_subscription_registered", subscriptions=subscriptions)
    return subscriptions


@app.post("/task-events")
async def handle_task_event(request: Request):
    """
    Handle task events from Kafka via Dapr.

    Logs all task events (created, updated, completed, deleted, reminder)
    to the audit_logs table for compliance and debugging.

    Args:
        request: FastAPI request containing event data

    Returns:
        dict: Status response for Dapr
    """
    try:
        # Parse event data from Dapr CloudEvents format
        event_data = await request.json()

        # Extract event fields
        # Dapr wraps events in CloudEvents format with 'data' field
        data = event_data.get("data", event_data)

        event_type = data.get("event_type")
        task_id = data.get("task_id")
        user_id = data.get("user_id")
        task_data = data.get("task_data", {})
        timestamp_str = data.get("timestamp")
        correlation_id = data.get("correlation_id")

        logger.info(
            "event_received",
            event_type=event_type,
            task_id=task_id,
            user_id=user_id,
            correlation_id=correlation_id
        )

        # Validate required fields
        if not all([event_type, task_id, user_id, correlation_id, timestamp_str]):
            logger.error(
                "invalid_event_missing_fields",
                event_data=data
            )
            raise HTTPException(
                status_code=400,
                detail="Missing required event fields"
            )

        # Check idempotency
        idempotency_key = create_idempotency_key(correlation_id, task_id)
        if await is_duplicate(idempotency_key):
            logger.info(
                "duplicate_event_skipped",
                idempotency_key=idempotency_key,
                event_type=event_type,
                task_id=task_id
            )
            return {"status": "SUCCESS", "reason": "duplicate"}

        # Parse timestamp
        try:
            timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        except (ValueError, AttributeError) as e:
            logger.error(
                "invalid_timestamp_format",
                timestamp=timestamp_str,
                error=str(e)
            )
            raise HTTPException(
                status_code=400,
                detail=f"Invalid timestamp format: {timestamp_str}"
            )

        # Create audit log entry
        audit_log = AuditLog(
            event_type=event_type,
            task_id=task_id,
            user_id=user_id,
            task_data=task_data,
            timestamp=timestamp,
            correlation_id=correlation_id
        )

        # Save to database
        async for session in get_session():
            try:
                session.add(audit_log)
                await session.commit()
                await session.refresh(audit_log)

                logger.info(
                    "audit_log_created",
                    audit_log_id=audit_log.id,
                    event_type=event_type,
                    task_id=task_id,
                    user_id=user_id,
                    correlation_id=correlation_id
                )

                # Mark as processed after successful save
                await mark_processed(idempotency_key)

                return {"status": "SUCCESS"}

            except Exception as e:
                await session.rollback()
                logger.error(
                    "database_save_failed",
                    event_type=event_type,
                    task_id=task_id,
                    error=str(e),
                    exc_info=True
                )
                # Re-raise to trigger Dapr retry
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to save audit log: {str(e)}"
                )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(
            "event_processing_failed",
            error=str(e),
            exc_info=True
        )
        # Return 500 to trigger Dapr retry
        raise HTTPException(
            status_code=500,
            detail=f"Event processing failed: {str(e)}"
        )


@app.get("/metrics")
async def metrics():
    """
    Metrics endpoint for monitoring.

    Returns basic metrics about audit log processing.
    """
    # TODO: Implement Prometheus metrics
    return {
        "service": "audit-service",
        "status": "operational"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=settings.SERVICE_PORT,
        reload=True
    )
