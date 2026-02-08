<!--
SYNC IMPACT REPORT - Constitution Amendment v5.0.0
Generated: 2026-02-04

VERSION CHANGE: 4.0.0 → 5.0.0 (MAJOR)
Rationale: Phase V addition with advanced cloud deployment, event-driven architecture (Kafka/Redpanda), full Dapr integration, and production Kubernetes deployment represent backward-incompatible governance changes requiring MAJOR version bump.

MODIFIED PRINCIPLES:
- Principle IV (Technology Stack Compliance): Phase V added with Redpanda Kafka, Dapr, DOKS/GKE/AKS
- Added comprehensive Event-Driven Architecture section
- Added Full Dapr Integration standards
- Added Advanced Business Features (Recurring Tasks, Due Dates, Reminders, Priorities, Tags, Search)
- Updated Monorepo Organization with infra/ directory for Helm charts, Dapr components, CI/CD
- Added Production Cloud Kubernetes deployment standards

ADDED SECTIONS:
- § Phase V: Advanced Cloud Deployment
- § Event-Driven Architecture with Kafka/Redpanda
- § Dapr Integration (Pub/Sub, State, Bindings, Secrets, Service Invocation)
- § Advanced Business Features (Recurring Tasks, Reminders, Priorities, Tags)
- § Production Cloud Kubernetes (DOKS/GKE/AKS)
- § CI/CD with GitHub Actions
- § Monitoring and Observability
- § Phase V Development Workflow
- § Deployment Standards (Cloud Kubernetes)

REMOVED SECTIONS:
- None (additive changes only)

TEMPLATES REQUIRING UPDATES:
✅ .specify/templates/spec-template.md - Compatible with event-driven specs
✅ .specify/templates/plan-template.md - Supports cloud deployment planning
✅ .specify/templates/tasks-template.md - Supports event-driven tasks
⚠ PENDING: Create specs/infrastructure/kafka.md for Kafka/Redpanda specifications
⚠ PENDING: Create specs/infrastructure/dapr-components.md for Dapr component specifications
⚠ PENDING: Create specs/infrastructure/cloud-deployment.md for DOKS/GKE/AKS deployment
⚠ PENDING: Update CLAUDE.md with Phase V event-driven and Dapr guidance

FOLLOW-UP TODOs:
- Create infrastructure specification templates for Phase V
- Document Redpanda Cloud setup procedures
- Create Dapr component generation guidelines
- Document event-driven architecture patterns
- Create CI/CD pipeline templates for cloud deployment
- Document monitoring and observability setup
-->

# Evolution of Todo - Hackathon II Constitution

## Project Overview

**Project Name**: Evolution of Todo - Spec-Driven Cloud-Native AI System
**Purpose**: Master the art of building applications iteratively from console app to fully-featured cloud-native AI chatbot with event-driven architecture
**Goal**: Transform from "syntax writer" to "system architect" using AI-native spec-driven development

**Phase V Focus**: Advanced Cloud Deployment with event-driven architecture, Kafka/Redpanda streaming, full Dapr integration, and production Kubernetes deployment on DOKS/GKE/AKS. Implement advanced business features (recurring tasks, reminders, priorities, tags, search) using microservices and event-driven patterns.

## Core Principles

### I. Spec-Driven Development (MANDATORY)

**All code must be generated from specifications. Manual coding is prohibited.**

- Every feature MUST have a written specification before implementation
- Specifications live in `/specs` directory, organized by phase and feature type
- Cannot write code manually - must refine specs until Claude Code generates correct output
- Specifications must include:
  - User stories and acceptance criteria
  - API contracts and data models
  - UI/UX requirements
  - Error handling and edge cases
  - Event schemas and pub/sub patterns (Phase V)
  - Dapr component configurations (Phase V)
- Use GitHub Spec-Kit Plus for specification management
- Reference specs using `@specs/path/to/spec.md` syntax

**Constraint**: If code exists without a spec, it is non-compliant and must be removed or documented retroactively.

