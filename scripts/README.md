# Phase IV Tools Installation Scripts

This directory contains scripts for installing and configuring the tools required for Phase IV Kubernetes deployment.

## Prerequisites

- **Windows 10/11** with Administrator access
- **Internet connection** for downloading packages
- **At least 16GB RAM** recommended (8GB minimum)
- **At least 20GB free disk space**

## Quick Start

### Option 1: One-Click Installation (Recommended)

1. Right-click [`install-phase4-tools.bat`](install-phase4-tools.bat) and select **"Run as administrator"**
2. Follow the prompts
3. When Docker Desktop download page opens, install Docker Desktop manually
4. Re-run the script after Docker Desktop is installed and running

### Option 2: PowerShell Direct

```powershell
# Open PowerShell as Administrator
# Navigate to the scripts directory
cd f:\phaselll\scripts

# Run the installer
.\install-phase4-tools.ps1
```

## Scripts Overview

| Script | Purpose |
|--------|---------|
| [`install-phase4-tools.bat`](install-phase4-tools.bat) | Batch wrapper for easy double-click execution |
| [`install-phase4-tools.ps1`](install-phase4-tools.ps1) | Main installer - installs all required tools |
| [`configure-minikube-docker.ps1`](configure-minikube-docker.ps1) | Configures Minikube to use Docker Desktop |

## Tools Installed

### Required Tools

| Tool | Purpose | Installation Method |
|------|---------|---------------------|
| **Chocolatey** | Windows package manager | PowerShell script |
| **Docker Desktop** | Container runtime | Manual download |
| **kubectl** | Kubernetes CLI | Chocolatey |
| **Helm** | Kubernetes package manager | Chocolatey |
| **Minikube** | Local Kubernetes cluster | Chocolatey |

### Optional Tools

| Tool | Purpose | Installation Method |
|------|---------|---------------------|
| **kubectl-ai** | AI-powered kubectl | krew plugin |
| **krew** | kubectl plugin manager | Direct download |

## Docker Desktop + Minikube Integration

The scripts configure Minikube to use Docker Desktop as the container runtime driver. This provides:

- **Seamless integration** - Minikube runs inside Docker Desktop
- **Shared Docker daemon** - Build images once, use everywhere
- **Resource efficiency** - No separate VM required
- **Easy cleanup** - Just delete the Minikube container

### How It Works

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Desktop                        │
│  ┌───────────────────────────────────────────────────┐  │
│  │              Minikube Container                    │  │
│  │  ┌─────────────────────────────────────────────┐  │  │
│  │  │           Kubernetes Cluster                 │  │  │
│  │  │  ┌─────────┐  ┌─────────┐  ┌─────────────┐  │  │  │
│  │  │  │Frontend │  │ Backend │  │   Ingress   │  │  │  │
│  │  │  │   Pod   │  │   Pod   │  │ Controller  │  │  │  │
│  │  │  └─────────┘  └─────────┘  └─────────────┘  │  │  │
│  │  └─────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Post-Installation Steps

### 1. Start Docker Desktop

Ensure Docker Desktop is running (whale icon in system tray).

### 2. Start Minikube

```powershell
minikube start
```

Or use the configuration script:

```powershell
.\configure-minikube-docker.ps1
```

### 3. Enable Addons

```powershell
minikube addons enable ingress
minikube addons enable dashboard
minikube addons enable metrics-server
```

### 4. Verify Installation

```powershell
# Check cluster status
kubectl get nodes

# Check all pods are running
kubectl get pods -A

# Open dashboard
minikube dashboard
```

## Building Docker Images for Minikube

### Option 1: Use Minikube's Docker Daemon (Recommended)

```powershell
# Point your shell to Minikube's Docker daemon
& minikube -p minikube docker-env --shell powershell | Invoke-Expression

# Build images (they'll be available in Minikube)
docker build -f docker/frontend.Dockerfile -t todo-frontend:latest ./frontend
docker build -f docker/backend.Dockerfile -t todo-backend:latest ./backend
```

### Option 2: Load Images into Minikube

```powershell
# Build with local Docker
docker build -f docker/frontend.Dockerfile -t todo-frontend:latest ./frontend
docker build -f docker/backend.Dockerfile -t todo-backend:latest ./backend

# Load into Minikube
minikube image load todo-frontend:latest
minikube image load todo-backend:latest
```

## Troubleshooting

### Docker Desktop Not Starting

1. Ensure virtualization is enabled in BIOS
2. Check Windows features: Hyper-V and WSL 2 should be enabled
3. Restart your computer after installing Docker Desktop

### Minikube Start Fails

```powershell
# Delete existing cluster and start fresh
minikube delete
minikube start --driver=docker

# If still failing, try with more resources
minikube start --driver=docker --cpus=4 --memory=8192
```

### kubectl Not Connecting

```powershell
# Ensure Minikube is running
minikube status

# Update kubectl context
minikube update-context

# Verify connection
kubectl cluster-info
```

### Images Not Found in Minikube

```powershell
# Make sure you're using Minikube's Docker daemon
& minikube -p minikube docker-env --shell powershell | Invoke-Expression

# Or load images explicitly
minikube image load <image-name>

# List images in Minikube
minikube image ls
```

### Port Forwarding Issues

```powershell
# Forward a service port
kubectl port-forward svc/frontend 3000:3000

# If port is in use, try a different local port
kubectl port-forward svc/frontend 3001:3000
```

## Resource Requirements

### Minimum Configuration

- **CPUs**: 2
- **Memory**: 4GB
- **Disk**: 20GB

### Recommended Configuration

- **CPUs**: 4
- **Memory**: 8GB
- **Disk**: 40GB

### Adjusting Resources

```powershell
# Stop Minikube first
minikube stop

# Update configuration
minikube config set cpus 4
minikube config set memory 8192

# Start with new settings
minikube start
```

## Useful Commands

### Minikube

```powershell
minikube start          # Start cluster
minikube stop           # Stop cluster
minikube delete         # Delete cluster
minikube status         # Check status
minikube dashboard      # Open web dashboard
minikube ip             # Get cluster IP
minikube ssh            # SSH into node
minikube logs           # View Minikube logs
minikube addons list    # List available addons
```

### kubectl

```powershell
kubectl get nodes                    # List nodes
kubectl get pods -A                  # List all pods
kubectl get svc -A                   # List all services
kubectl logs <pod-name>              # View pod logs
kubectl describe pod <pod-name>      # Describe pod
kubectl exec -it <pod-name> -- sh    # Shell into pod
kubectl apply -f <file.yaml>         # Apply manifest
kubectl delete -f <file.yaml>        # Delete resources
```

### Helm

```powershell
helm list                            # List releases
helm install <name> <chart>          # Install chart
helm upgrade <name> <chart>          # Upgrade release
helm uninstall <name>                # Uninstall release
helm template <chart>                # Render templates
```

## Next Steps

After installation, proceed with Phase IV deployment:

1. **Build Docker images** - See [`docker/README.md`](../docker/README.md)
2. **Create secrets** - See [`k8s/secrets/README.md`](../k8s/secrets/README.md)
3. **Deploy with Helm** - See [`specs/003-kubernetes-deployment/quickstart.md`](../specs/003-kubernetes-deployment/quickstart.md)

## Support

For issues with these scripts:

1. Check the troubleshooting section above
2. Review [`specs/deployment/minikube.md`](../specs/deployment/minikube.md)
3. Check Minikube logs: `minikube logs`
4. Check Docker Desktop logs in the Docker Desktop app
