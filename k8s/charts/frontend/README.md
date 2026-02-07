# Frontend Helm Chart

Next.js frontend service with ChatKit UI and Better Auth integration.

## Overview

This chart deploys the Todo application frontend service to Kubernetes with:
- Dapr sidecar for service communication
- Horizontal Pod Autoscaling (HPA)
- Health checks (liveness, readiness, startup)
- Secret management for authentication
- Resource limits and requests

## Prerequisites

- Kubernetes 1.29+
- Helm 4.1.0+
- Dapr control plane v1.16.8+ installed
- Kubernetes secrets created (see below)

## Installation

### Create Secrets

```bash
kubectl create secret generic frontend-secrets \
  --from-literal=BETTER_AUTH_SECRET="your-auth-secret" \
  --from-literal=BETTER_AUTH_URL="https://todo.example.com" \
  --from-literal=NEXT_PUBLIC_API_URL="https://todo.example.com/api" \
  -n todo
```

### Install Chart

```bash
# Install with default values
helm install frontend ./k8s/charts/frontend -n todo

# Install with custom values
helm install frontend ./k8s/charts/frontend -n todo -f custom-values.yaml
```

## Configuration

### Key Values

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of replicas | `2` |
| `image.repository` | Image repository | `registry.digitalocean.com/todo/frontend` |
| `image.tag` | Image tag | `latest` |
| `service.port` | Service port | `3000` |
| `dapr.appId` | Dapr app ID | `frontend-service` |
| `dapr.appPort` | Application port | `3000` |
| `healthCheck.path` | Health check path | `/api/health` |

## Upgrading

```bash
helm upgrade frontend ./k8s/charts/frontend -n todo -f custom-values.yaml
```

## Verification

```bash
# Check pods
kubectl get pods -n todo -l app.kubernetes.io/name=frontend

# Check logs
kubectl logs -n todo -l app.kubernetes.io/name=frontend -c frontend
```

## Uninstallation

```bash
helm uninstall frontend -n todo
```