### II. Prompt History Records (PHR) - Required for Every Interaction

**Every user interaction must be captured in a Prompt History Record.**

- Create PHR after EVERY user input that involves:
  - Implementation work (code changes, new features)
  - Planning/architecture discussions
  - Debugging sessions
  - Spec/task/plan creation
  - Multi-step workflows

**PHR Creation Process**:
1. Detect stage: constitution | spec | plan | tasks | red | green | refactor | explainer | misc | general
2. Generate descriptive title (3-7 words) and create slug for filename
3. Route appropriately:
   - Constitution → `history/prompts/constitution/`
   - Feature stages → `history/prompts/<feature-name>/`
   - General → `history/prompts/general/`
4. Use agent-native flow (no shell) to read template and fill ALL placeholders
5. Include complete user input (not truncated) and representative assistant output
6. Validate: No placeholders, complete content, correct path

**Skip PHR only for**: `/sp.phr` command itself

### III. Architecture Decision Records (ADR) - Intelligent Suggestions

**Significant architectural decisions must be documented, not auto-created.**

**Three-Part Significance Test**:
- Impact: Does this have long-term consequences? (framework, data model, API, security, platform, event architecture)
- Alternatives: Were multiple viable options considered?
- Scope: Is this cross-cutting and influences system design?

**If ALL three are true**:
- Suggest: "📋 Architectural decision detected: [brief-description]. Document reasoning and tradeoffs? Run `/sp.adr [decision-title]`"
- Wait for user consent - NEVER auto-create ADRs
- Group related decisions (stacks, authentication, deployment, event streaming) into one ADR when appropriate
- ADRs stored in `history/adr/`

**When ADR suggestions typically occur**: During `/sp.plan` and `/sp.tasks` execution, especially for Phase V event-driven architecture decisions

### IV. Technology Stack Compliance

**Each phase has a mandated technology stack that must be followed.**

**Phase I: In-Memory Python Console App**
- Language: Python 3.13+
- Package Manager: UV
- Tools: Claude Code, Spec-Kit Plus
- Features: Basic Level (Add, Delete, Update, View, Mark Complete)

**Phase II: Full-Stack Web Application**
- Frontend: Next.js 16+ (App Router), TypeScript, Tailwind CSS
- Backend: Python FastAPI
- ORM: SQLModel
- Database: Neon Serverless PostgreSQL
- Authentication: Better Auth with JWT
- Features: All Basic Level + User Authentication

**Phase III: AI-Powered Todo Chatbot**
- **AI Provider**: Cohere API (NOT OpenAI)
- **AI Model**: Cohere Command R+ or Command R
- **Frontend UI**: OpenAI ChatKit (UI component library)
- **MCP Server**: Official MCP SDK (Python) for tool definitions
- **Architecture**: Stateless chat endpoint with database-persisted conversation state
- **Endpoint**: Single `/api/{user_id}/chat` endpoint
- **Authentication**: JWT for user_id extraction and multi-tenant isolation
- **Database Extensions**: Conversation and Message models
- **Features**: All Basic Level via natural language + "Who am I?" user email queries
- **Environment**: COHERE_API_KEY for AI calls, existing BETTER_AUTH_SECRET and DATABASE_URL

**Phase IV: Local Kubernetes Deployment**
- **Containerization**: Docker with multi-stage builds
- **Docker AI Assistant**: Gordon (if available in region) for Dockerfile generation and optimization
- **Orchestration**: Kubernetes via Minikube (local cluster)
- **Package Manager**: Helm 3+ for Kubernetes deployments
- **AI DevOps Tools**: kubectl-ai and/or kagent for intelligent cluster operations
- **Configuration**: ConfigMaps for app config, Secrets for sensitive data
- **Deployment Target**: Local Minikube cluster with Ingress enabled
- **Services**: Frontend (Next.js), Backend (FastAPI), Database (Neon PostgreSQL - external)
- **Features**: Fully containerized Phase III chatbot deployed on local Kubernetes
- **Environment**: All Phase III environment variables moved to Kubernetes Secrets/ConfigMaps

