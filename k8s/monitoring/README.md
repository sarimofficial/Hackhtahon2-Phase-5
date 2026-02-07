# Monitoring & Observability

Comprehensive monitoring and observability for Phase V Todo microservices using Prometheus, Grafana, Loki, and structured logging.

## Overview

This monitoring stack provides:
- **Metrics Collection**: Prometheus scrapes metrics from all services every 15 seconds
- **Structured Logging**: JSON logs with correlation IDs for distributed tracing
- **Log Aggregation**: Centralized log search via Loki
- **Alerting**: Proactive notifications for critical issues via AlertManager
- **Dashboards**: Real-time visualization via Grafana

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Backend   │────▶│ Prometheus  │────▶│   Grafana   │
│  /metrics   │     │  (scrape)   │     │ (visualize) │
└─────────────┘     └─────────────┘     └─────────────┘
       │                    │
       │ JSON logs          │ alerts
       ▼                    ▼
┌─────────────┐     ┌─────────────┐
│    Loki     │     │AlertManager │
│ (aggregate) │     │  (notify)   │
└─────────────┘     └─────────────┘
```

## Quick Start

### Prerequisites

- Kubernetes cluster (Minikube or cloud)
- Helm v4.1.0+
- kubectl configured

### 1. Deploy Monitoring Infrastructure

```bash
# Create monitoring namespace
kubectl create namespace monitoring

# Deploy Prometheus
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install prometheus prometheus-community/prometheus \
  --namespace monitoring \
  --values k8s/monitoring/prometheus/values.yaml

# Deploy Grafana
helm repo add grafana https://grafana.github.io/helm-charts
helm install grafana grafana/grafana \
  --namespace monitoring \
  --set adminPassword=admin

# Deploy Loki
helm install loki grafana/loki-stack \
  --namespace monitoring \
  --set grafana.enabled=false

# Deploy AlertManager (included with Prometheus)
```

### 2. Configure Prometheus

```bash
# Apply Prometheus configuration
kubectl create configmap prometheus-config \
  --from-file=k8s/monitoring/prometheus/prometheus.yaml \
  --namespace monitoring

# Apply alert rules
kubectl create configmap prometheus-alerts \
  --from-file=k8s/monitoring/alerts/ \
  --namespace monitoring
```

### 3. Deploy Services with Monitoring

Services automatically expose metrics when deployed:

```bash
# Deploy backend with Prometheus annotations
helm upgrade --install backend ./k8s/charts/backend \
  --namespace todo \
  --set image.tag=latest
```

### 4. Access Dashboards

```bash
# Port forward Grafana
kubectl port-forward -n monitoring svc/grafana 3000:80

# Open browser
open http://localhost:3000
# Login: admin / admin

# Import dashboards from k8s/monitoring/dashboards/
```

## Metrics

### Service Metrics

All services expose these standard metrics at `/metrics`:

| Metric | Type | Description | Labels |
|--------|------|-------------|--------|
| `service_up` | Gauge | Service health (1=up, 0=down) | service, instance |
| `http_requests_total` | Counter | Total HTTP requests | service, method, path, status |
| `http_request_duration_seconds` | Histogram | Request latency | service, method, path |
| `http_request_errors_total` | Counter | Request errors | service, method, path, error_type |
| `process_cpu_seconds_total` | Counter | CPU usage | service, instance |
| `process_resident_memory_bytes` | Gauge | Memory usage | service, instance |

### Business Metrics

| Metric | Type | Description | Labels |
|--------|------|-------------|--------|
| `tasks_created_total` | Counter | Tasks created | user_id |
| `tasks_completed_total` | Counter | Tasks completed | user_id |
| `events_processed_total` | Counter | Events processed | service, topic, status |
| `event_processing_duration_seconds` | Histogram | Event processing latency | service, topic |
| `dlq_messages_total` | Counter | Dead letter queue messages | service, topic |
| `idempotency_cache_hits_total` | Counter | Idempotency cache hits | service |

### Example Queries

```promql
# Request rate by service
sum(rate(http_requests_total[5m])) by (service)

