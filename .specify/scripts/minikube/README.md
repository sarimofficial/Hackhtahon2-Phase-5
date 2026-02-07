# Minikube Deployment Scripts

Automation scripts for deploying the Todo application to Minikube for local Kubernetes development and testing.

## Overview

This directory contains scripts for:
- **Setup**: Initialize Minikube cluster with Dapr
- **Deployment**: Deploy all services via Helm
- **Access**: Port forwarding for local service access
- **Upgrade**: Update services with new code
- **Cleanup**: Remove all deployed resources

## Prerequisites

Before running these scripts, ensure you have installed:
- **Docker Desktop** (Windows/macOS) or **Docker Engine** (Linux)
- **kubectl** - Kubernetes CLI
- **Helm v4.1.0+** - Kubernetes package manager
- **Dapr CLI** - Dapr command-line tool
- **Minikube v1.32+** - Local Kubernetes cluster

### Installation Commands

**macOS (Homebrew)**:
```bash
brew install docker kubectl helm minikube
curl -fsSL https://raw.githubusercontent.com/dapr/cli/master/install/install.sh | bash
```

**Windows (Chocolatey)**:
```powershell
choco install docker-desktop kubectl kubernetes-helm minikube
powershell -Command "iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 | iex"
```

**Linux**:
```bash
# Install Docker, kubectl, helm, minikube via package manager
curl -fsSL https://raw.githubusercontent.com/dapr/cli/master/install/install.sh | bash
```

## Quick Start

### 1. Setup Minikube and Monitoring Infrastructure

#### Option A: Full Setup (Minikube + Monitoring)

**Windows**:
```powershell
.\setup-minikube.ps1
.\deploy-monitoring.ps1
```

**Linux/macOS**:
```bash
chmod +x *.sh
./setup-minikube.sh
./deploy-monitoring.sh
```

This will:
- Start Minikube cluster (4 CPUs, 8GB RAM)
- Enable ingress addon
- Install Dapr control plane
- Create `todo` namespace
- Deploy Prometheus, Grafana, Loki, AlertManager
- Configure alert rules
- Verify monitoring infrastructure

**Time**: ~10-15 minutes

#### Option B: Minikube Only (Deploy Monitoring Later)

### 1a. Setup Minikube

**Windows**:
```powershell
.\setup-minikube.ps1
```

**Linux/macOS**:
```bash
chmod +x *.sh
./setup-minikube.sh
```

This will:
- Start Minikube cluster (4 CPUs, 8GB RAM)
- Enable ingress addon
- Install Dapr control plane
- Create `todo` namespace
- Verify setup

**Time**: ~5 minutes

### 2. Deploy Services

**Windows**:
```powershell
.\deploy-all.ps1
```

**Linux/macOS**:
```bash
./deploy-all.sh
```

This will:
- Deploy Dapr components
- Deploy all 4 services via Helm
- Wait for pods to be ready
- Verify deployment

**Time**: ~3-5 minutes

### 3. Access Services

**Windows**:
```powershell
.\port-forward.ps1
```

**Linux/macOS**:
```bash
./port-forward.sh
```

This will:
- Forward backend to localhost:8000
- Forward frontend to localhost:3000
- Test connections

**Access**:
- Backend API: http://localhost:8000
- Backend Docs: http://localhost:8000/docs
- Frontend UI: http://localhost:3000

## Scripts Reference

### deploy-monitoring.sh / deploy-monitoring.ps1

**Purpose**: Deploy monitoring infrastructure (Prometheus, Grafana, Loki, AlertManager)

**Usage**:
```bash
./deploy-monitoring.sh    # Linux/macOS
.\deploy-monitoring.ps1   # Windows
```

**What it does**:
1. Checks prerequisites (kubectl, helm, Kubernetes cluster)
2. Creates monitoring namespace
3. Adds Helm repositories (prometheus-community, grafana)
4. Deploys Prometheus with 30-day retention and persistent storage
5. Deploys Grafana with Prometheus and Loki data sources
6. Deploys Loki for log aggregation
7. Configures alert rules from k8s/monitoring/alerts/
8. Waits for all pods to be ready
9. Displays access instructions

**Time**: ~5-10 minutes

**Requirements**:
- Minikube cluster running
- Helm v4.1.0+
- At least 4GB RAM available for monitoring stack

**Access URLs** (after port-forwarding):
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)
- AlertManager: http://localhost:9093

### verify-monitoring.sh / verify-monitoring.ps1

**Purpose**: Verify monitoring infrastructure deployment and health

**Usage**:
```bash
./verify-monitoring.sh    # Linux/macOS
.\verify-monitoring.ps1   # Windows
```

