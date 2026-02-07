# Feature Specification: Helm v4 Charts for Kubernetes Deployment

**Feature Branch**: `007-helm-charts`
**Created**: 2026-02-05
**Status**: Draft
**Input**: User description: "Create comprehensive Helm charts specification for Phase V Todo application: Helm v4 Charts for Kubernetes Deployment"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Deploy All Services via Helm (Priority: P1)

As a DevOps engineer, I can deploy all four services (backend, frontend, notification-service, recurring-service) to Kubernetes using Helm charts with a single command per service.

**Why this priority**: Foundation for all Kubernetes deployments. Without Helm charts, services cannot be deployed to Kubernetes.

**Independent Test**: Can be fully tested by running `helm install` for each chart and verifying all pods are running with correct configuration.

**Acceptance Scenarios**:

1. **Given** Helm v4 is installed, **When** DevOps runs `helm install backend ./k8s/charts/backend`, **Then** backend service deploys successfully with all pods running
2. **Given** chart is deployed, **When** deployment completes, **Then** all pods have Dapr sidecar containers (daprd) running
3. **Given** chart references ConfigMaps and Secrets, **When** pods start, **Then** environment variables are correctly injected from ConfigMaps and Secrets
4. **Given** chart is deployed, **When** `helm list` is run, **Then** release shows as "deployed" status
5. **Given** chart deployment fails, **When** failure occurs, **Then** Helm automatically rolls back to previous release

---

### User Story 2 - Configure Services via Helm Values (Priority: P1)

As a developer, I can configure services (replicas, resources, environment variables) via Helm values.yaml without modifying chart templates.

**Why this priority**: Essential for environment-specific configuration (dev, staging, production) without code changes.

**Independent Test**: Can be fully tested by deploying with custom values.yaml and verifying configuration is applied correctly.

**Acceptance Scenarios**:

1. **Given** custom values.yaml with replica count, **When** chart is deployed, **Then** specified number of replicas are created
2. **Given** custom values.yaml with resource limits, **When** pods start, **Then** pods have specified CPU and memory limits
3. **Given** custom values.yaml with environment variables, **When** pods start, **Then** environment variables are correctly set
4. **Given** different values for staging and production, **When** charts are deployed to each environment, **Then** each environment has correct configuration

---

### User Story 3 - Dapr Sidecar Integration (Priority: P1)

As a system, all services run with Dapr sidecars for event-driven communication, state management, and service invocation.

**Why this priority**: Critical for Phase V event-driven architecture. All services need Dapr sidecars to function.

**Independent Test**: Can be fully tested by deploying charts and verifying all pods have daprd sidecar container running.

**Acceptance Scenarios**:

1. **Given** chart has Dapr annotations, **When** pod is created, **Then** Dapr control plane injects daprd sidecar container
2. **Given** pod has Dapr sidecar, **When** pod starts, **Then** application can access Dapr HTTP API on localhost:3500
3. **Given** Dapr sidecar is running, **When** application publishes event, **Then** event is successfully published via Dapr
4. **Given** multiple pods with Dapr sidecars, **When** services communicate, **Then** Dapr provides service discovery and mTLS

---

### User Story 4 - Autoscaling Based on Resource Usage (Priority: P2)

As a platform, services automatically scale up or down based on CPU and memory usage to handle varying load.

**Why this priority**: Important for production efficiency but not critical for MVP deployment.

**Independent Test**: Can be fully tested by generating load and verifying HPA scales pods up, then removing load and verifying scale down.

**Acceptance Scenarios**:

1. **Given** HPA is configured with min 2, max 10 replicas, **When** CPU usage exceeds 70%, **Then** HPA scales up pods
2. **Given** pods are scaled up, **When** CPU usage drops below 70%, **Then** HPA scales down pods after cooldown period
3. **Given** HPA is configured, **When** `kubectl get hpa` is run, **Then** HPA shows current and target metrics
4. **Given** maximum replicas reached, **When** load continues to increase, **Then** HPA does not scale beyond max replicas

