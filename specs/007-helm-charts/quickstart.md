# Helm Charts Quick Start Guide

**Feature**: Helm v4 Charts for Kubernetes Deployment
**Last Updated**: 2026-02-06

## Prerequisites

- Kubernetes cluster running (Minikube or cloud)
- Helm v4.1.0+ installed: `helm version`
- kubectl configured and connected to cluster
- Dapr control plane installed: `dapr init -k`
- Docker images built and pushed to registry
- Kubernetes secrets created

## Quick Setup (10 Minutes)

### Step 1: Create Namespace

```bash
kubectl create namespace todo
```

### Step 2: Create Kubernetes Secrets

```bash
# Backend secrets
kubectl create secret generic backend-secrets \
  --from-literal=DATABASE_URL='postgresql://...' \
  --from-literal=COHERE_API_KEY='your-cohere-key' \
  --from-literal=BETTER_AUTH_SECRET='your-auth-secret' \
  -n todo

# Frontend secrets (if needed)
kubectl create secret generic frontend-secrets \
  --from-literal=NEXT_PUBLIC_API_URL='http://backend:8000' \
  -n todo
```

### Step 3: Deploy Backend Chart

```bash
helm install backend ./k8s/charts/backend -n todo
```

### Step 4: Deploy Frontend Chart

```bash
helm install frontend ./k8s/charts/frontend -n todo
```

### Step 5: Deploy Microservices

```bash
# Notification service
helm install notification-service ./k8s/charts/notification-service -n todo

# Recurring task service
helm install recurring-service ./k8s/charts/recurring-service -n todo
```

### Step 6: Deploy Ingress

```bash
helm install ingress ./k8s/charts/ingress -n todo
```

### Step 7: Verify Deployment

```bash
# Check releases
helm list -n todo

# Check pods (should show 2/2 containers ready)
kubectl get pods -n todo

# Check Dapr sidecars
kubectl get pods -n todo -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].name}{"\n"}{end}'

# Check HPA
kubectl get hpa -n todo

# Check ingress
kubectl get ingress -n todo
```

## Chart Customization

### Override Values

**Create custom-values.yaml**:
```yaml
# custom-values.yaml
replicaCount: 3

image:
  tag: v1.2.3

resources:
  requests:
    cpu: 200m
    memory: 256Mi
  limits:
    cpu: 1000m
    memory: 1Gi

autoscaling:
  minReplicas: 3
  maxReplicas: 20
  targetCPUUtilizationPercentage: 80

env:
  - name: LOG_LEVEL
    value: debug
```

**Deploy with custom values**:
```bash
helm install backend ./k8s/charts/backend -n todo -f custom-values.yaml
```

### Environment-Specific Values

**Staging values** (`values-staging.yaml`):
```yaml
image:
  tag: staging-latest

replicaCount: 2

env:
  - name: ENVIRONMENT
    value: staging
```

**Production values** (`values-production.yaml`):
```yaml
image:
  tag: v1.0.0

replicaCount: 5

autoscaling:
  minReplicas: 5
  maxReplicas: 20

env:
  - name: ENVIRONMENT
    value: production
```

**Deploy to staging**:
```bash
helm install backend ./k8s/charts/backend -n todo-staging -f values-staging.yaml
```

**Deploy to production**:
```bash
helm install backend ./k8s/charts/backend -n todo-production -f values-production.yaml
```

## Helm Operations

### Upgrade Release

```bash
# Upgrade with new image tag
helm upgrade backend ./k8s/charts/backend -n todo --set image.tag=v1.2.3

# Upgrade with custom values
helm upgrade backend ./k8s/charts/backend -n todo -f custom-values.yaml

# Upgrade and wait for rollout
helm upgrade backend ./k8s/charts/backend -n todo --wait --timeout 5m
```

### Rollback Release

```bash
# View release history
helm history backend -n todo

# Rollback to previous version
helm rollback backend -n todo

# Rollback to specific revision
helm rollback backend 2 -n todo
```

