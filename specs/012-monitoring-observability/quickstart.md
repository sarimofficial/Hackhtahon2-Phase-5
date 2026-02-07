# Monitoring & Observability Quick Start Guide

**Feature**: Metrics, Logging, Tracing, and Alerting for Microservices
**Last Updated**: 2026-02-06

## Prerequisites

- All services deployed to Kubernetes
- Prometheus installed for metrics collection
- Grafana installed for dashboards
- Loki or ELK stack for log aggregation (optional but recommended)
- AlertManager configured for alert delivery

## Quick Setup (20 Minutes)

### Step 1: Install Monitoring Stack

**Install Prometheus and Grafana** (using Helm):
```bash
# Add Prometheus community Helm repo
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Install Prometheus
helm install prometheus prometheus-community/prometheus -n monitoring --create-namespace

# Install Grafana
helm install grafana prometheus-community/grafana -n monitoring

# Get Grafana admin password
kubectl get secret --namespace monitoring grafana -o jsonpath="{.data.admin-password}" | base64 --decode ; echo
```

**Install Loki** (for log aggregation):
```bash
# Add Grafana Helm repo
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update

# Install Loki
helm install loki grafana/loki-stack -n monitoring
```

### Step 2: Add Metrics to Services

**Install prometheus-client**:
```bash
cd backend
pip install prometheus-client
```

**Add to requirements.txt**:
```txt
prometheus-client==0.19.0
```

**Create metrics module** (`backend/src/metrics.py`):
```python
from prometheus_client import Counter, Histogram, Gauge, make_asgi_app

# Define metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['service', 'method', 'path', 'status']
)

http_request_duration_seconds = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency',
    ['service', 'method', 'path']
)

service_up = Gauge(
    'service_up',
    'Service health status',
    ['service', 'instance']
)

tasks_created_total = Counter(
    'tasks_created_total',
    'Total tasks created',
    ['user_id']
)

tasks_completed_total = Counter(
    'tasks_completed_total',
    'Total tasks completed',
    ['user_id']
)
```

**Add metrics endpoint** (`backend/src/main.py`):
```python
from fastapi import FastAPI
from prometheus_client import make_asgi_app
from metrics import service_up
import os

app = FastAPI()

# Mount metrics endpoint
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

@app.on_event("startup")
async def startup():
    # Set service as up
    service_up.labels(
        service='backend',
        instance=os.getenv('HOSTNAME', 'unknown')
    ).set(1)
```

**Add metrics middleware** (`backend/src/middleware/metrics.py`):
```python
from fastapi import Request
from metrics import http_requests_total, http_request_duration_seconds
import time

async def metrics_middleware(request: Request, call_next):
    """Collect metrics for HTTP requests"""
    start_time = time.time()

    try:
        response = await call_next(request)

        # Record metrics
        http_requests_total.labels(
            service='backend',
            method=request.method,
            path=request.url.path,
            status=response.status_code
        ).inc()

        duration = time.time() - start_time
        http_request_duration_seconds.labels(
            service='backend',
            method=request.method,
            path=request.url.path
        ).observe(duration)

        return response

    except Exception as e:
        http_requests_total.labels(
            service='backend',
            method=request.method,
            path=request.url.path,
            status=500
        ).inc()
        raise

# Add to main.py
app.middleware("http")(metrics_middleware)
```

### Step 3: Add Structured Logging

**Install structlog**:
```bash
pip install structlog
```

**Add to requirements.txt**:
```txt
structlog==24.1.0
```

**Configure logging** (`backend/src/logging_config.py`):
```python
import structlog
import logging
import sys
from contextvars import ContextVar

# Context variable for correlation ID
correlation_id_var: ContextVar[str] = ContextVar('correlation_id', default=None)

def add_correlation_id(logger, method_name, event_dict):
    """Add correlation ID to log entries"""
    correlation_id = correlation_id_var.get()
    if correlation_id:
        event_dict['correlation_id'] = correlation_id
    return event_dict

def add_service_info(logger, method_name, event_dict):
    """Add service and instance info"""
    import os
    event_dict['service'] = 'backend'
    event_dict['instance'] = os.getenv('HOSTNAME', 'unknown')
    return event_dict

def configure_logging():
    """Configure structured logging"""
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            add_service_info,
            add_correlation_id,
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=True,
    )

configure_logging()
logger = structlog.get_logger()
```