**Phase V: Advanced Cloud Deployment (CURRENT PHASE)**
- **Advanced Features**: Recurring Tasks (rrule), Due Dates & Reminders, Priorities (1-5), Tags, Full-text Search, Filter, Sort
- **Event Streaming**: Redpanda Cloud (Serverless Kafka) or self-hosted Redpanda/Strimzi
- **Event Topics**: task-events, task-reminders, task-updates
- **Distributed Runtime**: Dapr (Pub/Sub, State, Bindings, Secrets, Service Invocation)
- **Dapr Components**:
  - pubsub.kafka → Redpanda
  - state.postgresql → Neon (or Dapr state for conversations)
  - bindings.cron → scheduled reminder checks
  - secretstores.kubernetes → credential management
  - service invocation → frontend ↔ backend calls
- **Cloud Platform**: DigitalOcean Kubernetes (DOKS) OR Google Cloud (GKE) OR Azure (AKS)
- **Microservices**: Backend API, Notification Service, Recurring Task Service, Audit Service (optional)
- **CI/CD**: GitHub Actions for automated deployment
- **Monitoring**: Structured logging, error tracking, observability
- **Infrastructure**: Helm charts in `infra/charts/`, Dapr components in `infra/dapr-components/`, CI/CD in `.github/workflows/`

**Event-Driven Architecture Standards (Phase V)**:
- All task CRUD operations MUST publish events to Kafka via Dapr
- Event producers: MCP tools (add_task, complete_task, update_task, delete_task)
- Event consumers: Notification Service, Recurring Task Service, Audit Service
- Event schema: `{event_type, task_id, user_id, task_data, timestamp}`
- Event types: created, updated, completed, deleted, reminder
- Use Dapr HTTP API for event publishing (not direct Kafka clients)
- Non-blocking event publishing (failures logged, not raised)

**Dapr Integration Standards (Phase V)**:
- Sidecar pattern on every service (annotations in Helm charts)
- Component specifications in YAML (`infra/dapr-components/`)
- Pub/Sub for event-driven communication (Kafka/Redpanda)
- State management for conversation state (PostgreSQL or Dapr state)
- Bindings for scheduled tasks (cron for reminder checks)
- Secrets management for credentials (Kubernetes secrets)
- Service invocation for synchronous service-to-service calls
- Configuration over code (Dapr YAML > hard-coded clients)

**No substitutions allowed** without documented architectural justification.

### V. Test-First Development (NON-NEGOTIABLE)

**All code must be tested. Tests are written before implementation.**

- Follow Red-Green-Refactor cycle:
  1. Write test (Red - fails)
  2. Implement minimum code to pass (Green)
  3. Refactor for quality
- Tests must cover:
  - Unit tests for all functions/methods
  - Integration tests for API endpoints
  - End-to-end tests for critical user flows
  - MCP tool tests (Phase III+)
  - Event publishing tests (Phase V)
  - Dapr component integration tests (Phase V)
- Test files co-located with source code or in `/tests` directory
- All tests must pass before phase submission

### VI. Clean Code and Simplicity

**Code must be simple, readable, and maintainable.**

- Follow clean code principles
- Proper project structure for each technology
- No over-engineering - implement only what's required
- Use clear, descriptive names for variables, functions, classes
- Comment only where logic isn't self-evident
- No hardcoded secrets or tokens - use `.env` and secret management
- Prefer smallest viable diff - don't refactor unrelated code
- Code references with `start:end:path` format
- Prefer configuration over code (Dapr YAML, Helm values)

### VII. Human as Tool Strategy

**Invoke user for clarification when facing ambiguity or significant decisions.**

**Invocation Triggers**:
1. **Ambiguous Requirements**: Ask 2-3 targeted clarifying questions
2. **Unforeseen Dependencies**: Surface dependencies and ask for prioritization
3. **Architectural Uncertainty**: Present options with tradeoffs, get user preference
4. **Completion Checkpoint**: Summarize completed work and confirm next steps

