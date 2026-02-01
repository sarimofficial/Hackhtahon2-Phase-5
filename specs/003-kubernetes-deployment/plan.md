# Implementation Plan: Phase IV - Local Kubernetes Deployment

**Branch**: `003-kubernetes-deployment` | **Date**: 2026-01-30 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/003-kubernetes-deployment/spec.md`

**Note**: This plan orchestrates the complete containerization and Kubernetes deployment of the Phase III AI Todo Chatbot using pure agentic workflow with AI DevOps tools (Gordon, kubectl-ai, kagent).

## Summary

**Primary Requirement**: Deploy the Phase III AI Todo Chatbot (Next.js frontend + FastAPI backend + Cohere-powered natural language interface) to a local Minikube Kubernetes cluster with production-grade containerization, orchestration, observability, and resilience.

**Technical Approach**:
1. **Containerization-First**: Use Gordon AI (Docker AI assistant) for intelligent Dockerfile generation with fallback to Docker Engineer Agent for ultra-optimized multi-stage builds
2. **AI-Generated Infrastructure**: Leverage kubectl-ai for initial Kubernetes manifest generation, then kagent for resource optimization and probe hardening
3. **Helm-Based Deployment**: Convert AI-generated manifests to parameterized Helm charts for repeatable, configurable deployments
4. **Production-Hardened**: Implement comprehensive health checks, resource limits, secrets management, and self-healing capabilities
5. **Demo-Perfect**: Create validation scripts, demo assets (screenshots, logs, "deploy-break-heal" demonstration), and comprehensive documentation for hackathon judges

**Success Metrics**:
- Docker images < 200MB (frontend), < 150MB (backend)
- Deployment time < 15 minutes on fresh Minikube
- All pods Running within 60 seconds
- 100% Phase III functional parity
- Automatic recovery < 30 seconds
- Zero secrets in version control
- 3+ documented AI DevOps operations

## Technical Context

**Containerization Stack**:
- **Docker**: Multi-stage builds with Alpine/slim base images
- **Gordon AI**: Docker AI assistant for intelligent Dockerfile generation (region-dependent, fallback to manual)
- **Base Images**: node:20-alpine (frontend), python:3.13-slim (backend)
- **Image Registry**: Local Minikube image cache (no external registry required)

**Orchestration Stack**:
- **Kubernetes**: Minikube v1.32+ with Docker driver
- **Helm**: v3.13+ for package management
- **kubectl**: v1.28+ for cluster operations
- **kubectl-ai**: AI-powered Kubernetes CLI (optional but recommended)
- **kagent**: AI agent for cluster management and troubleshooting (optional but recommended)

**Application Stack** (Phase III - Already Implemented):
- **Frontend**: Next.js 16+ (App Router), TypeScript, Tailwind CSS, OpenAI ChatKit
- **Backend**: Python 3.13+, FastAPI, SQLModel, Cohere API, MCP Server
- **Database**: Neon Serverless PostgreSQL (external, not containerized)
- **Authentication**: Better Auth with JWT

**Infrastructure Configuration**:
- **Minikube Resources**: 4 CPUs, 8GB RAM (enhanced from minimum 2 CPUs, 4GB for realistic chatbot performance)
- **Minikube Driver**: Docker (cross-platform compatibility)
- **Addons**: ingress (enabled), dashboard (enabled), metrics-server (enabled)
- **Networking**: Ingress for production-like access + kubectl port-forward for development

**Deployment Artifacts**:
- **Dockerfiles**: `docker/frontend.Dockerfile`, `docker/backend.Dockerfile`
- **Helm Charts**: `charts/frontend/`, `charts/backend/`
- **Kubernetes Manifests**: `k8s/` (AI-generated reference manifests)
- **Secrets Management**: Kubernetes Secrets (not committed), documented creation procedures

**Performance Goals**:
- Docker image build time: < 5 minutes per service
- Container startup time: < 30 seconds per service
- Pod scheduling time: < 60 seconds from Helm install
- Health check response time: < 100ms
- Resource utilization: CPU < 500m (frontend), < 1000m (backend); Memory < 512Mi (frontend), < 1Gi (backend)

**Constraints**:
- Local deployment only (no cloud infrastructure)
- External database (Neon PostgreSQL remains hosted)
- No CI/CD automation (manual deployment workflow)
- Minikube cluster must fit on laptop (8GB RAM total allocation)
- All secrets must be injected at runtime (never embedded in images)
- Zero manual YAML writing (all manifests AI-generated or Helm-templated)

**Scale/Scope**:
- 2 containerized services (frontend, backend)
- 2 Helm charts with full parameterization
- 4-6 Kubernetes resource types per service (Deployment, Service, ConfigMap, Secret, optional Ingress)
- 3+ documented AI DevOps operations
- Complete demo-ready deployment in < 15 minutes

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### ✅ Spec-Driven Development (Principle I)
- **Status**: PASS
- **Evidence**: Complete specification exists at `specs/003-kubernetes-deployment/spec.md` with 5 prioritized user stories, 20 functional requirements, 10 success criteria, and quality validation checklist (14/14 passed)
- **Compliance**: All deployment infrastructure will be generated from specifications via specialized agents (Docker Engineer, Helm Chart Engineer, Kubernetes Deploy Agent)

### ✅ Technology Stack Compliance (Principle IV)
- **Status**: PASS
- **Phase IV Mandated Stack**: Docker, Minikube, Helm 3+, kubectl-ai/kagent
- **Compliance**: Plan uses exact Phase IV stack - Docker with multi-stage builds, Minikube with Docker driver, Helm charts, AI DevOps tools (Gordon, kubectl-ai, kagent)
- **No Substitutions**: All mandated technologies present, no unauthorized alternatives

### ✅ Test-First Development (Principle V)
- **Status**: PASS
- **Testing Strategy**:
  - Container testing: Build and run locally before Minikube deployment
  - Integration testing: Verify Phase III functionality in containerized environment
  - Deployment testing: Validate Helm charts with `helm lint` and `helm template --dry-run`
  - Health check testing: Verify liveness/readiness probes respond correctly
  - Resilience testing: Kill pods and verify automatic recovery
  - End-to-end testing: Complete chatbot workflow validation
- **Compliance**: All deployment artifacts tested before production use

### ✅ Clean Code and Simplicity (Principle VI)
- **Status**: PASS
- **Simplicity**:
  - No over-engineering: Only containerizing existing Phase III application, not adding new features
  - Minimal abstractions: Direct Dockerfile → Image → Helm Chart → Deployment flow
  - Clear structure: Separate directories for docker/, charts/, k8s/
  - No premature optimization: Start with working deployment, optimize based on metrics
- **Security**: Non-root users, no embedded secrets, proper .gitignore, documented secret creation

### ✅ Monorepo Organization (Principle VIII)
- **Status**: PASS
- **Structure Compliance**: Plan adds Phase IV directories to existing monorepo:
  - `docker/` for Dockerfiles (new)
  - `charts/` for Helm charts (new)
  - `k8s/` for reference manifests (new)
  - `specs/003-kubernetes-deployment/` for deployment specs (new)
  - Preserves existing `frontend/`, `backend/`, `specs/` structure
- **No New Projects**: Reuses existing frontend and backend codebases

### ⚠️ Human as Tool Strategy (Principle VII)
- **Status**: CONDITIONAL PASS
- **Clarifications Needed**: None - all architectural decisions documented in this plan
- **User Decisions Captured**:
  - Docker Strategy: Gordon-first with Docker Engineer fallback
  - Helm Generation: kubectl-ai initial + kagent refinement
  - Minikube Resources: 4 CPUs, 8GB RAM (enhanced)
  - Networking: Ingress enabled + port-forward fallback
  - Timeline: 24-48 hours with parallel agent execution
- **Invocation Points**: Agents will surface issues during implementation (e.g., Gordon unavailable, resource constraints, deployment failures)

### ✅ Prompt History Records (Principle II)
- **Status**: PASS
- **Compliance**: PHR will be created for this planning session in `history/prompts/kubernetes-deployment/002-phase-iv-deployment-plan.plan.prompt.md`

### ✅ Architecture Decision Records (Principle III)
- **Status**: PASS - ADR Required
- **Significant Decisions Detected**:
  1. **Docker Strategy**: Gordon AI vs manual Dockerfile creation (AI-first approach with fallback)
  2. **Helm Chart Generation**: kubectl-ai + kagent workflow vs manual YAML (AI-generated infrastructure)
  3. **Minikube Resource Allocation**: 8GB RAM vs 4GB minimum (performance vs compatibility tradeoff)
  4. **Ingress vs Port-Forward**: Production-like Ingress vs simple port-forward (demo quality vs simplicity)
- **ADR Recommendation**: Create `history/adr/004-phase-iv-ai-first-deployment-strategy.md` documenting the AI-first infrastructure approach and resource allocation decisions

### Summary: All Gates PASS ✅
- No constitutional violations
- All principles satisfied
- Ready to proceed to Phase 0 research

## Project Structure

### Documentation (this feature)

```text
specs/003-kubernetes-deployment/
├── spec.md                    # Feature specification (COMPLETE)
├── plan.md                    # This file - implementation plan (IN PROGRESS)
├── research.md                # Phase 0 output - AI DevOps tools research (PENDING)
├── data-model.md              # Phase 1 output - deployment entity model (PENDING)
├── quickstart.md              # Phase 1 output - deployment guide (PENDING)
├── contracts/                 # Phase 1 output - deployment contracts (PENDING)
│   ├── docker-build.yaml      # Docker build contract
│   ├── helm-values.yaml       # Helm values schema
│   └── k8s-resources.yaml     # Kubernetes resource specifications
├── tasks.md                   # Phase 2 output - /sp.tasks command (NOT created by /sp.plan)
└── checklists/
    └── requirements.md        # Spec quality checklist (COMPLETE)
