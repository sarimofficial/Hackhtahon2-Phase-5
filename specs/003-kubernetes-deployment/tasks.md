# Tasks: Phase IV - Local Kubernetes Deployment

**Input**: Design documents from `/specs/003-kubernetes-deployment/`
**Prerequisites**: plan.md (complete), spec.md (complete)

**Tests**: Tests are NOT explicitly requested in the specification. This task list focuses on implementation and validation tasks only.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Monorepo structure**: `frontend/`, `backend/`, `docker/`, `charts/`, `k8s/`, `demo/`
- Deployment artifacts in new top-level directories
- Existing Phase III code remains unchanged

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and directory structure for Phase IV deployment artifacts

- [x] T001 Create docker/ directory structure with README.md
- [x] T002 [P] Create charts/ directory structure for Helm charts
- [x] T003 [P] Create k8s/ directory with subdirectories (ai-generated/, secrets/)
- [x] T004 [P] Create demo/ directory with subdirectories (screenshots/, logs/)
- [x] T005 [P] Create specs/deployment/ directory for deployment specifications
- [x] T006 Update .gitignore to exclude k8s/secrets/ and sensitive files
- [x] T007 [P] Create k8s/secrets/.gitignore to ignore all secrets
- [x] T008 [P] Create docker/.dockerignore.frontend for Next.js build exclusions
- [x] T009 [P] Create docker/.dockerignore.backend for FastAPI build exclusions

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T010 Verify Minikube installation and version (v1.32+)
- [ ] T011 [P] Verify Docker installation and Docker daemon running
- [ ] T012 [P] Verify Helm installation and version (v3.13+)
- [ ] T013 [P] Verify kubectl installation and version (v1.28+)
- [ ] T014 Start Minikube cluster with docker driver, 4 CPUs, 8GB RAM in minikube start command
- [ ] T015 Enable Minikube ingress addon using minikube addons enable ingress
- [ ] T016 [P] Enable Minikube dashboard addon using minikube addons enable dashboard
- [ ] T017 [P] Enable Minikube metrics-server addon using minikube addons enable metrics-server
- [ ] T018 Verify Minikube cluster is running and healthy with kubectl cluster-info
- [x] T019 Document Minikube setup procedure in specs/deployment/minikube.md

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

**⚠️ STATUS**: Tools not installed - T010-T018 require Minikube, Docker, Helm, kubectl to be installed per specs/deployment/minikube.md

---

## Phase 3: User Story 1 - Application Containerization (Priority: P1) 🎯 MVP

**Goal**: Containerize Phase III AI Todo Chatbot (Next.js frontend + FastAPI backend) into optimized, production-ready Docker images

**Independent Test**: Build Docker images locally, run containers with `docker run`, verify both services start successfully and maintain all Phase III chatbot functionality

### Implementation for User Story 1

- [ ] T020 [P] [US1] Research Gordon AI availability and test with sample Dockerfile prompt
- [x] T021 [P] [US1] Document Docker strategy (Gordon-first vs Docker Engineer fallback) in specs/deployment/docker.md
- [x] T022 [US1] Create multi-stage Dockerfile for Next.js frontend in docker/frontend.Dockerfile (node:20-alpine base, production build, non-root user, < 200MB target)
- [x] T023 [US1] Create multi-stage Dockerfile for FastAPI backend in docker/backend.Dockerfile (python:3.13-slim base, uv dependencies, non-root user, < 150MB target)
- [x] T024 [P] [US1] Add health check endpoint /api/health to frontend in frontend/src/app/api/health/route.ts
- [x] T025 [P] [US1] Add readiness check endpoint /api/ready to frontend in frontend/src/app/api/ready/route.ts
- [x] T026 [P] [US1] Add health check endpoint /health to backend in backend/src/routes/health.py
- [x] T027 [P] [US1] Add readiness check endpoint /ready to backend in backend/src/routes/health.py (check DB connectivity)
- [ ] T028 [US1] Build frontend Docker image with tag todo-frontend:latest using docker build command
- [ ] T029 [US1] Build backend Docker image with tag todo-backend:latest using docker build command
- [ ] T030 [US1] Verify frontend image size is < 200MB using docker images command
- [ ] T031 [US1] Verify backend image size is < 150MB using docker images command
- [ ] T032 [US1] Test frontend container locally with docker run on port 3000, verify UI loads
- [ ] T033 [US1] Test backend container locally with docker run on port 8000, verify API responds
- [ ] T034 [US1] Test frontend-backend communication with environment variable NEXT_PUBLIC_API_URL
- [ ] T035 [US1] Verify no secrets embedded in images by inspecting image layers with docker history
- [ ] T036 [US1] Load frontend image into Minikube using minikube image load todo-frontend:latest
- [ ] T037 [US1] Load backend image into Minikube using minikube image load todo-backend:latest
- [ ] T038 [US1] Document Docker build procedures in docker/README.md with build commands and optimization notes