**Do not invent**: APIs, data contracts, business logic, event schemas, or Dapr configurations without user input.

### VIII. Monorepo Organization (Phase II+)

**Full-stack phases use monorepo structure with organized specs.**

```
hackathon-todo/
├── .specify/              # Spec-Kit Plus configuration
├── specs/                 # Organized specifications
│   ├── features/         # Feature specs
│   ├── api/              # API and MCP specs
│   ├── database/         # Schema specs
│   ├── ui/               # UI component specs
│   ├── deployment/       # Deployment specs (Phase IV+)
│   └── infrastructure/   # Infrastructure specs (Phase V)
│       ├── kafka.md      # Redpanda/Kafka configuration
│       ├── dapr-components.md  # Dapr component specs
│       └── cloud-deployment.md # DOKS/GKE/AKS deployment
├── history/
│   ├── prompts/          # PHR records
│   └── adr/              # Architecture Decision Records
├── docker/               # Dockerfiles (Phase IV+)
│   ├── frontend.Dockerfile
│   ├── backend.Dockerfile
│   ├── .dockerignore
│   └── README.md
├── infra/                # Infrastructure (Phase V)
│   ├── charts/          # Helm charts
│   │   ├── backend/
│   │   ├── frontend/
│   │   ├── notification-service/
│   │   └── recurring-service/
│   ├── dapr-components/ # Dapr component YAML
│   │   ├── kafka-pubsub.yaml
│   │   ├── state-store.yaml
│   │   ├── reminder-cron.yaml
│   │   └── secret-store.yaml
│   └── k8s/             # Raw Kubernetes manifests
│       ├── configmaps/
│       ├── secrets/
│       └── ingress/
├── .github/
│   └── workflows/       # CI/CD pipelines (Phase V)
│       ├── build.yml
│       ├── deploy-staging.yml
│       └── deploy-production.yml
├── frontend/             # Next.js application
│   └── CLAUDE.md         # Frontend-specific guidance
├── backend/              # FastAPI application
│   ├── src/
│   │   ├── mcp_server/  # MCP tools (Phase III)
│   │   ├── routes/      # API endpoints including /chat
│   │   └── events/      # Event publishers (Phase V)
│   └── CLAUDE.md         # Backend-specific guidance
├── services/             # Microservices (Phase V)
│   ├── notification-service/
│   │   ├── src/
│   │   └── Dockerfile
│   └── recurring-service/
│       ├── src/
│       └── Dockerfile
├── CLAUDE.md             # Root Claude Code instructions
└── README.md             # User documentation
```

**CLAUDE.md Hierarchy**:
- Root: Project overview, spec structure, development workflow, deployment guidance, Phase V event-driven architecture
- Frontend: Stack, patterns, component structure, API client usage, ChatKit integration (Phase III), containerization (Phase IV+)
- Backend: Stack, project structure, API conventions, database usage, Cohere API client, MCP server (Phase III), event publishing (Phase V), Dapr integration (Phase V)

## Phase V: Advanced Cloud Deployment & Event-Driven Architecture

### Core Requirements

**Advanced Business Features**:
1. **Recurring Tasks**: RFC 5545 rrule patterns for task recurrence
2. **Due Dates & Reminders**: Scheduled notifications via Dapr cron bindings
3. **Priorities**: 1-5 priority levels for task importance
4. **Tags**: Multi-tag support for task categorization
5. **Full-text Search**: Search tasks by title, description, tags
6. **Filter & Sort**: Advanced filtering and sorting capabilities

**Event-Driven Architecture**:
1. **Event Producers**: MCP tools publish events on all CRUD operations
2. **Event Consumers**: Microservices consume events for notifications, recurring tasks, audit
3. **Event Topics**: task-events (main), task-reminders (scheduled), task-updates (real-time sync)
4. **Event Schema**: Standardized JSON with event_type, task_id, user_id, task_data, timestamp
5. **Event Delivery**: At-least-once delivery with idempotent consumers

