# ADR-002: Observability and Monitoring Architecture

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Accepted
- **Date:** 2026-02-07
- **Feature:** 012-monitoring-observability
- **Context:** Phase V Todo application requires comprehensive observability across all microservices (backend, frontend, notification-service, recurring-task-service) to enable operations teams to monitor service health, troubleshoot issues, trace requests through distributed systems, and respond to production incidents. The system must collect metrics, aggregate logs, enable distributed tracing, trigger alerts, and provide dashboards for visualization. Engineers need to instrument services with minimal overhead while operations teams need centralized visibility into system behavior.

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security? YES - defines how all services expose observability data and how operations monitors production
     2) Alternatives: Multiple viable options considered with tradeoffs? YES - Prometheus vs OpenTelemetry, structlog vs standard logging, Loki vs ELK, various tracing approaches
     3) Scope: Cross-cutting concern (not an isolated detail)? YES - affects all microservices, operations workflows, and debugging practices
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

We will implement observability and monitoring using the following integrated approach:

**Metrics Collection:**
- **Format**: Prometheus exposition format with standard metric types (Counter, Histogram, Gauge)
- **Library**: prometheus-client (Python) for metric instrumentation
- **Endpoint**: /metrics endpoint exposed by all services
- **Collection**: Prometheus server scrapes metrics every 15 seconds
- **Metrics**: Service health (service_up), HTTP requests (count, latency, errors), resource usage (CPU, memory), business metrics (tasks created/completed)
- **Labels**: Multi-dimensional metrics with service, method, path, status labels
- **Retention**: 30 days minimum

**Structured Logging:**
- **Library**: structlog for structured JSON logging
- **Format**: Flat JSON with required fields (timestamp, level, service, instance, correlation_id, message)
- **Processors**: JSON renderer, timestamp, log level, correlation_id injection
- **Levels**: ERROR, WARN, INFO, DEBUG (DEBUG disabled in production)
- **Aggregation**: Loki (recommended) or ELK stack for centralized log search
- **Searchability**: Logs searchable within 10 seconds of emission
- **Retention**: 30 days minimum

**Distributed Tracing:**
- **Method**: Correlation ID propagation via HTTP headers
- **Header**: X-Correlation-ID (standard header name)
- **Generation**: UUID v4 at API entry point
- **Propagation**: Include in all outgoing HTTP requests, Dapr calls, and log entries
- **Storage**: Thread-local or contextvars for async compatibility
- **Fallback**: Generate new correlation_id if missing (log warning)

**Alerting:**
- **System**: Prometheus AlertManager for alert routing and delivery
- **Rules**: Separate files per severity (critical.yaml, warning.yaml)
- **Critical Alerts**: Service down (2 min), high error rate (>5% for 5 min), high latency (p95 >2s for 5 min), DLQ growing
- **Warning Alerts**: High CPU (>80% for 10 min), high memory (>80% for 10 min)
- **Delivery**: Multiple channels (PagerDuty, Slack, email)
- **Deduplication**: No duplicate alerts within 15 minutes
- **Runbooks**: All alerts include runbook_url annotation

**Dashboards:**
- **System**: Grafana for visualization
- **Organization**: Overview dashboard + per-service dashboards (backend, frontend, notification-service, recurring-service, event-processing)
- **Data Sources**: Prometheus for metrics, Loki for logs
- **Refresh**: Auto-refresh every 15 seconds
- **Time Range**: Default last 24 hours, customizable
- **Format**: JSON files version-controlled in k8s/monitoring/dashboards/

## Consequences

### Positive

- **Industry Standard**: Prometheus is widely adopted, extensive documentation and community support
- **Powerful Queries**: PromQL enables complex metric queries and aggregations
- **Structured Logs**: JSON logs are searchable, parseable, and machine-readable
- **Distributed Tracing**: Correlation IDs enable request flow tracking without dedicated tracing infrastructure (Jaeger/Zipkin)
- **Low Overhead**: Metrics collection adds <5ms per request, minimal performance impact
- **Flexibility**: Prometheus pull model works well with Kubernetes service discovery
- **Unified Visualization**: Grafana integrates metrics and logs in single interface
- **Proactive Alerting**: Operations teams notified of issues before users report them
- **Debugging Efficiency**: Correlation IDs dramatically reduce time to trace issues across services
- **Operational Visibility**: Dashboards provide at-a-glance system health status
- **Cost Effective**: Open-source stack, no vendor lock-in
- **Kubernetes Native**: Prometheus designed for Kubernetes environments

### Negative

