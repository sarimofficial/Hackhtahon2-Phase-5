# Minikube Setup Guide - Phase IV

This guide covers the complete setup of a local Minikube Kubernetes cluster for deploying the Phase III AI Todo Chatbot.

## Prerequisites

### Required Tools

1. **Docker Desktop** (Windows/Mac) or **Docker Engine** (Linux)
   - Version: Latest stable
   - Purpose: Container runtime and Minikube driver
   - Download: https://www.docker.com/products/docker-desktop

2. **Minikube**
   - Version: v1.32+
   - Purpose: Local Kubernetes cluster
   - Download: https://minikube.sigs.k8s.io/docs/start/

3. **kubectl**
   - Version: v1.28+
   - Purpose: Kubernetes command-line tool
   - Download: https://kubernetes.io/docs/tasks/tools/

4. **Helm**
   - Version: v3.13+
   - Purpose: Kubernetes package manager
   - Download: https://helm.sh/docs/intro/install/

### System Requirements

- **CPU**: 4 cores (minimum 2)
- **RAM**: 8GB allocated to Minikube (minimum 4GB)
- **Disk**: 20GB free space
- **OS**: Windows 10/11, macOS 10.14+, or Linux

## Installation Instructions

### Windows - Automated Installation (Recommended)

Use the provided installation scripts for a streamlined setup:

```powershell
# Option 1: Double-click the batch file (Run as Administrator)
# Navigate to: scripts/install-phase4-tools.bat
# Right-click → "Run as administrator"

# Option 2: Run PowerShell script directly
cd f:\phaselll\scripts
.\install-phase4-tools.ps1
```

The automated installer will:
- Install Chocolatey package manager
- Install kubectl, Helm, and Minikube via Chocolatey
- Guide you through Docker Desktop installation
- Configure Minikube to use Docker as the driver
- Optionally start the Minikube cluster

### Windows (Manual PowerShell as Administrator)

```powershell
# Install Chocolatey (if not already installed)
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# Install tools
choco install minikube kubernetes-cli kubernetes-helm -y

# Docker Desktop must be installed manually from:
# https://www.docker.com/products/docker-desktop

# Verify installations
minikube version
kubectl version --client
helm version
docker --version
```

### macOS (Homebrew)

```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install tools
brew install minikube kubectl helm
brew install --cask docker

# Verify installations
minikube version
kubectl version --client
helm version
docker --version
```

### Linux (Ubuntu/Debian)

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
newgrp docker

# Install kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

# Install Minikube
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube

# Install Helm
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Verify installations
minikube version
kubectl version --client
helm version
docker --version
```

## Minikube Cluster Setup

### Docker Desktop Integration

Minikube uses Docker Desktop as its container runtime on Windows. This provides:

- **Seamless integration** - Minikube runs as a container inside Docker Desktop
- **Shared Docker daemon** - Build images once, use in both Docker and Minikube
- **Resource efficiency** - No separate VM required (uses Docker's VM)
- **Easy management** - Start/stop Minikube like any other container

#### Configure Minikube to Use Docker Driver

```powershell
# Set Docker as the default driver (one-time setup)
minikube config set driver docker

# Set recommended resource limits
minikube config set cpus 4
minikube config set memory 8192
```

Or use the configuration script:

```powershell
cd f:\phaselll\scripts
.\configure-minikube-docker.ps1
```

### Start Minikube with Recommended Configuration

```bash
# Start Minikube with Docker driver, 4 CPUs, 8GB RAM
minikube start --driver=docker --cpus=4 --memory=8192

# Expected output:
# 😄  minikube v1.32.0 on Windows 10
# ✨  Using the docker driver based on user configuration
# 👍  Starting control plane node minikube in cluster minikube
# 🚜  Pulling base image ...
# 🔥  Creating docker container (CPUs=4, Memory=8192MB) ...
# 🐳  Preparing Kubernetes v1.28.3 on Docker 24.0.7 ...
# 🔗  Configuring bridge CNI (Container Networking Interface) ...
# 🔎  Verifying Kubernetes components...
# 🌟  Enabled addons: storage-provisioner, default-storageclass
# 🏄  Done! kubectl is now configured to use "minikube" cluster
```

### Enable Required Addons

```bash
# Enable Ingress addon for external access
minikube addons enable ingress

# Enable Dashboard for visual cluster management
minikube addons enable dashboard

# Enable Metrics Server for resource monitoring
minikube addons enable metrics-server

# Verify addons are enabled
minikube addons list | grep -E "ingress|dashboard|metrics-server"
```

Expected output:
```
| ingress                     | minikube | enabled ✅   |
| dashboard                   | minikube | enabled ✅   |
| metrics-server              | minikube | enabled ✅   |
```

### Verify Cluster Health

```bash
# Check cluster info
kubectl cluster-info

# Expected output:
# Kubernetes control plane is running at https://127.0.0.1:xxxxx
# CoreDNS is running at https://127.0.0.1:xxxxx/api/v1/namespaces/kube-system/services/kube-dns:dns/proxy

# Check node status
kubectl get nodes