**Add correlation ID middleware** (`backend/src/middleware/correlation.py`):
```python
from fastapi import Request
import uuid
from logging_config import correlation_id_var, logger

async def correlation_id_middleware(request: Request, call_next):
    """Generate or extract correlation ID"""
    correlation_id = request.headers.get('X-Correlation-ID')

    if not correlation_id:
        correlation_id = str(uuid.uuid4())
        logger.warning("No correlation ID provided, generated new one")

    # Set in context
    correlation_id_var.set(correlation_id)

    # Process request
    response = await call_next(request)

    # Add to response headers
    response.headers['X-Correlation-ID'] = correlation_id

    return response

# Add to main.py
app.middleware("http")(correlation_id_middleware)
```

**Use structured logging** (`backend/src/api/tasks.py`):
```python
from logging_config import logger

async def create_task(task: TaskCreate):
    logger.info("Creating task", title=task.title, user_id=task.user_id)

    try:
        new_task = Task(**task.dict())
        session.add(new_task)
        session.commit()

        logger.info("Task created successfully", task_id=new_task.id)
        return new_task

    except Exception as e:
        logger.error("Task creation failed", error=str(e))
        raise
```

### Step 4: Configure Prometheus Scraping

**Add annotations to Helm chart** (`k8s/charts/backend/templates/deployment.yaml`):
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "backend.fullname" . }}
spec:
  template:
    metadata:
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/path: "/metrics"
        prometheus.io/port: "8000"
```

**Verify metrics endpoint**:
```bash
# Port forward to backend
kubectl port-forward svc/backend 8000:8000 -n todo

# Check metrics endpoint
curl http://localhost:8000/metrics

# Expected output: Prometheus format metrics
# http_requests_total{service="backend",method="GET",path="/health",status="200"} 5.0
# http_request_duration_seconds_bucket{service="backend",method="GET",path="/health",le="0.005"} 5.0
```

### Step 5: Create Alert Rules

**Create alert rules file** (`k8s/monitoring/alerts/critical.yaml`):
```yaml
groups:
  - name: critical_alerts
    interval: 30s
    rules:
      - alert: ServiceDown
        expr: service_up == 0
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "Service {{ $labels.service }} is down"
          description: "Service {{ $labels.service }} instance {{ $labels.instance }} has been down for 2 minutes"

      - alert: HighErrorRate
        expr: |
          (
            sum(rate(http_requests_total{status=~"5.."}[5m])) by (service)
            /
            sum(rate(http_requests_total[5m])) by (service)
          ) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate on {{ $labels.service }}"
          description: "Service {{ $labels.service }} has error rate above 5%"

      - alert: HighLatency
        expr: |
          histogram_quantile(0.95,
            sum(rate(http_request_duration_seconds_bucket[5m])) by (service, le)
          ) > 2
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High latency on {{ $labels.service }}"
          description: "Service {{ $labels.service }} has p95 latency above 2s"
```

**Apply alert rules**:
```bash
# Create ConfigMap with alert rules
kubectl create configmap prometheus-alerts \
  --from-file=k8s/monitoring/alerts/ \
  -n monitoring

# Update Prometheus to use alert rules
# (This depends on your Prometheus installation method)
```

### Step 6: Create Grafana Dashboards

**Access Grafana**:
```bash
# Port forward to Grafana
kubectl port-forward svc/grafana 3000:80 -n monitoring

# Open in browser: http://localhost:3000
# Login: admin / <password from Step 1>
```

**Add Prometheus data source**:
1. Go to Configuration → Data Sources
2. Click "Add data source"
3. Select "Prometheus"
4. Set URL: `http://prometheus-server.monitoring.svc.cluster.local`
5. Click "Save & Test"

**Import overview dashboard**:
1. Go to Dashboards → Import
2. Paste this JSON or upload file:

```json
{
  "dashboard": {
    "title": "Todo Application Overview",
    "panels": [
      {
        "title": "Service Health",
        "type": "stat",
        "targets": [{
          "expr": "service_up",
          "legendFormat": "{{ service }}"
        }]
      },
      {
        "title": "Request Rate",
        "type": "graph",
        "targets": [{
          "expr": "sum(rate(http_requests_total[5m])) by (service)",
          "legendFormat": "{{ service }}"
        }]
      },
      {
        "title": "Error Rate",
        "type": "graph",
        "targets": [{
          "expr": "sum(rate(http_requests_total{status=~\"5..\"}[5m])) by (service) / sum(rate(http_requests_total[5m])) by (service)",
          "legendFormat": "{{ service }}"
        }]
      },
      {
        "title": "Latency (p95)",
        "type": "graph",
        "targets": [{
          "expr": "histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (service, le))",
          "legendFormat": "{{ service }}"
        }]
      }
    ]
  }
}
```

### Step 7: Test Metrics Collection

