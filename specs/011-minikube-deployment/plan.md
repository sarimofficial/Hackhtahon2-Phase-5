# Implementation Plan: Minikube Local Deployment

**Feature**: Local Kubernetes Deployment for Development and Testing
**Spec**: [specs/011-minikube-deployment/spec.md](./spec.md)
**Branch**: `011-minikube-deployment`
**Created**: 2026-02-06

## Technical Context

### What We're Building
Local development environment using Minikube for testing Kubernetes deployments:
- **Minikube Setup**: Local Kubernetes cluster with Dapr control plane
- **Service Deployment**: Deploy all 4 services via Helm charts
- **Local Access**: Port forwarding for testing APIs and UI
- **Iterative Development**: Helm upgrade workflow for fast feedback
- **Troubleshooting**: Commands and procedures for debugging issues
- **Cross-Platform**: Support for Windows, macOS, and Linux

### Technology Stack
- **Minikube**: v1.32+ for local Kubernetes cluster
- **Dapr**: v1.16.8+ for event-driven architecture
- **Helm**: v4.1.0+ for package management
- **kubectl**: Kubernetes CLI for cluster management
- **Docker**: Container runtime for Minikube

### Key Technical Decisions

**Decision 1: Minikube Driver**
- **Choice**: Docker driver (default)
- **Rationale**: Cross-platform compatibility, no VM overhead, widely supported
- **Alternatives**: VirtualBox, HyperKit, KVM
- **Tradeoffs**: Docker dependency vs native VM, performance vs compatibility

**Decision 2: Resource Allocation**
- **Choice**: 2 CPUs, 4GB RAM (minimum), 4 CPUs, 8GB RAM (recommended)
- **Rationale**: Balance between resource usage and application performance
- **Alternatives**: Higher resources (6 CPUs, 12GB), lower resources (1 CPU, 2GB)
- **Tradeoffs**: Development machine resources vs application performance

**Decision 3: Ingress Configuration**
- **Choice**: Minikube ingress addon (nginx)
- **Rationale**: Built-in, easy to enable, sufficient for local development
- **Alternatives**: Custom ingress controller, no ingress (port-forward only)
- **Tradeoffs**: Simplicity vs advanced features, local vs production parity

**Decision 4: Image Loading Strategy**
- **Choice**: `minikube image load` for local images
- **Rationale**: Fast, no registry needed, works offline
- **Alternatives**: Local registry, remote registry, docker build in Minikube
- **Tradeoffs**: Manual loading vs automatic pull, speed vs automation

**Decision 5: Port Forwarding Approach**
- **Choice**: kubectl port-forward for individual services
- **Rationale**: Simple, no ingress configuration needed, works immediately
- **Alternatives**: Ingress only, minikube tunnel, NodePort services
- **Tradeoffs**: Manual setup vs automatic routing, simplicity vs production parity

**Decision 6: Troubleshooting Strategy**
- **Choice**: kubectl commands with detailed documentation
- **Rationale**: Standard Kubernetes debugging, no additional tools needed
- **Alternatives**: Minikube dashboard, k9s, Lens
- **Tradeoffs**: CLI proficiency vs GUI convenience, standard tools vs enhanced UX

### Dependencies
- **External**: Docker, kubectl, Helm, Dapr CLI, Minikube
- **Internal**: Helm charts (007), Dapr components (005), Docker images
- **Blocking**: Docker running, sufficient system resources

### Unknowns & Research Needed
- ✅ Minikube resource requirements (confirmed: 2 CPUs, 4GB RAM minimum)
- ✅ Dapr installation on Minikube (confirmed: `dapr init -k` command)
- ✅ Image loading to Minikube (confirmed: `minikube image load` command)
- ✅ Port forwarding syntax (confirmed: `kubectl port-forward svc/<name> <local>:<remote>`)

## Constitution Check

### Principle Compliance

**I. Spec-Driven Development**: ✅ PASS
- Comprehensive specification exists at specs/011-minikube-deployment/spec.md
- All 5 user stories defined with acceptance criteria
- 20 functional requirements documented