**What it does**:
1. Checks monitoring namespace exists
2. Verifies Prometheus pods are running
3. Verifies Grafana pod is running
4. Verifies Loki pod is running
5. Checks Prometheus and Grafana services are accessible
6. Checks if todo namespace and services are deployed
7. Verifies pods have Prometheus scrape annotations
8. Checks alert rules ConfigMap exists
9. Verifies persistent volumes are bound
10. Displays test summary and next steps

**Time**: ~30 seconds

**Exit Codes**:
- 0: All tests passed
- 1: Some tests failed

### setup-minikube.sh / setup-minikube.ps1

**Purpose**: Initialize Minikube cluster with Dapr

**Usage**:
```bash
./setup-minikube.sh    # Linux/macOS
.\setup-minikube.ps1   # Windows
```

**What it does**:
1. Checks prerequisites (Docker, kubectl, Helm, Dapr, Minikube)
2. Starts Minikube with 4 CPUs and 8GB RAM
3. Enables ingress addon
4. Installs Dapr control plane (`dapr init -k`)
5. Creates `todo` namespace
6. Verifies setup

**Time**: ~5 minutes

**Requirements**:
- Docker running
- At least 4GB RAM available
- At least 2 CPU cores available

### deploy-all.sh / deploy-all.ps1

**Purpose**: Deploy all services to Minikube via Helm

**Usage**:
```bash
./deploy-all.sh    # Linux/macOS
.\deploy-all.ps1   # Windows
```

**What it does**:
1. Checks if `todo` namespace exists
2. Deploys Dapr components (if directory exists)
3. Deploys backend via Helm
4. Deploys frontend via Helm
5. Deploys notification-service via Helm
6. Deploys recurring-service via Helm
7. Waits for all pods to be ready
8. Verifies deployment

**Time**: ~3-5 minutes

**Requirements**:
- Minikube cluster running
- Helm charts exist in `k8s/charts/`
- Docker images available locally

**Note**: Uses `image.pullPolicy=Never` to use local images

### port-forward.sh / port-forward.ps1

**Purpose**: Set up port forwarding for local service access

**Usage**:
```bash
./port-forward.sh    # Linux/macOS
.\port-forward.ps1   # Windows
```

**What it does**:
1. Stops any existing port forwards
2. Forwards backend service to localhost:8000
3. Forwards frontend service to localhost:3000
4. Tests backend health endpoint
5. Displays access URLs

**Access URLs**:
- Backend: http://localhost:8000
- Frontend: http://localhost:3000

**Stop port forwarding**:
```bash
# Linux/macOS
pkill -f 'kubectl port-forward'

# Windows
Get-Process kubectl | Where-Object {$_.CommandLine -like '*port-forward*'} | Stop-Process
```

### upgrade-service.sh / upgrade-service.ps1

**Purpose**: Upgrade a service with new code

**Usage**:
```bash
# Linux/macOS
./upgrade-service.sh <service-name> [image-tag]

# Windows
.\upgrade-service.ps1 -Service <service-name> [-ImageTag <tag>]
```

**Examples**:
```bash
# Upgrade backend with latest tag
./upgrade-service.sh backend

# Upgrade backend with specific version
./upgrade-service.sh backend v1.2.3

# Upgrade frontend
./upgrade-service.sh frontend
```

**What it does**:
1. Builds Docker image from service directory
2. Loads image into Minikube
3. Upgrades Helm release with new image tag
4. Watches rollout status
5. Verifies new pods are running

**Time**: ~2-3 minutes

**Requirements**:
- Service directory exists (./backend, ./services/backend, etc.)
- Dockerfile exists in service directory
- Service is already deployed

**Rollback if needed**:
```bash
helm rollback <service-name> -n todo
```

### cleanup.sh / cleanup.ps1

**Purpose**: Remove all deployed resources

**Usage**:
```bash
./cleanup.sh    # Linux/macOS
.\cleanup.ps1   # Windows
```

**What it does**:
1. Asks for confirmation
2. Stops all port forwards
3. Deletes all Helm releases
4. Deletes `todo` namespace
5. Displays next steps

**Time**: ~1-2 minutes

**Note**: This does NOT delete the Minikube cluster

**To stop Minikube**:
```bash
minikube stop
```

**To delete Minikube cluster**:
```bash
minikube delete
```

## Common Workflows

### Initial Setup

```bash
# 1. Setup Minikube
./setup-minikube.sh

# 2. Deploy services
./deploy-all.sh

# 3. Access services
./port-forward.sh
```

### Development Iteration

```bash
# 1. Make code changes in backend/

# 2. Upgrade backend
./upgrade-service.sh backend

# 3. Test changes at localhost:8000
curl http://localhost:8000/health
```

### Complete Teardown

```bash
# 1. Cleanup deployments
./cleanup.sh

# 2. Stop Minikube
minikube stop

# 3. (Optional) Delete cluster
minikube delete
```

