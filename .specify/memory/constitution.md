<!--
SYNC IMPACT REPORT - Constitution Amendment v4.0.0
Generated: 2026-01-30

VERSION CHANGE: 3.0.0 → 4.0.0 (MAJOR)
Rationale: Phase IV addition with Kubernetes deployment, containerization, Helm charts, and AI DevOps operations represent backward-incompatible governance changes requiring MAJOR version bump.

MODIFIED PRINCIPLES:
- Principle IV (Technology Stack Compliance): Phase IV added with Docker, Minikube, Helm, kubectl-ai, kagent
- Added comprehensive Deployment Standards section
- Added Containerization & AI-Assisted Docker guidance
- Added Helm Charts & Kubernetes orchestration standards
- Updated Monorepo Organization with docker/, charts/, k8s/ directories

ADDED SECTIONS:
- § Phase IV: Containerization & Kubernetes Deployment
- § Docker & Gordon AI Integration
- § Helm Charts & AI Generation Standards
- § Minikube Cluster Setup & Management
- § AI DevOps Operations (kubectl-ai, kagent)
- § Kubernetes Security & Secrets Management
- § Phase IV Development Workflow
- § Deployment Standards (Local Kubernetes)

REMOVED SECTIONS:
- None (additive changes only)

TEMPLATES REQUIRING UPDATES:
✅ .specify/templates/spec-template.md - Compatible with deployment specs
✅ .specify/templates/plan-template.md - Supports deployment planning
✅ .specify/templates/tasks-template.md - Supports containerization tasks
⚠ PENDING: Create specs/deployment/docker.md for Dockerfile specifications
⚠ PENDING: Create specs/deployment/helm.md for Helm chart specifications
⚠ PENDING: Update CLAUDE.md with Phase IV deployment guidance

FOLLOW-UP TODOs:
- Create deployment specification templates
- Document Minikube setup procedures
- Create Helm chart generation guidelines
- Document kubectl-ai and kagent usage patterns
- Update CI/CD guidance for containerized deployments
-->

# Evolution of Todo - Hackathon II Constitution

## Project Overview

**Project Name**: Evolution of Todo - Spec-Driven Cloud-Native AI System
**Purpose**: Master the art of building applications iteratively from console app to fully-featured cloud-native AI chatbot
**Goal**: Transform from "syntax writer" to "system architect" using AI-native spec-driven development

**Phase IV Focus**: Local Kubernetes Deployment with containerization, orchestration, and AI-assisted DevOps. Deploy the Phase III chatbot application to Minikube using Docker containers, Helm charts, and AI DevOps tools (kubectl-ai, kagent) for intelligent cluster management.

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
- Impact: Does this have long-term consequences? (framework, data model, API, security, platform)
- Alternatives: Were multiple viable options considered?
- Scope: Is this cross-cutting and influences system design?

**If ALL three are true**:
- Suggest: "📋 Architectural decision detected: [brief-description]. Document reasoning and tradeoffs? Run `/sp.adr [decision-title]`"
- Wait for user consent - NEVER auto-create ADRs
- Group related decisions (stacks, authentication, deployment) into one ADR when appropriate
- ADRs stored in `history/adr/`

**When ADR suggestions typically occur**: During `/sp.plan` and `/sp.tasks` execution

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

**Phase III: AI-Powered Todo Chatbot (CURRENT PHASE)**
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

**Cohere API Integration**:
- Use Cohere's chat endpoint for multi-turn conversations
- Adapt agent-style behavior: prompt Cohere to reason step-by-step and output tool invocation JSON
- Parse Cohere responses for tool calls, execute via MCP tools, return results to Cohere
- Maintain conversation history in database for context continuity
- Handle tool chaining for complex queries (e.g., "Add weekly meeting and list pending tasks")

**Phase IV: Local Kubernetes Deployment (CURRENT PHASE)**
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

**Docker & Containerization Standards**:
- Multi-stage Dockerfiles for optimized image sizes
- Separate Dockerfiles for frontend (`docker/frontend.Dockerfile`) and backend (`docker/backend.Dockerfile`)
- `.dockerignore` files to exclude unnecessary files
- Non-root user execution for security
- Health check endpoints for container orchestration
- Environment variable injection via Kubernetes
- Image tagging strategy: `<service>:<version>` or `<service>:latest`

