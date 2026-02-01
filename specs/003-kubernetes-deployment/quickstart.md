# Phase IV Quickstart Deployment Guide

Complete guide for deploying the Todo Chatbot to local Minikube Kubernetes cluster.

## Prerequisites Checklist

Before starting, ensure you have:

- [ ] **Docker Desktop** or **Docker Engine** installed and running
- [ ] **Minikube** v1.32+ installed
- [ ] **kubectl** v1.28+ installed
- [ ] **Helm** v3.13+ installed
- [ ] **Phase III application** fully functional
- [ ] **System resources**: 4 CPUs, 8GB RAM available for Minikube

**Installation Guide**: See [specs/deployment/minikube.md](./minikube.md) for detailed installation instructions.

## Deployment Overview

**Total Time**: ~15 minutes (after tools are installed)

**Steps**:
1. Start Minikube cluster
2. Build Docker images
3. Load images into Minikube
4. Create Kubernetes secrets
5. Deploy backend with Helm
6. Deploy frontend with Helm
7. Verify deployment
8. Access application

---

## Step 1: Start Minikube Cluster

```bash
# Start Minikube with recommended resources
minikube start --driver=docker --cpus=4 --memory=8192

# Enable required addons
minikube addons enable ingress
minikube addons enable dashboard
minikube addons enable metrics-server

# Verify cluster is running
kubectl cluster-info
kubectl get nodes
```

**Expected Output**:
```
✓ Kubernetes control plane is running
✓ Node status: Ready
```

---

## Step 2: Build Docker Images

### Frontend Image

```bash
# Build frontend image
docker build -f docker/frontend.Dockerfile -t todo-frontend:latest ./frontend

# Verify image size (should be < 200MB)
docker images | grep todo-frontend
```

### Backend Image

```bash
# Build backend image
docker build -f docker/backend.Dockerfile -t todo-backend:latest ./backend

# Verify image size (should be < 150MB)
docker images | grep todo-backend
```

### Verify Images

```bash
# Check for embedded secrets (should return nothing)
docker history todo-frontend:latest --no-trunc | grep -i "secret\|key\|password"
docker history todo-backend:latest --no-trunc | grep -i "secret\|key\|password"

# Verify non-root user
docker inspect todo-frontend:latest | grep -i user
docker inspect todo-backend:latest | grep -i user
```

---

## Step 3: Load Images into Minikube

```bash
# Load frontend image
minikube image load todo-frontend:latest

# Load backend image
minikube image load todo-backend:latest

# Verify images are loaded
minikube image ls | grep todo-
```

**Expected Output**:
```
docker.io/library/todo-frontend:latest
docker.io/library/todo-backend:latest
```

---

## Step 4: Create Kubernetes Secrets

### Using the Script (Recommended)

```bash
cd k8s/secrets
chmod +x create-secrets.sh
./create-secrets.sh
```

You'll be prompted for:
- `COHERE_API_KEY` - Your Cohere API key
- `BETTER_AUTH_SECRET` - Your Better Auth secret
- `DATABASE_URL` - Your Neon PostgreSQL connection string

### Manual Creation

```bash
kubectl create secret generic todo-backend-secrets \
  --from-literal=COHERE_API_KEY=your_cohere_api_key \
  --from-literal=BETTER_AUTH_SECRET=your_auth_secret \
  --from-literal=DATABASE_URL=postgresql://user:pass@host:5432/db
```

### Verify Secret

```bash
kubectl get secret todo-backend-secrets
kubectl describe secret todo-backend-secrets
```

---

## Step 5: Deploy Backend with Helm

```bash
# Install backend Helm chart
helm install todo-backend ./charts/backend

# Wait for pods to be ready
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=todo-backend --timeout=120s

# Verify deployment
kubectl get pods -l app.kubernetes.io/name=todo-backend
kubectl get svc todo-backend
```