```

### Source Code (repository root)

```text
# Monorepo structure with Phase IV additions

# Existing Phase III Application (NO CHANGES)
frontend/
├── src/
│   ├── app/                   # Next.js App Router
│   ├── components/            # React components including ChatKit
│   └── lib/                   # Client utilities
├── package.json
├── tsconfig.json
└── CLAUDE.md                  # Frontend agent guidance

backend/
├── src/
│   ├── main.py               # FastAPI application entry
│   ├── routes/               # API endpoints including /chat
│   ├── models/               # SQLModel database models
│   ├── mcp_server/           # MCP tools for chatbot
│   └── services/             # Business logic
├── pyproject.toml
├── uv.lock
└── CLAUDE.md                 # Backend agent guidance

# NEW: Phase IV Deployment Infrastructure
docker/
├── frontend.Dockerfile        # Multi-stage Next.js container (PENDING)
├── backend.Dockerfile         # Multi-stage FastAPI container (PENDING)
├── .dockerignore.frontend     # Frontend build exclusions (PENDING)
├── .dockerignore.backend      # Backend build exclusions (PENDING)
└── README.md                  # Docker build instructions (PENDING)

charts/
├── frontend/                  # Frontend Helm chart (PENDING)
│   ├── Chart.yaml            # Chart metadata
│   ├── values.yaml           # Configurable parameters
│   ├── templates/
│   │   ├── deployment.yaml   # Pod specification
│   │   ├── service.yaml      # Service endpoint
│   │   ├── configmap.yaml    # Non-sensitive config
│   │   ├── secret.yaml       # Sensitive data template
│   │   └── ingress.yaml      # Optional external access
│   └── README.md             # Chart documentation
└── backend/                   # Backend Helm chart (PENDING)
    ├── Chart.yaml
    ├── values.yaml
    ├── templates/
    │   ├── deployment.yaml
    │   ├── service.yaml
    │   ├── configmap.yaml
    │   ├── secret.yaml
    │   └── ingress.yaml
    └── README.md

