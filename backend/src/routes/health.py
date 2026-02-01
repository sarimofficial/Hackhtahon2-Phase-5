"""
Health Check Endpoints for Kubernetes Probes

This module provides health check endpoints for Kubernetes liveness and readiness probes.
"""

from fastapi import APIRouter, Response, status
from datetime import datetime
from typing import Dict, Any
import os

router = APIRouter()


@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """
    Health Check Endpoint (Liveness Probe)

    Returns 200 OK if the application is running.
    Used by Kubernetes liveness probe to determine if the container should be restarted.

    Returns:
        dict: Health status information
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "todo-backend",
    }


@router.get("/ready")
async def readiness_check(response: Response) -> Dict[str, Any]:
    """
    Readiness Check Endpoint (Readiness Probe)

    Returns 200 OK if the application is ready to serve traffic.
    Used by Kubernetes readiness probe to determine if traffic should be routed to this pod.

    Checks:
    - Database connection is available
    - Required environment variables are configured

    Returns:
        dict: Readiness status information
    """
    try:
        # Check if required environment variables are configured
        required_env_vars = [
            "DATABASE_URL",
            "COHERE_API_KEY",
            "BETTER_AUTH_SECRET",
        ]

        missing_vars = [var for var in required_env_vars if not os.getenv(var)]

        if missing_vars:
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
            return {
                "status": "not_ready",
                "reason": f"Missing environment variables: {', '.join(missing_vars)}",
                "timestamp": datetime.utcnow().isoformat(),
            }

        # TODO: Add database connectivity check when database connection is available
        # For now, we assume if env vars are set, the app is ready
        # In a full implementation, you would:
        # from sqlmodel import Session, select
        # from src.database import engine
        # with Session(engine) as session:
        #     session.exec(select(1))

        return {
            "status": "ready",
            "timestamp": datetime.utcnow().isoformat(),
            "service": "todo-backend",
            "checks": {
                "environment": "configured",
                "database": "not_checked",  # Update when DB check is implemented
            },
        }

    except Exception as e:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {
            "status": "not_ready",
            "reason": f"Readiness check failed: {str(e)}",
            "timestamp": datetime.utcnow().isoformat(),
        }
