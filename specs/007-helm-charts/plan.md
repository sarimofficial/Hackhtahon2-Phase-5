# Implementation Plan: Helm v4 Charts for Kubernetes Deployment

**Feature**: Helm v4 Charts for Phase V Services
**Spec**: [specs/007-helm-charts/spec.md](./spec.md)
**Branch**: `007-helm-charts`
**Created**: 2026-02-06

## Technical Context

### What We're Building
Helm v4 charts for deploying all Phase V services to Kubernetes:
- **backend**: FastAPI with MCP tools and event publishing
- **frontend**: Next.js with ChatKit UI
- **notification-service**: Event consumer for notifications
- **recurring-service**: Event consumer for recurring tasks
- **ingress**: TLS-enabled ingress for external access

### Technology Stack
- **Helm**: v4.1.0+ for Kubernetes package management
- **Kubernetes**: 1.29+ for container orchestration
- **Dapr**: v1.16.8+ sidecar annotations for all services
- **ConfigMaps**: Non-sensitive configuration
- **Secrets**: Sensitive credentials (DATABASE_URL, API keys)
- **HPA**: Horizontal Pod Autoscaler for automatic scaling

### Key Technical Decisions

**Decision 1: Chart Organization**
- **Choice**: Separate chart per service (5 charts total)
- **Rationale**: Independent versioning, deployment, and scaling per service
- **Alternatives**: Umbrella chart, single monolithic chart
- **Tradeoffs**: Management overhead vs flexibility, complexity vs simplicity

**Decision 2: values.yaml Structure**
- **Choice**: Hierarchical structure with sensible defaults
- **Rationale**: Environment-specific overrides, clear organization, minimal required values
- **Alternatives**: Flat structure, separate values per environment
- **Tradeoffs**: Nesting depth vs clarity, defaults vs explicit configuration

**Decision 3: Dapr Sidecar Configuration**
- **Choice**: Annotations in Deployment template (not separate component)
- **Rationale**: Standard Dapr pattern, automatic sidecar injection by Dapr control plane
- **Alternatives**: Manual sidecar container, init containers
- **Tradeoffs**: Dapr dependency vs manual control, simplicity vs flexibility

**Decision 4: Secret Management**
- **Choice**: Reference existing Kubernetes secrets (not create in chart)
- **Rationale**: Secrets created separately via CI/CD, not stored in Helm charts
- **Alternatives**: Sealed secrets, external secrets operator, chart-managed secrets
- **Tradeoffs**: Security vs convenience, separation of concerns vs all-in-one

**Decision 5: Resource Allocation**
- **Choice**: Conservative defaults (100m CPU, 128Mi memory requests)
- **Rationale**: Works on Minikube and cloud, prevents resource exhaustion
- **Alternatives**: Aggressive defaults, no defaults (required values)
- **Tradeoffs**: Resource utilization vs safety, performance vs cost

**Decision 6: HPA Configuration**
- **Choice**: CPU-based autoscaling (min 2, max 10, target 70%)
- **Rationale**: Simple, reliable, works without custom metrics
- **Alternatives**: Memory-based, custom metrics, no autoscaling
- **Tradeoffs**: Simplicity vs sophistication, CPU vs memory pressure

### Dependencies
- **External**: Kubernetes cluster, Dapr control plane, Ingress controller, Metrics server
- **Internal**: Docker images built and pushed, Kubernetes secrets created, Dapr components deployed
- **Blocking**: Namespace created, RBAC configured

### Unknowns & Research Needed
- ✅ Helm v4 template syntax (confirmed: compatible with v3, new features available)
- ✅ Dapr annotation format (confirmed: dapr.io/enabled, dapr.io/app-id, dapr.io/app-port)
- ✅ HPA API version (confirmed: autoscaling/v2 for Kubernetes 1.23+)
- ✅ Ingress API version (confirmed: networking.k8s.io/v1 for Kubernetes 1.19+)

## Constitution Check

### Principle Compliance

**I. Spec-Driven Development**: ✅ PASS
- Comprehensive specification exists at specs/007-helm-charts/spec.md
- All 5 user stories defined with acceptance criteria
- 20 functional requirements documented

**II. Prompt History Records**: ✅ PASS
- PHR created: history/prompts/helm-charts/1-create-helm-charts-specification.spec.prompt.md

**III. Architecture Decision Records**: ⚠️ PENDING
- Significant decisions identified (chart organization, values structure, resource allocation)
- Recommendation: Create ADR for "Helm Chart Architecture and Deployment Strategy"