**II. Prompt History Records**: ✅ PASS
- PHR created: history/prompts/minikube-deployment/1-create-minikube-deployment-specification.spec.prompt.md

**III. Architecture Decision Records**: ⚠️ PENDING
- Significant decisions identified (driver selection, resource allocation, ingress configuration)
- Recommendation: Create ADR for "Minikube Local Development Environment Configuration"

**IV. Technology Stack Compliance**: ✅ PASS
- Minikube v1.32+ as specified
- Dapr v1.16.8+ for event-driven architecture
- Helm v4.1.0+ for package management
- Kubernetes standards followed

**V. Test-First Development**: ✅ APPLICABLE
- Setup verification tests (cluster running, Dapr installed)
- Deployment tests (all pods running, sidecars injected)
- Access tests (port forwarding, health checks)
- Upgrade tests (rolling updates, rollbacks)

**VI. Clean Code and Simplicity**: ✅ PASS
- Standard Minikube setup (no custom configuration)
- Simple port forwarding (no complex networking)
- Clear troubleshooting procedures
- Minimal dependencies

**VII. Human as Tool Strategy**: ✅ PASS
- No ambiguous requirements remain
- All technical decisions documented with rationale

**VIII. Monorepo Organization**: ✅ PASS
- Documentation in specs/011-minikube-deployment/
- Scripts in .specify/scripts/ (if needed)
- Helm charts in k8s/charts/

### Phase V Specific Compliance

**Cloud Kubernetes Standards**: ✅ PASS
- Local Kubernetes environment mirrors cloud deployment
- Same Helm charts used for Minikube and cloud
- Dapr configuration consistent across environments
- Resource limits and health checks tested locally

**Dapr Integration Standards**: ✅ PASS
- Dapr control plane installed on Minikube
- Dapr sidecar injection verified
- Dapr components deployed and tested
- Event-driven architecture tested locally

### Gate Evaluation

**Gate 1: Specification Completeness**: ✅ PASS
- All mandatory sections complete
- User stories with acceptance scenarios
- Functional requirements testable

**Gate 2: Constitutional Compliance**: ✅ PASS
- All principles satisfied
- Phase V standards met
- ADR recommendation noted

**Gate 3: Technical Feasibility**: ✅ PASS
- Minikube supports all required features
- Dapr installation well-documented
- Helm charts deploy to Minikube
- Port forwarding is standard Kubernetes feature

**Gate 4: Dependency Clarity**: ✅ PASS
- Docker must be installed and running
- Helm charts must be created first
- Docker images must be built
- Sufficient system resources required

## Phase 0: Research & Decisions

### Research Completed

**R1: Minikube Resource Requirements**
- **Finding**: Minimum 2 CPUs and 4GB RAM for basic functionality
- **Recommendation**: 4 CPUs and 8GB RAM for comfortable development
- **Constraints**: All 4 services + Dapr + ingress require resources
- **Testing**: Verified with `minikube start --cpus=2 --memory=4096`

**R2: Dapr Installation on Minikube**
- **Finding**: `dapr init -k` installs Dapr control plane to Kubernetes
- **Components**: dapr-operator, dapr-sidecar-injector, dapr-sentry, dapr-placement
- **Verification**: `kubectl get pods -n dapr-system` shows all pods running
- **Time**: Installation completes in 2-3 minutes

**R3: Image Loading to Minikube**
- **Finding**: `minikube image load <image-name>` loads local images
- **Alternative**: `eval $(minikube docker-env)` to build directly in Minikube
- **Speed**: Loading is faster than pulling from remote registry
- **Offline**: Works without internet connection

**R4: Port Forwarding Best Practices**
- **Finding**: `kubectl port-forward svc/<name> <local>:<remote> -n <namespace>`
- **Background**: Add `&` to run in background
- **Multiple**: Can forward multiple services simultaneously
- **Limitations**: Connection lost if terminal closes or network interrupts