- **Infrastructure Overhead**: Requires deploying and maintaining Prometheus, Loki, AlertManager, Grafana
- **Storage Requirements**: 30-day retention for metrics and logs requires significant storage
- **Learning Curve**: PromQL query language requires training for operations teams
- **Manual Correlation**: Correlation IDs require manual propagation (not automatic like OpenTelemetry)
- **Limited Tracing**: Correlation IDs provide basic tracing, not full distributed tracing with spans/timing
- **Alert Fatigue Risk**: Poorly tuned alerts can overwhelm on-call engineers
- **Configuration Complexity**: Alert rules, dashboard JSON, scrape configs require careful maintenance
- **No Sampling**: Prometheus collects all metrics, can't sample high-cardinality data
- **Pull Model Limitations**: Services must be reachable by Prometheus (firewall considerations)
- **Loki Limitations**: Less feature-rich than ELK stack, limited query capabilities
- **Instrumentation Burden**: Engineers must manually instrument code with metrics and logging
- **Testing Complexity**: Integration tests require running monitoring infrastructure

## Alternatives Considered

**Alternative 1: OpenTelemetry (Metrics + Traces + Logs)**
- **Pros**: Unified observability standard, automatic instrumentation, vendor-neutral, full distributed tracing with spans
- **Cons**: More complex setup, requires OpenTelemetry Collector, less mature than Prometheus, steeper learning curve
- **Why Rejected**: Prometheus is more mature and widely adopted, OpenTelemetry adds complexity for MVP, can migrate later if needed

**Alternative 2: Standard Python logging (not structlog)**
- **Pros**: Built-in, no dependencies, familiar to all Python developers
- **Cons**: Unstructured logs hard to search, no built-in JSON support, manual correlation_id handling
- **Why Rejected**: Structured logs essential for distributed system debugging, JSON format required for log aggregation

**Alternative 3: ELK Stack (Elasticsearch + Logstash + Kibana) instead of Loki**
- **Pros**: More powerful search, rich query language, mature ecosystem, better visualization
- **Cons**: Higher resource requirements, more complex to operate, higher cost, slower for simple queries
- **Why Rejected**: Loki is lightweight and sufficient for MVP, integrates better with Grafana, can migrate to ELK if needed

**Alternative 4: Datadog / New Relic (Commercial SaaS)**
- **Pros**: Fully managed, no infrastructure to maintain, advanced features, automatic instrumentation
- **Cons**: High cost at scale, vendor lock-in, data leaves infrastructure, limited customization
- **Why Rejected**: Open-source stack preferred for cost control and flexibility, can migrate to SaaS later if needed

**Alternative 5: Jaeger / Zipkin for Distributed Tracing**
- **Pros**: Full distributed tracing with spans, timing breakdown, service dependency graphs
- **Cons**: Additional infrastructure, more complex instrumentation, higher overhead
- **Why Rejected**: Correlation IDs sufficient for MVP tracing needs, can add full tracing later if needed

**Alternative 6: Push-based Metrics (Graphite, InfluxDB)**
- **Pros**: Services push metrics, works behind firewalls, simpler for ephemeral jobs
- **Cons**: Services must handle push failures, no service discovery, less Kubernetes-native
- **Why Rejected**: Prometheus pull model better for Kubernetes, service discovery built-in

**Alternative 7: CloudWatch (AWS) / Azure Monitor (Azure) / Cloud Logging (GCP)**
- **Pros**: Native cloud integration, managed service, no infrastructure
- **Cons**: Cloud vendor lock-in, higher cost, limited portability, less powerful queries
- **Why Rejected**: Multi-cloud portability important, open-source stack works everywhere

**Alternative 8: Single Mega-Dashboard instead of Per-Service Dashboards**
- **Pros**: Single view of entire system, easier navigation
- **Cons**: Cluttered, slow to load, hard to focus on specific service
- **Why Rejected**: Per-service dashboards provide focused views, overview dashboard covers system-wide view

## References

- Feature Spec: [specs/012-monitoring-observability/spec.md](../../specs/012-monitoring-observability/spec.md)
- Implementation Plan: [specs/012-monitoring-observability/plan.md](../../specs/012-monitoring-observability/plan.md)
- Related ADRs: ADR-001 (Event-Driven Architecture - correlation IDs used for event tracing)
- Prometheus Documentation: https://prometheus.io/docs/
- structlog Documentation: https://www.structlog.org/
- Grafana Loki Documentation: https://grafana.com/docs/loki/
- Prometheus Best Practices: https://prometheus.io/docs/practices/naming/
