# Implementation Plan: Monitoring & Observability

**Feature**: Metrics, Logging, Tracing, and Alerting for Microservices
**Spec**: [specs/012-monitoring-observability/spec.md](./spec.md)
**Branch**: `012-monitoring-observability`
**Created**: 2026-02-06

## Technical Context

### What We're Building
Comprehensive monitoring and observability for Phase V microservices:
- **Metrics Collection**: CPU, memory, request rate, latency, error rate via Prometheus
- **Structured Logging**: JSON logs with correlation IDs for distributed tracing
- **Log Aggregation**: Centralized log search across all services
- **Distributed Tracing**: Request flow tracking with correlation IDs
- **Alerting**: Proactive notifications for critical issues
- **Dashboards**: Visual monitoring of system health and performance

### Technology Stack
- **Metrics**: Prometheus for collection and storage, prometheus-client library
- **Logging**: structlog for structured JSON logs
- **Log Aggregation**: Loki or ELK stack for centralized logs
- **Alerting**: Prometheus AlertManager for alert routing
- **Dashboards**: Grafana for visualization
- **Tracing**: Correlation IDs propagated via HTTP headers

### Key Technical Decisions

**Decision 1: Metrics Format**
- **Choice**: Prometheus format with standard metric types (Counter, Histogram, Gauge)
- **Rationale**: Industry standard, wide tool support, efficient storage, powerful query language
- **Alternatives**: StatsD, OpenMetrics, custom format
- **Tradeoffs**: Prometheus dependency vs flexibility, pull model vs push model

**Decision 2: Logging Library**
- **Choice**: structlog for structured JSON logging
- **Rationale**: Structured logs are searchable, JSON is standard, correlation IDs easy to add
- **Alternatives**: Standard logging, loguru, python-json-logger
- **Tradeoffs**: Library dependency vs features, structured vs unstructured

**Decision 3: Correlation ID Strategy**
- **Choice**: Generate UUID v4 at entry point, propagate via X-Correlation-ID header
- **Rationale**: Unique IDs, standard header name, works with HTTP and Dapr
- **Alternatives**: Request ID, Trace ID, custom header
- **Tradeoffs**: Manual propagation vs automatic (OpenTelemetry), simplicity vs features

**Decision 4: Log Aggregation System**
- **Choice**: Loki (recommended) or ELK stack
- **Rationale**: Loki is lightweight and integrates with Grafana, ELK is feature-rich
- **Alternatives**: Splunk, Datadog, CloudWatch Logs
- **Tradeoffs**: Self-hosted vs managed, cost vs features

**Decision 5: Alert Delivery**
- **Choice**: Prometheus AlertManager with multiple channels (PagerDuty, Slack, email)
- **Rationale**: Flexible routing, deduplication, grouping, standard tool
- **Alternatives**: Custom alerting, cloud provider alerts, third-party services
- **Tradeoffs**: Configuration complexity vs flexibility, self-hosted vs managed

**Decision 6: Dashboard Organization**
- **Choice**: Separate dashboards per service + overview dashboard
- **Rationale**: Clear organization, focused views, easy navigation
- **Alternatives**: Single mega-dashboard, per-metric dashboards, custom views
- **Tradeoffs**: Dashboard count vs clarity, maintenance vs usability

### Dependencies
- **External**: Prometheus, AlertManager, Grafana, Loki/ELK, PagerDuty/Slack
- **Internal**: All services must expose /metrics endpoint and emit structured logs
- **Blocking**: Monitoring infrastructure deployed, services instrumented

### Unknowns & Research Needed
- ✅ Prometheus client library for Python (confirmed: prometheus-client)
- ✅ structlog configuration (confirmed: JSON processor with correlation_id)
- ✅ Correlation ID propagation (confirmed: X-Correlation-ID HTTP header)
- ✅ Grafana dashboard JSON format (confirmed: exportable/importable JSON)

## Constitution Check

### Principle Compliance

**I. Spec-Driven Development**: ✅ PASS
- Comprehensive specification exists at specs/012-monitoring-observability/spec.md
- All 5 user stories defined with acceptance criteria
- 20 functional requirements documented

**II. Prompt History Records**: ✅ PASS
- PHR created: history/prompts/monitoring-observability/1-create-monitoring-observability-specification.spec.prompt.md

**III. Architecture Decision Records**: ⚠️ PENDING
- Significant decisions identified (metrics format, logging strategy, correlation ID approach)
- Recommendation: Create ADR for "Monitoring and Observability Architecture"

