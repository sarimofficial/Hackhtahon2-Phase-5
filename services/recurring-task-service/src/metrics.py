"""
Metrics collection for Recurring Task Service.

Provides Prometheus-compatible metrics for monitoring recurring task creation.
"""
import structlog
import os
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from typing import Dict, Any

logger = structlog.get_logger()

# Service identification
SERVICE_NAME = "recurring-task-service"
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

# Counters
recurring_tasks_created = Counter(
    'recurring_tasks_created_total',
    'Total number of recurring task instances created',
    ['status']  # success, failed
)

recurring_series_completed = Counter(
    'recurring_series_completed_total',
    'Total number of recurring series completed',
    ['reason']  # count_limit, until_limit, no_next_occurrence
)

invalid_rrule_patterns = Counter(
    'invalid_rrule_patterns_total',
    'Total number of invalid rrule patterns encountered'
)

duplicate_events = Counter(
    'duplicate_events_total',
    'Total number of duplicate events skipped'
)

# Histogram for task creation duration
task_creation_duration = Histogram(
    'task_creation_duration_seconds',
    'Time taken to create a recurring task instance',
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
)


def record_task_created_success():
    """Record successful task creation."""
    recurring_tasks_created.labels(status='success').inc()
    logger.debug("metric_recorded", metric="recurring_tasks_created", status="success")


def record_task_created_failure():
    """Record failed task creation."""
    recurring_tasks_created.labels(status='failed').inc()
    logger.debug("metric_recorded", metric="recurring_tasks_created", status="failed")


def record_series_completed(reason: str):
    """
    Record recurring series completion.

    Args:
        reason: Completion reason (count_limit, until_limit, no_next_occurrence)
    """
    recurring_series_completed.labels(reason=reason).inc()
    logger.debug("metric_recorded", metric="recurring_series_completed", reason=reason)


def record_invalid_rrule():
    """Record invalid rrule pattern encountered."""
    invalid_rrule_patterns.inc()
    logger.debug("metric_recorded", metric="invalid_rrule_patterns")


def record_duplicate_event():
    """Record duplicate event skipped."""
    duplicate_events.inc()
    logger.debug("metric_recorded", metric="duplicate_events")


def get_metrics_text() -> str:
    """
    Get Prometheus metrics in text format.

    Returns:
        Metrics in Prometheus text format
    """
    return generate_latest().decode('utf-8')


def get_metrics_summary() -> Dict[str, Any]:
    """
    Get metrics summary as JSON.

    Returns:
        Dictionary with metric values and calculated success rate
    """
    # Get counter values
    created_success = recurring_tasks_created.labels(status='success')._value.get()
    created_failed = recurring_tasks_created.labels(status='failed')._value.get()

    # Calculate success rate
    total_attempts = created_success + created_failed
    success_rate = (created_success / total_attempts * 100) if total_attempts > 0 else 100.0

    # Get series completion counts
    count_limit_completions = recurring_series_completed.labels(reason='count_limit')._value.get()
    until_limit_completions = recurring_series_completed.labels(reason='until_limit')._value.get()
    no_next_completions = recurring_series_completed.labels(reason='no_next_occurrence')._value.get()

    # Get error counts
    invalid_rrule_count = invalid_rrule_patterns._value.get()
    duplicate_event_count = duplicate_events._value.get()

    return {
        "recurring_tasks_created_total": {
            "success": created_success,
            "failed": created_failed,
            "total": total_attempts
        },
        "recurring_series_completed_total": {
            "count_limit": count_limit_completions,
            "until_limit": until_limit_completions,
            "no_next_occurrence": no_next_completions,
            "total": count_limit_completions + until_limit_completions + no_next_completions
        },
        "invalid_rrule_patterns_total": invalid_rrule_count,
        "duplicate_events_total": duplicate_event_count,
        "success_rate_percent": round(success_rate, 2),
        "health_status": "healthy" if success_rate >= 95.0 else "degraded"
    }
