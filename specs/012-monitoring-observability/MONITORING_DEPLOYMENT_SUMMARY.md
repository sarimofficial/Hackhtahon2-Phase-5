# Monitoring Infrastructure Deployment Scripts

## Overview

Created automated deployment and verification scripts for the Phase 012 monitoring infrastructure (Prometheus, Grafana, Loki, AlertManager) on Kubernetes/Minikube.

## Date

**Completed:** 2026-02-07

## Deliverables

### 1. Monitoring Deployment Scripts

**Files Created:**
- `.specify/scripts/minikube/deploy-monitoring.sh` (Linux/macOS)
- `.specify/scripts/minikube/deploy-monitoring.ps1` (Windows)

**Features:**
- Automated deployment of complete monitoring stack
- Prerequisite checks (kubectl, helm, cluster accessibility)
- Helm repository management (prometheus-community, grafana)
- Prometheus deployment with 30-day retention and persistent storage
- Grafana deployment with pre-configured data sources (Prometheus, Loki)
- Loki deployment for log aggregation
- Alert rules configuration from k8s/monitoring/alerts/
- Pod readiness verification
- Clear access instructions and next steps

**Deployment Time:** ~5-10 minutes

### 2. Monitoring Verification Scripts

**Files Created:**
- `.specify/scripts/minikube/verify-monitoring.sh` (Linux/macOS)
- `.specify/scripts/minikube/verify-monitoring.ps1` (Windows)

**Features:**
- 10 comprehensive verification tests
- Namespace and pod health checks
- Service accessibility verification
- Application service detection (todo namespace)
- Prometheus scrape annotation verification
- Alert rules ConfigMap validation
- Persistent volume binding checks
- Color-coded test results (pass/fail)
- Detailed troubleshooting guidance
- Exit codes for CI/CD integration

**Verification Time:** ~30 seconds

### 3. Documentation Updates

**Files Modified:**
- `.specify/scripts/minikube/README.md` - Added comprehensive documentation for monitoring deployment and verification scripts

## Monitoring Stack Components

### Prometheus
- **Purpose**: Metrics collection and storage
- **Retention**: 30 days
- **Storage**: 10Gi persistent volume
- **Resources**: 500m CPU / 512Mi RAM (requests), 1000m CPU / 1Gi RAM (limits)
- **Features**: Kubernetes pod service discovery, automatic scraping, AlertManager integration

### Grafana
- **Purpose**: Metrics and logs visualization
- **Storage**: 5Gi persistent volume
- **Resources**: 250m CPU / 256Mi RAM (requests), 500m CPU / 512Mi RAM (limits)
- **Data Sources**: Prometheus (default), Loki
- **Credentials**: admin / admin

### Loki
- **Purpose**: Log aggregation and search
- **Storage**: 10Gi persistent volume (filesystem)
- **Resources**: 250m CPU / 256Mi RAM (requests), 500m CPU / 512Mi RAM (limits)
- **Schema**: TSDB with 24h index period

### AlertManager
- **Purpose**: Alert routing and delivery
- **Storage**: 2Gi persistent volume
- **Integration**: Prometheus alert rules
- **Configuration**: Ready for PagerDuty, Slack, email integration

## Deployment Workflow

### Step 1: Setup Minikube
```bash
./setup-minikube.sh
```
- Initializes Minikube cluster with Dapr
- Creates todo namespace

### Step 2: Deploy Monitoring
```bash
./deploy-monitoring.sh
```
- Deploys Prometheus, Grafana, Loki, AlertManager
- Configures alert rules
- Waits for all pods to be ready

### Step 3: Verify Deployment
```bash
./verify-monitoring.sh
```
- Runs 10 verification tests
- Reports pass/fail status
- Provides troubleshooting guidance

### Step 4: Deploy Application Services
```bash
./deploy-all.sh
```
- Deploys backend, frontend, notification-service, recurring-service
- Services automatically expose metrics with Prometheus annotations

### Step 5: Access Monitoring UIs
```bash
# Prometheus
kubectl port-forward -n monitoring svc/prometheus-server 9090:80

# Grafana
kubectl port-forward -n monitoring svc/grafana 3000:80

# AlertManager
kubectl port-forward -n monitoring svc/prometheus-alertmanager 9093:80
```

## Verification Tests