**IV. Technology Stack Compliance**: ✅ PASS
- Prometheus for metrics (industry standard)
- Structured logging with JSON format
- Grafana for dashboards
- Standard observability practices

**V. Test-First Development**: ✅ APPLICABLE
- Metrics endpoint tests (verify format, labels)
- Logging tests (verify structure, correlation IDs)
- Alert tests (trigger conditions, verify delivery)
- Dashboard tests (verify queries, visualization)

**VI. Clean Code and Simplicity**: ✅ PASS
- Standard Prometheus metrics
- Simple correlation ID propagation
- Clear log structure
- Minimal instrumentation code

**VII. Human as Tool Strategy**: ✅ PASS
- No ambiguous requirements remain
- All technical decisions documented with rationale

**VIII. Monorepo Organization**: ✅ PASS
- Monitoring configuration in k8s/monitoring/
- Grafana dashboards in k8s/monitoring/dashboards/
- Alert rules in k8s/monitoring/alerts/

### Phase V Specific Compliance

**Cloud Kubernetes Standards**: ✅ PASS
- Prometheus metrics exposed by all services
- Structured logging for all services
- Health checks monitored
- Resource usage tracked

**Dapr Integration Standards**: ✅ PASS
- Dapr provides built-in metrics
- Dapr sidecar metrics collected
- Dapr tracing integrated with correlation IDs

### Gate Evaluation

**Gate 1: Specification Completeness**: ✅ PASS
- All mandatory sections complete
- User stories with acceptance scenarios
- Functional requirements testable

**Gate 2: Constitutional Compliance**: ✅ PASS
- All principles satisfied
- Phase V standards met
- ADR recommendation noted

**Gate 3: Technical Feasibility**: ✅ PASS
- Prometheus widely used and well-documented
- structlog supports JSON logging
- Correlation ID propagation is standard practice
- Grafana supports Prometheus data source

**Gate 4: Dependency Clarity**: ✅ PASS
- Prometheus must be deployed first
- Services must be instrumented
- Log aggregation system must be available
- Alert delivery channels must be configured

## Phase 0: Research & Decisions

### Research Completed

**R1: Prometheus Client Library**
- **Finding**: prometheus-client library for Python provides standard metrics
- **Metrics Types**: Counter, Gauge, Histogram, Summary
- **Exposition**: Automatic /metrics endpoint with FastAPI integration
- **Labels**: Support for multi-dimensional metrics with labels

**R2: structlog Configuration**
- **Finding**: structlog provides flexible structured logging
- **Processors**: JSON renderer, timestamp, log level, context variables
- **Correlation ID**: Add via contextvars or thread-local storage
- **Performance**: Minimal overhead, async-safe

**R3: Correlation ID Propagation**
- **Finding**: X-Correlation-ID is standard HTTP header name
- **Generation**: UUID v4 at entry point (backend API)
- **Propagation**: Include in all outgoing HTTP requests and Dapr calls
- **Logging**: Include in all log entries via structlog context

**R4: Grafana Dashboard JSON**
- **Finding**: Dashboards are JSON files that can be version-controlled
- **Import**: Dashboards can be imported via API or UI
- **Variables**: Support for template variables (service, instance)
- **Panels**: Support for graphs, tables, stats, alerts

### Decisions Finalized

**D1: Metrics Instrumentation Strategy**
- **Decision**: Instrument at application level (not middleware)
- **Rationale**: More control, custom labels, business metrics
- **Implementation**: Decorator pattern for API endpoints, manual for event handlers
- **Libraries**: prometheus-client for Python

**D2: Log Structure**
- **Decision**: Flat JSON structure with standard fields
- **Required Fields**: timestamp, level, service, instance, correlation_id, message
- **Optional Fields**: task_id, user_id, duration_ms, error
- **Rationale**: Easy to parse, searchable, consistent across services

**D3: Correlation ID Lifecycle**
- **Decision**: Generate at API entry, propagate to all services, include in all logs
- **Storage**: Thread-local or contextvars for async
- **Propagation**: HTTP header (X-Correlation-ID), Dapr metadata
- **Fallback**: Generate new ID if missing (log warning)

**D4: Alert Rule Organization**
- **Decision**: Separate alert files per severity (critical.yaml, warning.yaml)
- **Rationale**: Clear organization, easy to manage, different routing
- **Format**: Prometheus alert rule format
- **Location**: k8s/monitoring/alerts/

**D5: Dashboard Organization**
- **Decision**: One dashboard per service + overview dashboard
- **Dashboards**: overview.json, backend.json, frontend.json, notification-service.json, recurring-service.json
- **Rationale**: Focused views, easy navigation, clear ownership
- **Location**: k8s/monitoring/dashboards/

