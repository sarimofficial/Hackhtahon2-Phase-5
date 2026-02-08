# Notification Service - Quick Start Guide

**Last Updated**: 2026-02-07
**Estimated Time**: 20 minutes

## Overview

This guide walks you through deploying the Notification Service for task notifications and reminders.

## Prerequisites Checklist

Before starting, ensure you have:

- [ ] Kubernetes cluster running (Minikube or cloud)
- [ ] Dapr control plane installed (v1.16.8+)
- [ ] Dapr components deployed (pubsub-kafka, secret-store)
- [ ] Redis running (for idempotency cache)
- [ ] SendGrid account and API key (for email notifications)
- [ ] Namespace "todo" created

## Step 1: Set Up SendGrid (5 minutes)

### Create SendGrid Account

1. Sign up at [SendGrid](https://sendgrid.com/)
2. Verify your email address
3. Complete sender authentication

### Create API Key

1. Navigate to **Settings → API Keys**
2. Click **Create API Key**
3. Name: `notification-service`
4. Permissions: **Full Access** (or **Mail Send** only)
5. Copy the API key (you won't see it again!)

### Verify Sender Email

1. Navigate to **Settings → Sender Authentication**
2. Verify a single sender email (e.g., `notifications@yourdomain.com`)
3. Or set up domain authentication for production

## Step 2: Create Kubernetes Secrets (2 minutes)

### Create SendGrid Secret

```bash
kubectl create secret generic sendgrid-credentials \
  --from-literal=api_key='<YOUR_SENDGRID_API_KEY>' \
  -n todo
```

**Example**:
```bash
kubectl create secret generic sendgrid-credentials \
  --from-literal=api_key='SG.xxxxxxxxxxxxxxxxxxxxxxxxxxxxx' \
  -n todo
```

### Verify Secret

```bash
kubectl get secret sendgrid-credentials -n todo
kubectl get secret sendgrid-credentials -n todo -o jsonpath='{.data.api_key}' | base64 -d | cut -c1-10
echo
```

## Step 3: Build Docker Image (3 minutes)

### Build Image

```bash
# Navigate to notification-service directory
cd services/notification-service

# Build Docker image
docker build -t notification-service:latest .

# Verify image
docker images | grep notification-service
```

### Test Image Locally (Optional)

```bash
# Run container
docker run -d \
  --name notification-service-test \
  -p 8003:8003 \
  -e REDIS_URL=redis://host.docker.internal:6379/0 \
  -e SENDGRID_API_KEY=SG.xxx \
  notification-service:latest

# Check health
curl http://localhost:8003/health

# Check logs
docker logs notification-service-test

# Cleanup
docker stop notification-service-test
docker rm notification-service-test
```

## Step 4: Deploy to Kubernetes (5 minutes)

### Create Deployment YAML

Create `k8s/notification-service-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: notification-service
  namespace: todo
spec:
  replicas: 2
  selector:
    matchLabels:
      app: notification-service
  template:
    metadata:
      labels:
        app: notification-service
      annotations:
        dapr.io/enabled: "true"
        dapr.io/app-id: "notification-service"
        dapr.io/app-port: "8003"
        dapr.io/log-level: "info"
    spec:
      containers:
      - name: notification-service
        image: notification-service:latest
        imagePullPolicy: IfNotPresent
        ports:
        - containerPort: 8003
        env:
        - name: SERVICE_PORT
          value: "8003"
        - name: LOG_LEVEL
          value: "INFO"
        - name: REDIS_URL
          value: "redis://redis:6379/0"
        - name: SENDGRID_API_KEY
          valueFrom:
            secretKeyRef:
              name: sendgrid-credentials
              key: api_key
        - name: BACKEND_API_URL
          value: "http://backend:8000"
        resources:
          requests:
            cpu: 100m
            memory: 128Mi
          limits:
            cpu: 500m
            memory: 512Mi
        livenessProbe:
          httpGet:
            path: /health
            port: 8003
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /ready
            port: 8003
          initialDelaySeconds: 5
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: notification-service
  namespace: todo
spec:
  selector:
    app: notification-service
  ports:
  - port: 8003
    targetPort: 8003
  type: ClusterIP
```

### Deploy Service

```bash
# Apply deployment
kubectl apply -f k8s/notification-service-deployment.yaml

# Wait for pods to be ready
kubectl wait --for=condition=ready pod -l app=notification-service -n todo --timeout=120s

# Verify deployment
kubectl get pods -n todo -l app=notification-service
```

**Expected output**:
```
NAME                                    READY   STATUS    RESTARTS   AGE
notification-service-7d8f9c5b6d-abc12   2/2     Running   0          30s
notification-service-7d8f9c5b6d-xyz34   2/2     Running   0          30s
```

Note: `2/2` means both app container and Dapr sidecar are running.

## Step 5: Verify Deployment (5 minutes)

### Check Pod Status

```bash
# Get pod details
kubectl get pods -n todo -l app=notification-service -o wide

# Check pod logs (app container)
kubectl logs -n todo -l app=notification-service -c notification-service --tail=50

# Check Dapr sidecar logs
kubectl logs -n todo -l app=notification-service -c daprd --tail=50
```

### Verify Dapr Subscription

```bash
# Get pod name
POD_NAME=$(kubectl get pods -n todo -l app=notification-service -o jsonpath='{.items[0].metadata.name}')

# Check subscription endpoint
kubectl exec -n todo $POD_NAME -c notification-service -- \
  curl -s http://localhost:8003/dapr/subscribe

# Expected output:
# [
#   {"pubsubname":"kafka-pubsub","topic":"task-events","route":"/task-events"},
#   {"pubsubname":"kafka-pubsub","topic":"task-reminders","route":"/task-reminders"}
# ]
```

### Check Health Endpoints

```bash
# Health check
kubectl exec -n todo $POD_NAME -c notification-service -- \
  curl -s http://localhost:8003/health

# Readiness check
kubectl exec -n todo $POD_NAME -c notification-service -- \
  curl -s http://localhost:8003/ready

# Metrics
kubectl exec -n todo $POD_NAME -c notification-service -- \
  curl -s http://localhost:8003/metrics?format=json
```

## Step 6: Test Notification Delivery (5 minutes)

### Test 1: Publish Task Created Event

```bash
# Publish test event via Dapr
kubectl exec -n todo $POD_NAME -c notification-service -- \
  curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{
    "id": "test-evt-001",
    "source": "test",
    "type": "com.todo.task.created",
    "datacontenttype": "application/json",
    "data": {
      "event_type": "created",
      "task_id": 999,
      "user_id": "test-user",
      "task_data": {
        "title": "Test Task",
        "description": "Testing notification service",
        "due_at": "2026-02-08T10:00:00Z",
        "priority": "high"
      }
    }
  }'

# Expected: 204 No Content (event published successfully)
```

### Test 2: Check Service Logs

```bash
# Check for event processing logs
kubectl logs -n todo $POD_NAME -c notification-service --tail=20

# Look for logs like:
# {"event":"processing_task_event","event_type":"created","task_id":999}
# {"event":"email_sent_successfully","user_id":"test-user"}
```

### Test 3: Verify Metrics

```bash
# Check metrics
kubectl exec -n todo $POD_NAME -c notification-service -- \
  curl -s http://localhost:8003/metrics?format=json | jq

# Expected output:
# {
#   "notifications_sent_total": {
#     "success": 1,
#     "failed": 0,
#     "total": 1
#   },
#   "events_processed_total": 1,
#   "success_rate_percent": 100.0
# }
```

### Test 4: Publish Reminder Event

```bash
# Publish reminder event
kubectl exec -n todo $POD_NAME -c notification-service -- \
  curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-reminders \
  -H "Content-Type: application/json" \
  -d '{
    "id": "test-reminder-001",
    "source": "cron-service",
    "type": "com.todo.task.reminder",
    "datacontenttype": "application/json",
    "data": {
      "task_id": 999,
      "user_id": "test-user",
      "task_data": {
        "title": "Test Task",
        "due_at": "2026-02-07T15:00:00Z",
        "completed": false
      }
    }
  }'
```

### Test 5: Test Idempotency

```bash
# Publish same event again (duplicate)
kubectl exec -n todo $POD_NAME -c notification-service -- \
  curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{
    "id": "test-evt-001",
    "source": "test",
    "type": "com.todo.task.created",
    "datacontenttype": "application/json",
    "data": {
      "event_type": "created",
      "task_id": 999,
      "user_id": "test-user",
      "task_data": {
        "title": "Test Task"
      }
    }
  }'

# Check logs - should see "duplicate_event_detected"
kubectl logs -n todo $POD_NAME -c notification-service --tail=10 | grep duplicate
```

## Troubleshooting

### Service Not Starting

**Symptoms**: Pods stuck in CrashLoopBackOff

**Solutions**:
```bash
# Check pod events
kubectl describe pod -n todo -l app=notification-service

# Check container logs
kubectl logs -n todo $POD_NAME -c notification-service

# Common issues:
# - Missing SendGrid API key
# - Redis connection failed
# - Invalid environment variables
```

### No Events Received

**Symptoms**: Service running but no events processed

**Solutions**:
```bash
# Verify Dapr subscription
kubectl exec -n todo $POD_NAME -c notification-service -- \
  curl http://localhost:8003/dapr/subscribe

# Check Dapr sidecar logs
kubectl logs -n todo $POD_NAME -c daprd | grep subscription

# Verify pubsub.kafka component
kubectl get component kafka-pubsub -n todo

# Check Kafka topic exists
rpk topic list
```

### Notifications Not Delivered

**Symptoms**: Events processed but no emails received

**Solutions**:
```bash
# Check SendGrid API key
kubectl get secret sendgrid-credentials -n todo -o jsonpath='{.data.api_key}' | base64 -d | cut -c1-10

# Check service logs for SendGrid errors
kubectl logs -n todo $POD_NAME -c notification-service | grep email

# Verify SendGrid sender email is verified
# Check SendGrid dashboard for delivery status
```

### High Memory Usage

**Symptoms**: Pods restarting due to OOMKilled

**Solutions**:
```bash
# Check resource usage
kubectl top pod -n todo -l app=notification-service

# Increase memory limits
kubectl set resources deployment notification-service \
  --limits=memory=1Gi \
  -n todo

# Check for memory leaks in logs
```

## Scaling

### Horizontal Scaling

```bash
# Scale to 5 replicas
kubectl scale deployment notification-service --replicas=5 -n todo

# Verify scaling
kubectl get pods -n todo -l app=notification-service

# Check load distribution (consumer group)
kubectl logs -n todo -l app=notification-service -c notification-service | grep processing_task_event
```

### Resource Tuning

For high-volume workloads:

```yaml
resources:
  requests:
    cpu: 200m
    memory: 256Mi
  limits:
    cpu: 1000m
    memory: 1Gi
```

## Monitoring

### Prometheus Metrics

```bash
# Port-forward metrics endpoint
kubectl port-forward -n todo deployment/notification-service 8003:8003 &

# Query metrics
curl http://localhost:8003/metrics?format=prometheus

# Stop port-forward
kill %1
```

### Grafana Dashboard

Create dashboard with these queries:

**Success Rate**:
```promql
rate(notifications_sent_total{status="success"}[5m])
/
(rate(notifications_sent_total{status="success"}[5m]) + rate(notifications_sent_total{status="failed"}[5m]))
* 100
```

**Notification Latency**:
```promql
histogram_quantile(0.95, rate(notification_delivery_duration_seconds_bucket[5m]))
```

**Events Processed**:
```promql
rate(events_processed_total[5m])
```

## Next Steps

After successful deployment:

1. **Integrate with Backend**: Deploy backend service to publish events
2. **Deploy Recurring Service**: Deploy recurring-task-service for reminder events
3. **Set Up Monitoring**: Configure Prometheus and Grafana dashboards
4. **Configure Alerting**: Set up alerts for low success rate
5. **Test End-to-End**: Create task via backend, verify notification received

## Success Criteria

You've successfully completed this quickstart when:

- ✅ Service pods are running (2/2 containers)
- ✅ Dapr subscription is registered
- ✅ Test event publishes successfully
- ✅ Service logs show event processing
- ✅ Metrics endpoint returns data
- ✅ No errors in pod logs

**Congratulations!** Your notification service is ready to send task notifications.

## Support

For issues or questions:
- Check [README.md](./README.md) for detailed documentation
- Review service logs for errors
- Check Dapr documentation: https://docs.dapr.io/
- Check SendGrid documentation: https://docs.sendgrid.com/