## Troubleshooting

### Minikube won't start

**Issue**: `minikube start` fails

**Solutions**:
```bash
# Check Docker is running
docker ps

# Delete and recreate cluster
minikube delete
minikube start --cpus=4 --memory=8192

# Check system resources
# Ensure at least 4GB RAM and 2 CPUs available
```

### Pods not starting

**Issue**: Pods stuck in `Pending` or `ImagePullBackOff`

**Diagnosis**:
```bash
kubectl get pods -n todo
kubectl describe pod <pod-name> -n todo
```

**Solutions**:
```bash
# For ImagePullBackOff: Load images to Minikube
docker build -t backend:latest ./backend
minikube image load backend:latest

# For Pending: Check resources
kubectl top nodes
minikube start --cpus=4 --memory=8192
```

### Dapr sidecar not injecting

**Issue**: Pods show 1/1 containers instead of 2/2

**Diagnosis**:
```bash
kubectl get pods -n todo
kubectl describe pod <pod-name> -n todo | grep dapr
```

**Solutions**:
```bash
# Verify Dapr is installed
kubectl get pods -n dapr-system

# Reinstall Dapr if needed
dapr uninstall -k
dapr init -k
```

### Port forwarding not working

**Issue**: Cannot access localhost:8000 or localhost:3000

**Diagnosis**:
```bash
# Check if port forwards are running
ps aux | grep "kubectl port-forward"  # Linux/macOS
Get-Process kubectl                    # Windows

# Check if services exist
kubectl get svc -n todo
```

**Solutions**:
```bash
# Restart port forwarding
pkill -f 'kubectl port-forward'  # Linux/macOS
./port-forward.sh

# Or manually
kubectl port-forward svc/backend 8000:8000 -n todo &
kubectl port-forward svc/frontend 3000:3000 -n todo &
```

### Helm upgrade fails

**Issue**: `helm upgrade` command fails

**Diagnosis**:
```bash
helm list -n todo
kubectl get pods -n todo
kubectl logs <pod-name> -n todo
```

**Solutions**:
```bash
# Check Helm release status
helm status <service-name> -n todo

# Rollback to previous version
helm rollback <service-name> -n todo

# Force upgrade
helm upgrade <service-name> ./k8s/charts/<service-name> -n todo --force
```

## Resource Requirements

### Minimum

- **CPUs**: 2 cores
- **Memory**: 4GB RAM
- **Disk**: 20GB free space

### Recommended

- **CPUs**: 4 cores
- **Memory**: 8GB RAM
- **Disk**: 40GB free space

### Adjust Minikube Resources

```bash
# Stop Minikube
minikube stop

# Start with more resources
minikube start --cpus=6 --memory=12288

# Or delete and recreate
minikube delete
minikube start --cpus=6 --memory=12288
```

## Platform-Specific Notes

### Windows

- Use PowerShell (not Command Prompt)
- Run as Administrator if needed
- Docker Desktop must be running
- WSL2 backend recommended for Docker Desktop

### macOS

- Use Terminal or iTerm2
- Docker Desktop must be running
- May need to allow Minikube in Security & Privacy settings

### Linux

- Docker must be running and user must be in `docker` group
- May need to run with `sudo` for some commands
- Ensure virtualization is enabled in BIOS

## Best Practices

1. **Always run setup-minikube.sh first** before deploying services
2. **Use port forwarding** for local development (simpler than ingress)
3. **Build images locally** before upgrading services
4. **Test changes** with curl or browser before committing
5. **Clean up regularly** to free resources
6. **Monitor resources** with `kubectl top nodes` and `kubectl top pods`
7. **Check logs** with `kubectl logs` when debugging
8. **Use Helm rollback** if upgrades fail

## Additional Commands

### View Minikube Dashboard

```bash
minikube dashboard
```

### View Dapr Dashboard

```bash
dapr dashboard -k
```

### Check Resource Usage

```bash
kubectl top nodes
kubectl top pods -n todo
```

### View Logs

```bash
# Application logs
kubectl logs <pod-name> -c <container-name> -n todo

# Dapr sidecar logs
kubectl logs <pod-name> -c daprd -n todo

# Stream logs
kubectl logs -f <pod-name> -c <container-name> -n todo
```

### Execute Commands in Pod

```bash
kubectl exec -it <pod-name> -c <container-name> -n todo -- /bin/sh
```

### View Helm History

```bash
helm history <service-name> -n todo
```

## Support

For issues and questions:
- Check troubleshooting section above
- Review Helm chart documentation in `k8s/charts/*/README.md`
- Check Minikube documentation: https://minikube.sigs.k8s.io/
- Check Dapr documentation: https://docs.dapr.io/
