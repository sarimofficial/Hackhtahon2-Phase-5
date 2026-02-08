# Tasks: Helm v4 Charts for Kubernetes Deployment

**Input**: Design documents from `/specs/007-helm-charts/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), quickstart.md

**Tests**: Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Helm charts**: `k8s/charts/`
- **Chart templates**: `k8s/charts/*/templates/`
- **Values files**: `k8s/charts/*/values.yaml`
- **Documentation**: `k8s/charts/*/README.md`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and Helm chart directory structure

- [ ] T001 Create Helm charts root directory: k8s/charts/
- [ ] T002 [P] Create backend chart directory: k8s/charts/backend/
- [ ] T003 [P] Create frontend chart directory: k8s/charts/frontend/
- [ ] T004 [P] Create notification-service chart directory: k8s/charts/notification-service/
- [ ] T005 [P] Create recurring-service chart directory: k8s/charts/recurring-service/
- [ ] T006 [P] Create ingress chart directory: k8s/charts/ingress/
- [ ] T007 [P] Create templates subdirectory in k8s/charts/backend/templates/
- [ ] T008 [P] Create templates subdirectory in k8s/charts/frontend/templates/
- [ ] T009 [P] Create templates subdirectory in k8s/charts/notification-service/templates/
- [ ] T010 [P] Create templates subdirectory in k8s/charts/recurring-service/templates/
- [ ] T011 [P] Create templates subdirectory in k8s/charts/ingress/templates/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core chart metadata and helper templates that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T012 Create Chart.yaml for backend in k8s/charts/backend/Chart.yaml (apiVersion: v2, name, version, appVersion)
- [ ] T013 Create Chart.yaml for frontend in k8s/charts/frontend/Chart.yaml
- [ ] T014 Create Chart.yaml for notification-service in k8s/charts/notification-service/Chart.yaml
- [ ] T015 Create Chart.yaml for recurring-service in k8s/charts/recurring-service/Chart.yaml
- [ ] T016 Create Chart.yaml for ingress in k8s/charts/ingress/Chart.yaml
- [ ] T017 Create _helpers.tpl for backend in k8s/charts/backend/templates/_helpers.tpl with fullname, labels, selectorLabels helpers
- [ ] T018 [P] Create _helpers.tpl for frontend in k8s/charts/frontend/templates/_helpers.tpl
- [ ] T019 [P] Create _helpers.tpl for notification-service in k8s/charts/notification-service/templates/_helpers.tpl
- [ ] T020 [P] Create _helpers.tpl for recurring-service in k8s/charts/recurring-service/templates/_helpers.tpl
- [ ] T021 Run helm lint on all charts to validate Chart.yaml and _helpers.tpl

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Deploy All Services via Helm (Priority: P1) 🎯 MVP

**Goal**: Deploy all four services to Kubernetes using Helm charts with correct configuration

**Independent Test**: Run `helm install` for each chart, verify all pods running with 2/2 containers (app + daprd)

### Implementation for User Story 1

- [ ] T022 [US1] Create values.yaml for backend in k8s/charts/backend/values.yaml with replicaCount, image, service, resources
- [ ] T023 [US1] Add dapr configuration to backend values.yaml (enabled: true, appId: backend-service, appPort: 8000)
- [ ] T024 [US1] Add healthCheck configuration to backend values.yaml (path: /health, port: 8000, delays, thresholds)
- [ ] T025 [US1] Add env variables to backend values.yaml (ENVIRONMENT, LOG_LEVEL)
- [ ] T026 [US1] Add secrets references to backend values.yaml (DATABASE_URL, COHERE_API_KEY, BETTER_AUTH_SECRET)
- [ ] T027 [US1] Create deployment.yaml for backend in k8s/charts/backend/templates/deployment.yaml
- [ ] T028 [US1] Add Dapr annotations to backend deployment template (dapr.io/enabled, dapr.io/app-id, dapr.io/app-port)
- [ ] T029 [US1] Add container spec to backend deployment with image, ports, env from values
- [ ] T030 [US1] Add env variables from values.env to backend deployment template
- [ ] T031 [US1] Add secret references from values.secrets to backend deployment template (secretKeyRef)
- [ ] T032 [US1] Add liveness probe to backend deployment template (httpGet /health)
- [ ] T033 [US1] Add readiness probe to backend deployment template (httpGet /health)
- [ ] T034 [US1] Add startup probe to backend deployment template (httpGet /health, failureThreshold: 30)
- [ ] T035 [US1] Add resource requests and limits to backend deployment from values.resources
- [ ] T036 [US1] Create service.yaml for backend in k8s/charts/backend/templates/service.yaml (ClusterIP, port 8000)
- [ ] T037 [P] [US1] Create values.yaml for frontend in k8s/charts/frontend/values.yaml
- [ ] T038 [P] [US1] Add dapr configuration to frontend values.yaml (appId: frontend-service, appPort: 3000)
- [ ] T039 [P] [US1] Create deployment.yaml for frontend in k8s/charts/frontend/templates/deployment.yaml
- [ ] T040 [P] [US1] Add Dapr annotations to frontend deployment template
- [ ] T041 [P] [US1] Add health probes to frontend deployment template
- [ ] T042 [P] [US1] Create service.yaml for frontend in k8s/charts/frontend/templates/service.yaml (ClusterIP, port 3000)
- [ ] T043 [P] [US1] Create values.yaml for notification-service in k8s/charts/notification-service/values.yaml
- [ ] T044 [P] [US1] Add dapr configuration to notification-service values.yaml (appId: notification-service, appPort: 8001)
- [ ] T045 [P] [US1] Create deployment.yaml for notification-service in k8s/charts/notification-service/templates/deployment.yaml
- [ ] T046 [P] [US1] Add Dapr annotations to notification-service deployment template
- [ ] T047 [P] [US1] Add health probes to notification-service deployment template
- [ ] T048 [P] [US1] Create service.yaml for notification-service in k8s/charts/notification-service/templates/service.yaml
- [ ] T049 [P] [US1] Create values.yaml for recurring-service in k8s/charts/recurring-service/values.yaml
- [ ] T050 [P] [US1] Add dapr configuration to recurring-service values.yaml (appId: recurring-service, appPort: 8002)
- [ ] T051 [P] [US1] Create deployment.yaml for recurring-service in k8s/charts/recurring-service/templates/deployment.yaml
- [ ] T052 [P] [US1] Add Dapr annotations to recurring-service deployment template
- [ ] T053 [P] [US1] Add health probes to recurring-service deployment template
- [ ] T054 [P] [US1] Create service.yaml for recurring-service in k8s/charts/recurring-service/templates/service.yaml
- [ ] T055 [US1] Run helm lint on all service charts to validate templates
- [ ] T056 [US1] Run helm template backend ./k8s/charts/backend to verify rendering
- [ ] T057 [US1] Run helm template frontend ./k8s/charts/frontend to verify rendering
- [ ] T058 [US1] Run helm template notification-service ./k8s/charts/notification-service to verify rendering
- [ ] T059 [US1] Run helm template recurring-service ./k8s/charts/recurring-service to verify rendering
- [ ] T060 [US1] Run helm install --dry-run for backend chart to validate deployment
- [ ] T061 [US1] Run helm install --dry-run for frontend chart to validate deployment
- [ ] T062 [US1] Run helm install --dry-run for notification-service chart to validate deployment
- [ ] T063 [US1] Run helm install --dry-run for recurring-service chart to validate deployment
- [ ] T064 [US1] Deploy backend chart to Minikube: helm install backend ./k8s/charts/backend -n todo
- [ ] T065 [US1] Verify backend pods are running with 2/2 containers (app + daprd)
- [ ] T066 [US1] Deploy frontend chart to Minikube: helm install frontend ./k8s/charts/frontend -n todo
- [ ] T067 [US1] Verify frontend pods are running with 2/2 containers
- [ ] T068 [US1] Deploy notification-service chart to Minikube
- [ ] T069 [US1] Verify notification-service pods are running with 2/2 containers
- [ ] T070 [US1] Deploy recurring-service chart to Minikube
- [ ] T071 [US1] Verify recurring-service pods are running with 2/2 containers
- [ ] T072 [US1] Verify all pods have Dapr sidecar: kubectl get pods -n todo -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].name}{"\n"}{end}'
- [ ] T073 [US1] Verify ConfigMaps and Secrets are correctly referenced in pods
- [ ] T074 [US1] Test helm list -n todo shows all releases as "deployed"

**Checkpoint**: At this point, User Story 1 should be fully functional - all services deploy successfully via Helm

---

## Phase 4: User Story 2 - Configure Services via Helm Values (Priority: P1)

**Goal**: Configure services via values.yaml without modifying templates

**Independent Test**: Deploy with custom values.yaml, verify configuration is applied correctly

### Implementation for User Story 2

- [ ] T075 [US2] Create custom-values.yaml example for backend with custom replicaCount: 3
- [ ] T076 [US2] Add custom resource limits to custom-values.yaml (cpu: 1000m, memory: 1Gi)
- [ ] T077 [US2] Add custom environment variables to custom-values.yaml (LOG_LEVEL: debug)
- [ ] T078 [US2] Deploy backend with custom values: helm upgrade backend ./k8s/charts/backend -n todo -f custom-values.yaml
- [ ] T079 [US2] Verify backend has 3 replicas after custom values deployment
- [ ] T080 [US2] Verify backend pods have custom resource limits
- [ ] T081 [US2] Verify backend pods have custom environment variables
- [ ] T082 [US2] Create values-staging.yaml for backend with staging-specific configuration
- [ ] T083 [US2] Create values-production.yaml for backend with production-specific configuration
- [ ] T084 [US2] Test deployment with staging values: helm install backend-staging ./k8s/charts/backend -n todo-staging -f values-staging.yaml
- [ ] T085 [US2] Test deployment with production values: helm install backend-prod ./k8s/charts/backend -n todo-prod -f values-production.yaml
- [ ] T086 [US2] Verify staging and production deployments have different configurations
- [ ] T087 [US2] Document values.yaml customization in k8s/charts/backend/README.md
- [ ] T088 [US2] Document environment-specific values files in k8s/charts/backend/README.md
- [ ] T089 [US2] Test helm get values backend -n todo to verify applied values

**Checkpoint**: At this point, User Story 2 should be fully functional - services configurable via values.yaml

---

## Phase 5: User Story 3 - Dapr Sidecar Integration (Priority: P1)

**Goal**: All services run with Dapr sidecars for event-driven communication

**Independent Test**: Deploy charts, verify all pods have daprd sidecar, test Dapr HTTP API access

### Implementation for User Story 3

- [ ] T090 [US3] Verify dapr.io/enabled annotation is present in all deployment templates
- [ ] T091 [US3] Verify dapr.io/app-id annotation is unique per service
- [ ] T092 [US3] Verify dapr.io/app-port annotation matches service port
- [ ] T093 [US3] Verify dapr.io/log-level annotation is set to "info"
- [ ] T094 [US3] Test Dapr sidecar injection: kubectl describe pod <backend-pod> -n todo | grep daprd
- [ ] T095 [US3] Test Dapr HTTP API access from backend pod: kubectl exec <backend-pod> -c backend -n todo -- curl http://localhost:3500/v1.0/metadata
- [ ] T096 [US3] Test Dapr pub/sub from backend pod: publish test event via localhost:3500
- [ ] T097 [US3] Test Dapr service invocation from frontend pod: invoke backend via localhost:3500/v1.0/invoke/backend-service/method/health
- [ ] T098 [US3] Verify Dapr provides mTLS between services
- [ ] T099 [US3] Document Dapr sidecar configuration in chart README.md files

**Checkpoint**: At this point, User Story 3 should be fully functional - all services have Dapr sidecars

---

## Phase 6: User Story 4 - Autoscaling Based on Resource Usage (Priority: P2)

**Goal**: Services automatically scale based on CPU usage

**Independent Test**: Generate load, verify HPA scales pods up, remove load, verify scale down

### Implementation for User Story 4

- [ ] T100 [US4] Add autoscaling configuration to backend values.yaml (enabled: true, minReplicas: 2, maxReplicas: 10, targetCPU: 70)
- [ ] T101 [US4] Create hpa.yaml template for backend in k8s/charts/backend/templates/hpa.yaml
- [ ] T102 [US4] Add conditional rendering to hpa.yaml ({{- if .Values.autoscaling.enabled }})
- [ ] T103 [US4] Configure HPA scaleTargetRef to point to backend deployment
- [ ] T104 [US4] Configure HPA metrics for CPU utilization (autoscaling/v2 API)
- [ ] T105 [US4] Set minReplicas, maxReplicas, targetCPUUtilizationPercentage from values
- [ ] T106 [P] [US4] Create hpa.yaml template for frontend in k8s/charts/frontend/templates/hpa.yaml
- [ ] T107 [P] [US4] Create hpa.yaml template for notification-service in k8s/charts/notification-service/templates/hpa.yaml
- [ ] T108 [P] [US4] Create hpa.yaml template for recurring-service in k8s/charts/recurring-service/templates/hpa.yaml
- [ ] T109 [US4] Deploy backend chart with HPA enabled
- [ ] T110 [US4] Verify HPA resource is created: kubectl get hpa backend -n todo
- [ ] T111 [US4] Verify HPA shows current and target metrics: kubectl describe hpa backend -n todo
- [ ] T112 [US4] Generate load on backend: kubectl run -it --rm load-generator --image=busybox -n todo -- /bin/sh -c "while true; do wget -q -O- http://backend:8000/health; done"
- [ ] T113 [US4] Watch HPA scale up: kubectl get hpa backend -n todo --watch
- [ ] T114 [US4] Verify pods scale from 2 to higher number (3-10)
- [ ] T115 [US4] Stop load generator and verify HPA scales down after cooldown period
- [ ] T116 [US4] Test HPA does not scale beyond maxReplicas (10)
- [ ] T117 [US4] Document HPA configuration in k8s/charts/backend/README.md

**Checkpoint**: At this point, User Story 4 should be fully functional - HPA scales pods based on CPU

---

## Phase 7: User Story 5 - Zero-Downtime Rolling Updates (Priority: P1)

**Goal**: Health checks ensure zero-downtime rolling updates

**Independent Test**: Deploy new version, verify old pods remain until new pods pass health checks

### Implementation for User Story 5

- [ ] T118 [US5] Verify liveness probe is configured in all deployment templates
- [ ] T119 [US5] Verify readiness probe is configured in all deployment templates
- [ ] T120 [US5] Verify startup probe is configured in all deployment templates
- [ ] T121 [US5] Set appropriate initialDelaySeconds for startup probe (0 seconds)
- [ ] T122 [US5] Set appropriate failureThreshold for startup probe (30 attempts)
- [ ] T123 [US5] Set appropriate periodSeconds for liveness and readiness probes (10 seconds)
- [ ] T124 [US5] Deploy backend chart with version v1.0.0
- [ ] T125 [US5] Verify all pods pass health checks and are ready
- [ ] T126 [US5] Upgrade backend to version v1.1.0: helm upgrade backend ./k8s/charts/backend -n todo --set image.tag=v1.1.0
- [ ] T127 [US5] Watch rolling update: kubectl rollout status deployment/backend -n todo
- [ ] T128 [US5] Verify old pods remain running until new pods are ready
- [ ] T129 [US5] Verify new pods pass startup probe before receiving traffic
- [ ] T130 [US5] Verify new pods pass readiness probe before old pods terminate
- [ ] T131 [US5] Test liveness probe failure: simulate unhealthy pod, verify Kubernetes restarts it
- [ ] T132 [US5] Test readiness probe failure: simulate not-ready pod, verify traffic stops routing to it
- [ ] T133 [US5] Verify rolling update completes with zero downtime (99.9% uptime)
- [ ] T134 [US5] Test rollback: helm rollback backend -n todo
- [ ] T135 [US5] Verify rollback completes successfully with zero downtime
- [ ] T136 [US5] Document rolling update strategy in k8s/charts/backend/README.md

**Checkpoint**: At this point, User Story 5 should be fully functional - zero-downtime rolling updates work

---

## Phase 8: Ingress and Cross-Cutting Concerns

**Purpose**: Ingress configuration and improvements that affect multiple user stories

- [ ] T137 [P] Create values.yaml for ingress in k8s/charts/ingress/values.yaml
- [ ] T138 [P] Add ingress configuration to values.yaml (enabled: true, className: nginx, hosts, paths, tls)
- [ ] T139 [P] Create ingress.yaml template in k8s/charts/ingress/templates/ingress.yaml
- [ ] T140 [P] Configure ingress rules for frontend (path: /, service: frontend, port: 3000)
- [ ] T141 [P] Configure ingress rules for backend (path: /api, service: backend, port: 8000)
- [ ] T142 [P] Add TLS configuration to ingress template (secretName: todo-tls, hosts)
- [ ] T143 [P] Add cert-manager annotations to ingress (cert-manager.io/cluster-issuer: letsencrypt-prod)
- [ ] T144 Deploy ingress chart to Minikube: helm install ingress ./k8s/charts/ingress -n todo
- [ ] T145 Verify ingress resource is created: kubectl get ingress -n todo
- [ ] T146 Verify ingress routes traffic to frontend for path /
- [ ] T147 Verify ingress routes traffic to backend for path /api
- [ ] T148 Test TLS certificate provisioning (if cert-manager installed)
- [ ] T149 [P] Create README.md for backend chart in k8s/charts/backend/README.md
- [ ] T150 [P] Create README.md for frontend chart in k8s/charts/frontend/README.md
- [ ] T151 [P] Create README.md for notification-service chart in k8s/charts/notification-service/README.md
- [ ] T152 [P] Create README.md for recurring-service chart in k8s/charts/recurring-service/README.md
- [ ] T153 [P] Create README.md for ingress chart in k8s/charts/ingress/README.md
- [ ] T154 [P] Document chart installation in all README.md files
- [ ] T155 [P] Document values.yaml customization in all README.md files
- [ ] T156 [P] Document Helm upgrade process in all README.md files
- [ ] T157 [P] Document rollback procedures in all README.md files
- [ ] T158 Update quickstart.md with actual deployment steps and verification commands
- [ ] T159 Create troubleshooting guide in specs/007-helm-charts/TROUBLESHOOTING.md
- [ ] T160 Document common issues: ImagePullBackOff, Dapr sidecar not injecting, HPA not scaling
- [ ] T161 Document solutions for each common issue
- [ ] T162 Test all charts work on cloud Kubernetes (DOKS/GKE/AKS) without modification
- [ ] T163 Verify charts are idempotent: helm upgrade can be run multiple times safely
- [ ] T164 Verify all charts have proper labels and annotations for observability
- [ ] T165 Run helm lint on all charts to ensure zero errors
- [ ] T166 Package all charts: helm package ./k8s/charts/backend (creates backend-1.0.0.tgz)
- [ ] T167 Test chart installation from package: helm install backend backend-1.0.0.tgz -n todo
- [ ] T168 Run quickstart.md validation end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P1 → P1 → P1 → P2)
- **Ingress & Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1) - Deploy Services**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1) - Configure via Values**: Depends on User Story 1 (charts must exist first)
- **User Story 3 (P1) - Dapr Sidecars**: Depends on User Story 1 (deployments must exist first)
- **User Story 4 (P2) - Autoscaling**: Depends on User Story 1 (deployments must exist first)
- **User Story 5 (P1) - Zero-Downtime Updates**: Depends on User Story 1 (deployments must exist first)

### Within Each User Story

- Chart.yaml before templates
- values.yaml before deployment.yaml
- _helpers.tpl before all templates
- deployment.yaml before service.yaml
- Templates before validation (helm lint)
- Validation before deployment (helm install)
- Deployment before verification
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks (T002-T011) can run in parallel
- All Chart.yaml creation (T013-T016) can run in parallel after T012
- All _helpers.tpl creation (T018-T020) can run in parallel after T017
- Frontend, notification-service, recurring-service charts (T037-T054) can run in parallel after backend chart
- HPA templates (T106-T108) can run in parallel
- README.md creation (T149-T153) can run in parallel
- Documentation tasks (T154-T157) can run in parallel

---

## Parallel Example: User Story 1 (Service Charts)

```bash
# After backend chart is complete, create other service charts in parallel:
Task T037: "Create values.yaml for frontend"
Task T043: "Create values.yaml for notification-service"
Task T049: "Create values.yaml for recurring-service"

# After all charts created, run validation in parallel:
Task T056: "Run helm template backend"
Task T057: "Run helm template frontend"
Task T058: "Run helm template notification-service"
Task T059: "Run helm template recurring-service"
```

## Parallel Example: Phase 8 (Documentation)

```bash
# Create all README.md files in parallel:
Task T149: "Create README.md for backend chart"
Task T150: "Create README.md for frontend chart"
Task T151: "Create README.md for notification-service chart"
Task T152: "Create README.md for recurring-service chart"
Task T153: "Create README.md for ingress chart"
```

---

## Implementation Strategy

### MVP First (User Stories 1, 3, 5 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Deploy Services)
4. Complete Phase 5: User Story 3 (Dapr Sidecars)
5. Complete Phase 7: User Story 5 (Zero-Downtime Updates)
6. **STOP and VALIDATE**: Test all P1 stories independently
7. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Chart structure ready
2. Add User Story 1 (Deploy Services) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (Configure via Values) → Test independently → Deploy/Demo
4. Add User Story 3 (Dapr Sidecars) → Test independently → Deploy/Demo
5. Add User Story 5 (Zero-Downtime Updates) → Test independently → Deploy/Demo
6. Add User Story 4 (Autoscaling) → Test independently → Deploy/Demo
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Backend chart)
   - Developer B: User Story 1 (Frontend chart)
   - Developer C: User Story 1 (Notification-service chart)
   - Developer D: User Story 1 (Recurring-service chart)
3. After US1 completes:
   - Developer A: User Story 2 (Configure via Values)
   - Developer B: User Story 3 (Dapr Sidecars)
   - Developer C: User Story 4 (Autoscaling)
   - Developer D: User Story 5 (Zero-Downtime Updates)
4. Stories complete and integrate independently

---

## Task Summary

**Total Tasks**: 168
- Phase 1 (Setup): 11 tasks
- Phase 2 (Foundational): 10 tasks
- Phase 3 (US1 - Deploy Services): 53 tasks
- Phase 4 (US2 - Configure via Values): 15 tasks
- Phase 5 (US3 - Dapr Sidecars): 10 tasks
- Phase 6 (US4 - Autoscaling): 18 tasks
- Phase 7 (US5 - Zero-Downtime Updates): 19 tasks
- Phase 8 (Ingress & Polish): 32 tasks

**Parallel Opportunities**: 47 tasks marked [P] can run in parallel within their phase

**Independent Test Criteria**:
- US1: Run `helm install`, verify all pods running with 2/2 containers
- US2: Deploy with custom values.yaml, verify configuration applied
- US3: Deploy charts, verify daprd sidecar in all pods, test Dapr HTTP API
- US4: Generate load, verify HPA scales up, remove load, verify scale down
- US5: Deploy new version, verify old pods remain until new pods ready

**Suggested MVP Scope**: User Stories 1, 3, 5 (Deploy Services, Dapr Sidecars, Zero-Downtime Updates)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Foundational phase (Phase 2) is critical and blocks all user stories
- User Stories 2-5 all depend on User Story 1 (Deploy Services) being complete
- All charts must pass helm lint validation before deployment
- Dapr control plane must be installed before deploying charts
- Secrets must be created separately (not managed by Helm charts)
- Charts are environment-agnostic (use values.yaml for customization)