**Checkpoint**: At this point, User Story 1 should be fully functional - Docker images built, tested locally, and loaded into Minikube

---

## Phase 4: User Story 2 - Kubernetes Deployment with Helm (Priority: P1)

**Goal**: Deploy containerized Todo Chatbot to Minikube using Helm charts with proper service discovery and configuration management

**Independent Test**: Install Helm charts on fresh Minikube cluster, verify all pods reach Running state, access application via port-forwarding, confirm end-to-end chatbot functionality

### Implementation for User Story 2

- [ ] T039 [P] [US2] Research kubectl-ai installation and test with sample manifest generation command
- [ ] T040 [P] [US2] Research kagent installation and test with sample cluster diagnosis command
- [ ] T041 [US2] Document AI DevOps tools installation in specs/deployment/helm.md
- [ ] T042 [P] [US2] Use kubectl-ai to generate initial frontend Deployment manifest, save to k8s/ai-generated/frontend-deployment.yaml
- [ ] T043 [P] [US2] Use kubectl-ai to generate initial frontend Service manifest, save to k8s/ai-generated/frontend-service.yaml
- [ ] T044 [P] [US2] Use kubectl-ai to generate initial backend Deployment manifest, save to k8s/ai-generated/backend-deployment.yaml
- [ ] T045 [P] [US2] Use kubectl-ai to generate initial backend Service manifest, save to k8s/ai-generated/backend-service.yaml
- [x] T046 [US2] Create frontend Helm chart structure in charts/frontend/ with Chart.yaml, values.yaml, templates/
- [x] T047 [US2] Create frontend Chart.yaml with metadata (name: todo-frontend, version: 1.0.0, appVersion: 1.0.0)
- [x] T048 [US2] Create frontend values.yaml with configurable parameters (replicaCount: 2, image, service, resources, env, probes)
- [x] T049 [P] [US2] Create frontend Deployment template in charts/frontend/templates/deployment.yaml
- [x] T050 [P] [US2] Create frontend Service template in charts/frontend/templates/service.yaml
- [x] T051 [P] [US2] Create frontend ConfigMap template in charts/frontend/templates/configmap.yaml
- [x] T052 [P] [US2] Create frontend Ingress template (optional) in charts/frontend/templates/ingress.yaml
- [x] T053 [US2] Create backend Helm chart structure in charts/backend/ with Chart.yaml, values.yaml, templates/
- [x] T054 [US2] Create backend Chart.yaml with metadata (name: todo-backend, version: 1.0.0, appVersion: 1.0.0)
- [x] T055 [US2] Create backend values.yaml with configurable parameters (replicaCount: 2, image, service, resources, secrets, probes)
- [x] T056 [P] [US2] Create backend Deployment template in charts/backend/templates/deployment.yaml
- [x] T057 [P] [US2] Create backend Service template in charts/backend/templates/service.yaml
- [x] T058 [P] [US2] Create backend ConfigMap template in charts/backend/templates/configmap.yaml
- [ ] T059 [P] [US2] Create backend Secret template in charts/backend/templates/secret.yaml
- [x] T060 [P] [US2] Create backend Ingress template (optional) in charts/backend/templates/ingress.yaml
- [ ] T061 [US2] Validate frontend Helm chart with helm lint charts/frontend/
- [ ] T062 [US2] Validate backend Helm chart with helm lint charts/backend/
- [ ] T063 [US2] Test frontend Helm template rendering with helm template charts/frontend/ --dry-run
- [ ] T064 [US2] Test backend Helm template rendering with helm template charts/backend/ --dry-run
- [x] T065 [US2] Create Kubernetes secrets creation script in k8s/secrets/create-secrets.sh (COHERE_API_KEY, BETTER_AUTH_SECRET, DATABASE_URL)
- [x] T066 [US2] Document secret creation procedure in k8s/secrets/README.md
- [ ] T067 [US2] Execute secret creation script to create backend-secrets in Minikube cluster
- [ ] T068 [US2] Install backend Helm chart with helm install todo-backend charts/backend/
- [ ] T069 [US2] Verify backend pods reach Running state within 60 seconds using kubectl get pods
- [ ] T070 [US2] Verify backend service is created using kubectl get svc
- [ ] T071 [US2] Install frontend Helm chart with helm install todo-frontend charts/frontend/
- [ ] T072 [US2] Verify frontend pods reach Running state within 60 seconds using kubectl get pods
- [ ] T073 [US2] Verify frontend service is created using kubectl get svc
- [ ] T074 [US2] Test frontend access via port-forward using kubectl port-forward svc/todo-frontend 3000:3000
- [ ] T075 [US2] Test backend access via port-forward using kubectl port-forward svc/todo-backend 8000:8000
- [ ] T076 [US2] Verify frontend-backend communication using Kubernetes DNS (http://todo-backend:8000)
- [ ] T077 [US2] Test end-to-end chatbot functionality (add task, list tasks, complete task, update task, delete task, "Who am I?")
- [ ] T078 [US2] Test Helm upgrade with updated values (change replica count) using helm upgrade
- [ ] T079 [US2] Verify zero-downtime upgrade completed successfully
- [ ] T080 [US2] Document Helm chart structure and deployment procedures in charts/frontend/README.md
- [ ] T081 [US2] Document Helm chart structure and deployment procedures in charts/backend/README.md

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - Application containerized and deployed to Kubernetes

---

## Phase 5: User Story 3 - Deployment Health & Observability (Priority: P2)

**Goal**: Implement comprehensive health monitoring and observability for production-readiness demonstration

**Independent Test**: Deploy application, check pod health status, review logs, trigger failure scenarios (kill pod), verify automatic recovery

### Implementation for User Story 3

- [ ] T082 [P] [US3] Configure liveness probe for frontend in charts/frontend/templates/deployment.yaml (path: /api/health, initialDelaySeconds: 30, periodSeconds: 10)
- [ ] T083 [P] [US3] Configure readiness probe for frontend in charts/frontend/templates/deployment.yaml (path: /api/ready, initialDelaySeconds: 10, periodSeconds: 5)
- [ ] T084 [P] [US3] Configure liveness probe for backend in charts/backend/templates/deployment.yaml (path: /health, initialDelaySeconds: 30, periodSeconds: 10)
- [ ] T085 [P] [US3] Configure readiness probe for backend in charts/backend/templates/deployment.yaml (path: /ready, initialDelaySeconds: 15, periodSeconds: 5)
- [ ] T086 [P] [US3] Define resource limits for frontend in charts/frontend/values.yaml (CPU: 500m, Memory: 512Mi)
- [ ] T087 [P] [US3] Define resource requests for frontend in charts/frontend/values.yaml (CPU: 250m, Memory: 256Mi)
- [ ] T088 [P] [US3] Define resource limits for backend in charts/backend/values.yaml (CPU: 1000m, Memory: 1Gi)
- [ ] T089 [P] [US3] Define resource requests for backend in charts/backend/values.yaml (CPU: 500m, Memory: 512Mi)
- [ ] T090 [US3] Upgrade frontend Helm chart with health probes using helm upgrade todo-frontend charts/frontend/
- [ ] T091 [US3] Upgrade backend Helm chart with health probes using helm upgrade todo-backend charts/backend/
- [ ] T092 [US3] Verify liveness probes are configured using kubectl describe pod for frontend
- [ ] T093 [US3] Verify liveness probes are configured using kubectl describe pod for backend
- [ ] T094 [US3] Verify readiness probes are configured using kubectl describe pod for frontend
- [ ] T095 [US3] Verify readiness probes are configured using kubectl describe pod for backend
- [ ] T096 [US3] Test automatic restart by killing a frontend pod using kubectl delete pod
- [ ] T097 [US3] Verify new frontend pod is scheduled and starts within 60 seconds
- [ ] T098 [US3] Test automatic restart by killing a backend pod using kubectl delete pod
- [ ] T099 [US3] Verify new backend pod is scheduled and starts within 60 seconds
- [ ] T100 [US3] Verify service availability maintained during pod restart
- [ ] T101 [US3] Check frontend logs using kubectl logs for structured logging
- [ ] T102 [US3] Check backend logs using kubectl logs for structured logging
- [ ] T103 [US3] Monitor resource usage using kubectl top pods
- [ ] T104 [US3] Verify CPU and memory usage within defined limits
- [ ] T105 [US3] Access Minikube dashboard using minikube dashboard
- [ ] T106 [US3] Verify all deployments show green status in dashboard
- [ ] T107 [US3] Verify no warning or error events in dashboard
- [ ] T108 [US3] Document observability procedures in specs/deployment/minikube.md

**Checkpoint**: All health checks configured, automatic recovery verified, observability demonstrated

---

## Phase 6: User Story 4 - AI-Assisted DevOps Operations (Priority: P2)

**Goal**: Demonstrate modern AIOps practices using kubectl-ai and kagent for manifest generation, troubleshooting, and optimization

**Independent Test**: Perform at least 3 AI-assisted operations, document commands and outputs, verify AI-generated configurations work correctly

### Implementation for User Story 4

- [ ] T109 [P] [US4] Use kubectl-ai to generate a ConfigMap manifest for frontend configuration, save output to k8s/ai-generated/frontend-configmap.yaml
- [ ] T110 [P] [US4] Validate kubectl-ai generated ConfigMap with kubectl apply --dry-run=client
- [ ] T111 [P] [US4] Document kubectl-ai operation #1 in demo/logs/ai-devops-operations.log (command, output, validation)
- [ ] T112 [P] [US4] Use kagent to diagnose cluster health and resource utilization
- [ ] T113 [P] [US4] Document kagent operation #2 in demo/logs/ai-devops-operations.log (command, output, insights)
- [ ] T114 [P] [US4] Use kagent to optimize resource allocation for frontend deployment
- [ ] T115 [P] [US4] Document kagent operation #3 in demo/logs/ai-devops-operations.log (command, output, recommendations)
- [ ] T116 [US4] Apply kagent resource optimization recommendations to charts/frontend/values.yaml if beneficial
- [ ] T117 [US4] Test AI-generated configurations by applying to cluster
- [ ] T118 [US4] Verify AI-generated resources function correctly
- [ ] T119 [US4] Create AI DevOps operations summary in demo/README.md with all 3+ operations documented
- [ ] T120 [US4] Document kubectl-ai and kagent usage patterns in specs/deployment/helm.md

**Checkpoint**: AI DevOps operations demonstrated and documented with evidence of kubectl-ai and kagent usage

---

## Phase 7: User Story 5 - Hackathon Demonstration & Validation (Priority: P3)

**Goal**: Create demo-perfect deployment with comprehensive documentation, validation checklist, and demo assets for hackathon judges

**Independent Test**: Follow deployment guide from scratch, verify all success criteria met, run validation checklist, confirm production-readiness

### Implementation for User Story 5

- [ ] T121 [P] [US5] Create quickstart deployment guide in specs/003-kubernetes-deployment/quickstart.md (prerequisites, setup, deployment, verification, troubleshooting)
- [ ] T122 [P] [US5] Create deployment validation checklist in specs/003-kubernetes-deployment/checklists/deployment.md (22 success criteria from spec)
- [ ] T123 [P] [US5] Capture screenshot of Docker images built in demo/screenshots/01-docker-build.png
- [ ] T124 [P] [US5] Capture screenshot of Minikube dashboard showing all pods Running in demo/screenshots/02-minikube-dashboard.png
- [ ] T125 [P] [US5] Capture screenshot of kubectl get pods output in demo/screenshots/03-pods-running.png
- [ ] T126 [P] [US5] Capture screenshot of chatbot working in browser in demo/screenshots/04-chatbot-working.png
- [ ] T127 [P] [US5] Save deployment success logs to demo/logs/deployment-success.log
- [ ] T128 [P] [US5] Create deploy-break-heal demo script in demo/deploy-break-heal.sh (deploy → delete pod → verify auto-recovery)
- [ ] T129 [US5] Test deploy-break-heal script and verify automatic recovery works
- [ ] T130 [US5] Document demo script usage in demo/README.md
- [ ] T131 [US5] Update root README.md with Phase IV deployment section (overview, prerequisites, quick start, architecture diagram)
- [ ] T132 [US5] Update root CLAUDE.md with Phase IV deployment guidance for agents
- [ ] T133 [US5] Verify no secrets committed to version control using git status and git log
- [ ] T134 [US5] Run complete deployment validation checklist (all 22 criteria)
- [ ] T135 [US5] Test deployment from scratch following quickstart.md guide
- [ ] T136 [US5] Verify deployment completes in < 15 minutes
- [ ] T137 [US5] Verify all Phase III chatbot features work identically (natural language task management, authentication, conversation history)
- [ ] T138 [US5] Verify security requirements met (no secrets in git, non-root containers, proper secret isolation)
- [ ] T139 [US5] Verify resilience requirements met (automatic recovery, service availability maintained)
- [ ] T140 [US5] Verify observability requirements met (logs accessible, health checks configured, dashboard green)
- [ ] T141 [US5] Create judge evaluation guide in demo/README.md with validation steps and expected outcomes
- [ ] T142 [US5] Document troubleshooting common issues in specs/003-kubernetes-deployment/quickstart.md

**Checkpoint**: All user stories complete, demo assets created, documentation comprehensive, deployment validated and judge-ready

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Final improvements and documentation that affect multiple user stories

- [ ] T143 [P] Create Architecture Decision Record (ADR) in history/adr/004-phase-iv-ai-first-deployment-strategy.md documenting Docker strategy, Helm generation, Minikube resources, Ingress vs port-forward, chart structure decisions
- [ ] T144 [P] Review and optimize Dockerfiles for further size reduction if needed
- [ ] T145 [P] Review and optimize Helm charts for best practices
- [ ] T146 [P] Add helpful comments to Helm templates for maintainability
- [ ] T147 [P] Create NOTES.txt for frontend Helm chart with post-installation instructions
- [ ] T148 [P] Create NOTES.txt for backend Helm chart with post-installation instructions
- [ ] T149 Verify all documentation is complete and accurate
- [ ] T150 Verify all file paths in documentation are correct
- [ ] T151 Run final end-to-end validation of complete deployment
- [ ] T152 Create Prompt History Record (PHR) for tasks execution in history/prompts/kubernetes-deployment/003-phase-iv-deployment-tasks.tasks.prompt.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase completion
- **User Story 2 (Phase 4)**: Depends on User Story 1 completion (needs Docker images)
- **User Story 3 (Phase 5)**: Depends on User Story 2 completion (needs deployed application)
- **User Story 4 (Phase 6)**: Depends on User Story 2 completion (needs deployed cluster)
- **User Story 5 (Phase 7)**: Depends on User Stories 1-4 completion (needs complete deployment)
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on User Story 1 (needs Docker images to deploy)
- **User Story 3 (P2)**: Depends on User Story 2 (needs deployed application to add health checks)
- **User Story 4 (P2)**: Can start after User Story 2 (needs deployed cluster for AI operations)
- **User Story 5 (P3)**: Depends on all previous stories (needs complete deployment for validation)

### Within Each User Story

- Setup tasks before implementation
- Research/documentation before technical work
- Docker images before Helm charts
- Helm charts before deployment
- Deployment before validation
- Core functionality before optimization

### Parallel Opportunities

- **Phase 1 (Setup)**: All tasks marked [P] can run in parallel (T002-T009)
- **Phase 2 (Foundational)**: Tasks T011-T013, T016-T017 can run in parallel
- **User Story 1**: Tasks T020-T021, T024-T027, T030-T031 can run in parallel
- **User Story 2**: Tasks T039-T045, T049-T052, T056-T060 can run in parallel
- **User Story 3**: Tasks T082-T089 can run in parallel
- **User Story 4**: Tasks T109-T115 can run in parallel
- **User Story 5**: Tasks T121-T128 can run in parallel
- **Polish**: Tasks T143-T148 can run in parallel

---

## Parallel Example: User Story 1 (Containerization)

```bash
# Launch research and documentation together:
Task T020: "Research Gordon AI availability"
Task T021: "Document Docker strategy"

# Launch health endpoint creation together:
Task T024: "Add /api/health to frontend"
Task T025: "Add /api/ready to frontend"
Task T026: "Add /health to backend"
Task T027: "Add /ready to backend"

# Launch image verification together:
Task T030: "Verify frontend image size"
Task T031: "Verify backend image size"
```

---

## Parallel Example: User Story 2 (Helm Deployment)

```bash
# Launch AI manifest generation together:
Task T042: "kubectl-ai generate frontend Deployment"
Task T043: "kubectl-ai generate frontend Service"
Task T044: "kubectl-ai generate backend Deployment"
Task T045: "kubectl-ai generate backend Service"

# Launch frontend Helm templates together:
Task T049: "Create frontend Deployment template"
Task T050: "Create frontend Service template"
Task T051: "Create frontend ConfigMap template"
Task T052: "Create frontend Ingress template"

# Launch backend Helm templates together:
Task T056: "Create backend Deployment template"
Task T057: "Create backend Service template"
Task T058: "Create backend ConfigMap template"
Task T059: "Create backend Secret template"
Task T060: "Create backend Ingress template"
```

---

## Implementation Strategy

### MVP First (User Stories 1 & 2 Only)

1. Complete Phase 1: Setup (T001-T009)
2. Complete Phase 2: Foundational (T010-T019) - CRITICAL
3. Complete Phase 3: User Story 1 - Containerization (T020-T038)
4. Complete Phase 4: User Story 2 - Helm Deployment (T039-T081)
5. **STOP and VALIDATE**: Test deployment independently
6. Deploy/demo if ready (MVP = containerized app running on Kubernetes)

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Docker images ready
3. Add User Story 2 → Test independently → Kubernetes deployment ready (MVP!)
4. Add User Story 3 → Test independently → Health checks and observability added
5. Add User Story 4 → Test independently → AI DevOps demonstrated
6. Add User Story 5 → Test independently → Demo-perfect and judge-ready
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers or agents:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Agent A: User Story 1 (Containerization)
3. Once User Story 1 is done:
   - Agent B: User Story 2 (Helm Deployment)
4. Once User Story 2 is done:
   - Agent C: User Story 3 (Health & Observability)
   - Agent D: User Story 4 (AI DevOps) - can run in parallel with US3
5. Once User Stories 3 & 4 are done:
   - Agent E: User Story 5 (Demo & Validation)

---

## Task Summary

**Total Tasks**: 152 tasks
- Phase 1 (Setup): 9 tasks
- Phase 2 (Foundational): 10 tasks
- Phase 3 (User Story 1): 19 tasks
- Phase 4 (User Story 2): 43 tasks
- Phase 5 (User Story 3): 27 tasks
- Phase 6 (User Story 4): 12 tasks
- Phase 7 (User Story 5): 22 tasks
- Phase 8 (Polish): 10 tasks

**Parallel Opportunities**: 67 tasks marked [P] can run in parallel within their phases

**Independent Test Criteria**:
- US1: Build and run Docker containers locally, verify Phase III functionality
- US2: Deploy to Minikube, access via port-forward, verify end-to-end chatbot
- US3: Kill pods, verify automatic recovery, check logs and dashboard
- US4: Execute 3+ AI operations, verify AI-generated configs work
- US5: Follow quickstart guide, complete validation checklist, verify < 15min deployment

**Suggested MVP Scope**: User Stories 1 & 2 (T001-T081) = Containerized application deployed to Kubernetes

---

## Notes

- [P] tasks = different files, no dependencies, can run in parallel
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Tests are NOT included (not requested in specification)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- All tasks include exact file paths for clarity
- AI DevOps tools (kubectl-ai, kagent) are optional but recommended for hackathon differentiation
- Gordon AI is region-dependent; fallback to manual Dockerfile creation if unavailable