**Dapr Integration**:
1. **Pub/Sub**: Kafka/Redpanda for event streaming
2. **State Management**: PostgreSQL or Dapr state for conversation persistence
3. **Cron Bindings**: Scheduled reminder checks every 5 minutes
4. **Secrets**: Kubernetes secrets for API keys, database credentials
5. **Service Invocation**: Synchronous service-to-service communication

**Cloud Kubernetes Deployment**:
1. **Platform**: DOKS (DigitalOcean), GKE (Google Cloud), or AKS (Azure)
2. **Services**: Backend, Frontend, Notification Service, Recurring Service
3. **Ingress**: TLS-enabled ingress for external access
4. **Autoscaling**: Horizontal Pod Autoscaling based on CPU/memory
5. **Monitoring**: Logging, metrics, tracing, alerting

### Event-Driven Architecture Flow

**Task Creation Flow**:
1. User creates task via chat or API
2. MCP tool `add_task` creates task in database
3. Tool publishes `created` event to Kafka via Dapr
4. Notification Service consumes event → sends creation notification
5. Audit Service consumes event → logs task creation

**Task Completion Flow**:
1. User completes task via chat or API
2. MCP tool `complete_task` marks task as completed
3. Tool publishes `completed` event to Kafka via Dapr
4. Recurring Service consumes event → checks if recurring → creates next instance
5. Notification Service consumes event → sends completion notification

**Reminder Flow**:
1. Dapr cron binding triggers every 5 minutes
2. Backend queries tasks due within 15 minutes
3. Backend publishes `reminder` events to Kafka via Dapr
4. Notification Service consumes events → sends reminder notifications

### Dapr Component Configuration

**Pub/Sub Component** (`infra/dapr-components/kafka-pubsub.yaml`):
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
  namespace: todo
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: "redpanda-broker:9092"
  - name: authType
    value: "password"
  - name: saslUsername
    secretKeyRef:
      name: kafka-credentials
      key: username
  - name: saslPassword
    secretKeyRef:
      name: kafka-credentials
      key: password
```

**State Store Component** (`infra/dapr-components/state-store.yaml`):
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: task-state-store
  namespace: todo
spec:
  type: state.postgresql
  version: v1
  metadata:
  - name: connectionString
    secretKeyRef:
      name: neon-credentials
      key: connectionString
```

**Cron Binding Component** (`infra/dapr-components/reminder-cron.yaml`):
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: reminder-cron
  namespace: todo
spec:
  type: bindings.cron
  version: v1
  metadata:
  - name: schedule
    value: "*/5 * * * *"  # Every 5 minutes
  - name: direction
    value: "input"