k8s/
├── ai-generated/              # Reference manifests from kubectl-ai/kagent (PENDING)
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml
│   ├── backend-deployment.yaml
│   └── backend-service.yaml
├── secrets/                   # Secret creation scripts (NOT COMMITTED)
│   ├── .gitignore            # Ignore all secrets
│   ├── create-secrets.sh     # Secret creation script
│   └── README.md             # Secret management guide
└── README.md                  # Kubernetes deployment guide

# NEW: Phase IV Documentation
specs/deployment/              # Deployment specifications (PENDING)
├── docker.md                 # Dockerfile specifications
├── helm.md                   # Helm chart specifications
└── minikube.md               # Minikube setup guide

# NEW: Phase IV Demo Assets
demo/                          # Hackathon demonstration materials (PENDING)
├── screenshots/              # Deployment screenshots
│   ├── 01-docker-build.png
│   ├── 02-minikube-dashboard.png
│   ├── 03-pods-running.png
│   └── 04-chatbot-working.png
├── logs/                     # Sample logs
│   ├── deployment-success.log
│   └── ai-devops-operations.log
├── deploy-break-heal.sh      # Demo script: deploy → break → auto-heal
└── README.md                 # Demo guide for judges

# Existing Project Root Files (UPDATED)
CLAUDE.md                      # Root agent guidance (UPDATE with Phase IV)
README.md                      # Project documentation (UPDATE with deployment)
.gitignore                     # Ignore secrets, k8s/secrets/ (UPDATE)
```

**Structure Decision**: This is a **web application monorepo** (Option 2) with Phase IV deployment infrastructure additions. The existing `frontend/` and `backend/` directories remain unchanged. All deployment artifacts are organized in new top-level directories (`docker/`, `charts/`, `k8s/`, `demo/`) to maintain clear separation between application code and infrastructure code.

## Complexity Tracking

> **No violations detected - this section is empty**

All constitutional principles pass without justification needed. The deployment infrastructure follows the simplest viable approach: containerize existing applications, generate Helm charts, deploy to Minikube. No over-engineering, no unnecessary abstractions.

---

## Phase 0: Outline & Research

**Objective**: Resolve all technical unknowns and establish best practices for AI-first Kubernetes deployment.

**Prerequisites**: Constitution Check PASS (✅ Complete)

**Output**: `research.md` with all decisions documented

### Research Tasks

#### R1: Gordon AI Docker Assistant Evaluation
**Question**: Is Gordon AI available in the current region? What are the capabilities and limitations?

**Research Actions**:
1. Check Gordon AI availability: `docker help` or Docker Desktop settings
2. Test Gordon with sample prompt: "Generate a multi-stage Dockerfile for Next.js 16"
3. Evaluate output quality: layer optimization, security practices, size efficiency
4. Document fallback strategy if unavailable

**Decision Criteria**:
- If Gordon available and produces quality output → Use Gordon-first strategy
- If Gordon unavailable or region-locked → Use Docker Engineer Agent with best-practice templates

**Expected Outcome**: Clear Docker strategy documented with example commands

#### R2: kubectl-ai and kagent Installation & Capabilities
**Question**: How to install and use kubectl-ai/kagent for AI-assisted Kubernetes operations?

**Research Actions**:
1. kubectl-ai installation: Check npm/pip/brew availability, installation steps
2. kagent installation: Check installation methods, prerequisites
3. Test kubectl-ai: "Generate deployment for sample-app with 2 replicas"
4. Test kagent: "Diagnose cluster health" or "Optimize resource allocation"
5. Evaluate manifest quality: syntax correctness, best practices, completeness

**Decision Criteria**:
- If both available → Use kubectl-ai for generation, kagent for optimization
- If only one available → Use available tool for all operations
- If neither available → Use manual Helm chart creation with best-practice templates

**Expected Outcome**: AI DevOps tool installation guide and usage patterns

#### R3: Minikube Resource Allocation Best Practices
**Question**: What resource allocation provides optimal performance for chatbot deployment without overwhelming laptop?

**Research Actions**:
1. Review Minikube documentation for resource recommendations
2. Calculate resource needs: Frontend (Node.js) + Backend (Python/FastAPI) + Overhead
3. Test different configurations: 4GB vs 8GB RAM, 2 CPUs vs 4 CPUs
4. Measure startup time, pod scheduling time, application responsiveness

**Decision Criteria**:
- Minimum viable: 2 CPUs, 4GB RAM (constitution minimum)
- Recommended: 4 CPUs, 8GB RAM (user preference for realistic performance)
- Maximum: Based on laptop capabilities

**Expected Outcome**: Minikube start command with justified resource allocation

#### R4: Ingress vs Port-Forward Trade-offs
**Question**: Should we enable Ingress addon for production-like access or use simple port-forwarding?

**Research Actions**:
1. Compare Ingress benefits: production-like URLs, load balancing, TLS termination
2. Compare port-forward benefits: simplicity, no addon dependencies, faster setup
3. Evaluate demo impact: judge perception of production-readiness
4. Test Ingress setup time and complexity

**Decision Criteria**:
- Ingress if: Demo requires production-like access, time permits setup
- Port-forward if: Simplicity prioritized, time constrained
- Hybrid: Enable Ingress, document both access methods

**Expected Outcome**: Networking strategy with setup instructions for both methods

#### R5: Health Check Endpoint Implementation
**Question**: What health check endpoints need to be added to Phase III applications?

**Research Actions**:
1. Review Next.js health check patterns: `/api/health` or `/health`
2. Review FastAPI health check patterns: `/health` or `/healthz`
3. Define liveness check: Application is running (simple 200 OK)
4. Define readiness check: Application is ready to serve traffic (DB connected, dependencies available)
5. Identify code changes needed in frontend and backend

**Decision Criteria**:
- Liveness: Simple endpoint returning 200 OK (no dependencies)
- Readiness: Check critical dependencies (database, external APIs)
- Standard paths: `/health` for liveness, `/ready` for readiness

**Expected Outcome**: Health check endpoint specifications for both services

#### R6: Helm Chart Best Practices for Multi-Service Deployment
**Question**: How to structure Helm charts for frontend + backend with shared configuration?

**Research Actions**:
1. Review Helm chart patterns: separate charts vs umbrella chart
2. Evaluate dependency management: Chart.yaml dependencies vs manual install
3. Research values organization: shared values, service-specific overrides
4. Study secret management: Helm secrets, external-secrets, manual kubectl

**Decision Criteria**:
- Separate charts: Easier to version and deploy independently
- Umbrella chart: Simpler single-command deployment
- Recommendation: Separate charts with documented deployment order

**Expected Outcome**: Helm chart structure decision with rationale

#### R7: Docker Image Optimization Techniques
**Question**: What techniques achieve < 200MB frontend, < 150MB backend image sizes?

**Research Actions**:
1. Multi-stage builds: Separate build and runtime stages
2. Base image selection: Alpine vs slim vs distroless
3. Layer optimization: Combine RUN commands, order by change frequency
4. Dependency pruning: Production-only dependencies, remove dev tools
5. .dockerignore: Exclude unnecessary files from build context

**Decision Criteria**:
- Frontend: node:20-alpine base, multi-stage build, production dependencies only
- Backend: python:3.13-slim base, uv for dependency management, minimal system packages

**Expected Outcome**: Dockerfile optimization checklist with size targets

### Research Output Format (research.md)

```markdown
# Phase IV Deployment Research