### Uninstall Release

```bash
# Uninstall single release
helm uninstall backend -n todo

# Uninstall all releases
helm uninstall backend frontend notification-service recurring-service ingress -n todo
```

### View Release Status

```bash
# Get release status
helm status backend -n todo

# Get release values
helm get values backend -n todo

# Get release manifest
helm get manifest backend -n todo
```

## Testing Charts

### Lint Charts

```bash
# Lint single chart
helm lint ./k8s/charts/backend

# Lint all charts
for chart in k8s/charts/*/; do
  echo "Linting $chart"
  helm lint "$chart"
done
```

### Dry Run Installation

```bash
# Test installation without deploying
helm install backend ./k8s/charts/backend -n todo --dry-run --debug

# Generate manifests
helm template backend ./k8s/charts/backend -n todo > backend-manifests.yaml
```

### Validate Dapr Annotations

```bash
# Check pod annotations
kubectl get pod <pod-name> -n todo -o yaml | grep dapr

# Expected annotations:
# dapr.io/enabled: "true"
# dapr.io/app-id: "backend-service"
# dapr.io/app-port: "8000"
# dapr.io/log-level: "info"
```

### Test Health Checks

```bash
# Port-forward to pod
kubectl port-forward <pod-name> 8000:8000 -n todo

# Test health endpoint
curl http://localhost:8000/health

# Expected response: {"status": "healthy"}
```

### Test HPA Scaling

```bash
# Generate load
kubectl run -it --rm load-generator --image=busybox -n todo -- /bin/sh -c "while true; do wget -q -O- http://backend:8000/health; done"

# Watch HPA scale up
kubectl get hpa backend -n todo --watch

# Expected: Replicas increase from 2 to higher number
```

## Troubleshooting

### Pods Not Starting

**Check pod status**:
```bash
kubectl get pods -n todo
kubectl describe pod <pod-name> -n todo
```

**Common issues**:
- ImagePullBackOff: Image not found in registry
- CrashLoopBackOff: Container is crashing, check logs
- Pending: Insufficient resources or scheduling issues

**Check logs**:
```bash
# Application logs
kubectl logs <pod-name> -c <container-name> -n todo

# Dapr sidecar logs
kubectl logs <pod-name> -c daprd -n todo
```

### Dapr Sidecar Not Injecting

**Check Dapr control plane**:
```bash
kubectl get pods -n dapr-system
```

**Check pod annotations**:
```bash
kubectl get pod <pod-name> -n todo -o yaml | grep dapr
```

**Verify Dapr is enabled in values.yaml**:
```yaml
dapr:
  enabled: true
  appId: backend-service
  appPort: 8000
```

### HPA Not Scaling

**Check metrics server**:
```bash
kubectl get deployment metrics-server -n kube-system
```

**Check HPA status**:
```bash
kubectl describe hpa backend -n todo
```

**Check pod metrics**:
```bash
kubectl top pods -n todo
```

### Ingress Not Working

**Check ingress controller**:
```bash
kubectl get pods -n ingress-nginx
```

**Check ingress resource**:
```bash
kubectl describe ingress todo-ingress -n todo
```

**Check service endpoints**:
```bash
kubectl get endpoints -n todo
```

### Secret Not Found

**List secrets**:
```bash
kubectl get secrets -n todo
```

**Create missing secret**:
```bash
kubectl create secret generic backend-secrets \
  --from-literal=DATABASE_URL='...' \
  -n todo
```

**Verify secret reference in values.yaml**:
```yaml
secrets:
  - name: DATABASE_URL
    secretName: backend-secrets  # Must match secret name
    secretKey: DATABASE_URL      # Must match secret key
```

## Chart Development

### Create New Chart

```bash
# Create chart from scratch
helm create my-service

# Or copy existing chart
cp -r k8s/charts/backend k8s/charts/my-service

# Update Chart.yaml
vim k8s/charts/my-service/Chart.yaml
```

