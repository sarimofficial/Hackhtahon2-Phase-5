# Notification Service Helm Chart

Event consumer service for processing task notification events.

## Overview

This chart deploys the notification service to Kubernetes with:
- Dapr sidecar for event consumption from Kafka
- Horizontal Pod Autoscaling (HPA)
- Health checks (liveness, readiness, startup)
- SMTP configuration for email notifications
- Resource limits and requests

## Prerequisites

- Kubernetes 1.29+
- Helm 4.1.0+
- Dapr control plane v1.16.8+ installed
- Kafka/Redpanda cluster running
- Dapr pub/sub component deployed
- Kubernetes secrets created (see below)

## Installation

### Create Secrets

```bash
kubectl create secret generic notification-service-secrets \
  --from-literal=DATABASE_URL="postgresql+asyncpg://user:pass@host:5432/db" \
  --from-literal=SMTP_HOST="smtp.example.com" \
  --from-literal=SMTP_PORT="587" \
  --from-literal=SMTP_USER="notifications@example.com" \
  --from-literal=SMTP_PASSWORD="your-smtp-password" \
  -n todo
```

### Install Chart

```bash
helm install notification-service ./k8s/charts/notification-service -n todo
```

## Configuration

### Key Values

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of replicas | `2` |
| `image.repository` | Image repository | `registry.digitalocean.com/todo/notification-service` |
| `service.port` | Service port | `8001` |
| `dapr.appId` | Dapr app ID | `notification-service` |
| `dapr.appPort` | Application port | `8001` |

## Event Subscription

The notification service automatically subscribes to the `task-events` topic via Dapr and processes:
- `created` events: Send task creation notifications
- `completed` events: Send task completion notifications
- `updated` events: Send task update notifications
- `deleted` events: Send task deletion notifications

## Verification

```bash
# Check pods
kubectl get pods -n todo -l app.kubernetes.io/name=notification-service

# Check Dapr subscription
kubectl logs -n todo -l app.kubernetes.io/name=notification-service -c daprd | grep subscribe

# Check event processing
kubectl logs -n todo -l app.kubernetes.io/name=notification-service -c notification-service
```

## Uninstallation

```bash
helm uninstall notification-service -n todo
```