**IV. Technology Stack Compliance**: ✅ PASS
- Helm v4.1.0+ as specified
- Kubernetes 1.29+ compatibility
- Dapr v1.16.8+ sidecar annotations
- ConfigMaps and Secrets for configuration

**V. Test-First Development**: ✅ APPLICABLE
- Chart validation tests (helm lint)
- Template rendering tests (helm template)
- Deployment tests (helm install --dry-run)
- Integration tests (deploy and verify)

**VI. Clean Code and Simplicity**: ✅ PASS
- Standard Helm chart structure
- Clear template organization
- Sensible defaults in values.yaml
- Minimal required configuration

**VII. Human as Tool Strategy**: ✅ PASS
- No ambiguous requirements remain
- All technical decisions documented with rationale

**VIII. Monorepo Organization**: ✅ PASS
- Charts in k8s/charts/ directory
- Separate chart per service
- Shared _helpers.tpl for common templates

### Phase V Specific Compliance

**Cloud Kubernetes Standards**: ✅ PASS
- Separate charts for each service
- Configurable values for all environments
- Resource requests and limits defined
- Health checks (liveness, readiness, startup)
- Horizontal Pod Autoscaling configured
- Ingress configuration with TLS

**Dapr Integration Standards**: ✅ PASS
- Dapr sidecar annotations in all service charts
- dapr.io/enabled: "true" on all deployments
- dapr.io/app-id unique per service
- dapr.io/app-port configured correctly
- dapr.io/log-level set to "info"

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
- Helm v4 supports all required features
- Kubernetes 1.29+ supports all resources
- Dapr sidecar injection well-documented
- HPA and Ingress are standard Kubernetes features

**Gate 4: Dependency Clarity**: ✅ PASS
- Docker images must be built first
- Kubernetes secrets must be created before deployment
- Dapr components must be deployed before services
- Namespace must exist before chart installation

## Phase 0: Research & Decisions

### Research Completed

**R1: Helm v4 Features**
- **Finding**: Helm v4 is backward compatible with v3 charts
- **New Features**: Improved dependency management, better error messages
- **Template Syntax**: Same as v3 (Go templates)
- **Chart.yaml**: apiVersion: v2 (same as v3)

**R2: Dapr Sidecar Annotations**
- **Finding**: Dapr control plane injects sidecar based on annotations
- **Required Annotations**:
  - `dapr.io/enabled: "true"` - Enable Dapr sidecar
  - `dapr.io/app-id: "<service-name>"` - Unique app identifier
  - `dapr.io/app-port: "<port>"` - Application listening port
- **Optional Annotations**:
  - `dapr.io/log-level: "info"` - Logging level
  - `dapr.io/config: "<config-name>"` - Dapr configuration

**R3: Kubernetes Resource Sizing**
- **Finding**: Conservative defaults work on Minikube and cloud
- **Recommendations**:
  - Requests: 100m CPU, 128Mi memory (minimum for scheduling)
  - Limits: 500m CPU, 512Mi memory (prevent resource exhaustion)
  - HPA: min 2 (high availability), max 10 (cost control)

**R4: Health Check Best Practices**
- **Finding**: Three types of probes serve different purposes
- **Liveness**: Restart pod if unhealthy (checks if app is alive)
- **Readiness**: Stop routing traffic if not ready (checks if app can serve requests)
- **Startup**: Delay liveness checks during slow startup (prevents premature restarts)

### Decisions Finalized

**D1: Chart Directory Structure**
- **Decision**: Standard Helm chart structure per service
- **Structure**:
  ```
  k8s/charts/<service>/
  ├── Chart.yaml
  ├── values.yaml
  ├── templates/
  │   ├── deployment.yaml
  │   ├── service.yaml
  │   ├── hpa.yaml
  │   ├── configmap.yaml (optional)
  │   └── _helpers.tpl
  └── README.md
  ```
- **Rationale**: Standard structure, familiar to Helm users, clear organization

**D2: values.yaml Defaults**
- **Decision**: Provide sensible defaults for all values
- **Required Values**: image.repository, image.tag
- **Optional Values**: Everything else has defaults
- **Rationale**: Minimal configuration required, easy to get started

**D3: Template Naming Convention**
- **Decision**: Use fullname helper for all resource names
- **Format**: `{{ include "<chart>.fullname" . }}`
- **Example**: `backend-7d8f9c-abc123`
- **Rationale**: Unique names, supports multiple releases, standard pattern

**D4: ConfigMap vs Secret**
- **Decision**: ConfigMap for non-sensitive, Secret for sensitive
- **ConfigMap**: ENVIRONMENT, LOG_LEVEL, FEATURE_FLAGS
- **Secret**: DATABASE_URL, API_KEYS, TOKENS
- **Rationale**: Security best practice, clear separation