## R1: Docker Strategy - Gordon AI vs Manual
**Decision**: [Gordon-first with Docker Engineer fallback]
**Rationale**: [Why this approach chosen]
**Implementation**: [Specific commands and workflow]

## R2: AI DevOps Tools - kubectl-ai & kagent
**Decision**: [Tool selection and usage pattern]
**Installation**: [Step-by-step installation guide]
**Usage Examples**: [3+ documented operations]

## R3: Minikube Resource Allocation
**Decision**: [4 CPUs, 8GB RAM]
**Rationale**: [Performance vs compatibility tradeoff]
**Command**: `minikube start --cpus=4 --memory=8192 --driver=docker`

## R4: Networking Strategy
**Decision**: [Ingress enabled + port-forward fallback]
**Rationale**: [Production-like demo with simple fallback]
**Setup**: [Ingress addon enable, minikube tunnel, port-forward commands]

## R5: Health Check Endpoints
**Frontend**: `/api/health` (liveness), `/api/ready` (readiness)
**Backend**: `/health` (liveness), `/ready` (readiness)
**Implementation**: [Code changes needed]

## R6: Helm Chart Structure
**Decision**: [Separate charts for frontend and backend]
**Rationale**: [Independent versioning and deployment]
**Deployment Order**: [Backend first, then frontend]