### Decisions Finalized

**D1: Setup Script Structure**
- **Decision**: Create setup scripts for each platform (setup-minikube.sh, setup-minikube.ps1)
- **Rationale**: Automate repetitive setup tasks, reduce human error
- **Content**: Minikube start, Dapr init, namespace creation, verification
- **Location**: .specify/scripts/minikube/

**D2: Deployment Script Structure**
- **Decision**: Create deployment script for all services (deploy-all.sh)
- **Rationale**: Single command to deploy all services, consistent deployment
- **Content**: Helm install for all 4 services, verification, port forwarding setup
- **Location**: .specify/scripts/minikube/

**D3: Troubleshooting Documentation**
- **Decision**: Comprehensive troubleshooting guide in quickstart.md
- **Rationale**: Common issues documented with solutions, faster debugging
- **Content**: Pod issues, Dapr issues, networking issues, resource issues
- **Format**: Problem → Diagnosis → Solution

**D4: Upgrade Workflow**
- **Decision**: Document Helm upgrade workflow with image loading
- **Rationale**: Fast iteration for development, clear process
- **Steps**: Build image → Load to Minikube → Helm upgrade → Verify
- **Rollback**: Automatic on health check failure, manual with `helm rollback`

**D5: Cleanup Procedures**
- **Decision**: Document complete cleanup (releases, namespace, cluster)
- **Rationale**: Clean slate for testing, resource reclamation
- **Levels**: Soft cleanup (delete releases), hard cleanup (delete cluster)
- **Safety**: Confirm before destructive operations

## Phase 1: Design & Contracts

### Setup Script Design

**Minikube Setup Script** (`.specify/scripts/minikube/setup-minikube.sh`):
```bash
#!/bin/bash
set -e

echo "🚀 Setting up Minikube for Todo application..."

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "❌ Docker not found. Please install Docker first."; exit 1; }
command -v kubectl >/dev/null 2>&1 || { echo "❌ kubectl not found. Please install kubectl first."; exit 1; }
command -v helm >/dev/null 2>&1 || { echo "❌ Helm not found. Please install Helm first."; exit 1; }
command -v dapr >/dev/null 2>&1 || { echo "❌ Dapr CLI not found. Please install Dapr CLI first."; exit 1; }
command -v minikube >/dev/null 2>&1 || { echo "❌ Minikube not found. Please install Minikube first."; exit 1; }

# Start Minikube
echo "📦 Starting Minikube cluster..."
minikube start --cpus=4 --memory=8192 --driver=docker

# Verify cluster
echo "✅ Verifying cluster..."
kubectl get nodes

# Enable ingress addon
echo "🌐 Enabling ingress addon..."
minikube addons enable ingress

# Wait for ingress controller
echo "⏳ Waiting for ingress controller..."
kubectl wait --namespace ingress-nginx \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller \
  --timeout=120s

# Install Dapr
echo "🎯 Installing Dapr control plane..."
dapr init -k

# Wait for Dapr
echo "⏳ Waiting for Dapr control plane..."
kubectl wait --namespace dapr-system \
  --for=condition=ready pod \
  --selector=app=dapr-operator \
  --timeout=120s

# Create namespace
echo "📁 Creating todo namespace..."
kubectl create namespace todo || echo "Namespace already exists"

# Verify setup
echo "✅ Verifying setup..."
echo ""
echo "Minikube status:"
minikube status
echo ""
echo "Dapr status:"
kubectl get pods -n dapr-system
echo ""
echo "✅ Setup complete! Ready to deploy services."
```

