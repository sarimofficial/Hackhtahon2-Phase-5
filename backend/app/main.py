"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app
from .config import settings
from .database import init_db
from .routers import tasks, chat, auth, cron
from .middleware.correlation import CorrelationIdMiddleware
from .middleware.metrics import MetricsMiddleware
from .metrics import service_up, SERVICE_NAME, INSTANCE_ID
from .logging_config import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting backend service", service=SERVICE_NAME, instance=INSTANCE_ID)
    await init_db()

    # Set service as up
    service_up.labels(service=SERVICE_NAME, instance=INSTANCE_ID).set(1)
    logger.info("Service is up and ready", service=SERVICE_NAME, instance=INSTANCE_ID)

    yield

    # Shutdown
    logger.info("Shutting down backend service", service=SERVICE_NAME, instance=INSTANCE_ID)
    service_up.labels(service=SERVICE_NAME, instance=INSTANCE_ID).set(0)


app = FastAPI(
    title="Todo API",
    description="Phase II Full-Stack Todo Application API with AI Chatbot",
    version="2.0.0",
    lifespan=lifespan,
)

# Parse CORS origins from settings
origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=600,
)

# Add monitoring middleware (order matters: correlation ID first, then metrics)
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(MetricsMiddleware)

# Mount Prometheus metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


# Include routers
app.include_router(tasks.router)
app.include_router(chat.router)
app.include_router(auth.router, prefix="/api")
app.include_router(cron.router, prefix="/api")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "cors": "enabled"}