---

### User Story 5 - Zero-Downtime Rolling Updates (Priority: P1)

As a deployment, health checks ensure zero-downtime rolling updates by verifying pods are ready before routing traffic.

**Why this priority**: Critical for production deployments. Downtime is unacceptable.

**Independent Test**: Can be fully tested by deploying new version and verifying old pods remain until new pods pass health checks.

**Acceptance Scenarios**:

1. **Given** new version is deployed, **When** rolling update starts, **Then** old pods remain running until new pods are ready
2. **Given** new pod starts, **When** startup probe runs, **Then** pod is not marked ready until startup completes
3. **Given** pod is running, **When** liveness probe fails, **Then** Kubernetes restarts the pod
4. **Given** pod is running, **When** readiness probe fails, **Then** Kubernetes stops routing traffic to pod
5. **Given** rolling update completes, **When** all new pods are ready, **Then** old pods are terminated

---

### Edge Cases

- What happens when Helm chart has invalid YAML? → `helm install` fails with validation error before deployment
- What happens when Dapr control plane is not running? → Pods fail to start because Dapr sidecar cannot be injected
- What happens when referenced Secret doesn't exist? → Pods fail to start with "Secret not found" error
- What happens when resource requests exceed node capacity? → Pods remain in "Pending" state until resources available
- What happens when health check endpoint returns error? → Pod fails readiness check and doesn't receive traffic
- What happens when HPA metrics server is not installed? → HPA cannot scale and shows "unknown" metrics
- What happens when Ingress controller is not installed? → Ingress resource is created but no external access

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide Helm v4 charts for backend, frontend, notification-service, and recurring-service
- **FR-002**: All charts MUST include Dapr sidecar annotations (dapr.io/enabled: "true", dapr.io/app-id, dapr.io/app-port)
- **FR-003**: All charts MUST reference ConfigMaps for non-sensitive configuration
- **FR-004**: All charts MUST reference Secrets for sensitive data (DATABASE_URL, API keys)
- **FR-005**: All charts MUST define resource requests (minimum: 100m CPU, 128Mi memory)
- **FR-006**: All charts MUST define resource limits (default: 500m CPU, 512Mi memory)
- **FR-007**: All charts MUST include liveness probes for pod health monitoring
- **FR-008**: All charts MUST include readiness probes for traffic routing decisions
- **FR-009**: All charts MUST include startup probes for slow-starting applications
- **FR-010**: All charts MUST configure Horizontal Pod Autoscaling (HPA) with min 2, max 10 replicas
- **FR-011**: HPA MUST target 70% CPU utilization for scaling decisions
- **FR-012**: All health check endpoints MUST be /health for consistency
- **FR-013**: Charts MUST support configurable values for all environments (dev, staging, production)
- **FR-014**: Charts MUST work on both Minikube (local) and cloud Kubernetes (DOKS/GKE/AKS)
- **FR-015**: System MUST provide Ingress configuration with TLS support
- **FR-016**: Ingress MUST route / to frontend and /api to backend
- **FR-017**: All charts MUST pass `helm lint` validation
- **FR-018**: Charts MUST support rolling update strategy with zero downtime
- **FR-019**: Charts MUST be idempotent (can be reapplied safely with `helm upgrade`)
- **FR-020**: Charts MUST include proper labels and annotations for observability

### Key Entities

