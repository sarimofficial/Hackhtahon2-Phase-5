# Minikube Local Deployment Quick Start Guide

**Feature**: Local Kubernetes Deployment for Development and Testing
**Last Updated**: 2026-02-06

## Prerequisites

- **Docker Desktop** (Windows/macOS) or **Docker Engine** (Linux) installed and running
- **kubectl** CLI installed for Kubernetes management
- **Helm** v4.1.0+ installed for chart deployment
- **Dapr CLI** installed for Dapr initialization
- **Minikube** v1.32+ installed for local Kubernetes cluster
- **System Resources**: At least 4GB RAM and 2 CPU cores available (8GB RAM and 4 CPUs recommended)

## Quick Setup (10 Minutes)

### Step 1: Install Prerequisites

**macOS** (using Homebrew):
```bash
# Install kubectl
brew install kubectl

# Install Helm
brew install helm

# Install Dapr CLI
curl -fsSL https://raw.githubusercontent.com/dapr/cli/master/install/install.sh | bash

# Install Minikube
brew install minikube
```

**Windows** (using Chocolatey):
```powershell
# Install kubectl
choco install kubernetes-cli

# Install Helm
choco install kubernetes-helm

# Install Dapr CLI
powershell -Command "iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 | iex"

# Install Minikube
choco install minikube
```

**Linux**:
```bash
# Install kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Install Helm
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Install Dapr CLI
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

# Install Minikube
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
```

### Step 2: Start Minikube Cluster

```bash
# Start Minikube with sufficient resources
minikube start --cpus=4 --memory=8192 --driver=docker

# Verify cluster is running
kubectl get nodes

# Expected output:
# NAME       STATUS   ROLES           AGE   VERSION
# minikube   Ready    control-plane   1m    v1.28.3
```

### Step 3: Enable Ingress Addon

```bash
# Enable ingress controller
minikube addons enable ingress

# Verify ingress controller is running
kubectl get pods -n ingress-nginx

# Wait for ingress controller to be ready
kubectl wait --namespace ingress-nginx \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller \
  --timeout=120s
```

### Step 4: Install Dapr Control Plane

```bash
# Initialize Dapr on Kubernetes
dapr init -k

# Verify Dapr control plane is running
kubectl get pods -n dapr-system

# Expected pods:
# - dapr-operator
# - dapr-sidecar-injector
# - dapr-sentry
# - dapr-placement-server

# Wait for Dapr to be ready
kubectl wait --namespace dapr-system \
  --for=condition=ready pod \
  --selector=app=dapr-operator \
  --timeout=120s
```

### Step 5: Create Namespace

```bash
# Create todo namespace
kubectl create namespace todo

# Verify namespace exists
kubectl get namespaces | grep todo
```

### Step 6: Deploy Dapr Components

```bash
# Deploy Dapr components (if not already deployed)
kubectl apply -f k8s/dapr-components/ -n todo

# Verify components are created
kubectl get components -n todo
```

### Step 7: Deploy Services via Helm

```bash
# Deploy backend
helm install backend ./k8s/charts/backend -n todo

# Deploy frontend
helm install frontend ./k8s/charts/frontend -n todo

# Deploy notification-service
helm install notification-service ./k8s/charts/notification-service -n todo

# Deploy recurring-service
helm install recurring-service ./k8s/charts/recurring-service -n todo

# Verify all releases
helm list -n todo

# Expected output:
# NAME                    NAMESPACE  REVISION  STATUS    CHART
# backend                 todo       1         deployed  backend-1.0.0
# frontend                todo       1         deployed  frontend-1.0.0
# notification-service    todo       1         deployed  notification-service-1.0.0
# recurring-service       todo       1         deployed  recurring-service-1.0.0
```

### Step 8: Verify Deployment