**D5: Ingress Configuration**
- **Decision**: Separate ingress chart for shared ingress
- **Rationale**: Single ingress for all services, shared TLS certificate
- **Alternatives**: Ingress per service (more complex, more certificates)

## Phase 1: Design & Contracts

### Chart Structure

**Backend Chart** (`k8s/charts/backend/`):
```yaml
# Chart.yaml
apiVersion: v2
name: backend
description: FastAPI backend with MCP tools
type: application
version: 1.0.0
appVersion: "1.0.0"

# values.yaml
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
  - name: BETTER_AUTH_SECRET
    secretName: backend-secrets
    secretKey: BETTER_AUTH_SECRET
```

**Deployment Template** (`templates/deployment.yaml`):
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ include "backend.fullname" . }}
  labels:
    {{- include "backend.labels" . | nindent 4 }}
spec:
  {{- if not .Values.autoscaling.enabled }}
  replicas: {{ .Values.replicaCount }}
  {{- end }}
  selector:
    matchLabels:
      {{- include "backend.selectorLabels" . | nindent 6 }}
  template:
    metadata:
      annotations:
        {{- if .Values.dapr.enabled }}
        dapr.io/enabled: "true"
        dapr.io/app-id: {{ .Values.dapr.appId }}
        dapr.io/app-port: "{{ .Values.dapr.appPort }}"
        dapr.io/log-level: {{ .Values.dapr.logLevel }}
        {{- end }}
      labels:
        {{- include "backend.selectorLabels" . | nindent 8 }}
    spec:
      containers:
      - name: {{ .Chart.Name }}
        image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
        imagePullPolicy: {{ .Values.image.pullPolicy }}
        ports:
        - name: http
          containerPort: {{ .Values.service.port }}
          protocol: TCP
        env:
        {{- range .Values.env }}
        - name: {{ .name }}
          value: {{ .value | quote }}
        {{- end }}
        {{- range .Values.secrets }}
        - name: {{ .name }}
          valueFrom:
            secretKeyRef:
              name: {{ .secretName }}
              key: {{ .secretKey }}
        {{- end }}
        livenessProbe:
          httpGet:
            path: {{ .Values.healthCheck.path }}
            port: {{ .Values.healthCheck.port }}
          initialDelaySeconds: {{ .Values.healthCheck.initialDelaySeconds }}
          periodSeconds: {{ .Values.healthCheck.periodSeconds }}
          timeoutSeconds: {{ .Values.healthCheck.timeoutSeconds }}
          failureThreshold: {{ .Values.healthCheck.failureThreshold }}
        readinessProbe:
          httpGet:
            path: {{ .Values.healthCheck.path }}
            port: {{ .Values.healthCheck.port }}
          initialDelaySeconds: {{ .Values.healthCheck.initialDelaySeconds }}
          periodSeconds: {{ .Values.healthCheck.periodSeconds }}
          timeoutSeconds: {{ .Values.healthCheck.timeoutSeconds }}
          failureThreshold: {{ .Values.healthCheck.failureThreshold }}
        startupProbe:
          httpGet:
            path: {{ .Values.healthCheck.path }}
            port: {{ .Values.healthCheck.port }}
          initialDelaySeconds: 0
          periodSeconds: 5
          timeoutSeconds: 5
          failureThreshold: 30
        resources:
          {{- toYaml .Values.resources | nindent 12 }}