**Windows PowerShell Setup Script** (`.specify/scripts/minikube/setup-minikube.ps1`):
```powershell
# Setup Minikube for Todo application
Write-Host "🚀 Setting up Minikube for Todo application..." -ForegroundColor Green

# Check prerequisites
$commands = @("docker", "kubectl", "helm", "dapr", "minikube")
foreach ($cmd in $commands) {
    if (!(Get-Command $cmd -ErrorAction SilentlyContinue)) {
        Write-Host "❌ $cmd not found. Please install $cmd first." -ForegroundColor Red
        exit 1
    }
}

# Start Minikube
Write-Host "📦 Starting Minikube cluster..." -ForegroundColor Cyan
minikube start --cpus=4 --memory=8192 --driver=docker

# Verify cluster
Write-Host "✅ Verifying cluster..." -ForegroundColor Cyan
kubectl get nodes

# Enable ingress addon
Write-Host "🌐 Enabling ingress addon..." -ForegroundColor Cyan
minikube addons enable ingress

# Install Dapr
Write-Host "🎯 Installing Dapr control plane..." -ForegroundColor Cyan
dapr init -k

# Wait for Dapr
Write-Host "⏳ Waiting for Dapr control plane..." -ForegroundColor Cyan
Start-Sleep -Seconds 30

# Create namespace
Write-Host "📁 Creating todo namespace..." -ForegroundColor Cyan
kubectl create namespace todo 2>$null

# Verify setup
Write-Host "✅ Setup complete! Ready to deploy services." -ForegroundColor Green
```

### Deployment Script Design

**Deploy All Services Script** (`.specify/scripts/minikube/deploy-all.sh`):
```bash
#!/bin/bash
set -e

echo "🚀 Deploying all services to Minikube..."

# Check if namespace exists
kubectl get namespace todo >/dev/null 2>&1 || { echo "❌ Namespace 'todo' not found. Run setup-minikube.sh first."; exit 1; }

# Deploy backend
echo "📦 Deploying backend..."
helm install backend ./k8s/charts/backend -n todo

# Deploy frontend
echo "📦 Deploying frontend..."
helm install frontend ./k8s/charts/frontend -n todo

# Deploy notification-service
echo "📦 Deploying notification-service..."
helm install notification-service ./k8s/charts/notification-service -n todo

# Deploy recurring-service
echo "📦 Deploying recurring-service..."
helm install recurring-service ./k8s/charts/recurring-service -n todo

# Wait for pods to be ready
echo "⏳ Waiting for pods to be ready..."
kubectl wait --namespace todo \
  --for=condition=ready pod \
  --selector=app=backend \
  --timeout=120s

kubectl wait --namespace todo \
  --for=condition=ready pod \
  --selector=app=frontend \
  --timeout=120s

kubectl wait --namespace todo \
  --for=condition=ready pod \
  --selector=app=notification-service \
  --timeout=120s

kubectl wait --namespace todo \
  --for=condition=ready pod \
  --selector=app=recurring-service \
  --timeout=120s

# Verify deployment
echo "✅ Verifying deployment..."
echo ""
echo "Helm releases:"
helm list -n todo
echo ""
echo "Pods:"
kubectl get pods -n todo
echo ""
echo "Services:"
kubectl get svc -n todo
echo ""
echo "✅ Deployment complete!"
echo ""
echo "To access services locally, run:"
echo "  kubectl port-forward svc/backend 8000:8000 -n todo &"
echo "  kubectl port-forward svc/frontend 3000:3000 -n todo &"
```

### Port Forwarding Script

**Port Forward Script** (`.specify/scripts/minikube/port-forward.sh`):
```bash
#!/bin/bash

echo "🌐 Setting up port forwarding..."

# Kill existing port forwards
pkill -f "kubectl port-forward" || true

# Forward backend
echo "📡 Forwarding backend (localhost:8000)..."
kubectl port-forward svc/backend 8000:8000 -n todo > /dev/null 2>&1 &

# Forward frontend
echo "📡 Forwarding frontend (localhost:3000)..."
kubectl port-forward svc/frontend 3000:3000 -n todo > /dev/null 2>&1 &

# Wait for port forwards to establish
sleep 2

# Test connections
echo ""
echo "✅ Port forwarding active:"
echo "  Backend:  http://localhost:8000"
echo "  Frontend: http://localhost:3000"
echo ""
echo "Test backend health:"
echo "  curl http://localhost:8000/health"
echo ""
echo "To stop port forwarding:"
echo "  pkill -f 'kubectl port-forward'"
```