**Expected Output**:
```
NAME                            READY   STATUS    RESTARTS   AGE
todo-backend-xxxxxxxxxx-xxxxx   1/1     Running   0          30s
todo-backend-xxxxxxxxxx-xxxxx   1/1     Running   0          30s
```

### Test Backend Health

```bash
# Port forward to test
kubectl port-forward svc/todo-backend 8000:8000 &

# Test health endpoint
curl http://localhost:8000/health

# Test readiness endpoint
curl http://localhost:8000/ready

# Stop port forward
kill %1
```

---

## Step 6: Deploy Frontend with Helm

```bash
# Install frontend Helm chart
helm install todo-frontend ./charts/frontend

# Wait for pods to be ready
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=todo-frontend --timeout=120s

# Verify deployment
kubectl get pods -l app.kubernetes.io/name=todo-frontend
kubectl get svc todo-frontend
```

**Expected Output**:
```
NAME                             READY   STATUS    RESTARTS   AGE
todo-frontend-xxxxxxxxxx-xxxxx   1/1     Running   0          30s
todo-frontend-xxxxxxxxxx-xxxxx   1/1     Running   0          30s
```

### Test Frontend Health

```bash
# Port forward to test
kubectl port-forward svc/todo-frontend 3000:3000 &

# Test health endpoint
curl http://localhost:3000/api/health

# Test readiness endpoint
curl http://localhost:3000/api/ready

# Stop port forward
kill %1
```

---

## Step 7: Verify Deployment

### Check All Resources

```bash
# View all pods
kubectl get pods

# View all services
kubectl get svc

# View all deployments
kubectl get deployments

# Check pod logs
kubectl logs -l app.kubernetes.io/name=todo-backend --tail=50
kubectl logs -l app.kubernetes.io/name=todo-frontend --tail=50
```

### Verify Health Checks

```bash
# Check liveness probes
kubectl describe pod -l app.kubernetes.io/name=todo-backend | grep -A 5 "Liveness"
kubectl describe pod -l app.kubernetes.io/name=todo-frontend | grep -A 5 "Liveness"

# Check readiness probes
kubectl describe pod -l app.kubernetes.io/name=todo-backend | grep -A 5 "Readiness"
kubectl describe pod -l app.kubernetes.io/name=todo-frontend | grep -A 5 "Readiness"
```

### Verify Resource Usage

```bash
# Check resource usage
kubectl top pods

# Verify within limits
# Frontend: CPU < 500m, Memory < 512Mi
# Backend: CPU < 1000m, Memory < 1Gi
```

### Test Service Discovery

```bash
# Exec into frontend pod
FRONTEND_POD=$(kubectl get pod -l app.kubernetes.io/name=todo-frontend -o jsonpath='{.items[0].metadata.name}')

# Test backend connectivity from frontend
kubectl exec $FRONTEND_POD -- curl -s http://todo-backend:8000/health
```

**Expected Output**: `{"status":"healthy",...}`

---

## Step 8: Access Application

### Option A: Port Forwarding (Quick Test)

```bash
# Forward frontend port
kubectl port-forward svc/todo-frontend 3000:3000
```

Access: http://localhost:3000

### Option B: Ingress (Production-like)

```bash
# Enable ingress in values
helm upgrade todo-frontend ./charts/frontend --set ingress.enabled=true
helm upgrade todo-backend ./charts/backend --set ingress.enabled=true

# Get Minikube IP
minikube ip

# Add to /etc/hosts (or C:\Windows\System32\drivers\etc\hosts on Windows)
<minikube-ip> todo.local
<minikube-ip> api.todo.local

# Start Minikube tunnel (requires sudo/admin)
minikube tunnel
```

Access: http://todo.local

---

## Step 9: Test End-to-End Functionality

### Test Chatbot Features

1. **Open frontend**: http://localhost:3000 (or http://todo.local)
2. **Login** with your credentials
3. **Test natural language commands**:
   - "Add task: Buy groceries"
   - "Show my tasks"
   - "Mark task 1 as done"
   - "Update task 2 to 'Buy organic groceries'"
   - "Delete task 3"
   - "Who am I?"

