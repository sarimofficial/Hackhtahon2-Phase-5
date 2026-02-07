# Feature Specification: Minikube Local Deployment

**Feature Branch**: `011-minikube-deployment`
**Created**: 2026-02-06
**Status**: Draft
**Input**: User description: "Create comprehensive Minikube deployment specification for Phase V Todo application: Local Kubernetes deployment for development and testing"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Set Up Local Minikube Environment (Priority: P1)

As a developer, I can set up a local Minikube cluster with Dapr installed so that I can develop and test Kubernetes deployments locally before pushing to cloud.

**Why this priority**: Foundation for local development. Without Minikube setup, developers cannot test Kubernetes deployments locally.

**Independent Test**: Can be fully tested by running setup commands and verifying Minikube cluster and Dapr are running.

**Acceptance Scenarios**:

1. **Given** Minikube is not installed, **When** developer runs installation command, **Then** Minikube is installed successfully
2. **Given** Minikube is installed, **When** developer starts Minikube with `minikube start`, **Then** cluster starts with 2 CPUs and 4GB memory
3. **Given** Minikube cluster is running, **When** developer installs Dapr with `dapr init -k`, **Then** Dapr control plane is deployed to cluster
4. **Given** Dapr is installed, **When** developer checks Dapr status, **Then** all Dapr pods are running (dapr-operator, dapr-sidecar-injector, dapr-sentry, dapr-placement)
5. **Given** Minikube is running, **When** developer enables ingress addon, **Then** ingress controller is deployed and ready
6. **Given** environment is set up, **When** developer runs `kubectl get nodes`, **Then** Minikube node shows as Ready

---

### User Story 2 - Deploy All Services to Minikube via Helm (Priority: P1)

As a developer, I can deploy all four services (backend, frontend, notification-service, recurring-service) to Minikube using Helm charts so that I can test the complete application locally.

**Why this priority**: Core functionality for local testing. Developers need to deploy all services to test end-to-end flows.

**Independent Test**: Can be fully tested by running Helm install commands and verifying all pods are running.

**Acceptance Scenarios**:

1. **Given** Helm charts exist, **When** developer runs `helm install backend ./k8s/charts/backend -n todo`, **Then** backend pods are created and running
2. **Given** backend is deployed, **When** developer checks pods, **Then** backend pods have Dapr sidecar containers (daprd)
3. **Given** all charts are deployed, **When** developer runs `helm list -n todo`, **Then** all 4 releases show as "deployed" status
4. **Given** services are deployed, **When** developer runs `kubectl get pods -n todo`, **Then** all pods show as Running with 2/2 containers ready
5. **Given** deployment completes, **When** developer checks services, **Then** all services are accessible via ClusterIP
6. **Given** ingress is deployed, **When** developer accesses Minikube IP, **Then** frontend is accessible via browser

---

### User Story 3 - Access Services Locally via Port Forwarding (Priority: P1)

As a developer, I can access services running in Minikube via port forwarding so that I can test APIs and UI locally without ingress configuration.

**Why this priority**: Essential for development workflow. Developers need quick access to services for testing.

**Independent Test**: Can be fully tested by setting up port forwarding and accessing services via localhost.

**Acceptance Scenarios**:

1. **Given** backend is deployed, **When** developer runs `kubectl port-forward svc/backend 8000:8000 -n todo`, **Then** backend API is accessible at localhost:8000
2. **Given** frontend is deployed, **When** developer runs `kubectl port-forward svc/frontend 3000:3000 -n todo`, **Then** frontend UI is accessible at localhost:3000
3. **Given** port forwarding is active, **When** developer makes API request to localhost:8000/health, **Then** backend responds with 200 OK
4. **Given** port forwarding is active, **When** developer opens localhost:3000 in browser, **Then** frontend loads successfully
5. **Given** multiple port forwards are active, **When** developer tests end-to-end flow, **Then** frontend can communicate with backend via port-forwarded endpoints

---

### User Story 4 - Update Services with Helm Upgrade (Priority: P1)

As a developer, I can update deployed services using Helm upgrade so that I can test code changes without redeploying the entire cluster.