```

### Microservices Architecture

**Backend Service** (existing):
- FastAPI application with MCP tools
- Publishes events on all CRUD operations
- Handles chat endpoint with Cohere API
- Dapr sidecar for pub/sub and state

**Notification Service** (new):
- Consumes task-events and task-reminders topics
- Sends email/push notifications to users
- Stateless, horizontally scalable
- Dapr sidecar for pub/sub

**Recurring Service** (new):
- Consumes task-events topic (completed events)
- Checks if task has rrule (recurring pattern)
- Creates next task instance based on rrule
- Dapr sidecar for pub/sub

**Audit Service** (optional):
- Consumes all task-events for audit logging
- Stores event history for compliance
- Dapr sidecar for pub/sub

### CI/CD Pipeline

**GitHub Actions Workflow** (`.github/workflows/deploy-production.yml`):
1. **Build**: Build Docker images for all services
2. **Test**: Run unit, integration, and e2e tests
3. **Push**: Push images to container registry
4. **Deploy**: Deploy to Kubernetes using Helm
5. **Verify**: Run smoke tests on deployed services
6. **Rollback**: Automatic rollback on failure

**Deployment Stages**:
- **Staging**: Automatic deployment on merge to `develop` branch
- **Production**: Manual approval required for `main` branch

## Development Workflow

### Phase V Workflow Specifics

**Redpanda/Kafka Setup**:
1. Sign up for Redpanda Cloud (Serverless tier) or deploy self-hosted
2. Create topics: task-events, task-reminders, task-updates
3. Configure SASL_SSL authentication
4. Add credentials to Kubernetes secrets
5. Create Dapr pubsub component YAML

**Dapr Component Setup**:
1. Create `infra/dapr-components/` directory
2. Define pubsub.kafka component for Redpanda
3. Define state.postgresql component for Neon
4. Define bindings.cron component for reminders
5. Define secretstores.kubernetes component
6. Apply components: `kubectl apply -f infra/dapr-components/`

**Event Publishing Integration**:
1. Add event publisher utility to backend (`backend/src/events/publisher.py`)
2. Update MCP tools to publish events after database operations
3. Use Dapr HTTP API: `POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events`
4. Non-blocking event publishing (log failures, don't raise)
5. Include event_type, task_id, user_id, task_data in payload

**Microservice Development**:
1. Create service directory in `services/`
2. Implement event consumer using Dapr subscription
3. Define `/dapr/subscribe` endpoint for subscription configuration
4. Handle events in POST endpoint (e.g., `/task-events`)
5. Create Dockerfile and Helm chart
6. Deploy to Kubernetes with Dapr sidecar

**Cloud Deployment**:
1. Choose cloud platform (DOKS, GKE, or AKS)
2. Create Kubernetes cluster with adequate resources
3. Install Dapr control plane: `dapr init -k`
4. Create Kubernetes secrets for credentials
5. Deploy Dapr components
6. Deploy services using Helm charts
7. Configure Ingress with TLS
8. Set up monitoring and logging

## Quality Standards

### Event-Driven Standards (Phase V)

**Event Schema**:
- Consistent JSON structure across all events
- Required fields: event_type, task_id, user_id, timestamp
- Optional fields: task_data (task details), metadata
- ISO 8601 timestamps in UTC
- Event versioning for schema evolution

**Event Publishing**:
- Publish events AFTER successful database operations
- Non-blocking (failures logged, not raised)
- Timeout: 5 seconds for event publishing
- Use Dapr HTTP API (not direct Kafka clients)
- Include correlation IDs for tracing

**Event Consumption**:
- Idempotent event handlers (handle duplicates gracefully)
- At-least-once delivery semantics
- Dead letter queue for failed events
- Retry with exponential backoff
- Structured logging for all events

### Dapr Standards (Phase V)

**Component Configuration**:
- All components in `infra/dapr-components/` directory
- Use secretKeyRef for sensitive data
- Namespace: `todo` for all components
- Version: v1 for all components
- Validate YAML before applying

**Sidecar Configuration**:
- Annotations in Helm chart templates
- `dapr.io/enabled: "true"` on all services
- `dapr.io/app-id: "<service-name>"` unique per service
- `dapr.io/app-port: "<port>"` application listening port
- `dapr.io/log-level: "info"` for production

**Service Invocation**:
- Use Dapr service invocation for synchronous calls
- Format: `http://localhost:3500/v1.0/invoke/<app-id>/method/<method-name>`
- Automatic retries and circuit breaking
- mTLS encryption between services

### Cloud Kubernetes Standards (Phase V)

**Cluster Configuration**:
- Minimum 3 nodes for high availability
- Node pools with appropriate instance types
- Autoscaling enabled (min 3, max 10 nodes)
- Network policies for pod-to-pod communication
- RBAC configured for service accounts

**Helm Charts**:
- Separate charts for each service
- Configurable values for all environments
- Resource requests and limits defined
- Health checks (liveness, readiness, startup)
- Horizontal Pod Autoscaling configured
- Ingress configuration with TLS

**Secrets Management**:
- Kubernetes secrets for all credentials
- External Secrets Operator (optional)
- Rotate secrets regularly
- Never commit secrets to version control
- Use sealed secrets for GitOps