## Phase 1: Design & Contracts

### Metrics Instrumentation

**FastAPI Metrics Middleware** (`backend/src/middleware/metrics.py`):
```python
from prometheus_client import Counter, Histogram, Gauge
from fastapi import Request
import time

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
        # Record error
        http_requests_total.labels(
            service='backend',
            method=request.method,
            path=request.url.path,
            status=500
        ).inc()
        raise
```

**Metrics Endpoint** (`backend/src/main.py`):
```python
from fastapi import FastAPI
from prometheus_client import make_asgi_app, REGISTRY
from middleware.metrics import metrics_middleware, service_up

app = FastAPI()

# Add metrics middleware
app.middleware("http")(metrics_middleware)

# Mount metrics endpoint
metrics_app = make_asgi_app(registry=REGISTRY)
app.mount("/metrics", metrics_app)

@app.on_event("startup")
async def startup():
    # Set service as up
    service_up.labels(service='backend', instance=os.getenv('HOSTNAME')).set(1)

@app.on_event("shutdown")
async def shutdown():
    # Set service as down
    service_up.labels(service='backend', instance=os.getenv('HOSTNAME')).set(0)
```

### Structured Logging

**Logging Configuration** (`backend/src/logging_config.py`):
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

def configure_logging():
    """Configure structured logging"""
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            add_correlation_id,
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=True,
    )

# Configure on import
configure_logging()

# Get logger
logger = structlog.get_logger()
```

**Correlation ID Middleware** (`backend/src/middleware/correlation.py`):
```python
from fastapi import Request
import uuid
from logging_config import correlation_id_var, logger

async def correlation_id_middleware(request: Request, call_next):
    """Generate or extract correlation ID"""
    # Get correlation ID from header or generate new one
    correlation_id = request.headers.get('X-Correlation-ID')

    if not correlation_id:
        correlation_id = str(uuid.uuid4())
        logger.warning("No correlation ID provided, generated new one", correlation_id=correlation_id)

    # Set in context
    correlation_id_var.set(correlation_id)

    # Process request
    response = await call_next(request)

    # Add correlation ID to response headers
    response.headers['X-Correlation-ID'] = correlation_id

    return response
```

**Logging Usage** (`backend/src/api/tasks.py`):
```python
from logging_config import logger

async def create_task(task: TaskCreate):
    """Create new task"""
    logger.info(
        "Creating task",
        title=task.title,
        user_id=task.user_id
    )

    try:
        # Create task
        new_task = Task(**task.dict())
        session.add(new_task)
        session.commit()

        logger.info(
            "Task created successfully",
            task_id=new_task.id,
            user_id=task.user_id
        )

        return new_task

    except Exception as e:
        logger.error(
            "Task creation failed",
            error=str(e),
            user_id=task.user_id
        )
        raise
```

### Alert Rules

**Critical Alerts** (`k8s/monitoring/alerts/critical.yaml`):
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
          runbook_url: "https://docs.example.com/runbooks/service-down"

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
          description: "Service {{ $labels.service }} has error rate above 5% for 5 minutes"
          runbook_url: "https://docs.example.com/runbooks/high-error-rate"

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
          description: "Service {{ $labels.service }} has p95 latency above 2s for 5 minutes"
          runbook_url: "https://docs.example.com/runbooks/high-latency"

      - alert: DeadLetterQueueGrowing
        expr: dlq_messages_total > 10
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "Dead letter queue growing on {{ $labels.service }}"
          description: "Service {{ $labels.service }} has {{ $value }} messages in DLQ"
          runbook_url: "https://docs.example.com/runbooks/dlq-growing"
```

**Warning Alerts** (`k8s/monitoring/alerts/warning.yaml`):
```yaml
groups:
  - name: warning_alerts
    interval: 1m
    rules:
      - alert: HighCPUUsage
        expr: |
          (
            rate(process_cpu_seconds_total[5m])
            /
            on(instance) group_left() machine_cpu_cores
          ) > 0.8
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "High CPU usage on {{ $labels.service }}"
          description: "Service {{ $labels.service }} instance {{ $labels.instance }} has CPU usage above 80% for 10 minutes"

      - alert: HighMemoryUsage
        expr: |
          (
            process_resident_memory_bytes
            /
            on(instance) group_left() machine_memory_bytes
          ) > 0.8
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "High memory usage on {{ $labels.service }}"
          description: "Service {{ $labels.service }} instance {{ $labels.instance }} has memory usage above 80% for 10 minutes"
```