**Why this priority**: Critical for development iteration speed. Developers need fast feedback loops.

**Independent Test**: Can be fully tested by making code changes, rebuilding images, and running Helm upgrade.

**Acceptance Scenarios**:

1. **Given** service is deployed, **When** developer makes code changes and rebuilds Docker image, **Then** new image is available in local registry
2. **Given** new image is available, **When** developer runs `helm upgrade backend ./k8s/charts/backend -n todo`, **Then** backend pods are updated with new image
3. **Given** upgrade is triggered, **When** rolling update starts, **Then** old pods remain running until new pods are ready
4. **Given** new pods are ready, **When** health checks pass, **Then** old pods are terminated and traffic routes to new pods
5. **Given** upgrade fails, **When** new pods fail health checks, **Then** Helm automatically rolls back to previous version
6. **Given** upgrade succeeds, **When** developer checks revision history, **Then** new revision is recorded in Helm history

---

### User Story 5 - Troubleshoot Deployment Issues (Priority: P2)

As a developer, I can troubleshoot deployment issues using kubectl commands so that I can identify and fix problems quickly.

**Why this priority**: Important for development productivity but not blocking for initial setup.

**Independent Test**: Can be fully tested by intentionally creating deployment issues and using troubleshooting commands.

**Acceptance Scenarios**:

1. **Given** pod is not starting, **When** developer runs `kubectl describe pod <pod-name> -n todo`, **Then** pod events show reason for failure
2. **Given** pod is crashing, **When** developer runs `kubectl logs <pod-name> -c <container> -n todo`, **Then** container logs show error messages
3. **Given** Dapr sidecar is not injecting, **When** developer checks pod annotations, **Then** missing or incorrect Dapr annotations are identified
4. **Given** service is not accessible, **When** developer runs `kubectl get svc -n todo`, **Then** service endpoints and ports are displayed
5. **Given** deployment is failing, **When** developer runs `kubectl get events -n todo --sort-by='.lastTimestamp'`, **Then** recent events show deployment errors
6. **Given** resource limits are exceeded, **When** developer checks pod status, **Then** OOMKilled or resource constraint errors are visible

---

### Edge Cases

- What happens when Minikube runs out of resources? → Pods remain in Pending state with "Insufficient CPU/memory" error
- What happens when Docker images are not available locally? → Pods fail with ImagePullBackOff error
- What happens when Dapr is not installed? → Pods start without Dapr sidecar, event-driven features don't work
- What happens when namespace doesn't exist? → Helm install fails with "namespace not found" error
- What happens when port forwarding is interrupted? → Connection is lost, developer must restart port-forward command
- What happens when Minikube is stopped? → All pods are stopped, state is preserved, restart with `minikube start`
- What happens when Helm chart has errors? → `helm install` fails with validation error before deployment

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST support Minikube v1.32+ for local Kubernetes cluster
- **FR-002**: System MUST support Dapr v1.16.8+ installation on Minikube
- **FR-003**: System MUST deploy all 4 services (backend, frontend, notification-service, recurring-service) via Helm
- **FR-004**: System MUST enable Minikube ingress addon for external access
- **FR-005**: System MUST create "todo" namespace before deploying services
- **FR-006**: System MUST support port forwarding for local service access
- **FR-007**: System MUST support Helm upgrade for iterative development
- **FR-008**: System MUST support Helm rollback for failed deployments
- **FR-009**: System MUST provide troubleshooting commands for common issues
- **FR-010**: System MUST support local Docker registry for custom images
- **FR-011**: System MUST configure Minikube with minimum 2 CPUs and 4GB memory
- **FR-012**: System MUST verify Dapr control plane is running before service deployment
- **FR-013**: System MUST verify all pods have Dapr sidecar containers after deployment
- **FR-014**: System MUST support kubectl commands for pod inspection and debugging
- **FR-015**: System MUST provide health check verification commands
- **FR-016**: System MUST support log streaming for debugging (kubectl logs -f)
- **FR-017**: System MUST support Minikube dashboard for visual cluster inspection
- **FR-018**: System MUST document common deployment issues and solutions
- **FR-019**: System MUST support clean teardown (delete namespace, stop Minikube)
- **FR-020**: System MUST work on Windows, macOS, and Linux