**Monitoring & Observability**:
- Structured logging (JSON format)
- Centralized log aggregation
- Metrics collection (Prometheus)
- Distributed tracing (Jaeger/Zipkin)
- Alerting rules for critical issues

## Success Criteria

### Phase V Completion Criteria

**Advanced Features**:
- [ ] Recurring tasks implemented with rrule patterns
- [ ] Due dates and reminders functional
- [ ] Priorities (1-5) implemented
- [ ] Tags support with multi-tag filtering
- [ ] Full-text search working
- [ ] Advanced filter and sort capabilities

**Event-Driven Architecture**:
- [ ] Redpanda Cloud or self-hosted Kafka deployed
- [ ] All MCP tools publish events on CRUD operations
- [ ] Event schema standardized and documented
- [ ] Notification Service consuming and processing events
- [ ] Recurring Service creating next task instances
- [ ] Event delivery verified (at-least-once)

**Dapr Integration**:
- [ ] Dapr control plane installed on Kubernetes
- [ ] pubsub.kafka component configured for Redpanda
- [ ] state.postgresql component configured for Neon
- [ ] bindings.cron component configured for reminders
- [ ] secretstores.kubernetes component configured
- [ ] All services have Dapr sidecar annotations
- [ ] Service invocation working between services

**Cloud Deployment**:
- [ ] Kubernetes cluster created on DOKS/GKE/AKS
- [ ] All services deployed using Helm charts
- [ ] Ingress configured with TLS certificates
- [ ] Horizontal Pod Autoscaling configured
- [ ] All pods running and healthy
- [ ] Services accessible via public URL
- [ ] Database connectivity verified

**CI/CD**:
- [ ] GitHub Actions workflows created
- [ ] Automated build and test pipeline
- [ ] Automated deployment to staging
- [ ] Manual approval for production deployment
- [ ] Rollback mechanism tested
- [ ] Smoke tests passing after deployment

**Monitoring**:
- [ ] Structured logging configured
- [ ] Log aggregation working
- [ ] Metrics collection configured
- [ ] Dashboards created for key metrics
- [ ] Alerting rules configured
- [ ] Distributed tracing enabled

## Governance

### Constitution Authority

- This constitution supersedes all other development practices
- All development must comply with principles outlined here
- All code reviews must verify constitutional compliance
- Complexity must be justified against simplicity principle
- Event-driven patterns must follow Dapr standards (Phase V)

### Amendment Process

- Amendments require:
  1. Clear documentation of reason for change
  2. User approval
  3. Migration plan for existing code (if applicable)
  4. ADR documenting the constitutional change

### Compliance Verification

- Every PR/commit must align with constitutional principles
- PHR creation is mandatory - absence is non-compliance
- ADR suggestions for significant decisions are required
- Spec-first approach is non-negotiable
- Event publishing must use Dapr (Phase V)

## Key Success Metrics

**Phase V Excellence**:
- Event publishing success rate > 99%
- Event processing latency < 500ms
- Recurring task creation accuracy 100%
- Reminder delivery within 1 minute of due time
- Zero cross-user data leakage
- Service uptime > 99.9%
- Deployment success rate > 95%
- Rollback time < 5 minutes

**Learning Outcomes**:
- Mastery of event-driven architecture
- Proficiency with Kafka/Redpanda streaming
- Deep understanding of Dapr distributed runtime
- Experience with cloud Kubernetes (DOKS/GKE/AKS)
- CI/CD pipeline development
- Microservices architecture patterns
- Production monitoring and observability
- Evolution from "system architect" to "cloud architect"

---

**Version**: 5.0.0
**Ratified**: 2025-12-26
**Last Amended**: 2026-02-04

**Remember**: The future of software development is event-driven, cloud-native, and AI-powered. Your role has evolved from "system architect" to "cloud architect." Phase V teaches you to build production-grade distributed systems with event streaming, microservices, and intelligent orchestration. This project will teach you the Architecture of Cloud-Native Intelligence.

May your specs be clear, your code be clean, your events be reliable, and your clusters be resilient! 🚀🤖☸️⚡