# Error rate percentage
sum(rate(http_requests_total{status=~"5.."}[5m])) by (service)
/
sum(rate(http_requests_total[5m])) by (service) * 100

# p95 latency
histogram_quantile(0.95,
  sum(rate(http_request_duration_seconds_bucket[5m])) by (service, le)
)

# CPU usage
rate(process_cpu_seconds_total[5m])

# Memory usage in MB
process_resident_memory_bytes / 1024 / 1024
```

## Structured Logging

### Log Format

All services emit structured JSON logs:

```json
{
  "timestamp": "2026-02-07T10:30:00.123Z",
  "level": "INFO",
  "service": "backend",
  "instance": "backend-7d8f9c-abc123",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Task created successfully",
  "task_id": 123,
  "user_id": "user-uuid",
  "duration_ms": 45
}
```

### Log Levels

- **ERROR**: Errors requiring immediate attention
- **WARN**: Warnings that may require investigation
- **INFO**: Informational messages for audit trail
- **DEBUG**: Detailed debugging (disabled in production)

### Searching Logs

In Grafana Explore with Loki data source:

```logql
# All logs from backend service
{service="backend"}

# Error logs only
{service="backend"} |= "ERROR"

# Logs for specific correlation ID
{service="backend"} | json | correlation_id="550e8400-e29b-41d4-a716-446655440000"

# Logs for specific user
{service="backend"} | json | user_id="user-uuid"

# Logs with high latency
{service="backend"} | json | duration_ms > 1000
```

## Distributed Tracing

### Correlation IDs

Every request gets a unique correlation ID (UUID v4) that flows through all services:

1. **Generation**: Backend generates correlation ID if not present in `X-Correlation-ID` header
2. **Propagation**: Correlation ID included in all outgoing HTTP requests and Dapr calls
3. **Logging**: Correlation ID automatically added to all log entries
4. **Response**: Correlation ID returned in `X-Correlation-ID` response header

### Tracing a Request

```bash
# Make request with custom correlation ID
curl -H "X-Correlation-ID: my-trace-123" http://localhost:8000/api/tasks