```

**HPA Template** (`templates/hpa.yaml`):
```yaml
{{- if .Values.autoscaling.enabled }}
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: {{ include "backend.fullname" . }}
  labels:
    {{- include "backend.labels" . | nindent 4 }}
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: {{ include "backend.fullname" . }}
  minReplicas: {{ .Values.autoscaling.minReplicas }}
  maxReplicas: {{ .Values.autoscaling.maxReplicas }}
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: {{ .Values.autoscaling.targetCPUUtilizationPercentage }}
{{- end }}
```

**Helpers Template** (`templates/_helpers.tpl`):
```yaml
{{/*
Expand the name of the chart.
*/}}
{{- define "backend.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
*/}}
{{- define "backend.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "backend.labels" -}}
helm.sh/chart: {{ include "backend.chart" . }}
{{ include "backend.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "backend.selectorLabels" -}}
app.kubernetes.io/name: {{ include "backend.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}
```

### Ingress Chart

**Ingress values.yaml**:
```yaml
ingress:
  enabled: true
  className: nginx
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
  hosts:
    - host: todo.example.com
      paths:
        - path: /
          pathType: Prefix
          service: frontend
          port: 3000
        - path: /api
          pathType: Prefix
          service: backend
          port: 8000
  tls:
    - secretName: todo-tls
      hosts:
        - todo.example.com
```

### Validation Rules

**Chart Validation**:
- Chart.yaml must have apiVersion: v2
- Chart.yaml must have name, version, appVersion
- values.yaml must have all required fields
- Templates must use helpers for names and labels
- All resources must have proper labels

**Deployment Validation**:
- Dapr annotations must be present if dapr.enabled
- Health checks must be configured
- Resource requests and limits must be set
- Secrets must reference existing Kubernetes secrets

**HPA Validation**:
- minReplicas must be >= 1
- maxReplicas must be > minReplicas
- targetCPUUtilizationPercentage must be 1-100
- Metrics server must be installed

## Phase 2: Implementation Tasks

### Task Breakdown

**Chart Creation Tasks** (per service):
1. Create chart directory structure
2. Create Chart.yaml with metadata
3. Create values.yaml with defaults
4. Create deployment.yaml template
5. Create service.yaml template
6. Create hpa.yaml template
7. Create configmap.yaml template (if needed)
8. Create _helpers.tpl with common templates
9. Create README.md with usage instructions

**Backend Chart Tasks** (9 tasks):
10-18. Create backend chart with all templates

**Frontend Chart Tasks** (9 tasks):
19-27. Create frontend chart with all templates

**Notification Service Chart Tasks** (9 tasks):
28-36. Create notification-service chart with all templates

**Recurring Service Chart Tasks** (9 tasks):
37-45. Create recurring-service chart with all templates

**Ingress Chart Tasks** (5 tasks):
46. Create ingress chart directory
47. Create ingress Chart.yaml
48. Create ingress values.yaml
49. Create ingress.yaml template
50. Create ingress README.md

**Validation Tasks**:
51. Run helm lint on all charts
52. Run helm template on all charts
53. Run helm install --dry-run on all charts
54. Validate Dapr annotations
55. Validate resource limits
56. Validate health checks

**Testing Tasks**:
57. Deploy backend chart to Minikube
58. Deploy frontend chart to Minikube
59. Deploy notification-service chart to Minikube
60. Deploy recurring-service chart to Minikube
61. Deploy ingress chart to Minikube
62. Verify all pods are running
63. Verify Dapr sidecars are injected
64. Verify HPA is working
65. Verify ingress routing

**Documentation Tasks**:
66. Document chart installation process
67. Document values.yaml customization
68. Document Helm upgrade process
69. Document rollback procedures
70. Create troubleshooting guide

### Dependencies Between Tasks
- Tasks 1-9 (Chart Structure) must complete before service-specific charts
- Tasks 10-45 (Service Charts) can run in parallel
- Tasks 46-50 (Ingress) can run in parallel with service charts
- Tasks 51-56 (Validation) depend on all charts being created
- Tasks 57-65 (Testing) depend on validation passing
- Tasks 66-70 (Documentation) can run in parallel with testing

### Estimated Complexity
- **Chart Creation**: Medium (repetitive but straightforward)
- **Template Development**: Medium (Go template syntax, Helm helpers)
- **Validation**: Low (automated tools)
- **Testing**: High (deployment, verification, troubleshooting)
- **Documentation**: Medium (comprehensive examples needed)

## Next Steps

1. **Create ADR**: Document Helm chart architecture decisions
2. **Run `/sp.tasks`**: Generate detailed task list with test cases
3. **Create Chart Structure**: Set up directory structure for all charts
4. **Develop Templates**: Create deployment, service, HPA templates
5. **Validate Charts**: Run helm lint and template rendering
6. **Test on Minikube**: Deploy all charts locally
7. **Document Usage**: Create installation and upgrade guides

## Success Criteria

- ✅ All 5 Helm charts created (backend, frontend, notification, recurring, ingress)
- ✅ All charts pass helm lint validation
- ✅ All charts render templates correctly
- ✅ All charts deploy successfully to Minikube
- ✅ All pods have Dapr sidecar containers (2/2 ready)
- ✅ Health checks pass for all services
- ✅ HPA scales pods based on CPU usage
- ✅ Ingress routes traffic correctly
- ✅ Charts work on both Minikube and cloud Kubernetes
- ✅ Documentation complete and accurate
- ✅ Ready for CI/CD integration

## Notes

- Charts are environment-agnostic (use values.yaml for customization)
- Secrets must be created separately (not managed by Helm)
- Dapr control plane must be installed before deploying charts
- Metrics server required for HPA functionality
- Ingress controller required for external access
- Charts support rolling updates with zero downtime
- Resource limits prevent resource exhaustion
- Health checks ensure traffic only routes to ready pods