- **Helm Chart**: Package containing Kubernetes manifests and configuration templates
- **values.yaml**: Configuration file with default values for chart templates
- **Deployment**: Kubernetes resource managing pod replicas and rolling updates
- **Service**: Kubernetes resource exposing pods via stable network endpoint
- **ConfigMap**: Kubernetes resource storing non-sensitive configuration
- **Secret**: Kubernetes resource storing sensitive data (credentials, API keys)
- **HorizontalPodAutoscaler (HPA)**: Kubernetes resource managing automatic pod scaling
- **Ingress**: Kubernetes resource managing external HTTP/HTTPS access
- **Dapr Annotations**: Metadata enabling Dapr sidecar injection and configuration

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 4 services deploy successfully to Kubernetes via Helm
- **SC-002**: 100% of pods have Dapr sidecar containers running
- **SC-003**: Deployment time is under 3 minutes per service
- **SC-004**: Health checks pass for 100% of pods before receiving traffic
- **SC-005**: HPA scales pods within 30 seconds of CPU threshold breach
- **SC-006**: Rolling updates complete with zero downtime (99.9% uptime)
- **SC-007**: Charts work on both Minikube and cloud Kubernetes without modification
- **SC-008**: Configuration changes can be applied via values.yaml without template changes
- **SC-009**: All charts pass `helm lint` validation with zero errors
- **SC-010**: Ingress routes traffic correctly with TLS encryption

## Scope *(mandatory)*

### In Scope

- Helm v4 chart for backend service (FastAPI with MCP tools)
- Helm v4 chart for frontend service (Next.js)
- Helm v4 chart for notification-service (event consumer)
- Helm v4 chart for recurring-service (event consumer)
- Dapr sidecar annotations for all services
- ConfigMap configuration for non-sensitive data
- Secret references for sensitive data
- Resource requests and limits for all pods
- Health checks (liveness, readiness, startup) for all services
- Horizontal Pod Autoscaling (HPA) configuration
- Ingress configuration with TLS support
- values.yaml with configurable parameters
- Chart documentation (README.md per chart)

### Out of Scope

- Kubernetes cluster provisioning (assumed to exist)
- Dapr control plane installation (assumed to be installed)
- Secret creation (handled by CI/CD pipeline)
- ConfigMap creation (handled by CI/CD pipeline)
- Ingress controller installation (assumed to exist)
- Metrics server installation (required for HPA, assumed to exist)
- TLS certificate provisioning (handled by cert-manager separately)
- Monitoring and observability setup (separate feature)
- Database deployment (Neon PostgreSQL is external)
- Kafka deployment (Redpanda Cloud is external)

## Assumptions *(mandatory)*

1. **Kubernetes Cluster Exists**: Kubernetes 1.29+ cluster is provisioned (Minikube or cloud)
2. **Dapr Installed**: Dapr control plane v1.16.8+ is installed on cluster
3. **Helm v4 Installed**: Helm v4.1.0+ is installed on deployment machine
4. **Ingress Controller Exists**: Ingress controller (nginx, traefik) is installed on cluster
5. **Metrics Server Installed**: Metrics server is installed for HPA functionality
6. **Secrets Pre-Created**: Kubernetes secrets are created before chart deployment
7. **ConfigMaps Pre-Created**: Kubernetes configmaps are created before chart deployment
8. **Docker Images Exist**: Docker images for all services are built and pushed to registry
9. **Namespace Created**: Target namespace (e.g., "todo") exists before deployment
10. **Network Policies**: Cluster allows pod-to-pod communication for Dapr

## Dependencies *(mandatory)*

### Internal Dependencies

- **Docker Images**: Charts require Docker images for all services (separate feature)
- **Dapr Components**: Charts assume Dapr components are deployed (005-dapr-components)
- **Kubernetes Secrets**: Charts reference secrets that must be created by CI/CD
- **Kubernetes ConfigMaps**: Charts reference configmaps that must be created by CI/CD

### External Dependencies

- **Kubernetes Cluster**: Charts require Kubernetes 1.29+ cluster
- **Dapr Control Plane**: Charts require Dapr v1.16.8+ installed
- **Helm CLI**: Charts require Helm v4.1.0+ for deployment
- **Ingress Controller**: Ingress resource requires controller installed
- **Metrics Server**: HPA requires metrics server for CPU/memory metrics

## Non-Functional Requirements *(optional)*

### Performance

- Chart deployment time: < 3 minutes per service
- Pod startup time: < 30 seconds (including Dapr sidecar)
- Health check response time: < 100ms
- HPA scaling time: < 30 seconds from threshold breach
- Rolling update time: < 5 minutes for complete rollout