### Key Entities

- **Minikube Cluster**: Local Kubernetes cluster for development
- **Dapr Control Plane**: Dapr system components (operator, sidecar-injector, sentry, placement)
- **Helm Release**: Deployed instance of Helm chart
- **Port Forward**: Tunnel from localhost to Kubernetes service
- **Namespace**: Kubernetes namespace for isolating resources (todo)
- **Ingress Controller**: Nginx ingress for external access
- **Docker Registry**: Local or remote registry for Docker images

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Minikube cluster starts within 2 minutes
- **SC-002**: Dapr installation completes within 3 minutes
- **SC-003**: All 4 services deploy successfully via Helm within 5 minutes
- **SC-004**: 100% of pods have Dapr sidecar containers running
- **SC-005**: Port forwarding provides access to services within 5 seconds
- **SC-006**: Helm upgrade completes within 2 minutes
- **SC-007**: Failed deployments roll back automatically within 1 minute
- **SC-008**: Troubleshooting commands provide actionable error information
- **SC-009**: Setup works on Windows, macOS, and Linux without modification
- **SC-010**: Complete teardown (cleanup) completes within 2 minutes

## Scope *(mandatory)*

### In Scope

- Minikube installation and setup instructions
- Dapr installation on Minikube
- Namespace creation (todo)
- Helm chart deployment for all 4 services
- Ingress addon configuration
- Port forwarding setup for local access
- Helm upgrade workflow for iterative development
- Helm rollback for failed deployments
- Troubleshooting commands and common issues
- Health check verification
- Log streaming for debugging
- Minikube dashboard access
- Clean teardown instructions
- Cross-platform support (Windows, macOS, Linux)

### Out of Scope

- Minikube performance tuning (use defaults)
- Custom Minikube drivers (use default docker driver)
- Multi-node Minikube clusters (single node sufficient)
- Production-grade monitoring (use kubectl logs)
- Load testing on Minikube (use cloud for load tests)
- Minikube addons beyond ingress (metrics-server optional)
- Custom DNS configuration (use Minikube defaults)
- TLS certificate management (use HTTP for local development)

## Assumptions *(mandatory)*

1. **Docker Installed**: Docker Desktop or Docker Engine is installed and running
2. **kubectl Installed**: kubectl CLI is installed for Kubernetes management
3. **Helm Installed**: Helm v4.1.0+ is installed for chart deployment
4. **Dapr CLI Installed**: Dapr CLI is installed for Dapr initialization
5. **Sufficient Resources**: Development machine has at least 4GB RAM and 2 CPU cores available
6. **Internet Access**: Internet connection is available for downloading images
7. **Helm Charts Exist**: Helm charts are created and available in k8s/charts/ directory
8. **Docker Images Available**: Docker images are built and available (local or remote registry)
9. **No Port Conflicts**: Ports 8000, 3000, and 80 are not in use by other applications
10. **Admin Privileges**: User has admin/sudo privileges for Minikube installation

## Dependencies *(mandatory)*

### Internal Dependencies

- **Helm Charts**: Deployment depends on Helm charts (007-helm-charts)
- **Dapr Components**: Services depend on Dapr components (005-dapr-components)
- **Docker Images**: Deployment depends on Docker images being built

### External Dependencies

- **Minikube**: Local Kubernetes cluster (v1.32+)
- **Docker**: Container runtime for Minikube
- **kubectl**: Kubernetes CLI for cluster management
- **Helm**: Package manager for Kubernetes (v4.1.0+)
- **Dapr CLI**: Dapr command-line tool for initialization

## Non-Functional Requirements *(optional)*

### Performance

- Minikube startup time: < 2 minutes
- Dapr installation time: < 3 minutes
- Service deployment time: < 5 minutes for all 4 services
- Port forward setup time: < 5 seconds
- Helm upgrade time: < 2 minutes per service

### Reliability

