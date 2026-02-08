# Recurring Task Service - Quick Start Guide

**Last Updated**: 2026-02-07

## Overview

This guide walks you through deploying and testing the Recurring Task Service locally and in Kubernetes.

## Prerequisites

- Docker installed
- Kubernetes cluster (Minikube or cloud)
- Dapr control plane installed: `dapr init -k`
- kubectl configured
- Backend API running
- Redis (optional, has in-memory fallback)

## Quick Start (Local Development)

### Step 1: Install Dependencies

```bash
cd services/recurring-task-service
pip install -r requirements.txt
```

### Step 2: Set Environment Variables

```bash
export REDIS_URL=redis://localhost:6379/0
export BACKEND_API_URL=http://localhost:8000
export LOG_LEVEL=INFO
```

### Step 3: Run the Service

```bash
uvicorn src.main:app --host 0.0.0.0 --port 8002 --reload
```

### Step 4: Verify Service is Running

```bash
# Check health
curl http://localhost:8002/health

# Check Dapr subscription
curl http://localhost:8002/dapr/subscribe

# Check metrics
curl http://localhost:8002/metrics
```

## Docker Deployment

### Step 1: Build Docker Image

```bash
cd services/recurring-task-service
docker build -t recurring-task-service:latest .
```

### Step 2: Run Docker Container

```bash
docker run -d \
  --name recurring-service \
  -p 8002:8002 \
  -e REDIS_URL=redis://host.docker.internal:6379/0 \
  -e BACKEND_API_URL=http://host.docker.internal:8000 \
  -e LOG_LEVEL=INFO \
  recurring-task-service:latest
```

### Step 3: Check Container Logs

```bash
docker logs -f recurring-service
```

### Step 4: Test the Service

```bash
# Health check
curl http://localhost:8002/health

# Metrics
curl http://localhost:8002/metrics
```

## Kubernetes Deployment

### Step 1: Create Namespace

```bash
kubectl create namespace todo
```

### Step 2: Create Kubernetes Secrets

```bash
# Redis credentials (if using external Redis)
kubectl create secret generic redis-credentials \
  --from-literal=url='redis://redis:6379/0' \
  -n todo

# Backend API URL
kubectl create configmap recurring-service-config \
  --from-literal=BACKEND_API_URL='http://backend:8000' \
  -n todo
```

### Step 3: Deploy with Helm

```bash
# Install the service
helm install recurring-service ./k8s/charts/recurring-service \
  --namespace todo \
  --set image.tag=latest \
  --set image.pullPolicy=IfNotPresent
```

### Step 4: Verify Deployment

```bash
# Check pods (should show 2/2 containers: app + daprd)
kubectl get pods -n todo -l app=recurring-service

# Check Dapr subscription
kubectl exec -n todo deployment/recurring-service -- \
  curl http://localhost:8002/dapr/subscribe

# Check logs
kubectl logs -n todo -l app=recurring-service -c recurring-service --tail=50
```

## Testing the Service

### Test 1: Create Recurring Task

```bash
# Create a recurring task via backend API
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Daily standup",
    "description": "Team meeting",
    "rrule": "FREQ=DAILY;COUNT=3",
    "due_at": "2026-02-07T09:00:00Z",
    "user_id": "test-user"
  }'
```

### Test 2: Complete the Task

```bash
# Complete the task (triggers event)
curl -X PATCH http://localhost:8000/api/tasks/1/complete \
  -H "Content-Type: application/json"
```

### Test 3: Verify Next Instance Created

```bash
# List tasks (should show 2 tasks now)
curl http://localhost:8000/api/tasks?user_id=test-user

# Check service logs
kubectl logs -n todo -l app=recurring-service -c recurring-service --tail=20

# Check metrics
curl http://localhost:8002/metrics
```

### Test 4: Verify COUNT Limit

```bash
# Complete second instance
curl -X PATCH http://localhost:8000/api/tasks/2/complete

# Complete third instance
curl -X PATCH http://localhost:8000/api/tasks/3/complete

# Verify no 4th instance created (COUNT=3 reached)
curl http://localhost:8000/api/tasks?user_id=test-user
```

## Monitoring

### View Metrics (JSON Format)

```bash
curl http://localhost:8002/metrics?format=json
```

**Expected Output:**
```json
{
  "recurring_tasks_created_total": {
    "success": 2,
    "failed": 0,
    "total": 2
  },
  "recurring_series_completed_total": {
    "count_limit": 1,
    "until_limit": 0,
    "no_next_occurrence": 0,
    "total": 1
  },
  "invalid_rrule_patterns_total": 0,
  "duplicate_events_total": 0,
  "success_rate_percent": 100.0,
  "health_status": "healthy"
}
```

