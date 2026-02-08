# Alerting Rules for Recurring Task Service

## Prometheus Alerting Rules

Create these alerting rules in your Prometheus configuration to monitor the recurring task service health.

### File: `prometheus-alerts.yml`

```yaml
groups:
  - name: recurring_task_service
    interval: 30s
    rules:
      # Alert when task creation success rate drops below 95%
      - alert: RecurringTaskCreationSuccessRateLow
        expr: |
          (
            rate(recurring_tasks_created_total{status="success"}[5m])
            /
            (rate(recurring_tasks_created_total{status="success"}[5m]) + rate(recurring_tasks_created_total{status="failed"}[5m]))
          ) < 0.95
        for: 5m
        labels:
          severity: warning
          service: recurring-task-service
        annotations:
          summary: "Recurring task creation success rate below 95%"
          description: "Success rate is {{ $value | humanizePercentage }}. Check service logs and backend API health."

      # Alert when task creation latency is high
      - alert: RecurringTaskCreationLatencyHigh
        expr: |
          histogram_quantile(0.95, rate(task_creation_duration_seconds_bucket[5m])) > 5
        for: 5m
        labels:
          severity: warning
          service: recurring-task-service
        annotations:
          summary: "Task creation latency is high (p95 > 5s)"
          description: "P95 latency is {{ $value }}s. Check backend API performance."

      # Alert when invalid rrule pattern rate is high
      - alert: InvalidRrulePatternRateHigh
        expr: |
          rate(invalid_rrule_patterns_total[5m]) > 0.01
        for: 10m
        labels:
          severity: info
          service: recurring-task-service
        annotations:
          summary: "High rate of invalid rrule patterns"
          description: "{{ $value }} invalid patterns per second. Check task creation validation."

      # Alert when service is down
      - alert: RecurringTaskServiceDown
        expr: |
          up{job="recurring-task-service"} == 0
        for: 2m
        labels:
          severity: critical
          service: recurring-task-service
        annotations:
          summary: "Recurring Task Service is down"
          description: "Service has been down for more than 2 minutes. Check pod status and logs."

      # Alert when no tasks are being created (possible issue)
      - alert: RecurringTaskCreationStalled
        expr: |
          rate(recurring_tasks_created_total[10m]) == 0
        for: 30m
        labels:
          severity: warning
          service: recurring-task-service
        annotations:
          summary: "No recurring tasks created in 30 minutes"
          description: "Service may not be receiving events. Check Dapr subscription and Kafka connectivity."

      # Alert when duplicate event rate is unusually high
      - alert: DuplicateEventRateHigh
        expr: |
          rate(duplicate_events_total[5m]) > 0.1
        for: 10m
        labels:
          severity: info
          service: recurring-task-service
        annotations:
          summary: "High rate of duplicate events"
          description: "{{ $value }} duplicate events per second. Check idempotency cache and event publishing."
```

## Grafana Dashboard Queries

### Success Rate Panel

```promql
# Success rate over time
(
  rate(recurring_tasks_created_total{status="success"}[5m])
  /
  (rate(recurring_tasks_created_total{status="success"}[5m]) + rate(recurring_tasks_created_total{status="failed"}[5m]))
) * 100
```

### Task Creation Rate Panel

```promql
# Tasks created per second
rate(recurring_tasks_created_total{status="success"}[5m])
```

### Task Creation Latency Panel

```promql
# P50, P95, P99 latency
histogram_quantile(0.50, rate(task_creation_duration_seconds_bucket[5m]))
histogram_quantile(0.95, rate(task_creation_duration_seconds_bucket[5m]))
histogram_quantile(0.99, rate(task_creation_duration_seconds_bucket[5m]))
```

### Series Completion Breakdown Panel

```promql
# Series completed by reason
rate(recurring_series_completed_total[5m])
```

### Error Rate Panel

```promql
# Failed task creations per second
rate(recurring_tasks_created_total{status="failed"}[5m])

# Invalid rrule patterns per second
rate(invalid_rrule_patterns_total[5m])
```

## Alert Severity Levels

- **Critical**: Service is down or completely non-functional
- **Warning**: Success rate below threshold or high latency
- **Info**: Unusual patterns that may indicate issues

## Alert Response Procedures

### RecurringTaskCreationSuccessRateLow

1. Check service logs for errors
2. Verify backend API health and connectivity
3. Check Redis connectivity (idempotency cache)
4. Review recent deployments or configuration changes
5. Check Kafka/Dapr connectivity

### RecurringTaskCreationLatencyHigh

1. Check backend API response times
2. Review database query performance
3. Check network latency between services
4. Verify resource limits (CPU/memory)
5. Check for high load or traffic spikes

### InvalidRrulePatternRateHigh

1. Review recent task creations
2. Check frontend validation
3. Verify rrule pattern examples in documentation
4. Check for API changes affecting rrule format

### RecurringTaskServiceDown

1. Check pod status: `kubectl get pods -n todo -l app=recurring-service`
2. Check pod logs: `kubectl logs <pod> -n todo`
3. Check Dapr sidecar logs: `kubectl logs <pod> -c daprd -n todo`
4. Verify resource availability
5. Check for OOMKilled or CrashLoopBackOff

### RecurringTaskCreationStalled

1. Verify Dapr subscription: `curl http://localhost:8002/dapr/subscribe`
2. Check Kafka topic for events
3. Verify pubsub.kafka component deployed
4. Check Dapr control plane health
5. Review service logs for errors

## Monitoring Best Practices

1. **Set up alerts in staging first** to tune thresholds
2. **Use runbooks** for each alert type
3. **Monitor trends** over time to identify patterns
4. **Set up on-call rotation** for critical alerts
5. **Review alerts weekly** to reduce noise and improve accuracy

## Integration with PagerDuty/Slack

### PagerDuty Integration

```yaml
receivers:
  - name: pagerduty
    pagerduty_configs:
      - service_key: <your-service-key>
        severity: '{{ .GroupLabels.severity }}'
        description: '{{ .Annotations.summary }}'
        details:
          firing: '{{ .Annotations.description }}'
```

### Slack Integration

```yaml
receivers:
  - name: slack
    slack_configs:
      - api_url: <your-webhook-url>
        channel: '#alerts-recurring-service'
        title: '{{ .GroupLabels.alertname }}'
        text: '{{ .Annotations.description }}'
```

## Health Check Endpoints

- **Liveness**: `GET /health` - Always returns 200 if service is running
- **Readiness**: `GET /ready` - Returns 200 if service is ready to accept traffic
- **Metrics**: `GET /metrics?format=json` - JSON summary with success rate
- **Metrics**: `GET /metrics?format=prometheus` - Prometheus text format for scraping

## SLO/SLA Targets

- **Availability**: 99.9% uptime
- **Success Rate**: 99% of task creations succeed
- **Latency**: P95 < 5 seconds for task creation
- **Error Budget**: 0.1% of requests can fail per month