**Generate traffic**:
```bash
# Create some tasks
for i in {1..10}; do
  curl -X POST http://localhost:8000/api/tasks \
    -H "Content-Type: application/json" \
    -d "{\"title\": \"Test task $i\"}"
done
```

**Query metrics in Prometheus**:
```bash
# Port forward to Prometheus
kubectl port-forward svc/prometheus-server 9090:80 -n monitoring

# Open in browser: http://localhost:9090

# Try these queries:
# - service_up
# - rate(http_requests_total[5m])
# - histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))
```

**View in Grafana**:
```bash
# Open Grafana: http://localhost:3000
# Navigate to Overview dashboard
# Should see request rate, error rate, and latency graphs
```

### Step 8: Test Logging

**View structured logs**:
```bash
# View backend logs
kubectl logs -l app=backend -c backend -n todo --tail=20

# Expected format:
# {"timestamp": "2026-02-06T10:30:00.123Z", "level": "info", "service": "backend", "instance": "backend-abc123", "correlation_id": "uuid", "message": "Task created successfully", "task_id": 123}
```

**Search logs by correlation ID**:
```bash
# Get correlation ID from response
CORRELATION_ID=$(curl -i http://localhost:8000/api/tasks | grep X-Correlation-ID | awk '{print $2}')

# Search logs
kubectl logs -l app=backend -c backend -n todo | grep $CORRELATION_ID
```

**Configure Loki log shipping** (if using Loki):
```bash
# Loki automatically collects logs from Kubernetes pods
# Verify in Grafana:
# 1. Add Loki data source: http://loki.monitoring.svc.cluster.local:3100
# 2. Go to Explore
# 3. Select Loki data source
# 4. Query: {namespace="todo"}
```

### Step 9: Test Correlation ID Propagation

**Make request and trace**:
```bash
# Create task with custom correlation ID
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -H "X-Correlation-ID: test-trace-123" \
  -d '{"title": "Test tracing"}'

# Search logs across all services
kubectl logs -l app=backend -c backend -n todo | grep test-trace-123
kubectl logs -l app=notification-service -c notification-service -n todo | grep test-trace-123

# Should see logs from both services with same correlation ID
```

### Step 10: Test Alerting

**Trigger service down alert**:
```bash
# Scale backend to 0 replicas
kubectl scale deployment backend --replicas=0 -n todo

# Wait 2 minutes for alert to fire
# Check AlertManager: http://localhost:9093 (if port-forwarded)

# Scale back up
kubectl scale deployment backend --replicas=2 -n todo
```

**Trigger high error rate alert**:
```bash
# Make requests that cause errors
for i in {1..100}; do
  curl -X GET http://localhost:8000/api/tasks/99999
done

# Wait 5 minutes for alert to fire
```

## Monitoring Queries

### Prometheus Queries

**Service health**:
```promql
service_up
```

**Request rate (requests per second)**:
```promql
rate(http_requests_total[5m])
```

**Error rate (percentage)**:
```promql
sum(rate(http_requests_total{status=~"5.."}[5m])) by (service)
/
sum(rate(http_requests_total[5m])) by (service)
* 100
```

**Latency percentiles**:
```promql
# p50
histogram_quantile(0.50, rate(http_request_duration_seconds_bucket[5m]))

# p95
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# p99
histogram_quantile(0.99, rate(http_request_duration_seconds_bucket[5m]))
```

**CPU usage**:
```promql
rate(process_cpu_seconds_total[5m])
```

**Memory usage**:
```promql
process_resident_memory_bytes
```

**Tasks created per minute**:
```promql
rate(tasks_created_total[1m]) * 60
```

### Loki Queries

**All logs from backend**:
```logql
{namespace="todo", app="backend"}
```

**Error logs only**:
```logql
{namespace="todo"} |= "level" |= "error"
```

**Logs by correlation ID**:
```logql
{namespace="todo"} |= "correlation_id" |= "your-correlation-id"
```

**Logs with task_id**:
```logql
{namespace="todo"} | json | task_id != ""
```

**Count errors per service**:
```logql
sum(count_over_time({namespace="todo"} |= "error" [5m])) by (service)
```

## Troubleshooting

### Metrics Not Appearing

**Check metrics endpoint**:
```bash
# Port forward to service
kubectl port-forward svc/backend 8000:8000 -n todo

# Test metrics endpoint
curl http://localhost:8000/metrics

# Should return Prometheus format metrics
```

**Check Prometheus scraping**:
```bash
# Port forward to Prometheus
kubectl port-forward svc/prometheus-server 9090:80 -n monitoring

# Open: http://localhost:9090/targets
# Verify backend target is UP
```