**Helm Charts Standards**:
- Chart structure: `charts/<service>/` with Chart.yaml, values.yaml, templates/
- Configurable values for: replicas, resources, image tags, environment variables
- Templates for: Deployment, Service, ConfigMap, Secret, Ingress (if needed)
- Use `kubectl-ai` or `kagent` to generate initial manifests, then convert to Helm templates
- Values organized by environment (development, staging, production)
- Dependency management for multi-service deployments

**Minikube Setup**:
- Minikube with Docker driver (or Hyper-V on Windows)
- Ingress addon enabled for external access
- Resource allocation: minimum 4GB RAM, 2 CPUs
- Local image loading: `minikube image load <image-name>`
- Port forwarding for service access during development
- Dashboard enabled for visual cluster management

**AI DevOps Operations**:
- Use `kubectl-ai` for natural language Kubernetes operations
  - Example: "kubectl-ai create deployment for my-app with 3 replicas"
  - Example: "kubectl-ai show me all failing pods"
- Use `kagent` for intelligent cluster management and troubleshooting
  - Example: "kagent diagnose why my pod is crashing"
  - Example: "kagent optimize resource allocation"
- Validate generated manifests before applying
- Document AI-generated configurations in deployment specs

**Phase V: Advanced Cloud Deployment**
- Advanced Features: Recurring Tasks, Due Dates & Reminders, Priorities, Tags, Search, Filter, Sort
- Event Streaming: Kafka on Redpanda Cloud (Serverless tier)
- Distributed Runtime: Dapr (Pub/Sub, State, Bindings, Secrets, Service Invocation)
- Cloud Platform: DigitalOcean Kubernetes (DOKS) OR Google Cloud (GKE) OR Azure (AKS)
- CI/CD: GitHub Actions
- Monitoring: Configured logging and observability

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

### VII. Human as Tool Strategy

**Invoke user for clarification when facing ambiguity or significant decisions.**

**Invocation Triggers**:
1. **Ambiguous Requirements**: Ask 2-3 targeted clarifying questions
2. **Unforeseen Dependencies**: Surface dependencies and ask for prioritization
3. **Architectural Uncertainty**: Present options with tradeoffs, get user preference
4. **Completion Checkpoint**: Summarize completed work and confirm next steps