## R7: Image Optimization
**Frontend Target**: < 200MB
**Backend Target**: < 150MB
**Techniques**: [Multi-stage, Alpine base, production deps only]
```

**Phase 0 Completion Criteria**:
- ✅ All 7 research tasks completed
- ✅ All decisions documented with rationale
- ✅ No "NEEDS CLARIFICATION" markers remain
- ✅ research.md file created and validated

---

## Phase 1: Design & Contracts

**Objective**: Define deployment entity model, API contracts, and quickstart guide.

**Prerequisites**: Phase 0 research.md complete

**Output**: `data-model.md`, `contracts/`, `quickstart.md`

### Task 1.1: Deployment Entity Model (data-model.md)

**Purpose**: Define the conceptual model of deployment artifacts and their relationships.

**Entities to Document**:

1. **Docker Image**
   - Attributes: name, tag, base_image, size_mb, build_time, layers
   - Relationships: Built from Dockerfile, loaded into Minikube, referenced by Deployment
   - Validation: Size < target (200MB frontend, 150MB backend), no embedded secrets

2. **Dockerfile**
   - Attributes: service_name, stages[], base_images[], commands[]
   - Relationships: Produces Docker Image, references application source
   - Validation: Multi-stage structure, non-root user, health check support

3. **Helm Chart**
   - Attributes: name, version, app_version, values{}, templates[]
   - Relationships: Deploys Kubernetes resources, references Docker Image
   - Validation: Valid Chart.yaml, parameterized values, complete templates

4. **Kubernetes Deployment**
   - Attributes: name, replicas, image, resources{}, probes{}, env[]
   - Relationships: Manages Pods, references ConfigMap/Secret, exposed by Service
   - Validation: Resource limits defined, health probes configured, no hardcoded secrets

5. **Kubernetes Service**
   - Attributes: name, type, ports[], selector{}
   - Relationships: Routes traffic to Pods, referenced by Ingress
   - Validation: Correct selector labels, appropriate service type

6. **Kubernetes Secret**
   - Attributes: name, data{}, type
   - Relationships: Injected into Deployment as env vars
   - Validation: Base64 encoded, not committed to git, documented creation

7. **Kubernetes ConfigMap**
   - Attributes: name, data{}
   - Relationships: Injected into Deployment as env vars or files
   - Validation: Non-sensitive data only, environment-specific values

8. **Minikube Cluster**
   - Attributes: cpus, memory_mb, driver, addons[], loaded_images[]
   - Relationships: Hosts all Kubernetes resources
   - Validation: Adequate resources, required addons enabled

**Entity Relationship Diagram** (text format):
```
Dockerfile --builds--> Docker Image --loaded-into--> Minikube Cluster
                                    |
                                    referenced-by
                                    |
                                    v
