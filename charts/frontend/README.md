# Todo Frontend Helm Chart

Helm chart for deploying the Todo Chatbot Frontend (Next.js) to Kubernetes.

## Prerequisites

- Kubernetes 1.28+
- Helm 3.13+
- Docker image `todo-frontend:latest` loaded into cluster
- Backend service deployed and accessible

## Installing the Chart

```bash
helm install todo-frontend ./charts/frontend
```

With custom values:

```bash
helm install todo-frontend ./charts/frontend \
  --set replicaCount=3 \
  --set env[0].value=http://todo-backend:8000
```

## Uninstalling the Chart

```bash
helm uninstall todo-frontend
```

## Configuration

The following table lists the configurable parameters and their default values.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `replicaCount` | Number of replicas | `2` |
| `image.repository` | Image repository | `todo-frontend` |
| `image.tag` | Image tag | `latest` |
| `image.pullPolicy` | Image pull policy | `IfNotPresent` |
| `service.type` | Service type | `ClusterIP` |
| `service.port` | Service port | `3000` |
| `resources.limits.cpu` | CPU limit | `500m` |
| `resources.limits.memory` | Memory limit | `512Mi` |
| `resources.requests.cpu` | CPU request | `250m` |
| `resources.requests.memory` | Memory request | `256Mi` |
| `livenessProbe.initialDelaySeconds` | Liveness probe initial delay | `30` |
| `readinessProbe.initialDelaySeconds` | Readiness probe initial delay | `10` |
| `ingress.enabled` | Enable ingress | `false` |
| `ingress.hosts[0].host` | Ingress hostname | `todo.local` |
| `env[0].value` | Backend API URL | `http://todo-backend:8000` |

## Health Checks

The chart configures Kubernetes probes:

- **Liveness Probe**: `GET /api/health` - Checks if the application is running
- **Readiness Probe**: `GET /api/ready` - Checks if the application is ready to serve traffic

## Environment Variables

Configuration is managed via ConfigMap:

- `NEXT_PUBLIC_API_URL` - Backend API URL (default: `http://todo-backend:8000`)
- `NODE_ENV` - Node environment (default: `production`)

## Security

- Runs as non-root user (UID 1001)
- Read-only root filesystem (where possible)
- Drops all capabilities
- Security context enforced

## Upgrading

```bash
# Update values
helm upgrade todo-frontend ./charts/frontend \
  --set replicaCount=4

# Rollback if needed
helm rollback todo-frontend
```

## Accessing the Application

### Port Forward (Development)

```bash
kubectl port-forward svc/todo-frontend 3000:3000
```

Then access: http://localhost:3000

### Ingress (Production-like)

Enable ingress in values.yaml:

```yaml
ingress:
  enabled: true
  hosts:
    - host: todo.local
      paths:
        - path: /
          pathType: Prefix
```

Add to `/etc/hosts`:
```
<minikube-ip> todo.local
```

Access: http://todo.local

## Troubleshooting

### Pods not starting

```bash
# Check pod status
kubectl get pods -l app.kubernetes.io/name=todo-frontend

# Describe pod
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name>
```

### Cannot connect to backend

```bash
# Verify backend service exists
kubectl get svc todo-backend

# Test backend connectivity from frontend pod
kubectl exec <frontend-pod> -- curl http://todo-backend:8000/health
```

### Service not accessible

```bash
# Check service
kubectl get svc todo-frontend

# Port forward for testing
kubectl port-forward svc/todo-frontend 3000:3000

# Test endpoint
curl http://localhost:3000/api/health
```

## Values File Example

```yaml
replicaCount: 3

image:
  repository: todo-frontend
  tag: "v1.0.0"

resources:
  limits:
    cpu: 1000m
    memory: 1Gi
  requests:
    cpu: 500m
    memory: 512Mi

env:
  - name: NEXT_PUBLIC_API_URL
    value: "http://todo-backend:8000"

ingress:
  enabled: true
  hosts:
    - host: todo.example.com
      paths:
        - path: /
          pathType: Prefix
```