**Do not invent**: APIs, data contracts, or business logic without user input.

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
│   └── deployment/       # Deployment specs (Phase IV+)
├── history/
│   ├── prompts/          # PHR records
│   └── adr/              # Architecture Decision Records
├── docker/               # Dockerfiles (Phase IV+)
│   ├── frontend.Dockerfile
│   ├── backend.Dockerfile
│   ├── .dockerignore
│   └── README.md
├── charts/               # Helm charts (Phase IV+)
│   ├── frontend/
│   │   ├── Chart.yaml
│   │   ├── values.yaml
│   │   └── templates/
│   └── backend/
│       ├── Chart.yaml
│       ├── values.yaml
│       └── templates/
├── k8s/                  # Raw Kubernetes manifests (Phase IV+)
│   ├── configmaps/
│   ├── secrets/
│   └── ingress/
├── frontend/             # Next.js application
│   └── CLAUDE.md         # Frontend-specific guidance
├── backend/              # FastAPI application
│   ├── src/
│   │   ├── mcp_server/  # MCP tools (Phase III)
│   │   └── routes/      # API endpoints including /chat
│   └── CLAUDE.md         # Backend-specific guidance
├── CLAUDE.md             # Root Claude Code instructions
└── README.md             # User documentation
```

**CLAUDE.md Hierarchy**:
- Root: Project overview, spec structure, development workflow, deployment guidance (Phase IV+)
- Frontend: Stack, patterns, component structure, API client usage, ChatKit integration (Phase III), containerization (Phase IV+)
- Backend: Stack, project structure, API conventions, database usage, Cohere API client, MCP server (Phase III), containerization (Phase IV+)

## Phase III: Chatbot Functionality & Natural Language Handling

### Core Requirements

**Conversational Interface for 5 Basic Features**:
1. **Add Task**: "Add task: Buy groceries" → calls `add_task` tool
2. **List Tasks**: "Show my tasks" → calls `list_tasks` tool
3. **Complete Task**: "Mark task 123 as done" → calls `complete_task` tool
4. **Update Task**: "Change task 456 to 'Buy organic groceries'" → calls `update_task` tool
5. **Delete Task**: "Delete task 789" → calls `delete_task` tool

**User Email Queries**:
- "Who am I?" → Extract email from JWT, respond "Logged in as user@example.com"
- User identity always derived from JWT token, never from user input

**Stateless Endpoint**:
- Single endpoint: `POST /api/{user_id}/chat`
- No server-side session state
- All conversation history loaded from database
- All messages persisted to database after processing

### Natural Language Processing Flow

1. **Request Received**: User sends message to `/api/{user_id}/chat`
2. **JWT Validation**: Extract and verify user_id from JWT token
3. **Load History**: Fetch conversation history from database for context
4. **Cohere Reasoning**: Send message + history + tool definitions to Cohere API
5. **Tool Invocation**: Parse Cohere response for tool calls, execute via MCP tools
6. **Tool Results**: Send tool results back to Cohere for final response generation
7. **Persist State**: Save user message, tool calls, and assistant response to database
8. **Return Response**: Send assistant message with tool_calls to frontend

### Example Interactions

**Simple Query**:
- User: "Add task: Weekly team meeting"
- Cohere: Reasons → invokes `add_task(title="Weekly team meeting", user_email=<from_jwt>)`
- Tool: Creates task, returns success
- Cohere: "I've added 'Weekly team meeting' to your tasks."

**Complex Query (Tool Chaining)**:
- User: "Add weekly meeting and show my pending tasks"
- Cohere: Reasons → invokes `add_task`, then `list_tasks(status="pending")`
- Tools: Execute sequentially
- Cohere: "I've added 'Weekly meeting' and here are your pending tasks: [list]"

**Error Handling**:
- User: "Complete task 999" (non-existent)
- Tool: Returns error "Task not found"
- Cohere: "I couldn't find task 999. Would you like to see your current tasks?"

**Confirmation**:
- User: "Delete all my tasks"
- Cohere: "This will delete all your tasks. Are you sure? (This is a significant action)"

### Authentication & Security (Phase III)

**JWT Authentication**:
- All `/api/{user_id}/chat` requests MUST include valid JWT token
- Extract user_id and email from JWT claims
- Validate token signature using BETTER_AUTH_SECRET
- Reject requests with invalid or expired tokens

**Multi-Tenant Isolation**:
- All MCP tools MUST filter by user_email from JWT
- Database queries MUST include `WHERE user_id = <jwt_user_id>`
- Conversations MUST be scoped to user_id
- NEVER allow cross-user data access

**Security Constraints**:
- No user input should override JWT-derived user_id
- All tool calls include user_email parameter from JWT
- Cohere API key stored in environment variable, never exposed to frontend
- Input validation on all tool parameters

## Phase IV: Containerization & Kubernetes Deployment

### Core Requirements

**Containerization Objectives**:
1. **Frontend Container**: Multi-stage Dockerfile for Next.js with optimized production build
2. **Backend Container**: Multi-stage Dockerfile for FastAPI with Python dependencies
3. **Image Optimization**: Minimal image sizes using Alpine or distroless base images
4. **Security Hardening**: Non-root users, minimal attack surface, no secrets in images
5. **Health Checks**: Liveness and readiness probes for Kubernetes orchestration

**Helm Chart Objectives**:
1. **Frontend Chart**: Deployment, Service, ConfigMap for Next.js app
2. **Backend Chart**: Deployment, Service, ConfigMap, Secret for FastAPI app
3. **Configurable Values**: Replicas, resources, image tags, environment variables
4. **AI-Generated Manifests**: Use kubectl-ai or kagent to generate initial Kubernetes manifests
5. **Template Conversion**: Convert AI-generated manifests to Helm templates with parameterized values

**Minikube Deployment Objectives**:
1. **Cluster Setup**: Initialize Minikube with adequate resources (4GB RAM, 2 CPUs)
2. **Ingress Configuration**: Enable Ingress addon for external access
3. **Image Loading**: Load locally built images into Minikube
4. **Service Deployment**: Deploy frontend and backend using Helm charts
5. **Verification**: Validate deployments, check pod status, test application functionality

### Containerization Workflow

**Step 1: Dockerfile Creation (AI-Assisted)**
- Use Gordon AI (if available) or manual creation for Dockerfiles
- Frontend Dockerfile structure:
  ```dockerfile
  # Stage 1: Dependencies
  FROM node:20-alpine AS deps
  WORKDIR /app
  COPY package*.json ./
  RUN npm ci

  # Stage 2: Build
  FROM node:20-alpine AS builder
  WORKDIR /app
  COPY --from=deps /app/node_modules ./node_modules
  COPY . .
  RUN npm run build

  # Stage 3: Production
  FROM node:20-alpine AS runner
  WORKDIR /app
  ENV NODE_ENV=production
  RUN addgroup -g 1001 -S nodejs && adduser -S nextjs -u 1001
  COPY --from=builder --chown=nextjs:nodejs /app/.next ./.next
  COPY --from=builder /app/node_modules ./node_modules
  COPY --from=builder /app/package.json ./package.json
  USER nextjs
  EXPOSE 3000
  CMD ["npm", "start"]
  ```

- Backend Dockerfile structure:
  ```dockerfile
  # Stage 1: Dependencies
  FROM python:3.13-slim AS deps
  WORKDIR /app
  RUN pip install uv
  COPY pyproject.toml uv.lock ./
  RUN uv sync --frozen

  # Stage 2: Production
  FROM python:3.13-slim AS runner
  WORKDIR /app
  RUN addgroup --gid 1001 appgroup && adduser --uid 1001 --gid 1001 --disabled-password appuser
  COPY --from=deps /app/.venv /app/.venv
  COPY ./src ./src
  USER appuser
  EXPOSE 8000
  CMD [".venv/bin/uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
  ```

**Step 2: Image Building & Testing**
- Build images locally: `docker build -f docker/frontend.Dockerfile -t todo-frontend:latest ./frontend`
- Test containers locally: `docker run -p 3000:3000 todo-frontend:latest`
- Verify health endpoints and functionality
- Load images into Minikube: `minikube image load todo-frontend:latest`

**Step 3: Kubernetes Manifest Generation (AI-Assisted)**
- Use kubectl-ai to generate initial manifests:
  - `kubectl-ai create deployment for todo-frontend with image todo-frontend:latest and 2 replicas`
  - `kubectl-ai create service for todo-frontend on port 3000`
  - `kubectl-ai create configmap for todo-frontend with environment variables`
- Review and validate generated manifests
- Save manifests to `k8s/` directory for reference

**Step 4: Helm Chart Creation**
- Convert AI-generated manifests to Helm templates
- Create `charts/frontend/` and `charts/backend/` directories
- Define `Chart.yaml` with metadata (name, version, description)
- Define `values.yaml` with configurable parameters:
  ```yaml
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
    - name: NEXT_PUBLIC_API_URL
      value: "http://backend:8000"
  ```
- Create templates: `deployment.yaml`, `service.yaml`, `configmap.yaml`, `secret.yaml`

**Step 5: Deployment to Minikube**
- Install Helm charts: `helm install todo-frontend ./charts/frontend`
- Verify deployments: `kubectl get pods,svc,deployments`
- Check logs: `kubectl logs -f deployment/todo-frontend`
- Port forward for testing: `kubectl port-forward svc/todo-frontend 3000:3000`
- Access application: `http://localhost:3000`

### Security & Secrets Management

**Kubernetes Secrets**:
- Create secrets for sensitive data:
  ```bash
  kubectl create secret generic backend-secrets \
    --from-literal=COHERE_API_KEY=<key> \
    --from-literal=BETTER_AUTH_SECRET=<secret> \
    --from-literal=DATABASE_URL=<url>
  ```
- Reference secrets in Helm templates:
  ```yaml
  env:
    - name: COHERE_API_KEY
      valueFrom:
        secretKeyRef:
          name: backend-secrets
          key: COHERE_API_KEY
  ```
- NEVER commit secrets to version control
- Use `.gitignore` for `k8s/secrets/` directory
- Document secret creation in deployment specs

**ConfigMaps**:
- Use ConfigMaps for non-sensitive configuration
- Separate configuration from code
- Enable environment-specific configurations
- Version ConfigMaps with deployments

### AI DevOps Integration

**kubectl-ai Usage**:
- Natural language Kubernetes operations
- Generate manifests from descriptions
- Troubleshoot deployment issues
- Query cluster state conversationally

**kagent Usage**:
- Intelligent cluster diagnostics
- Resource optimization recommendations
- Automated troubleshooting workflows
- Performance analysis and tuning

**Best Practices**:
- Always review AI-generated configurations before applying
- Validate manifests with `kubectl apply --dry-run=client`
- Test in local Minikube before cloud deployment
- Document AI-assisted decisions in deployment specs
- Create ADRs for significant infrastructure choices

## Development Workflow

### Feature Implementation Flow

1. **Specification Phase**
   - Write spec in `/specs/features/<feature-name>.md`
   - Include user stories, acceptance criteria, API contracts
   - Review and refine spec with user

2. **Planning Phase** (if complex)
   - Run `/sp.plan` to generate implementation plan
   - Document architectural decisions
   - Suggest ADRs for significant decisions

3. **Task Breakdown** (if complex)
   - Run `/sp.tasks` to generate testable tasks
   - Tasks must reference code precisely
   - Include test cases for each task

4. **Implementation Phase**
   - Use Claude Code to generate implementation from specs
   - Follow Test-First Development
   - Create PHR for implementation session
   - Refine spec if Claude Code output is incorrect

5. **Verification Phase**
   - Run all tests
   - Verify acceptance criteria met
   - Test manually if needed

6. **Documentation Phase**
   - Update README with setup instructions
   - Document API endpoints
   - Document deployment procedures

### Phase III Workflow Specifics

**Cohere API Setup**:
1. Add COHERE_API_KEY to `.env` file
2. Install Cohere Python SDK: `pip install cohere`
3. Create Cohere client in backend service layer
4. Configure chat endpoint with tool definitions

**MCP Server Setup**:
1. Install Official MCP SDK: `pip install mcp`
2. Define 5 tools in `backend/src/mcp_server/tools.py`
3. Each tool: stateless, database-backed, user-isolated
4. Register tools with MCP server

**ChatKit Frontend Setup**:
1. Install OpenAI ChatKit: `npm install @openai/chatkit`
2. Configure domain allowlist in environment
3. Build chat UI component with history display
4. Integrate with `/api/{user_id}/chat` endpoint
5. Display tool calls visually in chat interface

### Phase IV Workflow Specifics

**Docker Setup**:
1. Create `docker/` directory in project root
2. Create separate Dockerfiles for frontend and backend
3. Create `.dockerignore` files to exclude unnecessary files
4. Use Gordon AI (if available) for Dockerfile generation assistance
5. Build and test images locally before Minikube deployment

**Helm Chart Setup**:
1. Create `charts/` directory with subdirectories for each service
2. Use kubectl-ai or kagent to generate initial Kubernetes manifests
3. Convert manifests to Helm templates with parameterized values
4. Define `Chart.yaml` with proper metadata and versioning
5. Create comprehensive `values.yaml` with all configurable parameters
6. Test Helm charts with `helm lint` and `helm template`

**Minikube Deployment**:
1. Start Minikube: `minikube start --memory=4096 --cpus=2`
2. Enable Ingress: `minikube addons enable ingress`
3. Build Docker images locally
4. Load images into Minikube: `minikube image load <image-name>`
5. Create Kubernetes secrets for sensitive data
6. Install Helm charts: `helm install <release-name> ./charts/<service>`
7. Verify deployments: `kubectl get all`
8. Port forward for testing: `kubectl port-forward svc/<service> <port>:<port>`
9. Test application functionality end-to-end

**Deployment Specification**:
- Create `specs/deployment/docker.md` for Dockerfile specifications
- Create `specs/deployment/helm.md` for Helm chart specifications
- Document Minikube setup procedures
- Include troubleshooting guides for common issues

### Git Workflow

**Commit Requirements**:
- ONLY create commits when requested by user
- Follow Git Safety Protocol (see CLAUDE.md)
- NEVER skip hooks or force push to main/master without explicit user request
- Commit message format:
  ```
  [Descriptive message focusing on "why" not "what"]

  🤖 Generated with [Claude Code](https://claude.com/claude-code)

  Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>
  ```

**Branch Strategy** (if used):
- Feature branches for each phase
- Main branch protected
- Create PRs for phase completions

### Pull Request Requirements

**When user requests PR creation**:
1. Understand full commit history from branch divergence
2. Analyze all changes (not just latest commit)
3. Draft comprehensive PR summary with test plan
4. Push to remote with `-u` flag if needed
5. Use `gh pr create` with proper template
6. Include documentation updates and deployment notes

## Quality Standards

### Code Quality

- **Security**: No vulnerabilities (XSS, SQL injection, command injection, OWASP Top 10)
- **Performance**: Efficient queries, proper indexing, optimized assets
- **Scalability**: Stateless services, horizontal scaling support (Phase IV+)
- **Observability**: Structured logging, error tracking, monitoring (Phase V)
- **Documentation**: README, API docs, setup instructions

### API Standards (Phase II+)

- RESTful conventions
- Consistent error responses with HTTP status codes
- JSON request/response format
- API versioning if needed
- Proper authentication and authorization
- Input validation and sanitization

### MCP Tools Standards (Phase III+)

**Tool Naming**: verb_noun format (e.g., `add_task`, `list_tasks`)

**Required 5 Tools**:

1. **add_task**
   - Parameters: `title` (string), `user_email` (string, from JWT)
   - Returns: `{status: "success", task_id: string, message: string}`
   - Behavior: Creates new task in database for user

2. **list_tasks**
   - Parameters: `user_email` (string, from JWT), `status` (optional: "pending" | "completed")
   - Returns: `{status: "success", tasks: Array<Task>, count: number}`
   - Behavior: Retrieves all tasks for user, optionally filtered by status

3. **complete_task**
   - Parameters: `task_id` (string), `user_email` (string, from JWT)
   - Returns: `{status: "success" | "error", message: string}`
   - Behavior: Marks task as completed, validates ownership

4. **update_task**
   - Parameters: `task_id` (string), `title` (string), `user_email` (string, from JWT)
   - Returns: `{status: "success" | "error", message: string}`
   - Behavior: Updates task title, validates ownership

5. **delete_task**
   - Parameters: `task_id` (string), `user_email` (string, from JWT)
   - Returns: `{status: "success" | "error", message: string}`
   - Behavior: Deletes task, validates ownership

**Tool Standards**:
- Stateless tools that store state in database
- Clear parameter definitions with types and descriptions
- Consistent return format with status and data
- Error handling with meaningful messages
- User isolation enforced in every tool
- Async database operations for performance

### Database Standards

- SQLModel for all database operations
- Proper foreign key relationships
- Indexes on frequently queried fields
- Migration scripts for schema changes
- Connection pooling
- Environment-based connection strings

**Phase III Database Extensions**:

**Conversation Model**:
```python
class Conversation(SQLModel, table=True):
    id: str  # UUID
    user_id: str  # From JWT
    created_at: datetime
    updated_at: datetime
```

**Message Model**:
```python
class Message(SQLModel, table=True):
    id: str  # UUID
    conversation_id: str  # FK to Conversation
    role: str  # "user" | "assistant"
    content: str  # Message text
    tool_calls: Optional[str]  # JSON string of tool invocations
    created_at: datetime
```

**Indexes**:
- `conversation.user_id` (for user isolation)
- `message.conversation_id` (for history loading)
- `message.created_at` (for chronological ordering)

### Deployment Standards (Phase IV+)

**Local Kubernetes (Minikube) - Phase IV**:
- **Dockerfiles**: Multi-stage builds for all services in `docker/` directory
- **Image Optimization**: Alpine or slim base images, minimal layers, non-root users
- **Helm Charts**: Organized in `charts/<service>/` with Chart.yaml, values.yaml, templates/
- **ConfigMaps**: Non-sensitive configuration (API URLs, feature flags, app settings)
- **Secrets**: Sensitive data (COHERE_API_KEY, BETTER_AUTH_SECRET, DATABASE_URL)
- **Resource Limits**: CPU and memory limits defined for all containers
- **Health Checks**: Liveness and readiness probes configured
- **Ingress**: Optional Ingress configuration for external access
- **AI DevOps**: Use kubectl-ai or kagent for manifest generation and troubleshooting
- **Documentation**: Comprehensive deployment guide in `specs/deployment/`

**Dockerfile Best Practices**:
- Use multi-stage builds to minimize final image size
- Copy only necessary files (use .dockerignore)
- Run as non-root user for security
- Use specific base image versions (not `latest`)
- Combine RUN commands to reduce layers
- Order commands from least to most frequently changing
- Include health check endpoints in application code
- Document build arguments and environment variables

**Helm Chart Best Practices**:
- Use semantic versioning for Chart.yaml
- Parameterize all environment-specific values
- Include resource requests and limits
- Use ConfigMaps for configuration, Secrets for sensitive data
- Add helpful comments in values.yaml
- Test with `helm lint` and `helm template` before installation
- Document all configurable values
- Include NOTES.txt for post-installation instructions

**Minikube Best Practices**:
- Allocate sufficient resources (minimum 4GB RAM, 2 CPUs)
- Enable necessary addons (ingress, metrics-server, dashboard)
- Use `minikube image load` for local images (faster than registry)
- Use `kubectl port-forward` for development testing
- Monitor resource usage with `minikube dashboard`
- Clean up unused resources regularly
- Document cluster setup and configuration

**Cloud Kubernetes (DOKS/GKE/AKS) - Phase V**:
- Production-grade Helm charts
- Horizontal Pod Autoscaling
- Ingress configuration
- TLS certificates
- Monitoring and logging configured

**Dapr Integration (Phase V)**:
- Component specifications in YAML
- Pub/Sub for event-driven communication
- State management for conversation state
- Bindings for scheduled tasks (cron)
- Secrets management for credentials

## Constraints and Non-Goals

### Constraints

- **No Manual Coding**: All code must be generated from specs via Claude Code
- **No Skipping Phases**: Must complete phases in order (I → II → III → IV → V)
- **WSL 2 Required**: Windows users must use WSL 2 for development
- **Individual Work**: No team submissions - individual hackathon
- **Technology Stack Fixed**: Cannot substitute core technologies without justification
- **Cohere API Only**: Phase III MUST use Cohere API, not OpenAI API

### Non-Goals

- **No Over-Engineering**: Don't add features beyond phase requirements
- **No Premature Optimization**: Optimize only when needed
- **No Unrelated Refactoring**: Change only code related to current feature
- **No Auto-Documentation**: Don't create docs unless explicitly requested

## Success Criteria

### Phase Completion Criteria

**Phase I: In-Memory Python Console App**
- [ ] Console app with all 5 Basic Level features
- [ ] Spec files in `/specs`
- [ ] Clean Python project structure
- [ ] Tests passing
- [ ] GitHub repository with proper structure

**Phase II: Full-Stack Web Application**
- [ ] Responsive web UI with all Basic Level features
- [ ] RESTful API with proper endpoints
- [ ] Better Auth authentication working
- [ ] JWT token verification
- [ ] Neon DB integrated
- [ ] Deployed on Vercel (frontend) and accessible backend
- [ ] Monorepo structure with specs

**Phase III: AI-Powered Todo Chatbot (CURRENT PHASE)**
- [ ] ChatKit UI integrated in frontend
- [ ] Cohere API client functional in backend
- [ ] MCP server with all 5 tools (add_task, list_tasks, complete_task, update_task, delete_task)
- [ ] Stateless `/api/{user_id}/chat` endpoint implemented
- [ ] Database models for Conversation and Message created
- [ ] Natural language task management working (all 5 basic features)
- [ ] "Who am I?" user email query functional
- [ ] JWT authentication enforced on chat endpoint
- [ ] Multi-tenant isolation verified (users cannot access others' data)
- [ ] Tool chaining working for complex queries
- [ ] Error handling graceful with friendly messages
- [ ] Conversation history persisted and loaded correctly
- [ ] COHERE_API_KEY configured in environment
- [ ] ChatKit domain allowlist configured

**Phase IV: Local Kubernetes Deployment (CURRENT PHASE)**
- [ ] Multi-stage Dockerfiles created for frontend and backend
- [ ] Docker images built and tested locally
- [ ] Images optimized (Alpine/slim base, non-root user, minimal layers)
- [ ] `.dockerignore` files configured to exclude unnecessary files
- [ ] Health check endpoints implemented in applications
- [ ] Helm charts created for frontend and backend services
- [ ] `Chart.yaml` with proper metadata and versioning
- [ ] `values.yaml` with all configurable parameters
- [ ] Helm templates for Deployment, Service, ConfigMap, Secret
- [ ] Minikube cluster initialized with adequate resources (4GB RAM, 2 CPUs)
- [ ] Ingress addon enabled in Minikube
- [ ] Kubernetes secrets created for sensitive data (COHERE_API_KEY, BETTER_AUTH_SECRET, DATABASE_URL)
- [ ] ConfigMaps created for non-sensitive configuration
- [ ] Docker images loaded into Minikube
- [ ] Helm charts installed successfully
- [ ] All pods running and healthy (liveness/readiness probes passing)
- [ ] Services accessible via port-forwarding
- [ ] Frontend and backend communication working
- [ ] Database connectivity verified from backend pods
- [ ] Chatbot functionality working in Kubernetes deployment
- [ ] kubectl-ai and/or kagent used for manifest generation or troubleshooting
- [ ] Deployment specifications created in `specs/deployment/`
- [ ] Documentation for Minikube setup and deployment procedures
- [ ] Resource limits and requests defined for all containers
- [ ] No secrets committed to version control

**Phase V: Advanced Cloud Deployment**
- [ ] All Advanced Level features implemented (Recurring Tasks, Due Dates, Reminders)
- [ ] All Intermediate Level features implemented (Priorities, Tags, Search, Filter, Sort)
- [ ] Kafka integration with Redpanda Cloud
- [ ] Dapr components configured (Pub/Sub, State, Bindings, Secrets, Service Invocation)
- [ ] Deployed on cloud Kubernetes (DOKS/GKE/AKS)
- [ ] CI/CD pipeline with GitHub Actions
- [ ] Monitoring and logging configured
- [ ] Event-driven architecture functional

### Bonus Criteria (Optional)

- [ ] **Reusable Intelligence**: Create and use Claude Code Subagents and Agent Skills
- [ ] **Cloud-Native Blueprints**: Create and use blueprints via Agent Skills
- [ ] **Multi-language Support**: Support Urdu in chatbot
- [ ] **Voice Commands**: Add voice input for todo commands

### Repository Structure Requirements

**Repository Must Contain**:
- Constitution file (this document)
- `/specs` folder with all specification files organized by type
- `/history/prompts` folder with PHR records
- `/history/adr` folder with ADRs (if any)
- `/src` or phase-appropriate source folders
- `README.md` with comprehensive setup instructions
- `CLAUDE.md` with Claude Code instructions and development guidance
- Working code for completed phases
- Tests for all implemented features

## Governance

### Constitution Authority

- This constitution supersedes all other development practices
- All development must comply with principles outlined here
- All code reviews must verify constitutional compliance
- Complexity must be justified against simplicity principle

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

### Runtime Guidance

- Use `CLAUDE.md` files for runtime development guidance
- Constitution provides principles, CLAUDE.md provides implementation patterns
- When conflict arises, constitution takes precedence

## Key Success Metrics

**Technical Excellence**:
- All phases completed with working deployments
- All tests passing
- No security vulnerabilities
- Clean, maintainable code structure
- Comprehensive documentation

**Spec-Driven Development**:
- Every feature has corresponding spec
- PHR created for all development sessions
- ADRs created for significant decisions
- Clear traceability from spec to implementation

**Phase III Chatbot Excellence**:
- Natural language understanding accurate for all 5 basic features
- Tool invocation success rate > 95%
- Response latency < 2 seconds for simple queries
- Conversation context maintained across multiple turns
- Zero cross-user data leakage (perfect isolation)
- Graceful error handling with helpful messages
- User satisfaction with conversational interface

**Phase IV Deployment Excellence**:
- Docker image build success rate 100%
- Container startup time < 30 seconds
- All health checks passing consistently
- Helm chart installation success without errors
- Zero configuration drift between environments
- Resource utilization within defined limits
- Pod restart count = 0 (stable deployments)
- Service discovery and communication working
- Secrets properly isolated and never exposed
- AI DevOps tools successfully used for at least one operation

**Learning Outcomes**:
- Mastery of Claude Code and Spec-Kit Plus
- Understanding of full-stack development with modern tools
- Experience with AI agent development (MCP, Cohere API)
- Proficiency in cloud-native technologies (Kubernetes, Helm, Dapr, Kafka)
- Containerization expertise with Docker and multi-stage builds
- AIOps experience with kubectl-ai and kagent
- Understanding of Kubernetes orchestration and service mesh concepts
- Experience with Helm chart development and package management
- Security best practices for containerized applications
- Evolution from "syntax writer" to "system architect"

---

**Version**: 4.0.0
**Ratified**: 2025-12-26
**Last Amended**: 2026-01-30

**Remember**: The future of software development is AI-native and spec-driven. Your role is evolving from "syntax writer" to "system architect." Phase IV teaches you to containerize and orchestrate intelligent applications on Kubernetes, leveraging AI DevOps tools for efficient cluster management. This project will teach you the Architecture of Intelligence and Cloud-Native Deployment.

May your specs be clear, your code be clean, your containers be optimized, and your clusters be resilient! 🚀🤖☸️