### Grafana Dashboards

**Overview Dashboard** (`k8s/monitoring/dashboards/overview.json`):
```json
{
  "dashboard": {
    "title": "Todo Application Overview",
    "panels": [
      {
        "title": "Service Health",
        "type": "stat",
        "targets": [
          {
            "expr": "service_up",
            "legendFormat": "{{ service }}"
          }
        ]
      },
      {
        "title": "Request Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "sum(rate(http_requests_total[5m])) by (service)",
            "legendFormat": "{{ service }}"
          }
        ]
      },
      {
        "title": "Error Rate",
        "type": "graph",
        "targets": [
          {
            "expr": "sum(rate(http_requests_total{status=~\"5..\"}[5m])) by (service) / sum(rate(http_requests_total[5m])) by (service)",
            "legendFormat": "{{ service }}"
          }
        ]
      },
      {
        "title": "Latency (p95)",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (service, le))",
            "legendFormat": "{{ service }}"
          }
        ]
      }
    ]
  }
}
```

**Backend Dashboard** (`k8s/monitoring/dashboards/backend.json`):
```json
{
  "dashboard": {
    "title": "Backend Service",
    "panels": [
      {
        "title": "Request Rate by Endpoint",
        "type": "graph",
        "targets": [
          {
            "expr": "sum(rate(http_requests_total{service=\"backend\"}[5m])) by (path)",
            "legendFormat": "{{ path }}"
          }
        ]
      },
      {
        "title": "Latency by Endpoint (p50, p95, p99)",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.50, sum(rate(http_request_duration_seconds_bucket{service=\"backend\"}[5m])) by (path, le))",
            "legendFormat": "{{ path }} (p50)"
          },
          {
            "expr": "histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket{service=\"backend\"}[5m])) by (path, le))",
            "legendFormat": "{{ path }} (p95)"
          },
          {
            "expr": "histogram_quantile(0.99, sum(rate(http_request_duration_seconds_bucket{service=\"backend\"}[5m])) by (path, le))",
            "legendFormat": "{{ path }} (p99)"
          }
        ]
      },
      {
        "title": "CPU Usage",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(process_cpu_seconds_total{service=\"backend\"}[5m])",
            "legendFormat": "{{ instance }}"
          }
        ]
      },
      {
        "title": "Memory Usage",
        "type": "graph",
        "targets": [
          {
            "expr": "process_resident_memory_bytes{service=\"backend\"}",
            "legendFormat": "{{ instance }}"
          }
        ]
      }
    ]
  }
}
```

### Prometheus Configuration

**Scrape Configuration** (`k8s/monitoring/prometheus/prometheus.yaml`):
```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'kubernetes-pods'
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep
        regex: true
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_path]
        action: replace
        target_label: __metrics_path__
        regex: (.+)
      - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
        action: replace
        regex: ([^:]+)(?::\d+)?;(\d+)
        replacement: $1:$2
        target_label: __address__
      - source_labels: [__meta_kubernetes_pod_label_app]
        action: replace
        target_label: service
      - source_labels: [__meta_kubernetes_pod_name]
        action: replace
        target_label: instance

alerting:
  alertmanagers:
    - static_configs:
        - targets:
            - alertmanager:9093

rule_files:
  - /etc/prometheus/alerts/*.yaml
```

## Phase 2: Implementation Tasks

### Task Breakdown

**Metrics Instrumentation Tasks**:
1. Add prometheus-client to requirements.txt
2. Create metrics middleware for FastAPI
3. Define standard metrics (requests, latency, errors)
4. Add /metrics endpoint to all services
5. Instrument API endpoints with metrics
6. Instrument event handlers with metrics
7. Add business metrics (tasks created, completed)
8. Test metrics endpoint format
9. Write unit tests for metrics

**Logging Configuration Tasks**:
10. Add structlog to requirements.txt
11. Create logging configuration module
12. Configure JSON logging with structlog
13. Create correlation ID middleware
14. Add correlation ID to all log entries
15. Update all services to use structured logging
16. Test log format and correlation IDs
17. Write unit tests for logging

**Correlation ID Propagation Tasks**:
18. Implement correlation ID generation
19. Add correlation ID to HTTP response headers
20. Propagate correlation ID to Dapr calls
21. Propagate correlation ID to database queries
22. Test correlation ID propagation end-to-end
23. Write integration tests for tracing

**Alert Rules Tasks**:
24. Create alert rules directory structure
25. Define critical alert rules (service down, high error rate, high latency)
26. Define warning alert rules (high CPU, high memory)
27. Configure AlertManager routing
28. Configure alert delivery channels (PagerDuty, Slack)
29. Test alert triggering and delivery
30. Document runbooks for each alert