### Test Template Rendering

```bash
# Render templates
helm template my-service ./k8s/charts/my-service

# Render with custom values
helm template my-service ./k8s/charts/my-service -f custom-values.yaml

# Render specific template
helm template my-service ./k8s/charts/my-service -s templates/deployment.yaml
```

### Package Chart

```bash
# Package chart for distribution
helm package ./k8s/charts/backend

# Creates: backend-1.0.0.tgz
```

### Update Dependencies

```bash
# If chart has dependencies in Chart.yaml
helm dependency update ./k8s/charts/backend
```

## Best Practices

### Chart Development
- ✅ Use _helpers.tpl for common templates
- ✅ Provide sensible defaults in values.yaml
- ✅ Document all values in README.md
- ✅ Use semantic versioning for chart versions
- ✅ Test charts with helm lint and dry-run
- ❌ Don't hardcode values in templates

### Resource Management
- ✅ Always set resource requests and limits
- ✅ Use conservative defaults (100m CPU, 128Mi memory)
- ✅ Configure HPA for automatic scaling
- ✅ Set appropriate health check timeouts
- ❌ Don't set limits too low (causes OOMKilled)

### Security
- ✅ Reference secrets, don't create them in charts
- ✅ Use secretKeyRef for sensitive values
- ✅ Enable RBAC for service accounts
- ✅ Use network policies for pod-to-pod communication
- ❌ Never commit secrets to version control

### Deployment
- ✅ Use --wait flag for synchronous deployments
- ✅ Set appropriate timeout values
- ✅ Test in staging before production
- ✅ Use helm rollback for quick recovery
- ✅ Monitor pod status after deployment

### Dapr Integration
- ✅ Always set dapr.io/enabled annotation
- ✅ Use unique app-id per service
- ✅ Set correct app-port for your application
- ✅ Use info log level for production
- ❌ Don't forget Dapr control plane installation

## Advanced Usage

### Helm Hooks

```yaml
# Pre-install hook (runs before installation)
apiVersion: batch/v1
kind: Job
metadata:
  name: {{ include "backend.fullname" . }}-migration
  annotations:
    "helm.sh/hook": pre-install
    "helm.sh/hook-weight": "-5"
    "helm.sh/hook-delete-policy": hook-succeeded
```

### Conditional Resources

```yaml
# Only create if autoscaling is enabled
{{- if .Values.autoscaling.enabled }}
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
# ...
{{- end }}
```

### Multiple Environments

```bash
# Use Helm environments plugin
helm plugin install https://github.com/adamreese/helm-env

# Set environment
export HELM_ENV=production

# Deploy with environment-specific values
helm install backend ./k8s/charts/backend -n todo
```

## Monitoring Deployments

### Watch Rollout Status

```bash
# Watch deployment rollout
kubectl rollout status deployment/backend -n todo

# Watch pod creation
kubectl get pods -n todo --watch
```

### Check Deployment History

```bash
# View deployment revisions
kubectl rollout history deployment/backend -n todo

# View specific revision
kubectl rollout history deployment/backend -n todo --revision=2
```

### Rollback Deployment

```bash
# Rollback to previous revision
kubectl rollout undo deployment/backend -n todo

# Rollback to specific revision
kubectl rollout undo deployment/backend -n todo --to-revision=2
```

## Next Steps

1. **Customize Values**: Create environment-specific values files
2. **Test Locally**: Deploy all charts to Minikube
3. **CI/CD Integration**: Add Helm commands to GitHub Actions
4. **Production Deployment**: Deploy to cloud Kubernetes (DOKS/GKE/AKS)
5. **Monitoring**: Set up metrics and logging for deployed services

## Resources

- [Helm Documentation](https://helm.sh/docs/)
- [Helm Chart Best Practices](https://helm.sh/docs/chart_best_practices/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [Dapr Kubernetes Deployment](https://docs.dapr.io/operations/hosting/kubernetes/)