### View Metrics (Prometheus Format)

```bash
curl http://localhost:8002/metrics?format=prometheus
```

### View Structured Logs

```bash
# Kubernetes
kubectl logs -n todo -l app=recurring-service -c recurring-service --tail=100

# Docker
docker logs recurring-service --tail=100
```

## Troubleshooting

### Service Not Receiving Events

**Symptoms**: No logs showing event processing

**Solutions**:
1. Check Dapr subscription: `curl http://localhost:8002/dapr/subscribe`
2. Verify Dapr sidecar running: `kubectl get pods -n todo` (should show 2/2)
3. Check Dapr logs: `kubectl logs <pod> -c daprd -n todo`
4. Verify pubsub.kafka component: `kubectl get components -n todo`

### Next Instance Not Created

**Symptoms**: Task completed but no new instance

**Solutions**:
1. Check service logs for errors
2. Verify rrule pattern is valid
3. Check COUNT/UNTIL limits not reached
4. Verify backend API is accessible
5. Check metrics for failures: `curl http://localhost:8002/metrics`

### Invalid rrule Errors

**Symptoms**: Logs show "invalid_rrule_pattern"

**Solutions**:
1. Verify rrule format: `FREQ=DAILY;COUNT=5`
2. Check supported frequencies: DAILY, WEEKLY, MONTHLY, YEARLY
3. Verify UNTIL date format: `UNTIL=20261231T235959Z`
4. Test pattern locally with python-dateutil

### Task Creation Failures

**Symptoms**: Metrics show high failure rate

**Solutions**:
1. Check backend API health: `curl http://backend:8000/health`
2. Verify network connectivity
3. Check backend API logs
4. Review Dapr retry configuration
5. Check metrics: `curl http://localhost:8002/metrics`

### High Latency

**Symptoms**: Metrics show high p95 latency

**Solutions**:
1. Check backend API response times
2. Review database query performance
3. Check network latency
4. Verify resource limits (CPU/memory)
5. Check for high load

## Performance Benchmarks

- **Event Processing**: < 100ms (p95)
- **Task Creation**: < 5 seconds (p95)
- **Throughput**: 100+ events/second per instance
- **Success Rate**: > 99%

## Scaling

### Horizontal Scaling

```bash
# Scale to 3 replicas
kubectl scale deployment recurring-service --replicas=3 -n todo

# Verify scaling
kubectl get pods -n todo -l app=recurring-service
```

**Note**: Service is stateless and uses Kafka consumer groups for load balancing.

### Resource Limits

Recommended resource configuration:

```yaml
resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    cpu: 500m
    memory: 512Mi
```

## Health Checks

### Liveness Probe

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8002
  initialDelaySeconds: 10
  periodSeconds: 30
```

### Readiness Probe

```yaml
readinessProbe:
  httpGet:
    path: /ready
    port: 8002
  initialDelaySeconds: 5
  periodSeconds: 10
```

## Configuration Examples

### Daily Recurrence

```json
{
  "title": "Daily task",
  "rrule": "FREQ=DAILY;COUNT=5",
  "due_at": "2026-02-07T09:00:00Z"
}
```

### Weekly Recurrence

```json
{
  "title": "Weekly meeting",
  "rrule": "FREQ=WEEKLY;BYDAY=MO,WE,FR;COUNT=12",
  "due_at": "2026-02-07T14:00:00Z"
}
```

### Monthly Recurrence

```json
{
  "title": "Monthly report",
  "rrule": "FREQ=MONTHLY;BYMONTHDAY=1;UNTIL=20261231T235959Z",
  "due_at": "2026-03-01T09:00:00Z"
}
```

## Next Steps

1. **Set up monitoring**: Configure Prometheus and Grafana dashboards
2. **Configure alerting**: Set up alerts for success rate and latency
3. **Deploy to production**: Deploy to cloud Kubernetes (DOKS/GKE/AKS)
4. **Load testing**: Test with realistic event volumes
5. **Documentation**: Update team runbooks and procedures

## Resources

- [README.md](./README.md) - Comprehensive service documentation
- [ALERTING.md](./ALERTING.md) - Alerting rules and monitoring setup
- [Dapr Documentation](https://docs.dapr.io/)
- [python-dateutil Documentation](https://dateutil.readthedocs.io/)