Helm Chart --deploys--> Kubernetes Deployment --manages--> Pods
                        |                                   |
                        references                          exposed-by
                        |                                   |
                        v                                   v
                ConfigMap/Secret                    Kubernetes Service
                                                            |
                                                            exposed-by
                                                            |
                                                            v
                                                    Kubernetes Ingress
```

### Task 1.2: Deployment Contracts (contracts/)

**Purpose**: Define the interfaces and schemas for all deployment artifacts.

#### Contract 1: docker-build.yaml
```yaml
# Docker Build Contract
# Defines the interface for building Docker images

frontend:
  dockerfile: docker/frontend.Dockerfile
  context: ./frontend
  target_size_mb: 200
  build_args:
    NODE_ENV: production
  tags:
    - todo-frontend:latest
    - todo-frontend:v1.0.0
  health_check:
    endpoint: /api/health
    port: 3000
    expected_status: 200

backend:
  dockerfile: docker/backend.Dockerfile
  context: ./backend
  target_size_mb: 150
  build_args:
    PYTHON_ENV: production
  tags:
    - todo-backend:latest
    - todo-backend:v1.0.0
  health_check:
    endpoint: /health
    port: 8000
    expected_status: 200
```

#### Contract 2: helm-values.yaml
```yaml
# Helm Values Schema
# Defines the configurable parameters for Helm charts