### Verify All Features Work

- [ ] User authentication
- [ ] Add task via natural language
- [ ] List tasks
- [ ] Complete task
- [ ] Update task
- [ ] Delete task
- [ ] "Who am I?" query returns user email
- [ ] Conversation history persists

---

## Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl get pods

# Describe pod for details
kubectl describe pod <pod-name>

# Check logs
kubectl logs <pod-name>

# Common issues:
# - Image not loaded: minikube image load <image-name>
# - Secret missing: kubectl get secret todo-backend-secrets
# - Resource limits: kubectl top pods
```

### Image Pull Errors

```bash
# Verify image is in Minikube
minikube image ls | grep todo-

# Reload if needed
minikube image load todo-frontend:latest
minikube image load todo-backend:latest

# Ensure imagePullPolicy is IfNotPresent
helm upgrade todo-frontend ./charts/frontend --set image.pullPolicy=IfNotPresent
```

### Backend Cannot Connect to Database

```bash
# Check secret
kubectl get secret todo-backend-secrets -o yaml

# Verify DATABASE_URL is correct
kubectl get secret todo-backend-secrets -o jsonpath='{.data.DATABASE_URL}' | base64 --decode

# Check backend logs
kubectl logs -l app.kubernetes.io/name=todo-backend
```

### Frontend Cannot Connect to Backend

```bash
# Verify backend service exists
kubectl get svc todo-backend

# Test from frontend pod
FRONTEND_POD=$(kubectl get pod -l app.kubernetes.io/name=todo-frontend -o jsonpath='{.items[0].metadata.name}')
kubectl exec $FRONTEND_POD -- curl http://todo-backend:8000/health

# Check NEXT_PUBLIC_API_URL
kubectl describe pod -l app.kubernetes.io/name=todo-frontend | grep NEXT_PUBLIC_API_URL
```

### Minikube Issues

```bash
# Check Minikube status
minikube status

# Restart if needed
minikube stop
minikube start --driver=docker --cpus=4 --memory=8192

# Check logs
minikube logs

# Delete and recreate (last resort)
minikube delete
minikube start --driver=docker --cpus=4 --memory=8192
```

---

## Cleanup

### Remove Deployments

```bash
# Uninstall Helm releases
helm uninstall todo-frontend
helm uninstall todo-backend

# Delete secrets
kubectl delete secret todo-backend-secrets

# Verify cleanup
kubectl get all
```

### Stop Minikube

```bash
# Stop cluster (preserves state)
minikube stop

# Delete cluster (removes all data)
minikube delete
```

---

## Validation Checklist

Use this checklist to verify successful deployment:

- [ ] Minikube cluster running with 4 CPUs, 8GB RAM
- [ ] Docker images built (frontend < 200MB, backend < 150MB)
- [ ] Images loaded into Minikube
- [ ] Kubernetes secrets created
- [ ] Backend Helm chart installed
- [ ] Frontend Helm chart installed
- [ ] All pods in Running state
- [ ] Health checks passing (liveness + readiness)
- [ ] Services accessible
- [ ] Frontend-backend communication working
- [ ] All Phase III chatbot features functional
- [ ] Resource usage within limits
- [ ] No secrets in version control
- [ ] Deployment completes in < 15 minutes

---

## Next Steps

After successful deployment:

1. **Test resilience**: Kill a pod and verify automatic recovery
2. **Monitor resources**: Use `kubectl top pods` and Minikube dashboard
3. **Document AI DevOps operations**: Use kubectl-ai or kagent for 3+ operations
4. **Create demo assets**: Screenshots, logs, demo script
5. **Prepare for judges**: Complete validation checklist

---

## References

- [Minikube Setup Guide](./minikube.md)
- [Docker Strategy](./docker.md)
- [Helm Chart Documentation](../../charts/README.md)
- [Secrets Management](../../k8s/secrets/README.md)