### Reliability

- Zero-downtime rolling updates (99.9% uptime)
- Automatic pod restart on liveness probe failure
- Automatic rollback on deployment failure
- HPA prevents resource exhaustion
- Health checks prevent traffic to unhealthy pods

### Scalability

- Horizontal scaling from 2 to 10 replicas per service
- HPA responds to CPU and memory metrics
- Independent scaling of each service
- Load balancing across pod replicas

### Portability

- Charts work on Minikube without modification
- Charts work on DOKS without modification
- Charts work on GKE without modification
- Charts work on AKS without modification
- Only environment-specific values: image registry, ingress host

## Chart Structure

### Directory Layout

```
k8s/charts/
├── backend/
│   ├── Chart.yaml
│   ├── values.yaml
│   ├── templates/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── hpa.yaml
│   │   ├── configmap.yaml
│   │   └── _helpers.tpl
│   └── README.md
├── frontend/
│   ├── Chart.yaml
│   ├── values.yaml
│   ├── templates/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── hpa.yaml
│   │   ├── configmap.yaml
│   │   └── _helpers.tpl
│   └── README.md
├── notification-service/
│   ├── Chart.yaml
│   ├── values.yaml
│   ├── templates/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── hpa.yaml
│   │   └── _helpers.tpl
│   └── README.md
├── recurring-service/
│   ├── Chart.yaml
│   ├── values.yaml
│   ├── templates/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── hpa.yaml
│   │   └── _helpers.tpl
│   └── README.md
└── ingress/
    ├── Chart.yaml
    ├── values.yaml
    ├── templates/
    │   └── ingress.yaml
    └── README.md
```

### values.yaml Structure

```yaml
replicaCount: 2

image:
  repository: registry.digitalocean.com/todo/backend
  tag: latest
  pullPolicy: IfNotPresent

service:
  type: ClusterIP
  port: 8000

resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    cpu: 500m
    memory: 512Mi

autoscaling:
  enabled: true
  minReplicas: 2
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70

dapr:
  enabled: true
  appId: backend-service
  appPort: 8000
  logLevel: info

healthCheck:
  path: /health
  port: 8000
  initialDelaySeconds: 10
  periodSeconds: 10
  timeoutSeconds: 5
  failureThreshold: 3

env:
  - name: ENVIRONMENT
    value: production
  - name: LOG_LEVEL
    value: info

secrets:
  - name: DATABASE_URL
    secretName: backend-secrets
    secretKey: DATABASE_URL
  - name: COHERE_API_KEY
    secretName: backend-secrets
    secretKey: COHERE_API_KEY
```

## Deployment Instructions

### Prerequisites

1. Kubernetes cluster running (Minikube or cloud)
2. Dapr control plane installed: `dapr init -k`
3. Helm v4 installed: `helm version`
4. Namespace created: `kubectl create namespace todo`
5. Secrets created: `kubectl create secret generic backend-secrets --from-literal=DATABASE_URL=... -n todo`

### Deploy Charts

```bash
# Deploy backend
helm install backend ./k8s/charts/backend -n todo

# Deploy frontend
helm install frontend ./k8s/charts/frontend -n todo

# Deploy notification-service
helm install notification-service ./k8s/charts/notification-service -n todo

# Deploy recurring-service
helm install recurring-service ./k8s/charts/recurring-service -n todo

# Deploy ingress
helm install ingress ./k8s/charts/ingress -n todo
```

### Verify Deployment

```bash
# Check releases
helm list -n todo

# Check pods
kubectl get pods -n todo

# Check Dapr sidecars
kubectl get pods -n todo -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].name}{"\n"}{end}'

# Check HPA
kubectl get hpa -n todo

# Check ingress
kubectl get ingress -n todo
```

### Update Configuration

```bash
# Update with custom values
helm upgrade backend ./k8s/charts/backend -n todo -f custom-values.yaml

# Rollback if needed
helm rollback backend -n todo
```