frontend:
  replicaCount: 2
  image:
    repository: todo-frontend
    tag: latest
    pullPolicy: IfNotPresent
  service:
    type: ClusterIP
    port: 3000
  resources:
    limits:
      cpu: 500m
      memory: 512Mi
    requests:
      cpu: 250m
      memory: 256Mi
  env:
    NEXT_PUBLIC_API_URL: http://backend:8000
  probes:
    liveness:
      path: /api/health
      initialDelaySeconds: 30
      periodSeconds: 10
    readiness:
      path: /api/ready
      initialDelaySeconds: 10
      periodSeconds: 5

backend:
  replicaCount: 2
  image:
    repository: todo-backend
    tag: latest
    pullPolicy: IfNotPresent
  service:
    type: ClusterIP
    port: 8000
  resources:
    limits:
      cpu: 1000m
      memory: 1Gi
    requests:
      cpu: 500m
      memory: 512Mi
  secrets:
    COHERE_API_KEY: <from-k8s-secret>
    BETTER_AUTH_SECRET: <from-k8s-secret>
    DATABASE_URL: <from-k8s-secret>
  probes:
    liveness:
      path: /health
      initialDelaySeconds: 30
      periodSeconds: 10
    readiness:
      path: /ready
      initialDelaySeconds: 15
      periodSeconds: 5
```

#### Contract 3: k8s-resources.yaml
```yaml
# Kubernetes Resource Specifications
# Defines the expected Kubernetes resources for each service

frontend:
  resources:
    - kind: Deployment
      replicas: 2
      containers: 1
      required_labels:
        - app: todo-frontend
        - tier: frontend
    - kind: Service
      type: ClusterIP
      ports:
        - port: 3000
          targetPort: 3000
    - kind: ConfigMap
      data_keys:
        - NEXT_PUBLIC_API_URL
    - kind: Ingress (optional)
      host: todo.local
      path: /

backend:
  resources:
    - kind: Deployment
      replicas: 2
      containers: 1
      required_labels:
        - app: todo-backend
        - tier: backend
    - kind: Service
      type: ClusterIP
      ports:
        - port: 8000
          targetPort: 8000
    - kind: ConfigMap
      data_keys:
        - LOG_LEVEL
        - ENVIRONMENT
    - kind: Secret
      data_keys:
        - COHERE_API_KEY
        - BETTER_AUTH_SECRET
        - DATABASE_URL
    - kind: Ingress (optional)
      host: api.todo.local
      path: /
