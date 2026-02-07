# Recurring Service Helm Chart

Event consumer service for processing recurring task events.

## Overview

This chart deploys the recurring service to Kubernetes with:
- Dapr sidecar for event consumption from Kafka
- Horizontal Pod Autoscaling (HPA)
- Health checks (liveness, readiness, startup)
- rrule parsing for recurring task patterns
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
kubectl create secret generic recurring-service-secrets \
  --from-literal=DATABASE_URL="postgresql+asyncpg://user:pass@host:5432/db" \
  -n todo
```

### Install Chart

```bash
helm install recurring-service ./k8s/charts/recurring-service -n todo
```

## Configuration

### Key Values

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of replicas | `2` |
| `image.repository` | Image repository | `registry.digitalocean.com/todo/recurring-service` |
| `service.port` | Service port | `8002` |
| `dapr.appId` | Dapr app ID | `recurring-service` |
| `dapr.appPort` | Application port | `8002` |

## Event Subscription

The recurring service automatically subscribes to the `task-events` topic via Dapr and processes:
- `completed` events: Creates next instance of recurring tasks based on rrule pattern

## Verification

```bash
# Check pods
kubectl get pods -n todo -l app.kubernetes.io/name=recurring-service

# Check event processing
kubectl logs -n todo -l app.kubernetes.io/name=recurring-service -c recurring-service
```

## Uninstallation

```bash
helm uninstall recurring-service -n todo
```