# Search logs by correlation ID in Grafana
{service=~"backend|notification-service"} | json | correlation_id="my-trace-123"
```

## Alerts

### Critical Alerts (P1)

| Alert | Condition | Duration | Action |
|-------|-----------|----------|--------|
| ServiceDown | `service_up == 0` | 2 minutes | Check pod status, logs |
| HighErrorRate | Error rate > 5% | 5 minutes | Check logs, recent deployments |
| HighLatency | p95 > 2 seconds | 5 minutes | Check resource usage, database |
| DeadLetterQueueGrowing | DLQ messages > 10 | 5 minutes | Check event processing logs |

### Warning Alerts (P2)

| Alert | Condition | Duration | Action |
|-------|-----------|----------|--------|
| HighCPUUsage | CPU > 80% | 10 minutes | Consider scaling up |
| HighMemoryUsage | Memory > 800MB | 10 minutes | Check for memory leaks |
| SlowEventProcessing | Event p95 > 5s | 10 minutes | Check Kafka lag, processing logic |

### Alert Configuration

Alerts are defined in:
- `k8s/monitoring/alerts/critical.yaml` - Critical alerts
- `k8s/monitoring/alerts/warning.yaml` - Warning alerts

Each alert includes:
- **Summary**: Brief description
- **Description**: Detailed context with metric values
- **Runbook URL**: Link to response procedures
- **Dashboard URL**: Link to relevant dashboard

## Dashboards

### Available Dashboards

1. **Overview Dashboard** (`overview.json`)
   - Service health status
   - Request rate across all services
   - Error rate across all services
   - Latency (p50, p95, p99)
   - CPU and memory usage
   - Business metrics (tasks created/completed)

2. **Backend Dashboard** (`backend.json`)
   - Detailed backend metrics
   - Request rate by endpoint
   - Latency by endpoint
   - CPU/memory by instance
   - Business metrics by user
   - Event processing metrics
   - Dead letter queue status

### Importing Dashboards

```bash
# Via Grafana UI
1. Open Grafana (http://localhost:3000)
2. Click "+" → "Import"
3. Upload JSON file from k8s/monitoring/dashboards/
4. Select Prometheus data source
5. Click "Import"

# Via API
curl -X POST http://admin:admin@localhost:3000/api/dashboards/db \
  -H "Content-Type: application/json" \
  -d @k8s/monitoring/dashboards/overview.json
```

## Troubleshooting

### Metrics Not Appearing

```bash
# Check if service exposes /metrics
kubectl port-forward -n todo svc/backend 8000:8000
curl http://localhost:8000/metrics

# Check Prometheus targets
kubectl port-forward -n monitoring svc/prometheus-server 9090:80
# Open http://localhost:9090/targets

# Check pod annotations
kubectl get pod -n todo -o yaml | grep prometheus.io
```

### Logs Not Searchable

```bash
# Check Loki is running
kubectl get pods -n monitoring | grep loki

# Check log format
kubectl logs -n todo deployment/backend | head -1 | jq .

# Test Loki query
curl -G -s "http://localhost:3100/loki/api/v1/query" \
  --data-urlencode 'query={service="backend"}' | jq .
```

### Alerts Not Firing

```bash
# Check AlertManager
kubectl port-forward -n monitoring svc/prometheus-alertmanager 9093:80
# Open http://localhost:9093

# Check alert rules loaded
kubectl get configmap prometheus-alerts -n monitoring

# Check Prometheus rules
# Open http://localhost:9090/rules
```

### Correlation IDs Missing

```bash
# Check middleware is loaded
kubectl logs -n todo deployment/backend | grep "correlation"

# Test correlation ID propagation
curl -v -H "X-Correlation-ID: test-123" http://localhost:8000/health
# Should see X-Correlation-ID: test-123 in response headers
```

## Best Practices

1. **Always include correlation IDs** in external requests
2. **Use structured logging** with key-value pairs, not string formatting
3. **Monitor alert fatigue** - tune thresholds to reduce false positives
4. **Review dashboards weekly** to identify trends
5. **Document runbooks** for each alert type
6. **Test alerts** by triggering conditions in staging
7. **Set up alert routing** to appropriate teams/channels
8. **Monitor the monitoring system** (meta-monitoring)
9. **Retain metrics and logs** for at least 30 days
10. **Use labels consistently** across all metrics

## Development

### Adding New Metrics

```python
from metrics import Counter

# Define metric
my_metric = Counter(
    "my_metric_total",
    "Description of metric",
    ["label1", "label2"]
)

# Increment metric
my_metric.labels(label1="value1", label2="value2").inc()
```

### Adding Structured Logs

```python
from logging_config import logger

# Log with context
logger.info(
    "Operation completed",
    operation="create_task",
    task_id=123,
    duration_ms=45
)

# Log error
logger.error(
    "Operation failed",
    operation="create_task",
    error=str(e),
    error_type=type(e).__name__
)
```

### Propagating Correlation IDs

```python
from logging_config import get_correlation_id
import httpx

# Get current correlation ID
correlation_id = get_correlation_id()

# Include in outgoing requests
async with httpx.AsyncClient() as client:
    response = await client.post(
        "http://other-service/api/endpoint",
        headers={"X-Correlation-ID": correlation_id}
    )
```

## References

- [ADR-002: Observability and Monitoring Architecture](../../history/adr/ADR-002-observability-and-monitoring-architecture.md)
- [Feature Spec](../specs/012-monitoring-observability/spec.md)
- [Implementation Plan](../specs/012-monitoring-observability/plan.md)
- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Loki Documentation](https://grafana.com/docs/loki/)
- [structlog Documentation](https://www.structlog.org/)
