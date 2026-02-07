# Helm Charts Troubleshooting Guide

This guide covers common issues when deploying the Todo application Helm charts to Kubernetes.

## Table of Contents

1. [Pod Issues](#pod-issues)
2. [Dapr Issues](#dapr-issues)
3. [Autoscaling Issues](#autoscaling-issues)
4. [Ingress Issues](#ingress-issues)
5. [Secret Issues](#secret-issues)
6. [Health Check Issues](#health-check-issues)
7. [Resource Issues](#resource-issues)

---

## Pod Issues

### ImagePullBackOff

**Symptoms:**
- Pods stuck in `ImagePullBackOff` or `ErrImagePull` state
- Error: "Failed to pull image"

**Diagnosis:**
```bash
kubectl describe pod <pod-name> -n todo
kubectl get events -n todo --sort-by='.lastTimestamp'
```

**Common Causes & Solutions:**

1. **Image doesn't exist**
   - Verify image exists: `docker pull <image-repository>:<tag>`
   - Check image tag in values.yaml
   - Solution: Build and push image, or update tag

2. **Registry authentication required**
   - Private registry needs credentials
   - Solution: Create imagePullSecret
   ```bash
   kubectl create secret docker-registry regcred \
     --docker-server=registry.digitalocean.com \
     --docker-username=<username> \
     --docker-password=<password> \
     -n todo

   # Update values.yaml
   imagePullSecrets:
     - name: regcred
   ```

3. **Wrong registry URL**
   - Check image.repository in values.yaml
   - Solution: Update to correct registry URL

### CrashLoopBackOff

**Symptoms:**
- Pods repeatedly crashing and restarting
- Status shows `CrashLoopBackOff`

**Diagnosis:**
```bash
kubectl logs <pod-name> -c <container-name> -n todo
kubectl logs <pod-name> -c <container-name> -n todo --previous
kubectl describe pod <pod-name> -n todo
```

**Common Causes & Solutions:**

1. **Application error on startup**
   - Check logs for error messages
   - Common: Database connection failed, missing environment variables
   - Solution: Fix application code or configuration

2. **Missing secrets**
   - Error: "Secret not found" or "Environment variable not set"
   - Solution: Create required secrets (see chart README)

3. **Health check failing immediately**
   - Startup probe failing before app is ready
   - Solution: Increase `startupProbe.failureThreshold` or `initialDelaySeconds`

### Pods Pending

**Symptoms:**
- Pods stuck in `Pending` state
- Not scheduled to any node

**Diagnosis:**
```bash
kubectl describe pod <pod-name> -n todo
kubectl get nodes
kubectl describe node <node-name>
```

**Common Causes & Solutions:**

1. **Insufficient resources**
   - Error: "Insufficient cpu" or "Insufficient memory"
   - Solution: Reduce resource requests or add more nodes
   ```yaml
   resources:
     requests:
       cpu: 50m      # Reduce from 100m
       memory: 64Mi  # Reduce from 128Mi
   ```

2. **No nodes available**
   - Cluster has no nodes or all nodes are full
   - Solution: Add nodes to cluster or scale down other workloads

3. **Node selector mismatch**
   - Pod requires specific node labels that don't exist
   - Solution: Remove nodeSelector or add matching labels to nodes

---

## Dapr Issues

### Dapr Sidecar Not Injecting

**Symptoms:**
- Pods only have 1/1 containers (should be 2/2 with Dapr)
- No `daprd` container in pod

**Diagnosis:**
```bash
kubectl get pods -n todo
kubectl describe pod <pod-name> -n todo | grep daprd
kubectl get pods -n dapr-system
```

**Common Causes & Solutions:**

1. **Dapr control plane not installed**
   - Check if Dapr is running: `kubectl get pods -n dapr-system`
   - Solution: Install Dapr
   ```bash
   dapr init -k
   ```

2. **Missing Dapr annotations**
   - Check deployment annotations
   ```bash
   kubectl get deployment <deployment-name> -n todo -o yaml | grep dapr.io
   ```
   - Solution: Verify `dapr.enabled: true` in values.yaml

3. **Wrong namespace**
   - Dapr only injects in namespaces with proper configuration
   - Solution: Ensure namespace exists and Dapr is configured

### Dapr Sidecar Crashing

**Symptoms:**
- Pod shows 1/2 ready (app running, daprd crashing)
- Dapr sidecar in CrashLoopBackOff

**Diagnosis:**
```bash
kubectl logs <pod-name> -c daprd -n todo
kubectl describe pod <pod-name> -n todo
```

**Common Causes & Solutions:**

1. **Dapr component not found**
   - Error: "component not found: kafka-pubsub"
   - Solution: Deploy Dapr components
   ```bash
   kubectl apply -f k8s/dapr-components/
   ```

2. **Invalid Dapr configuration**
   - Check dapr.io/config annotation
   - Solution: Verify Dapr configuration exists

3. **Port conflict**
   - dapr.io/app-port doesn't match application port
   - Solution: Update values.yaml to match service.port

---

## Autoscaling Issues

### HPA Not Scaling

**Symptoms:**
- HPA shows "unknown" for current metrics
- Pods not scaling despite high CPU usage

**Diagnosis:**
```bash
kubectl get hpa -n todo
kubectl describe hpa <hpa-name> -n todo
kubectl top pods -n todo
```

**Common Causes & Solutions:**

1. **Metrics server not installed**
   - Error: "unable to get metrics"
   - Check: `kubectl get deployment metrics-server -n kube-system`
   - Solution: Install metrics server
   ```bash
   kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
   ```

2. **Resource requests not set**
   - HPA requires resource requests to calculate percentage
   - Solution: Ensure resources.requests are set in values.yaml

3. **Target metric not reached**
   - CPU usage below threshold (70%)
   - Solution: Generate load or adjust targetCPUUtilizationPercentage

### HPA Scaling Too Aggressively

**Symptoms:**
- Pods scaling up and down rapidly
- Unstable replica count

**Solutions:**

1. **Adjust scaling behavior**
   ```yaml
   autoscaling:
     targetCPUUtilizationPercentage: 80  # Increase threshold
     minReplicas: 3  # Increase minimum
   ```

2. **Add stabilization window** (requires HPA v2)
   - Prevents rapid scale-down
   - Configure in HPA spec

---

## Ingress Issues

### Ingress Not Routing Traffic

**Symptoms:**
- 404 errors when accessing domain
- Ingress exists but traffic not reaching services

**Diagnosis:**
```bash
kubectl get ingress -n todo
kubectl describe ingress todo-ingress -n todo
kubectl get svc -n todo
kubectl get endpoints -n todo
```

**Common Causes & Solutions:**

1. **Ingress controller not installed**
   - Check: `kubectl get pods -n ingress-nginx`
   - Solution: Install NGINX ingress controller
   ```bash
   helm install ingress-nginx ingress-nginx/ingress-nginx -n ingress-nginx --create-namespace
   ```

2. **Wrong service name or port**
   - Ingress backend references non-existent service
   - Solution: Verify service names match in ingress values.yaml
   ```yaml
   backend:
     service:
       name: backend  # Must match service name
       port: 8000     # Must match service port
   ```

3. **DNS not configured**
   - Domain doesn't point to ingress controller
   - Solution: Configure DNS A record to point to ingress controller IP
   ```bash
   kubectl get svc -n ingress-nginx
   ```

### TLS Certificate Not Provisioning

**Symptoms:**
- HTTPS not working
- Certificate shows as invalid or self-signed

**Diagnosis:**
```bash
kubectl get certificate -n todo
kubectl describe certificate todo-tls -n todo
kubectl get certificaterequest -n todo
kubectl logs -n cert-manager -l app=cert-manager
```

**Common Causes & Solutions:**

1. **cert-manager not installed**
   - Check: `kubectl get pods -n cert-manager`
   - Solution: Install cert-manager
   ```bash
   kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml
   ```

2. **ClusterIssuer not created**
   - Certificate can't be issued without issuer
   - Solution: Create ClusterIssuer
   ```yaml
   apiVersion: cert-manager.io/v1
   kind: ClusterIssuer
   metadata:
     name: letsencrypt-prod
   spec:
     acme:
       server: https://acme-v02.api.letsencrypt.org/directory
       email: admin@example.com
       privateKeySecretRef:
         name: letsencrypt-prod
       solvers:
       - http01:
           ingress:
             class: nginx
   ```

3. **DNS challenge failing**
   - Let's Encrypt can't verify domain ownership
   - Solution: Ensure domain is publicly accessible and DNS is correct

---

## Secret Issues

### Secret Not Found

**Symptoms:**
- Pods in CrashLoopBackOff
- Error: "Secret 'backend-secrets' not found"

**Diagnosis:**
```bash
kubectl get secrets -n todo
kubectl describe pod <pod-name> -n todo
```

**Solution:**

Create the required secret before deploying chart:

```bash
kubectl create secret generic backend-secrets \
  --from-literal=DATABASE_URL="postgresql+asyncpg://..." \
  --from-literal=COHERE_API_KEY="..." \
  --from-literal=BETTER_AUTH_SECRET="..." \
  --from-literal=BETTER_AUTH_URL="..." \
  -n todo
```

### Secret Key Not Found

**Symptoms:**
- Error: "key 'DATABASE_URL' not found in secret 'backend-secrets'"

**Diagnosis:**
```bash
kubectl get secret backend-secrets -n todo -o yaml
```

**Solution:**

Update secret with missing key:
```bash
kubectl delete secret backend-secrets -n todo
kubectl create secret generic backend-secrets \
  --from-literal=DATABASE_URL="..." \
  --from-literal=MISSING_KEY="..." \
  -n todo
```

---

## Health Check Issues

### Liveness Probe Failing

**Symptoms:**
- Pods restarting frequently
- Error: "Liveness probe failed"

**Diagnosis:**
```bash
kubectl describe pod <pod-name> -n todo
kubectl logs <pod-name> -c <container-name> -n todo
kubectl exec <pod-name> -c <container-name> -n todo -- curl http://localhost:8000/health
```

**Solutions:**

1. **Health endpoint not responding**
   - Application not listening on correct port
   - Solution: Verify service.port matches application port

2. **Probe timing too aggressive**
   - Application needs more time to respond
   - Solution: Increase timeouts
   ```yaml
   healthCheck:
     initialDelaySeconds: 30  # Increase from 10
     timeoutSeconds: 10       # Increase from 5
     failureThreshold: 5      # Increase from 3
   ```

### Readiness Probe Failing

**Symptoms:**
- Pods running but not receiving traffic
- Service endpoints empty

**Diagnosis:**
```bash
kubectl get endpoints <service-name> -n todo
kubectl describe pod <pod-name> -n todo
```

**Solutions:**

1. **Application not ready**
   - Database connection not established
   - Solution: Fix application startup or increase initialDelaySeconds

2. **Wrong health check path**
   - Path doesn't exist or returns error
   - Solution: Update healthCheck.path in values.yaml

---

## Resource Issues

### Out of Memory (OOMKilled)

**Symptoms:**
- Pods restarting with reason "OOMKilled"
- Application crashes under load

**Diagnosis:**
```bash
kubectl describe pod <pod-name> -n todo
kubectl top pod <pod-name> -n todo
```

**Solutions:**

1. **Increase memory limits**
   ```yaml
   resources:
     limits:
       memory: 1Gi  # Increase from 512Mi
     requests:
       memory: 512Mi  # Increase from 128Mi
   ```

2. **Fix memory leak**
   - Profile application to find memory leak
   - Solution: Fix application code

### CPU Throttling

**Symptoms:**
- Application slow or unresponsive
- High CPU usage but not scaling

**Diagnosis:**
```bash
kubectl top pod <pod-name> -n todo
```

**Solutions:**

1. **Increase CPU limits**
   ```yaml
   resources:
     limits:
       cpu: 1000m  # Increase from 500m
     requests:
       cpu: 200m   # Increase from 100m
   ```

2. **Optimize application**
   - Profile application to find CPU bottlenecks
   - Solution: Optimize hot code paths

---

## General Debugging Commands

```bash
# Check all resources in namespace
kubectl get all -n todo

# Check events (sorted by time)
kubectl get events -n todo --sort-by='.lastTimestamp'

# Check pod logs
kubectl logs <pod-name> -c <container-name> -n todo

# Check previous pod logs (after crash)
kubectl logs <pod-name> -c <container-name> -n todo --previous

# Execute command in pod
kubectl exec -it <pod-name> -c <container-name> -n todo -- /bin/sh

# Port forward to pod
kubectl port-forward <pod-name> 8000:8000 -n todo

# Check resource usage
kubectl top pods -n todo
kubectl top nodes

# Describe resource for detailed info
kubectl describe pod <pod-name> -n todo
kubectl describe deployment <deployment-name> -n todo
kubectl describe hpa <hpa-name> -n todo
```

---

## Getting Help

If you're still experiencing issues:

1. Check the chart README.md for service-specific troubleshooting
2. Review Kubernetes events: `kubectl get events -n todo`
3. Check application logs: `kubectl logs <pod-name> -n todo`
4. Verify all prerequisites are met (Dapr, ingress controller, metrics server)
5. Open an issue on GitHub with:
   - Chart version
   - Kubernetes version
   - Error messages
   - Output of `kubectl describe pod <pod-name> -n todo`