**Dashboard Tasks**:
31. Create dashboard directory structure
32. Create overview dashboard JSON
33. Create backend dashboard JSON
34. Create frontend dashboard JSON
35. Create notification-service dashboard JSON
36. Create recurring-service dashboard JSON
37. Create event processing dashboard JSON
38. Import dashboards to Grafana
39. Test dashboard queries and visualization
40. Document dashboard usage

**Prometheus Deployment Tasks**:
41. Create Prometheus Helm chart or configuration
42. Configure scrape targets for all services
43. Configure alert rules
44. Configure AlertManager
45. Deploy Prometheus to Kubernetes
46. Verify metrics collection
47. Test Prometheus queries

**Log Aggregation Tasks**:
48. Deploy Loki or ELK stack
49. Configure log shipping from services
50. Configure log retention (30 days)
51. Test log search and filtering
52. Create log queries for common scenarios
53. Document log search procedures

**Integration Tasks**:
54. Integrate Prometheus with Grafana
55. Integrate Loki with Grafana
56. Configure Grafana data sources
57. Test end-to-end observability flow
58. Verify correlation IDs in logs and traces
59. Test alert delivery end-to-end

**Documentation Tasks**:
60. Document metrics specification
61. Document log format specification
62. Document alert rules and runbooks
63. Document dashboard usage
64. Create troubleshooting guide
65. Document monitoring best practices

### Dependencies Between Tasks
- Tasks 1-9 (Metrics) must complete before Prometheus deployment
- Tasks 10-17 (Logging) must complete before log aggregation
- Tasks 18-23 (Correlation ID) depend on logging configuration
- Tasks 24-30 (Alerts) depend on metrics instrumentation
- Tasks 31-40 (Dashboards) depend on metrics and Prometheus
- Tasks 41-47 (Prometheus) depend on metrics instrumentation
- Tasks 48-53 (Log Aggregation) depend on logging configuration
- Tasks 54-59 (Integration) depend on all components
- Tasks 60-65 (Documentation) can run in parallel with implementation

### Estimated Complexity
- **Metrics Instrumentation**: Medium (library integration, endpoint decoration)
- **Logging Configuration**: Medium (structlog setup, correlation ID propagation)
- **Correlation ID Propagation**: High (cross-service propagation, testing)
- **Alert Rules**: Low (YAML configuration)
- **Dashboards**: Medium (JSON configuration, query optimization)
- **Prometheus Deployment**: Medium (Kubernetes configuration)
- **Log Aggregation**: High (infrastructure setup, configuration)
- **Integration**: High (end-to-end testing, debugging)
- **Documentation**: Medium (comprehensive examples needed)

## Next Steps

1. **Create ADR**: Document monitoring and observability architecture decisions
2. **Run `/sp.tasks`**: Generate detailed task list with test cases
3. **Instrument Services**: Add metrics and structured logging to all services
4. **Deploy Prometheus**: Set up metrics collection infrastructure
5. **Configure Alerts**: Define alert rules and delivery channels
6. **Create Dashboards**: Build Grafana dashboards for visualization
7. **Deploy Log Aggregation**: Set up centralized log search
8. **Test End-to-End**: Verify complete observability flow
9. **Document Runbooks**: Create response procedures for alerts

## Success Criteria

- ✅ All services expose /metrics endpoint in Prometheus format
- ✅ Metrics collected every 15 seconds from all services
- ✅ All services emit structured JSON logs with correlation IDs
- ✅ Logs searchable within 10 seconds of emission
- ✅ Correlation IDs present in 100% of logs
- ✅ Traces show complete request flow across services
- ✅ Critical alerts configured and tested
- ✅ Alerts delivered within 30 seconds of threshold breach
- ✅ Dashboards display real-time metrics
- ✅ Dashboards refresh every 15 seconds
- ✅ Metrics and logs retained for 30 days
- ✅ Documentation complete and accurate
- ✅ Ready for production monitoring

## Notes

- Metrics are pull-based (Prometheus scrapes services)
- Logs are push-based (services send to aggregation system)
- Correlation IDs enable distributed tracing without dedicated tracing system
- Alert rules are evaluated every 30 seconds
- Dashboards use Prometheus as data source
- Runbooks are critical for alert response
- Monitoring system itself should be monitored (meta-monitoring)
- Start with critical alerts, add warning alerts later
- Dashboard organization: overview + per-service dashboards
- Log retention and metrics retention should match (30 days)