- Minikube cluster stability: No crashes during normal development
- Automatic rollback on failed deployments
- State preservation across Minikube restarts
- Graceful handling of resource constraints

### Usability

- Clear error messages for common issues
- Step-by-step setup instructions
- Troubleshooting guide for debugging
- Cross-platform compatibility (Windows, macOS, Linux)

### Resource Efficiency

- Minimum resource requirements: 2 CPUs, 4GB RAM
- Recommended resources: 4 CPUs, 8GB RAM
- Disk space: 20GB minimum for images and volumes

## Setup Instructions

### Prerequisites

1. Install Docker Desktop (Windows/macOS) or Docker Engine (Linux)
2. Install kubectl: `brew install kubectl` (macOS) or download from kubernetes.io
3. Install Helm v4: `brew install helm` (macOS) or download from helm.sh
4. Install Dapr CLI: `curl -fsSL https://raw.githubusercontent.com/dapr/cli/master/install/install.sh | bash`
5. Install Minikube: `brew install minikube` (macOS) or download from minikube.sigs.k8s.io

### Minikube Setup

```bash
# Start Minikube with sufficient resources
minikube start --cpus=2 --memory=4096

# Verify cluster is running
kubectl get nodes

# Enable ingress addon
minikube addons enable ingress

# Verify ingress controller is running
kubectl get pods -n ingress-nginx
```

### Dapr Installation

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
```

### Namespace Creation

```bash
# Create todo namespace
kubectl create namespace todo

# Verify namespace exists
kubectl get namespaces
```

### Service Deployment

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

# Verify all pods are running
kubectl get pods -n todo

# Expected output: All pods show 2/2 containers ready (app + daprd)
```

### Port Forwarding

```bash
# Forward backend API
kubectl port-forward svc/backend 8000:8000 -n todo &

# Forward frontend UI
kubectl port-forward svc/frontend 3000:3000 -n todo &

# Test backend health
curl http://localhost:8000/health

# Open frontend in browser
open http://localhost:3000
```

### Helm Upgrade Workflow

```bash
# Make code changes and rebuild Docker image
docker build -t backend:latest ./backend

# Load image into Minikube
minikube image load backend:latest

# Upgrade backend release
helm upgrade backend ./k8s/charts/backend -n todo

# Watch rollout status
kubectl rollout status deployment/backend -n todo

# Verify new pods are running
kubectl get pods -n todo -l app=backend
```

## Troubleshooting Guide

### Pod Not Starting

```bash
# Check pod status
kubectl get pods -n todo

# Describe pod for events
kubectl describe pod <pod-name> -n todo

# Common issues:
# - ImagePullBackOff: Image not available in registry
# - CrashLoopBackOff: Container is crashing, check logs
# - Pending: Insufficient resources or scheduling issues
```

### Check Pod Logs

```bash
# View application logs
kubectl logs <pod-name> -c <container-name> -n todo

# Stream logs in real-time
kubectl logs -f <pod-name> -c <container-name> -n todo

# View Dapr sidecar logs
kubectl logs <pod-name> -c daprd -n todo
```

### Dapr Sidecar Not Injecting

```bash
# Check pod annotations
kubectl get pod <pod-name> -n todo -o yaml | grep dapr

# Expected annotations:
# dapr.io/enabled: "true"
# dapr.io/app-id: "<service-name>"
# dapr.io/app-port: "<port>"

# If missing, check Helm chart templates
```

### Service Not Accessible

```bash
# Check service endpoints
kubectl get svc -n todo

# Check service details
kubectl describe svc <service-name> -n todo

# Verify pods are ready
kubectl get pods -n todo -l app=<service-name>
```

### Resource Constraints

```bash
# Check node resources
kubectl top nodes

# Check pod resources
kubectl top pods -n todo

# If resources are exhausted, increase Minikube resources:
minikube stop
minikube start --cpus=4 --memory=8192
```

## Cleanup Instructions

```bash
# Delete all Helm releases
helm uninstall backend frontend notification-service recurring-service -n todo

# Delete namespace
kubectl delete namespace todo

# Stop Minikube
minikube stop

# Delete Minikube cluster (optional)
minikube delete
```