```bash
# Check all pods are running
kubectl get pods -n todo

# Expected output: All pods show 2/2 containers ready (app + daprd)
# NAME                                    READY   STATUS    RESTARTS   AGE
# backend-7d8f9c-abc123                   2/2     Running   0          2m
# frontend-5b6c7d-def456                  2/2     Running   0          2m
# notification-service-8e9f0a-ghi789      2/2     Running   0          2m
# recurring-service-1a2b3c-jkl012         2/2     Running   0          2m

# Verify Dapr sidecars are injected
kubectl get pods -n todo -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].name}{"\n"}{end}'

# Expected: Each pod should have two containers (app container + daprd)
```

### Step 9: Set Up Port Forwarding

```bash
# Forward backend API (in background)
kubectl port-forward svc/backend 8000:8000 -n todo &

# Forward frontend UI (in background)
kubectl port-forward svc/frontend 3000:3000 -n todo &

# Wait for port forwards to establish
sleep 2

# Test backend health
curl http://localhost:8000/health

# Expected response: {"status": "healthy"}

# Open frontend in browser
# macOS: open http://localhost:3000
# Linux: xdg-open http://localhost:3000
# Windows: start http://localhost:3000
```

### Step 10: Verify End-to-End Flow

```bash
# Create a task via backend API
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Minikube deployment",
    "description": "Verify all services are working"
  }'

# Check backend logs
kubectl logs -l app=backend -c backend -n todo --tail=20

# Check Dapr sidecar logs
kubectl logs -l app=backend -c daprd -n todo --tail=20

# Open frontend and verify task appears
# Navigate to http://localhost:3000
```

## Development Workflow

### Build and Load Docker Images

```bash
# Build backend image
cd backend
docker build -t backend:latest .

# Load image to Minikube
minikube image load backend:latest

# Verify image is loaded
minikube image ls | grep backend
```

### Update Service with Helm Upgrade

```bash
# Make code changes and rebuild image
docker build -t backend:v1.2.3 ./backend

# Load new image to Minikube
minikube image load backend:v1.2.3

# Upgrade Helm release
helm upgrade backend ./k8s/charts/backend \
  --set image.tag=v1.2.3 \
  -n todo

# Watch rollout status
kubectl rollout status deployment/backend -n todo

# Verify new pods are running
kubectl get pods -n todo -l app=backend

# Check pod image version
kubectl get pods -n todo -l app=backend -o jsonpath='{.items[0].spec.containers[0].image}'
```

### Rollback Failed Deployment

```bash
# View release history
helm history backend -n todo

# Rollback to previous version
helm rollback backend -n todo

# Rollback to specific revision
helm rollback backend 2 -n todo

# Verify rollback
kubectl get pods -n todo -l app=backend
```

### View Logs

```bash
# Stream application logs
kubectl logs -f <pod-name> -c <container-name> -n todo

# Stream Dapr sidecar logs
kubectl logs -f <pod-name> -c daprd -n todo

# View logs from all backend pods
kubectl logs -l app=backend -c backend -n todo --tail=50

# View recent events
kubectl get events -n todo --sort-by='.lastTimestamp' | tail -20
```

## Testing Dapr Integration

### Test Pub/Sub

```bash
# Publish event via Dapr
kubectl exec -it <backend-pod> -c daprd -n todo -- \
  curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "created",
    "task_id": 123,
    "user_id": "test-user",
    "task_data": {"title": "Test task"},
    "timestamp": "2026-02-06T10:00:00Z",
    "correlation_id": "test-id",
    "version": "1.0"
  }'

# Check notification-service logs
kubectl logs -l app=notification-service -c notification-service -n todo --tail=20

# Should see: "Event processed: created"
```

### Test State Store

```bash
# Save state via Dapr
kubectl exec -it <backend-pod> -c daprd -n todo -- \
  curl -X POST http://localhost:3500/v1.0/state/postgres-state \
  -H "Content-Type: application/json" \
  -d '[{
    "key": "test-key",
    "value": "test-value"
  }]'

# Get state via Dapr
kubectl exec -it <backend-pod> -c daprd -n todo -- \
  curl http://localhost:3500/v1.0/state/postgres-state/test-key

# Expected response: "test-value"
```

### Test Service Invocation

```bash
# Invoke backend service via Dapr
kubectl exec -it <frontend-pod> -c daprd -n todo -- \
  curl http://localhost:3500/v1.0/invoke/backend-service/method/health

# Expected response: {"status": "healthy"}
```

