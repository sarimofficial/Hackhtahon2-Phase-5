# Backend Helm Chart

FastAPI backend service with MCP tools and event publishing capabilities.

## Overview

This chart deploys the Todo application backend service to Kubernetes with:
- Dapr sidecar for event-driven communication
- Horizontal Pod Autoscaling (HPA)
- Health checks (liveness, readiness, startup)
- ConfigMap and Secret management
- Resource limits and requests

## Prerequisites

- Kubernetes 1.29+
- Helm 4.1.0+
- Dapr control plane v1.16.8+ installed
- Kubernetes secrets created (see below)

## Installation

### Create Secrets

Before installing the chart, create the required secrets:

```bash
kubectl create secret generic backend-secrets \
  --from-literal=DATABASE_URL="postgresql+asyncpg://user:pass@host:5432/db" \
  --from-literal=COHERE_API_KEY="your-cohere-api-key" \
  --from-literal=BETTER_AUTH_SECRET="your-auth-secret" \
  --from-literal=BETTER_AUTH_URL="https://todo.example.com" \
  -n todo
```

### Install Chart

```bash
# Install with default values
helm install backend ./k8s/charts/backend -n todo

# Install with custom values
helm install backend ./k8s/charts/backend -n todo -f custom-values.yaml

# Install with specific image tag
helm install backend ./k8s/charts/backend -n todo \
  --set image.tag=v1.0.0
```

## Configuration

### Key Values

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of replicas | `2` |
| `image.repository` | Image repository | `registry.digitalocean.com/todo/backend` |
| `image.tag` | Image tag | `latest` |
| `service.port` | Service port | `8000` |
| `resources.requests.cpu` | CPU request | `100m` |
| `resources.requests.memory` | Memory request | `128Mi` |
| `resources.limits.cpu` | CPU limit | `500m` |
| `resources.limits.memory` | Memory limit | `512Mi` |
| `autoscaling.enabled` | Enable HPA | `true` |
| `autoscaling.minReplicas` | Minimum replicas | `2` |
| `autoscaling.maxReplicas` | Maximum replicas | `10` |
| `autoscaling.targetCPUUtilizationPercentage` | Target CPU % | `70` |
| `dapr.enabled` | Enable Dapr sidecar | `true` |
| `dapr.appId` | Dapr app ID | `backend-service` |
| `dapr.appPort` | Application port | `8000` |

### Custom Values Example

Create a `custom-values.yaml` file:

```yaml
replicaCount: 3

image:
  tag: v1.2.0

resources:
  limits:
    cpu: 1000m
    memory: 1Gi
  requests:
    cpu: 200m
    memory: 256Mi

autoscaling:
  minReplicas: 3
  maxReplicas: 20
  targetCPUUtilizationPercentage: 60

env:
  - name: LOG_LEVEL
    value: debug
```

## Upgrading

```bash
# Upgrade with new values
helm upgrade backend ./k8s/charts/backend -n todo -f custom-values.yaml

# Upgrade with new image tag
helm upgrade backend ./k8s/charts/backend -n todo \
  --set image.tag=v1.1.0

# Check upgrade status
helm status backend -n todo

# View upgrade history
helm history backend -n todo
```

## Rollback

```bash
# Rollback to previous version
helm rollback backend -n todo

# Rollback to specific revision
helm rollback backend 2 -n todo
```

## Verification

```bash
# Check release status
helm list -n todo

# Check pods
kubectl get pods -n todo -l app.kubernetes.io/name=backend

# Check Dapr sidecar
kubectl get pods -n todo -l app.kubernetes.io/name=backend \
  -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].name}{"\n"}{end}'

# Check HPA
kubectl get hpa backend -n todo

# Check logs
kubectl logs -n todo -l app.kubernetes.io/name=backend -c backend

# Check Dapr logs
kubectl logs -n todo -l app.kubernetes.io/name=backend -c daprd
```

## Health Checks

The chart configures three types of health checks:

- **Liveness Probe**: Checks if the application is alive (restarts pod if fails)
- **Readiness Probe**: Checks if the application is ready to serve traffic
- **Startup Probe**: Allows slow-starting applications time to initialize

All probes use the `/health` endpoint on port 8000.

## Dapr Integration

The backend service runs with a Dapr sidecar for:
- Event publishing to Kafka via Dapr pub/sub
- Service-to-service invocation
- State management
- Secrets management

Dapr annotations are automatically added to the deployment.

## Autoscaling

HPA automatically scales the backend based on CPU utilization:
- Scales up when CPU > 70%
- Scales down when CPU < 70%
- Min replicas: 2 (high availability)
- Max replicas: 10 (cost control)

## Troubleshooting

### Pods not starting

```bash
# Check pod status
kubectl describe pod <pod-name> -n todo

# Common issues:
# - ImagePullBackOff: Check image repository and tag
# - CrashLoopBackOff: Check logs for application errors
# - Pending: Check resource availability
```

### Dapr sidecar not injecting

```bash
# Verify Dapr control plane is running
kubectl get pods -n dapr-system

# Check Dapr annotations
kubectl get deployment backend -n todo -o yaml | grep dapr.io
```

### Health checks failing

```bash
# Test health endpoint manually
kubectl exec -it <pod-name> -c backend -n todo -- curl http://localhost:8000/health

# Check health check configuration
kubectl describe pod <pod-name> -n todo
```

## Uninstallation

```bash
# Uninstall release
helm uninstall backend -n todo

# Delete secrets (if needed)
kubectl delete secret backend-secrets -n todo
```

## Support

For issues and questions:
- GitHub: https://github.com/todo/backend
- Documentation: https://docs.todo.example.com