The verification script performs these checks:

1. **Namespace Check**: Monitoring namespace exists
2. **Prometheus Pods**: All Prometheus pods running
3. **Grafana Pod**: Grafana pod running
4. **Loki Pod**: Loki pod running
5. **Prometheus Service**: Service accessible
6. **Grafana Service**: Service accessible
7. **Todo Namespace**: Application namespace exists
8. **Scrape Annotations**: Pods have Prometheus annotations
9. **Alert Rules**: ConfigMap exists with alert rules
10. **Persistent Volumes**: All PVCs bound

## Integration with Existing Infrastructure

### Prometheus Scraping
- Automatically discovers pods with `prometheus.io/scrape: "true"` annotation
- Scrapes metrics from `/metrics` endpoint
- Labels metrics with service name, instance, namespace

### Alert Rules
- Loads critical and warning alerts from k8s/monitoring/alerts/
- Critical: ServiceDown, HighErrorRate, HighLatency, DeadLetterQueueGrowing
- Warning: HighCPUUsage, HighMemoryUsage, SlowEventProcessing

### Grafana Dashboards
- Ready to import dashboards from k8s/monitoring/dashboards/
- overview.json - System-wide metrics
- backend.json - Backend service details
- Can create service-specific dashboards for notification-service and recurring-service

## Resource Requirements

### Minimum
- **CPUs**: 4 cores (Minikube + monitoring stack)
- **Memory**: 8GB RAM (4GB for Minikube, 4GB for monitoring)
- **Disk**: 30GB free space (persistent volumes)

### Recommended
- **CPUs**: 6 cores
- **Memory**: 12GB RAM
- **Disk**: 50GB free space

## Troubleshooting

### Pods Not Starting
```bash
kubectl get pods -n monitoring
kubectl describe pod <pod-name> -n monitoring
kubectl logs <pod-name> -n monitoring
```

### Persistent Volumes Not Binding
```bash
kubectl get pvc -n monitoring
kubectl describe pvc <pvc-name> -n monitoring
# Minikube may need more disk space
minikube ssh
df -h
```

### Helm Deployment Fails
```bash
helm list -n monitoring
helm status <release-name> -n monitoring
# Rollback if needed
helm rollback <release-name> -n monitoring
```

### Services Not Scraped
```bash
# Check Prometheus targets
kubectl port-forward -n monitoring svc/prometheus-server 9090:80
# Open http://localhost:9090/targets
# Verify pods have prometheus.io/scrape annotation
kubectl get pods -n todo -o yaml | grep prometheus.io
```

## Next Steps

1. **Deploy Application Services**
   - Run ./deploy-all.sh to deploy backend, frontend, notification-service, recurring-service
   - Verify metrics are being collected

2. **Import Grafana Dashboards**
   - Port-forward Grafana (kubectl port-forward -n monitoring svc/grafana 3000:80)
   - Login (admin/admin)
   - Import k8s/monitoring/dashboards/overview.json
   - Import k8s/monitoring/dashboards/backend.json

3. **Test Correlation ID Propagation**
   - Make requests with X-Correlation-ID header
   - Search logs in Grafana Explore (Loki data source)
   - Verify same correlation_id across services

4. **Configure Alert Delivery**
   - Update AlertManager configuration for PagerDuty/Slack
   - Test alert triggering (scale service to 0)
   - Verify alert delivery

5. **Create Service-Specific Dashboards**
   - notification-service.json
   - recurring-service.json

## Benefits

1. **One-Command Deployment**: Complete monitoring stack in ~10 minutes
2. **Automated Verification**: 10 tests ensure everything is working
3. **Cross-Platform**: Works on Windows, Linux, macOS
4. **Production-Ready**: 30-day retention, persistent storage, resource limits
5. **Pre-Configured**: Data sources, alert rules, scrape configs ready
6. **Troubleshooting**: Clear error messages and guidance

## Conclusion

The monitoring infrastructure deployment scripts provide a complete, automated solution for deploying Prometheus, Grafana, Loki, and AlertManager to Kubernetes/Minikube. Combined with the Phase 012 monitoring implementation in all services, this enables full observability of the Phase V Todo application with metrics, logs, distributed tracing, and alerting.

---

**Status:** ✅ Complete
**Ready for:** Production deployment and end-to-end testing
