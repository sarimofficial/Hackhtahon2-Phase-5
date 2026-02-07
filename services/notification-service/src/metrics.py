"""
Prometheus metrics for notification service monitoring

Tracks notification delivery success rate, latency, and failures
"""
from prometheus_client import Counter, Histogram, Gauge, generate_latest
import structlog
import os

logger = structlog.get_logger()

# Service identification
SERVICE_NAME = "notification-service"
INSTANCE_ID = os.getenv("HOSTNAME", "unknown")

# Standard service health metric
service_up = Gauge(
    "service_up",
    "Service health status (1=up, 0=down)",
    ["service", "instance"]
)

# Standard HTTP request metrics
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["service", "method", "path", "status"]
)

http_request_duration_seconds = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["service", "method", "path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)
)

http_request_errors_total = Counter(
    "http_request_errors_total",
    "Total HTTP request errors",
    ["service", "method", "path", "error_type"]
)

# Notification delivery metrics
notifications_sent = Counter(
    'notifications_sent_total',
    'Total number of notifications sent',
    ['status', 'channel', 'event_type']
)

notification_delivery_duration = Histogram(
    'notification_delivery_duration_seconds',
    'Time taken to deliver a notification',
    ['channel'],
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
)

# Event processing metrics
events_processed = Counter(
    'events_processed_total',
    'Total number of events processed',
    ['event_type', 'status']
)

duplicate_events = Counter(
    'duplicate_events_total',
    'Total number of duplicate events detected',
    ['event_type']
)

# Channel-specific metrics
channel_failures = Counter(
    'channel_failures_total',
    'Total number of channel delivery failures',
    ['channel', 'error_type']
)

# User preference metrics
notifications_skipped = Counter(
    'notifications_skipped_total',
    'Total number of notifications skipped due to user preferences',
    ['reason']
)


def record_notification_sent(status: str, channel: str, event_type: str):
    """Record notification sent metric"""
    notifications_sent.labels(status=status, channel=channel, event_type=event_type).inc()


def record_notification_duration(channel: str, duration: float):
    """Record notification delivery duration"""
    notification_delivery_duration.labels(channel=channel).observe(duration)


def record_event_processed(event_type: str, status: str):
    """Record event processed metric"""
    events_processed.labels(event_type=event_type, status=status).inc()


def record_duplicate_event(event_type: str):
    """Record duplicate event detected"""
    duplicate_events.labels(event_type=event_type).inc()


def record_channel_failure(channel: str, error_type: str):
    """Record channel delivery failure"""
    channel_failures.labels(channel=channel, error_type=error_type).inc()


def record_notification_skipped(reason: str):
    """Record notification skipped"""
    notifications_skipped.labels(reason=reason).inc()


def get_metrics_summary() -> dict:
    """
    Get metrics summary in JSON format

    Returns:
        Dictionary with key metrics
    """
    # Calculate success rate
    total_sent = sum(
        notifications_sent.labels(status=s, channel=c, event_type=e)._value.get()
        for s in ['success', 'failed']
        for c in ['email', 'push', 'in_app']
        for e in ['created', 'completed', 'updated', 'deleted', 'reminder']
    )

    successful_sent = sum(
        notifications_sent.labels(status='success', channel=c, event_type=e)._value.get()
        for c in ['email', 'push', 'in_app']
        for e in ['created', 'completed', 'updated', 'deleted', 'reminder']
    )

    success_rate = (successful_sent / total_sent * 100) if total_sent > 0 else 100.0

    return {
        "notifications_sent_total": {
            "success": successful_sent,
            "failed": total_sent - successful_sent,
            "total": total_sent
        },
        "events_processed_total": sum(
            events_processed.labels(event_type=e, status=s)._value.get()
            for e in ['created', 'completed', 'updated', 'deleted', 'reminder']
            for s in ['success', 'failed']
        ),
        "duplicate_events_total": sum(
            duplicate_events.labels(event_type=e)._value.get()
            for e in ['created', 'completed', 'updated', 'deleted', 'reminder']
        ),
        "notifications_skipped_total": sum(
            notifications_skipped.labels(reason=r)._value.get()
            for r in ['disabled', 'quiet_hours', 'no_preferences']
        ),
        "success_rate_percent": round(success_rate, 2),
        "health_status": "healthy" if success_rate >= 95 else "degraded"
    }


def get_metrics_text() -> str:
    """
    Get metrics in Prometheus text format

    Returns:
        Prometheus-formatted metrics string
    """
    return generate_latest().decode('utf-8')
