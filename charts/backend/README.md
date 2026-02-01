# Todo Backend Helm Chart

Helm chart for deploying the Todo Chatbot Backend (FastAPI) to Kubernetes.

## Prerequisites

- Kubernetes 1.28+
- Helm 3.13+
- Docker image `todo-backend:latest` loaded into cluster

## Installing the Chart

### 1. Create Kubernetes Secrets

Before installing the chart, create the required secrets:

```bash
kubectl create secret generic todo-backend-secrets \
  --from-literal=COHERE_API_KEY=your_cohere_api_key \
  --from-literal=BETTER_AUTH_SECRET=your_auth_secret \
  --from-literal=DATABASE_URL=your_database_url
```

Or use the provided script:

```bash
cd ../../k8s/secrets
./create-secrets.sh
```

### 2. Install the Chart

```bash
helm install todo-backend ./charts/backend
```

With custom values:

```bash
helm install todo-backend ./charts/backend \
  --set replicaCount=3 \
  --set resources.limits.memory=2Gi
```

## Uninstalling the Chart

```bash
helm uninstall todo-backend
```

## Configuration

The following table lists the configurable parameters and their default values.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of replicas | `2` |
| `image.repository` | Image repository | `todo-backend` |
| `image.tag` | Image tag | `latest` |
| `image.pullPolicy` | Image pull policy | `IfNotPresent` |
| `service.type` | Service type | `ClusterIP` |
| `service.port` | Service port | `8000` |
| `resources.limits.cpu` | CPU limit | `1000m` |
| `resources.limits.memory` | Memory limit | `1Gi` |
| `resources.requests.cpu` | CPU request | `500m` |
| `resources.requests.memory` | Memory request | `512Mi` |
| `livenessProbe.initialDelaySeconds` | Liveness probe initial delay | `30` |
| `readinessProbe.initialDelaySeconds` | Readiness probe initial delay | `15` |
| `ingress.enabled` | Enable ingress | `false` |
| `ingress.hosts[0].host` | Ingress hostname | `api.todo.local` |

## Health Checks

The chart configures Kubernetes probes:

- **Liveness Probe**: `GET /health` - Checks if the application is running
- **Readiness Probe**: `GET /ready` - Checks if the application is ready to serve traffic

## Secrets

The chart expects a secret named `todo-backend-secrets` with the following keys:

- `COHERE_API_KEY` - Cohere API key for AI chatbot
- `BETTER_AUTH_SECRET` - Better Auth secret for JWT
- `DATABASE_URL` - Neon PostgreSQL connection string

## Environment Variables

Non-sensitive configuration is managed via ConfigMap:

- `LOG_LEVEL` - Logging level (default: `INFO`)
- `ENVIRONMENT` - Environment name (default: `production`)

## Security

- Runs as non-root user (UID 1001)
- Read-only root filesystem (where possible)
- Drops all capabilities
- Security context enforced

## Upgrading

```bash
# Update values
helm upgrade todo-backend ./charts/backend \
  --set replicaCount=4

# Rollback if needed
helm rollback todo-backend
```

## Troubleshooting

### Pods not starting

```bash
# Check pod status
kubectl get pods -l app.kubernetes.io/name=todo-backend

# Describe pod
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name>
```

### Secret errors

```bash
# Verify secret exists
kubectl get secret todo-backend-secrets

# Check secret contents (base64 encoded)
kubectl get secret todo-backend-secrets -o yaml
```

### Service not accessible

```bash
# Check service
kubectl get svc todo-backend

# Port forward for testing
kubectl port-forward svc/todo-backend 8000:8000

# Test endpoint
curl http://localhost:8000/health
```

## Values File Example

```yaml
replicaCount: 3

image:
  repository: todo-backend
  tag: "v1.0.0"

resources:
  limits:
    cpu: 2000m
    memory: 2Gi
  requests:
    cpu: 1000m
    memory: 1Gi

ingress:
  enabled: true
  hosts:
    - host: api.todo.example.com
      paths:
        - path: /
          pathType: Prefix
```