**Check pod annotations**:
```bash
kubectl get pod <pod-name> -n todo -o yaml | grep prometheus

# Expected annotations:
# prometheus.io/scrape: "true"
# prometheus.io/path: "/metrics"
# prometheus.io/port: "8000"
```

### Logs Not Structured

**Check logging configuration**:
```python
# Verify structlog is configured
import structlog
print(structlog.is_configured())  # Should be True
```

**Check log output**:
```bash
# View raw logs
kubectl logs <pod-name> -c <container> -n todo

# Should be JSON format, not plain text
```

**Check logger usage**:
```python
# Use structlog logger, not standard logging
from logging_config import logger  # Correct
import logging; logger = logging.getLogger()  # Wrong
```

### Correlation ID Missing

**Check middleware order**:
```python
# Correlation ID middleware must be added BEFORE other middleware
app.middleware("http")(correlation_id_middleware)  # First
app.middleware("http")(metrics_middleware)  # Second
```

**Check header propagation**:
```bash
# Make request and check response headers
curl -i http://localhost:8000/api/tasks

# Should include: X-Correlation-ID: <uuid>
```

**Check context variable**:
```python
# Verify correlation ID is set in context
from logging_config import correlation_id_var
print(correlation_id_var.get())  # Should return UUID
```

### Alerts Not Firing

**Check alert rules**:
```bash
# Port forward to Prometheus
kubectl port-forward svc/prometheus-server 9090:80 -n monitoring

# Open: http://localhost:9090/alerts
# Verify alert rules are loaded
```

**Check AlertManager**:
```bash
# Port forward to AlertManager
kubectl port-forward svc/prometheus-alertmanager 9093:80 -n monitoring

# Open: http://localhost:9093
# Check for active alerts
```

**Test alert condition**:
```bash
# Query Prometheus to verify condition is true
# Example: service_up == 0
```

### Dashboard Not Loading

**Check data source**:
```bash
# In Grafana, go to Configuration → Data Sources
# Test Prometheus connection
# Should show "Data source is working"
```

**Check query syntax**:
```bash
# Test query in Prometheus first
# Then use same query in Grafana
```

**Check time range**:
```bash
# Ensure time range includes data
# Try "Last 5 minutes" or "Last 1 hour"
```

## Best Practices

### Metrics
- ✅ Use standard metric types (Counter, Gauge, Histogram)
- ✅ Add labels for dimensions (service, method, path, status)
- ✅ Keep label cardinality low (avoid user_id in labels)
- ✅ Use histograms for latency (not summaries)
- ✅ Expose /metrics endpoint on all services
- ❌ Don't create too many metrics (causes memory issues)

### Logging
- ✅ Use structured JSON logging
- ✅ Include correlation ID in all logs
- ✅ Log at appropriate levels (ERROR, WARN, INFO, DEBUG)
- ✅ Include context (task_id, user_id, duration)
- ✅ Log errors with stack traces
- ❌ Don't log sensitive data (passwords, tokens)

### Tracing
- ✅ Generate correlation ID at entry point
- ✅ Propagate correlation ID to all services
- ✅ Include correlation ID in response headers
- ✅ Use correlation ID for log search
- ✅ Include correlation ID in error messages
- ❌ Don't lose correlation ID in async operations

### Alerting
- ✅ Alert on symptoms, not causes (high error rate, not disk full)
- ✅ Set appropriate thresholds (5% error rate, 2s latency)
- ✅ Use "for" duration to avoid flapping (2m, 5m)
- ✅ Include runbook links in alerts
- ✅ Test alerts regularly
- ❌ Don't alert on everything (alert fatigue)

### Dashboards
- ✅ Create overview dashboard for all services
- ✅ Create detailed dashboards per service
- ✅ Use consistent time ranges (5m, 1h, 24h)
- ✅ Show percentiles for latency (p50, p95, p99)
- ✅ Use appropriate visualization types (graph, stat, table)
- ❌ Don't create too many dashboards (hard to maintain)

## Next Steps

1. **Instrument All Services**: Add metrics and logging to all microservices
2. **Create Service Dashboards**: Build dashboards for each service
3. **Configure Alerts**: Set up critical and warning alerts
4. **Test Alert Delivery**: Verify alerts reach on-call engineers
5. **Document Runbooks**: Create response procedures for each alert
6. **Train Team**: Ensure team knows how to use monitoring tools

## Resources

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [structlog Documentation](https://www.structlog.org/)
- [Prometheus Best Practices](https://prometheus.io/docs/practices/)
- [Logging Best Practices](https://www.loggly.com/ultimate-guide/python-logging-basics/)
