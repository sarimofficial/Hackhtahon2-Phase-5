# Ingress Helm Chart

Kubernetes Ingress configuration with TLS support for the Todo application.

## Overview

This chart creates an Ingress resource that routes external traffic to the Todo application services:
- Routes `/` to frontend service (Next.js UI)
- Routes `/api` to backend service (FastAPI API)
- TLS termination with cert-manager integration
- NGINX ingress controller support

## Prerequisites

- Kubernetes 1.29+
- Helm 4.1.0+
- Ingress controller installed (NGINX, Traefik, etc.)
- cert-manager installed (for TLS certificates)
- DNS configured to point to ingress controller

## Installation

### Install Chart

```bash
# Install with default values
helm install ingress ./k8s/charts/ingress -n todo

# Install with custom domain
helm install ingress ./k8s/charts/ingress -n todo \
  --set ingress.hosts[0].host=todo.yourdomain.com \
  --set ingress.tls[0].hosts[0]=todo.yourdomain.com
```

## Configuration

### Key Values

| Parameter | Description | Default |
|-----------|-------------|---------|
| `ingress.enabled` | Enable ingress | `true` |
| `ingress.className` | Ingress class name | `nginx` |
| `ingress.hosts[0].host` | Hostname | `todo.example.com` |
| `ingress.tls[0].secretName` | TLS secret name | `todo-tls` |

### Custom Values Example

```yaml
ingress:
  enabled: true
  className: nginx
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
  hosts:
    - host: todo.yourdomain.com
      paths:
        - path: /
          pathType: Prefix
          backend:
            service:
              name: frontend
              port: 3000
        - path: /api
          pathType: Prefix
          backend:
            service:
              name: backend
              port: 8000
  tls:
    - secretName: todo-tls
      hosts:
        - todo.yourdomain.com
```

## Local Development (Minikube)

For local development without TLS:

```yaml
ingress:
  enabled: true
  className: nginx
  annotations: {}
  hosts:
    - host: todo.local
      paths:
        - path: /
          pathType: Prefix
          backend:
            service:
              name: frontend
              port: 3000
        - path: /api
          pathType: Prefix
          backend:
            service:
              name: backend
              port: 8000
  tls: []
```

Add to `/etc/hosts`:
```
127.0.0.1 todo.local
```

Access via: `http://todo.local`

## Verification

```bash
# Check ingress resource
kubectl get ingress -n todo

# Check ingress details
kubectl describe ingress todo-ingress -n todo

# Check TLS certificate (if using cert-manager)
kubectl get certificate -n todo

# Test access
curl https://todo.example.com
curl https://todo.example.com/api/health
```

## Troubleshooting

### Ingress not routing traffic

```bash
# Check ingress controller is running
kubectl get pods -n ingress-nginx

# Check ingress resource
kubectl describe ingress todo-ingress -n todo

# Check service endpoints
kubectl get endpoints frontend backend -n todo
```

### TLS certificate not provisioning

```bash
# Check cert-manager is running
kubectl get pods -n cert-manager

# Check certificate status
kubectl describe certificate todo-tls -n todo

# Check certificate request
kubectl get certificaterequest -n todo
```

## Uninstallation

```bash
helm uninstall ingress -n todo
```