# Expected output:
# NAME       STATUS   ROLES           AGE   VERSION
# minikube   Ready    control-plane   1m    v1.28.3

# Check system pods
kubectl get pods -n kube-system

# All pods should be Running or Completed
```

## Accessing the Cluster

### Minikube Dashboard

```bash
# Open dashboard in browser
minikube dashboard

# Or get dashboard URL
minikube dashboard --url
```

### kubectl Context

```bash
# Verify kubectl is configured for Minikube
kubectl config current-context
# Output: minikube

# View cluster configuration
kubectl config view
```

## Common Operations

### Cluster Management

```bash
# Stop Minikube (preserves cluster state)
minikube stop

# Start existing Minikube cluster
minikube start

# Delete Minikube cluster (removes all data)
minikube delete

# Check Minikube status
minikube status

# SSH into Minikube node
minikube ssh
```

### Resource Monitoring

```bash
# View cluster resource usage
kubectl top nodes

# View pod resource usage
kubectl top pods --all-namespaces

# Access Minikube dashboard for visual monitoring
minikube dashboard
```

### Image Management

When using Docker Desktop with Minikube, you have two options for making images available:

#### Option 1: Use Minikube's Docker Daemon (Recommended)

This approach builds images directly in Minikube's Docker environment:

```powershell
# PowerShell: Point shell to Minikube's Docker daemon
& minikube -p minikube docker-env --shell powershell | Invoke-Expression

# Now docker commands use Minikube's daemon
docker build -t todo-frontend:latest -f docker/frontend.Dockerfile ./frontend
docker build -t todo-backend:latest -f docker/backend.Dockerfile ./backend

# Images are immediately available in Minikube
# No need to load or push!
```

```bash
# Bash/Linux: Point shell to Minikube's Docker daemon
eval $(minikube docker-env)

# Build images
docker build -t todo-frontend:latest -f docker/frontend.Dockerfile ./frontend
docker build -t todo-backend:latest -f docker/backend.Dockerfile ./backend
```

#### Option 2: Load Images from Local Docker

This approach builds with your local Docker and loads into Minikube:

```bash
# Build with local Docker
docker build -t todo-frontend:latest -f docker/frontend.Dockerfile ./frontend
docker build -t todo-backend:latest -f docker/backend.Dockerfile ./backend

# Load into Minikube
minikube image load todo-frontend:latest
minikube image load todo-backend:latest

# Verify images are loaded
minikube image ls | grep todo
```

#### Image Management Commands

```bash
# List images in Minikube
minikube image ls

# Remove image from Minikube
minikube image rm <image-name>:<tag>

# Pull image from registry into Minikube
minikube image pull <image-name>:<tag>
```

### Networking

```bash
# Get Minikube IP
minikube ip

# Access service via NodePort
minikube service <service-name>

# Port forward to local machine
kubectl port-forward svc/<service-name> <local-port>:<service-port>

# Enable Ingress tunnel (for Ingress access)
minikube tunnel
```

## Troubleshooting

### Minikube Won't Start

```bash
# Check Docker is running
docker ps

# Delete and recreate cluster
minikube delete
minikube start --driver=docker --cpus=4 --memory=8192

# Check logs
minikube logs
```

### Insufficient Resources

```bash
# Check current allocation
minikube config view

# Increase resources (requires restart)
minikube stop
minikube delete
minikube start --driver=docker --cpus=4 --memory=8192
```

### Pods Not Starting

```bash
# Check pod status
kubectl get pods --all-namespaces

# Describe pod for details
kubectl describe pod <pod-name>

# Check pod logs
kubectl logs <pod-name>

# Check events
kubectl get events --sort-by='.lastTimestamp'
```

### Image Pull Errors

```bash
# Verify image is loaded in Minikube
minikube image ls | grep <image-name>

# Reload image
minikube image load <image-name>:<tag>

# Use imagePullPolicy: IfNotPresent in deployment
```

## Cleanup

### Remove All Resources

```bash
# Delete all deployments
kubectl delete deployments --all

# Delete all services
kubectl delete services --all

# Delete all pods
kubectl delete pods --all

# Uninstall Helm releases
helm list
helm uninstall <release-name>
```

### Complete Cluster Reset

```bash
# Stop and delete Minikube
minikube stop
minikube delete

# Remove Minikube configuration
rm -rf ~/.minikube

# Start fresh cluster
minikube start --driver=docker --cpus=4 --memory=8192
```

## Next Steps

After completing this setup:

1. ✅ Verify all tools are installed and working
2. ✅ Minikube cluster is running with adequate resources
3. ✅ Required addons are enabled (ingress, dashboard, metrics-server)
4. ✅ kubectl can communicate with the cluster
5. ➡️ Proceed to containerization (User Story 1)

## References

- [Minikube Documentation](https://minikube.sigs.k8s.io/docs/)
- [kubectl Documentation](https://kubernetes.io/docs/reference/kubectl/)
- [Helm Documentation](https://helm.sh/docs/)
- [Docker Documentation](https://docs.docker.com/)