## Troubleshooting

### Pods Not Starting

**Check pod status**:
```bash
kubectl get pods -n todo

# Common statuses:
# - Pending: Waiting for resources or scheduling
# - ImagePullBackOff: Image not available
# - CrashLoopBackOff: Container is crashing
# - Error: Container failed to start
```

**Describe pod for details**:
```bash
kubectl describe pod <pod-name> -n todo

# Look for:
# - Events section (shows errors and warnings)
# - Conditions section (shows readiness/liveness status)
# - Container statuses (shows exit codes and reasons)
```

**Check pod logs**:
```bash
# Application logs
kubectl logs <pod-name> -c <container-name> -n todo

# Previous container logs (if crashed)
kubectl logs <pod-name> -c <container-name> -n todo --previous
```

### ImagePullBackOff Error

**Diagnosis**:
```bash
kubectl describe pod <pod-name> -n todo | grep -A 5 "Events"

# Look for: "Failed to pull image" or "Image not found"
```

**Solution**:
```bash
# Build image locally
docker build -t <image-name>:<tag> ./<service>

# Load image to Minikube
minikube image load <image-name>:<tag>

# Verify image is loaded
minikube image ls | grep <image-name>

# Delete pod to trigger recreation
kubectl delete pod <pod-name> -n todo
```

### Dapr Sidecar Not Injecting

**Check Dapr annotations**:
```bash
kubectl get pod <pod-name> -n todo -o yaml | grep dapr

# Expected annotations:
# dapr.io/enabled: "true"
# dapr.io/app-id: "<service-name>"
# dapr.io/app-port: "<port>"
```

**Check Dapr control plane**:
```bash
kubectl get pods -n dapr-system

# All pods should be Running
```

**Solution**:
```bash
# If annotations are missing, check Helm chart templates
cat k8s/charts/<service>/templates/deployment.yaml | grep dapr

# If Dapr control plane is not running, reinstall
dapr uninstall -k
dapr init -k
```

### Service Not Accessible

**Check service endpoints**:
```bash
kubectl get svc -n todo

# Verify service has ClusterIP and correct ports
```

**Check pod readiness**:
```bash
kubectl get pods -n todo -l app=<service-name>

# Pods should show 2/2 READY
```

**Check health checks**:
```bash
# Test health endpoint directly
kubectl exec -it <pod-name> -c <container-name> -n todo -- \
  curl http://localhost:<port>/health
```

**Solution**:
```bash
# If health checks fail, check application logs
kubectl logs <pod-name> -c <container-name> -n todo

# If service has no endpoints, check pod labels
kubectl get pods -n todo --show-labels
```

### Insufficient Resources

**Check node resources**:
```bash
# Check node capacity
kubectl describe node minikube | grep -A 5 "Allocated resources"

# Check pod resource usage
kubectl top pods -n todo
```

**Solution**:
```bash
# Stop Minikube
minikube stop

# Start with more resources
minikube start --cpus=4 --memory=8192

# Or delete and recreate cluster
minikube delete
minikube start --cpus=4 --memory=8192
```

### Port Forwarding Issues

**Check if port is already in use**:
```bash
# macOS/Linux
lsof -i :8000

# Windows
netstat -ano | findstr :8000
```

**Solution**:
```bash
# Kill existing port forward
pkill -f "kubectl port-forward"

# Or kill specific process
kill <PID>

# Restart port forward
kubectl port-forward svc/backend 8000:8000 -n todo &
```

### Helm Upgrade Fails

**Check release status**:
```bash
helm status backend -n todo

# Look for: STATUS: failed or pending-upgrade
```

**View release history**:
```bash
helm history backend -n todo
```

**Solution**:
```bash
# Rollback to previous version
helm rollback backend -n todo

# Or force upgrade
helm upgrade backend ./k8s/charts/backend -n todo --force

# Or delete and reinstall
helm uninstall backend -n todo
helm install backend ./k8s/charts/backend -n todo
```

## Minikube Dashboard

### Access Dashboard

