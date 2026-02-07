"""
Prometheus metrics definitions for backend service.

This module defines all metrics collected by the backend service:
- Service health metrics (service_up)
- HTTP request metrics (count, latency, errors)
- Resource usage metrics (CPU, memory)
- Business metrics (tasks created, completed)
"""

from prometheus_client import Counter, Histogram, Gauge
import os

# Service identification
SERVICE_NAME = "backend"
INSTANCE_ID = os.getenv("HOSTNAME", "unknown")

# Service health metric
service_up = Gauge(
    "service_up",
    "Service health status (1=up, 0=down)",
    ["service", "instance"]
)

# HTTP request metrics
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

# Resource usage metrics (process metrics are automatically collected by prometheus-client)
# process_cpu_seconds_total - automatically collected
# process_resident_memory_bytes - automatically collected

# Business metrics
tasks_created_total = Counter(
    "tasks_created_total",
    "Total tasks created",
    ["user_id"]
)

tasks_completed_total = Counter(
    "tasks_completed_total",
    "Total tasks completed",
    ["user_id"]
)

# Event processing metrics (for Dapr pub/sub)
events_processed_total = Counter(
    "events_processed_total",
    "Total events processed",
    ["service", "topic", "status"]
)

event_processing_duration_seconds = Histogram(
    "event_processing_duration_seconds",
    "Event processing latency in seconds",
    ["service", "topic"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)
)

dlq_messages_total = Counter(
    "dlq_messages_total",
    "Total messages sent to dead letter queue",
    ["service", "topic"]
)

idempotency_cache_hits_total = Counter(
    "idempotency_cache_hits_total",
    "Total idempotency cache hits",
    ["service"]
)
