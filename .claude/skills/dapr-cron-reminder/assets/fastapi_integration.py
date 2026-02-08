"""
FastAPI Integration for Reminder Cron

Adds the cron endpoint to an existing FastAPI application.
"""
from fastapi import FastAPI, Request
import logging
from .cron_handler import handle_reminder_cron

logger = logging.getLogger(__name__)

# This can be added to an existing FastAPI app (e.g., backend or notification-service)
app = FastAPI()


@app.post("/reminder-cron")
async def reminder_cron_endpoint(request: Request):
    """
    Dapr cron binding endpoint.

    This endpoint is called by Dapr every 5 minutes based on the cron schedule.
    Dapr sends a POST request with cron trigger data.

    Returns:
        Response indicating reminder processing status
    """
    logger.info("Received cron trigger from Dapr")

    # Handle the cron trigger
    result = await handle_reminder_cron(request)

    return result


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "reminder-cron"}


# Example: Adding to existing backend app
# from backend.main import app
# app.post("/reminder-cron")(reminder_cron_endpoint)
