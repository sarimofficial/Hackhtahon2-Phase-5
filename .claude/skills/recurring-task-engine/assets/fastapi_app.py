"""
FastAPI Integration for Recurring Service

Complete FastAPI application for the recurring-service microservice.
"""
from fastapi import FastAPI, Request
from contextlib import asynccontextmanager
import logging
from .event_consumer import handle_task_completed_event, DAPR_SUBSCRIPTION

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown."""
    logger.info("Recurring service starting up...")
    yield
    logger.info("Recurring service shutting down...")


app = FastAPI(
    title="Todo Recurring Service",
    description="Handles recurring task creation via Kafka events",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "recurring-service"}


@app.get("/dapr/subscribe")
async def dapr_subscribe():
    """
    Dapr subscription endpoint.

    Returns the subscription configuration for Dapr to route events.
    """
    return [DAPR_SUBSCRIPTION]


@app.post("/task-events")
async def receive_task_event(request: Request):
    """
    Receive task events from Dapr pub/sub.

    This endpoint is called by Dapr when a message arrives on the task-events topic.
    """
    try:
        # Parse the event data
        event_data = await request.json()

        logger.info(f"Received event: {event_data.get('event_type')} for task {event_data.get('task_id')}")

        # Handle the event
        result = await handle_task_completed_event(event_data)

        logger.info(f"Event processing result: {result}")

        return result
    except Exception as e:
        logger.error(f"Error processing event: {e}")
        return {"status": "error", "message": str(e)}


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "recurring-service",
        "description": "Handles recurring task creation",
        "endpoints": {
            "health": "/health",
            "subscribe": "/dapr/subscribe",
            "events": "/task-events"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