```

### Task 1.3: Quickstart Deployment Guide (quickstart.md)

**Purpose**: Provide step-by-step instructions for deploying the application.

**Content Structure**:
1. Prerequisites checklist
2. Minikube setup
3. Docker image building
4. Kubernetes secrets creation
5. Helm chart installation
6. Verification steps
7. Access methods (Ingress + port-forward)
8. Troubleshooting common issues

**Phase 1 Completion Criteria**:
- ✅ data-model.md created with all 8 entities documented
- ✅ contracts/ directory created with 3 contract files
- ✅ quickstart.md created with complete deployment guide
- ✅ All contracts validated against spec requirements
- ✅ Agent context updated (run update-agent-context.ps1)

---

## Phase 2: Task Breakdown

**Note**: Phase 2 is handled by the `/sp.tasks` command, NOT by `/sp.plan`.

**Expected Output**: `tasks.md` with detailed implementation tasks

**Task Categories** (for reference):
1. **Infrastructure Setup**: Minikube initialization, addon configuration
2. **Containerization**: Dockerfile creation, image building, optimization
3. **Helm Chart Development**: Chart structure, templates, values
4. **Kubernetes Deployment**: Resource creation, secret management, deployment
5. **Health & Observability**: Probe configuration, logging, monitoring
6. **AI DevOps Operations**: kubectl-ai/kagent usage, documentation
7. **Demo Preparation**: Screenshots, logs, demo script
8. **Documentation**: README updates, deployment guides, troubleshooting

**Agent Assignment** (for reference):
- Docker Engineer Agent → Containerization tasks
- Helm Chart Engineer Agent → Helm chart development
- Kubernetes Deploy Agent → Deployment and verification
- AIOps Troubleshooter Agent → AI DevOps operations
- Integration Tester Agent → End-to-end validation

---

## Execution Timeline

**Total Duration**: 24-48 hours with parallel agent execution

### Phase 0: Research (Hours 0-4)
- **Duration**: 4 hours
- **Parallelization**: All research tasks can run concurrently
- **Output**: research.md with all decisions documented

### Phase 1: Design & Contracts (Hours 4-8)
- **Duration**: 4 hours
- **Dependencies**: Phase 0 complete
- **Parallelization**: data-model.md and contracts/ can be developed concurrently
- **Output**: data-model.md, contracts/, quickstart.md

### Phase 2: Task Generation (Hours 8-10)
- **Duration**: 2 hours
- **Dependencies**: Phase 1 complete
- **Command**: `/sp.tasks`
- **Output**: tasks.md with detailed implementation tasks

### Phase 3: Implementation (Hours 10-36)
- **Duration**: 26 hours (parallelized across agents)
- **Dependencies**: Phase 2 complete
- **Agents**: Docker Engineer, Helm Chart Engineer, Kubernetes Deploy Agent, AIOps Troubleshooter
- **Milestones**:
  - Hour 12: Dockerfiles complete, images built
  - Hour 18: Helm charts complete, validated
  - Hour 24: Minikube deployment successful
  - Hour 30: Health checks and observability complete
  - Hour 36: AI DevOps operations documented

### Phase 4: Validation & Demo (Hours 36-48)
- **Duration**: 12 hours
- **Dependencies**: Phase 3 complete
- **Activities**:
  - End-to-end testing
  - Demo script creation
  - Screenshot capture
  - Documentation finalization
  - Judge validation checklist completion

---

## Success Criteria Validation

**Before declaring Phase IV complete, verify**:

1. ✅ Docker images built successfully (frontend < 200MB, backend < 150MB)
2. ✅ Images loaded into Minikube
3. ✅ Helm charts created for both services
4. ✅ Helm charts pass `helm lint` validation
5. ✅ Minikube cluster running with 4 CPUs, 8GB RAM
6. ✅ Ingress addon enabled
7. ✅ Kubernetes secrets created (not committed)
8. ✅ Helm charts installed successfully
9. ✅ All pods reach Running state within 60 seconds
10. ✅ Health checks (liveness + readiness) passing
11. ✅ Frontend accessible via Ingress or port-forward
12. ✅ Backend accessible via Ingress or port-forward
13. ✅ Frontend-backend communication working (service discovery)
14. ✅ All Phase III chatbot features functional
15. ✅ Resource utilization within limits
16. ✅ Pod restart count = 0 (stable deployment)
17. ✅ 3+ AI DevOps operations documented
18. ✅ Demo script created and tested
19. ✅ Screenshots captured
20. ✅ Documentation complete (README, quickstart, troubleshooting)
21. ✅ No secrets in version control
22. ✅ Judge validation checklist complete

---

## Next Steps

1. **Immediate**: Run `/sp.plan` completion (this file is now complete)
2. **Phase 0**: Execute research tasks, create research.md
3. **Phase 1**: Create data-model.md, contracts/, quickstart.md
4. **Phase 2**: Run `/sp.tasks` to generate detailed implementation tasks
5. **Implementation**: Execute tasks using specialized agents
6. **Validation**: Complete success criteria checklist
7. **Demo**: Prepare for hackathon judge evaluation

**ADR Recommendation**: After Phase 1 design complete, create `history/adr/004-phase-iv-ai-first-deployment-strategy.md` documenting:
- Gordon AI vs manual Dockerfile decision
- kubectl-ai + kagent workflow
- Minikube resource allocation (8GB RAM justification)
- Ingress vs port-forward strategy
- Separate Helm charts vs umbrella chart decision