### Upgrade Workflow Script

**Upgrade Service Script** (`.specify/scripts/minikube/upgrade-service.sh`):
```bash
#!/bin/bash
set -e

SERVICE=$1
IMAGE_TAG=${2:-latest}

if [ -z "$SERVICE" ]; then
    echo "Usage: ./upgrade-service.sh <service-name> [image-tag]"
    echo "Example: ./upgrade-service.sh backend v1.2.3"
    exit 1
fi

echo "🔄 Upgrading $SERVICE to $IMAGE_TAG..."

# Build Docker image
echo "🏗️  Building Docker image..."
docker build -t $SERVICE:$IMAGE_TAG ./$SERVICE

# Load image to Minikube
echo "📦 Loading image to Minikube..."
minikube image load $SERVICE:$IMAGE_TAG

# Upgrade Helm release
echo "⬆️  Upgrading Helm release..."
helm upgrade $SERVICE ./k8s/charts/$SERVICE \
  --set image.tag=$IMAGE_TAG \
  -n todo

# Watch rollout
echo "👀 Watching rollout..."
kubectl rollout status deployment/$SERVICE -n todo

# Verify pods
echo "✅ Verifying new pods..."
kubectl get pods -n todo -l app=$SERVICE

echo ""
echo "✅ Upgrade complete!"
```

### Cleanup Script

**Cleanup Script** (`.specify/scripts/minikube/cleanup.sh`):
```bash
#!/bin/bash

echo "🧹 Cleaning up Minikube deployment..."

# Ask for confirmation
read -p "This will delete all services and the todo namespace. Continue? (y/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

# Delete Helm releases
echo "🗑️  Deleting Helm releases..."
helm uninstall backend frontend notification-service recurring-service -n todo 2>/dev/null || echo "No releases found"

# Delete namespace
echo "🗑️  Deleting namespace..."
kubectl delete namespace todo

# Stop port forwards
echo "🛑 Stopping port forwards..."
pkill -f "kubectl port-forward" || true

echo ""
echo "✅ Cleanup complete!"
echo ""
echo "To stop Minikube:"
echo "  minikube stop"
echo ""
echo "To delete Minikube cluster:"
echo "  minikube delete"
```

### Troubleshooting Procedures

**Common Issues and Solutions**:

1. **ImagePullBackOff**:
   - Diagnosis: `kubectl describe pod <pod-name> -n todo`
   - Solution: Load image with `minikube image load <image-name>`

2. **CrashLoopBackOff**:
   - Diagnosis: `kubectl logs <pod-name> -c <container> -n todo`
   - Solution: Fix application error, rebuild image, upgrade

3. **Dapr Sidecar Not Injecting**:
   - Diagnosis: `kubectl get pod <pod-name> -n todo -o yaml | grep dapr`
   - Solution: Verify Dapr annotations in Helm chart

4. **Insufficient Resources**:
   - Diagnosis: `kubectl top nodes`
   - Solution: Increase Minikube resources with `minikube start --cpus=4 --memory=8192`

5. **Port Already in Use**:
   - Diagnosis: `lsof -i :<port>` (macOS/Linux) or `netstat -ano | findstr :<port>` (Windows)
   - Solution: Kill process or use different port

## Phase 2: Implementation Tasks

### Task Breakdown

**Setup Script Tasks**:
1. Create setup-minikube.sh for Linux/macOS
2. Create setup-minikube.ps1 for Windows
3. Add prerequisite checks (Docker, kubectl, Helm, Dapr, Minikube)
4. Add Minikube start with resource configuration
5. Add ingress addon enablement
6. Add Dapr installation
7. Add namespace creation
8. Add verification steps
9. Test setup script on all platforms

**Deployment Script Tasks**:
10. Create deploy-all.sh script
11. Add Helm install commands for all 4 services
12. Add pod readiness checks
13. Add deployment verification
14. Add port forwarding instructions
15. Test deployment script