```bash
# Start dashboard (opens in browser)
minikube dashboard

# Or get dashboard URL
minikube dashboard --url

# Dashboard provides:
# - Visual pod inspection
# - Log viewing
# - Resource monitoring
# - Event tracking
```

## Performance Optimization

### Increase Minikube Resources

```bash
# Stop Minikube
minikube stop

# Start with more resources
minikube start --cpus=6 --memory=12288

# Verify new resources
kubectl describe node minikube | grep -A 5 "Capacity"
```

### Enable Metrics Server

```bash
# Enable metrics-server addon
minikube addons enable metrics-server

# Wait for metrics to be available
sleep 30

# Check pod resource usage
kubectl top pods -n todo

# Check node resource usage
kubectl top nodes
```

### Use Local Docker Registry

```bash
# Enable registry addon
minikube addons enable registry

# Get registry address
kubectl get svc -n kube-system registry

# Tag and push images to local registry
docker tag backend:latest localhost:5000/backend:latest
docker push localhost:5000/backend:latest

# Update Helm values to use local registry
helm upgrade backend ./k8s/charts/backend \
  --set image.repository=localhost:5000/backend \
  -n todo
```

## Cleanup

### Soft Cleanup (Keep Cluster)

```bash
# Delete all Helm releases
helm uninstall backend frontend notification-service recurring-service -n todo

# Delete namespace
kubectl delete namespace todo

# Stop port forwards
pkill -f "kubectl port-forward"

# Cluster remains running for quick restart
```

### Hard Cleanup (Delete Cluster)

```bash
# Stop Minikube
minikube stop

# Delete Minikube cluster
minikube delete

# This removes all data and frees resources
```

### Selective Cleanup

```bash
# Delete single service
helm uninstall backend -n todo

# Delete specific pods
kubectl delete pod <pod-name> -n todo

# Delete Dapr components
kubectl delete components --all -n todo
```

## Best Practices

### Development Workflow
- ✅ Use port forwarding for quick testing (faster than ingress)
- ✅ Load images to Minikube after building (faster than pulling)
- ✅ Use Helm upgrade for iterative development (preserves state)
- ✅ Check logs immediately after deployment (catch errors early)
- ✅ Use `kubectl get events` for debugging (shows recent issues)
- ❌ Don't use `latest` tag in production (use specific versions)

### Resource Management
- ✅ Start Minikube with sufficient resources (4 CPUs, 8GB RAM)
- ✅ Monitor resource usage with `kubectl top`
- ✅ Set resource requests and limits in Helm charts
- ✅ Clean up unused resources regularly
- ❌ Don't run too many services simultaneously (resource constraints)

### Debugging
- ✅ Use `kubectl describe` for detailed pod information
- ✅ Use `kubectl logs -f` for real-time log streaming
- ✅ Check Dapr sidecar logs separately from app logs
- ✅ Use Minikube dashboard for visual inspection
- ✅ Test Dapr components independently before integration
- ❌ Don't ignore pod events (they show important errors)

### Helm Management
- ✅ Use `helm upgrade` instead of delete/install (preserves state)
- ✅ Use `--wait` flag for synchronous deployments
- ✅ Keep Helm values in separate files (values-dev.yaml)
- ✅ Use `helm rollback` for quick recovery
- ✅ Check `helm history` before rollback
- ❌ Don't force upgrade unless necessary (can cause issues)

## Next Steps

1. **Test All Services**: Verify end-to-end functionality locally
2. **Iterate Quickly**: Use Helm upgrade for fast feedback loops
3. **Monitor Resources**: Keep an eye on CPU and memory usage
4. **Document Issues**: Note any problems for troubleshooting guide
5. **Prepare for Cloud**: Test same Helm charts work on cloud Kubernetes

## Resources

- [Minikube Documentation](https://minikube.sigs.k8s.io/docs/)
- [Dapr on Kubernetes](https://docs.dapr.io/operations/hosting/kubernetes/)
- [Helm Documentation](https://helm.sh/docs/)
- [kubectl Cheat Sheet](https://kubernetes.io/docs/reference/kubectl/cheatsheet/)