**Port Forwarding Script Tasks**:
16. Create port-forward.sh script
17. Add port forwarding for backend and frontend
18. Add connection testing
19. Add cleanup instructions
20. Test port forwarding script

**Upgrade Workflow Tasks**:
21. Create upgrade-service.sh script
22. Add Docker image build
23. Add image loading to Minikube
24. Add Helm upgrade command
25. Add rollout status monitoring
26. Test upgrade workflow

**Cleanup Script Tasks**:
27. Create cleanup.sh script
28. Add confirmation prompt
29. Add Helm release deletion
30. Add namespace deletion
31. Add port forward cleanup
32. Test cleanup script

**Documentation Tasks**:
33. Create comprehensive quickstart.md
34. Document prerequisites and installation
35. Document Minikube setup procedure
36. Document service deployment procedure
37. Document port forwarding setup
38. Document Helm upgrade workflow
39. Document troubleshooting procedures
40. Document cleanup procedures
41. Add platform-specific notes (Windows, macOS, Linux)
42. Add common issues and solutions
43. Add verification commands

**Testing Tasks**:
44. Test complete setup on Windows
45. Test complete setup on macOS
46. Test complete setup on Linux
47. Test deployment of all services
48. Test port forwarding access
49. Test Helm upgrade workflow
50. Test Helm rollback
51. Test cleanup procedures
52. Verify Dapr sidecar injection
53. Verify health checks
54. Verify resource limits

### Dependencies Between Tasks
- Tasks 1-9 (Setup Scripts) must complete first
- Tasks 10-15 (Deployment) depend on setup scripts
- Tasks 16-20 (Port Forwarding) can run in parallel with deployment
- Tasks 21-26 (Upgrade) depend on deployment
- Tasks 27-32 (Cleanup) can run in parallel with other tasks
- Tasks 33-43 (Documentation) can run in parallel with implementation
- Tasks 44-54 (Testing) depend on all scripts being complete

### Estimated Complexity
- **Setup Scripts**: Low (standard Minikube commands)
- **Deployment Scripts**: Low (Helm install commands)
- **Port Forwarding**: Low (kubectl port-forward)
- **Upgrade Workflow**: Medium (image building, loading, upgrading)
- **Cleanup Scripts**: Low (delete commands)
- **Documentation**: Medium (comprehensive guide needed)
- **Testing**: High (cross-platform testing, multiple scenarios)

## Next Steps

1. **Create ADR**: Document Minikube configuration decisions
2. **Run `/sp.tasks`**: Generate detailed task list with test cases
3. **Create Scripts**: Implement setup, deployment, and utility scripts
4. **Test Scripts**: Verify scripts work on all platforms
5. **Create Documentation**: Write comprehensive quickstart guide
6. **Test End-to-End**: Deploy all services and verify functionality
7. **Document Issues**: Create troubleshooting guide with solutions

## Success Criteria

- ✅ Setup script works on Windows, macOS, and Linux
- ✅ Minikube cluster starts within 2 minutes
- ✅ Dapr installation completes within 3 minutes
- ✅ All 4 services deploy successfully via Helm
- ✅ All pods have Dapr sidecar containers (2/2 ready)
- ✅ Port forwarding provides access to services
- ✅ Helm upgrade workflow completes within 2 minutes
- ✅ Troubleshooting guide covers common issues
- ✅ Cleanup script removes all resources
- ✅ Documentation is clear and comprehensive
- ✅ Ready for developer use

## Notes

- Scripts should be idempotent (safe to run multiple times)
- Use default Minikube configuration (no custom drivers)
- Port forwarding is manual (not automated on startup)
- Ingress is optional (port forwarding is primary access method)
- Resource requirements are minimum (4 CPUs, 8GB RAM recommended)
- Scripts include verification steps for debugging
- Cleanup is two-level (soft: delete releases, hard: delete cluster)
- Cross-platform compatibility is priority
- Documentation includes platform-specific notes
