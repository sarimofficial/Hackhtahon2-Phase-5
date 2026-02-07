# Tasks: Minikube Local Deployment

**Input**: Design documents from `/specs/011-minikube-deployment/`
**Prerequisites**: plan.md, spec.md, quickstart.md

**Tests**: Tests are optional per specification (not included in this task list)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Scripts: `.specify/scripts/minikube/`
- Helm charts: `k8s/charts/`
- Documentation: `specs/011-minikube-deployment/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and script directory structure

- [ ] T001 Create script directory structure at .specify/scripts/minikube/
- [ ] T002 [P] Create README.md in .specify/scripts/minikube/ documenting all scripts
- [ ] T003 [P] Verify Helm charts exist in k8s/charts/ (backend, frontend, notification-service, recurring-service)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core scripts and documentation that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Create script template structure with error handling and prerequisite checks
- [ ] T005 [P] Define common functions for script reuse (check_command, wait_for_pods, verify_dapr)
- [ ] T006 [P] Create .gitignore entries for script logs and temporary files

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Set Up Local Minikube Environment (Priority: P1) 🎯 MVP

**Goal**: Enable developers to set up a local Minikube cluster with Dapr installed for local Kubernetes testing

**Independent Test**: Run setup script and verify Minikube cluster is running with Dapr control plane deployed

### Implementation for User Story 1

- [ ] T007 [P] [US1] Create setup-minikube.sh for Linux/macOS in .specify/scripts/minikube/setup-minikube.sh
- [ ] T008 [P] [US1] Create setup-minikube.ps1 for Windows in .specify/scripts/minikube/setup-minikube.ps1
- [ ] T009 [US1] Add prerequisite checks to setup-minikube.sh (docker, kubectl, helm, dapr, minikube)
- [ ] T010 [US1] Add prerequisite checks to setup-minikube.ps1 (docker, kubectl, helm, dapr, minikube)
- [ ] T011 [US1] Add Minikube start command with resource configuration (4 CPUs, 8GB RAM) to setup-minikube.sh
- [ ] T012 [US1] Add Minikube start command with resource configuration (4 CPUs, 8GB RAM) to setup-minikube.ps1
- [ ] T013 [US1] Add cluster verification (kubectl get nodes) to setup-minikube.sh
- [ ] T014 [US1] Add cluster verification (kubectl get nodes) to setup-minikube.ps1
- [ ] T015 [US1] Add ingress addon enablement to setup-minikube.sh
- [ ] T016 [US1] Add ingress addon enablement to setup-minikube.ps1
- [ ] T017 [US1] Add ingress controller readiness wait to setup-minikube.sh
- [ ] T018 [US1] Add ingress controller readiness wait to setup-minikube.ps1
- [ ] T019 [US1] Add Dapr installation (dapr init -k) to setup-minikube.sh
- [ ] T020 [US1] Add Dapr installation (dapr init -k) to setup-minikube.ps1
- [ ] T021 [US1] Add Dapr control plane readiness wait to setup-minikube.sh
- [ ] T022 [US1] Add Dapr control plane readiness wait to setup-minikube.ps1
- [ ] T023 [US1] Add namespace creation (kubectl create namespace todo) to setup-minikube.sh
- [ ] T024 [US1] Add namespace creation (kubectl create namespace todo) to setup-minikube.ps1
- [ ] T025 [US1] Add verification steps (minikube status, dapr status) to setup-minikube.sh
- [ ] T026 [US1] Add verification steps (minikube status, dapr status) to setup-minikube.ps1
- [ ] T027 [US1] Add success message with next steps to setup-minikube.sh
- [ ] T028 [US1] Add success message with next steps to setup-minikube.ps1
- [ ] T029 [US1] Make setup-minikube.sh executable (chmod +x)
- [ ] T030 [US1] Test setup-minikube.sh on Linux
- [ ] T031 [US1] Test setup-minikube.sh on macOS
- [ ] T032 [US1] Test setup-minikube.ps1 on Windows
- [ ] T033 [US1] Verify Minikube cluster starts within 2 minutes
- [ ] T034 [US1] Verify Dapr installation completes within 3 minutes
- [ ] T035 [US1] Verify all Dapr pods are running (dapr-operator, dapr-sidecar-injector, dapr-sentry, dapr-placement)
- [ ] T036 [US1] Verify ingress controller is ready
- [ ] T037 [US1] Verify todo namespace is created

**Checkpoint**: At this point, Minikube environment should be fully set up and ready for service deployment

---

## Phase 4: User Story 2 - Deploy All Services to Minikube via Helm (Priority: P1)

**Goal**: Enable developers to deploy all four services to Minikube using Helm charts for complete local testing

**Independent Test**: Run deployment script and verify all pods are running with Dapr sidecars

### Implementation for User Story 2

- [ ] T038 [P] [US2] Create deploy-all.sh script in .specify/scripts/minikube/deploy-all.sh
- [ ] T039 [P] [US2] Create deploy-all.ps1 script in .specify/scripts/minikube/deploy-all.ps1
- [ ] T040 [US2] Add namespace existence check to deploy-all.sh
- [ ] T041 [US2] Add namespace existence check to deploy-all.ps1
- [ ] T042 [US2] Add Dapr components deployment to deploy-all.sh (kubectl apply -f k8s/dapr-components/)
- [ ] T043 [US2] Add Dapr components deployment to deploy-all.ps1 (kubectl apply -f k8s/dapr-components/)
- [ ] T044 [US2] Add backend Helm install command to deploy-all.sh
- [ ] T045 [US2] Add backend Helm install command to deploy-all.ps1
- [ ] T046 [US2] Add frontend Helm install command to deploy-all.sh
- [ ] T047 [US2] Add frontend Helm install command to deploy-all.ps1
- [ ] T048 [US2] Add notification-service Helm install command to deploy-all.sh
- [ ] T049 [US2] Add notification-service Helm install command to deploy-all.ps1
- [ ] T050 [US2] Add recurring-service Helm install command to deploy-all.sh
- [ ] T051 [US2] Add recurring-service Helm install command to deploy-all.ps1
- [ ] T052 [US2] Add pod readiness wait for backend to deploy-all.sh
- [ ] T053 [US2] Add pod readiness wait for backend to deploy-all.ps1
- [ ] T054 [US2] Add pod readiness wait for frontend to deploy-all.sh
- [ ] T055 [US2] Add pod readiness wait for frontend to deploy-all.ps1
- [ ] T056 [US2] Add pod readiness wait for notification-service to deploy-all.sh
- [ ] T057 [US2] Add pod readiness wait for notification-service to deploy-all.ps1
- [ ] T058 [US2] Add pod readiness wait for recurring-service to deploy-all.sh
- [ ] T059 [US2] Add pod readiness wait for recurring-service to deploy-all.ps1
- [ ] T060 [US2] Add deployment verification (helm list, kubectl get pods) to deploy-all.sh
- [ ] T061 [US2] Add deployment verification (helm list, kubectl get pods) to deploy-all.ps1
- [ ] T062 [US2] Add Dapr sidecar verification to deploy-all.sh
- [ ] T063 [US2] Add Dapr sidecar verification to deploy-all.ps1
- [ ] T064 [US2] Add port forwarding instructions to deploy-all.sh output
- [ ] T065 [US2] Add port forwarding instructions to deploy-all.ps1 output
- [ ] T066 [US2] Make deploy-all.sh executable (chmod +x)
- [ ] T067 [US2] Test deploy-all.sh on Linux
- [ ] T068 [US2] Test deploy-all.sh on macOS
- [ ] T069 [US2] Test deploy-all.ps1 on Windows
- [ ] T070 [US2] Verify all 4 services deploy successfully within 5 minutes
- [ ] T071 [US2] Verify all pods show 2/2 containers ready (app + daprd)
- [ ] T072 [US2] Verify all Helm releases show "deployed" status
- [ ] T073 [US2] Verify services are accessible via ClusterIP

**Checkpoint**: At this point, all services should be deployed and running with Dapr sidecars

---

## Phase 5: User Story 3 - Access Services Locally via Port Forwarding (Priority: P1)

**Goal**: Enable developers to access services running in Minikube via port forwarding for local testing

**Independent Test**: Run port forwarding script and verify services are accessible via localhost

### Implementation for User Story 3

- [ ] T074 [P] [US3] Create port-forward.sh script in .specify/scripts/minikube/port-forward.sh
- [ ] T075 [P] [US3] Create port-forward.ps1 script in .specify/scripts/minikube/port-forward.ps1
- [ ] T076 [US3] Add existing port forward cleanup to port-forward.sh (pkill -f "kubectl port-forward")
- [ ] T077 [US3] Add existing port forward cleanup to port-forward.ps1
- [ ] T078 [US3] Add backend port forwarding (8000:8000) to port-forward.sh
- [ ] T079 [US3] Add backend port forwarding (8000:8000) to port-forward.ps1
- [ ] T080 [US3] Add frontend port forwarding (3000:3000) to port-forward.sh
- [ ] T081 [US3] Add frontend port forwarding (3000:3000) to port-forward.ps1
- [ ] T082 [US3] Add connection establishment wait to port-forward.sh
- [ ] T083 [US3] Add connection establishment wait to port-forward.ps1
- [ ] T084 [US3] Add connection testing (curl backend health) to port-forward.sh
- [ ] T085 [US3] Add connection testing (curl backend health) to port-forward.ps1
- [ ] T086 [US3] Add access URLs display to port-forward.sh output
- [ ] T087 [US3] Add access URLs display to port-forward.ps1 output
- [ ] T088 [US3] Add cleanup instructions to port-forward.sh output
- [ ] T089 [US3] Add cleanup instructions to port-forward.ps1 output
- [ ] T090 [US3] Make port-forward.sh executable (chmod +x)
- [ ] T091 [US3] Test port-forward.sh on Linux
- [ ] T092 [US3] Test port-forward.sh on macOS
- [ ] T093 [US3] Test port-forward.ps1 on Windows
- [ ] T094 [US3] Verify backend is accessible at localhost:8000
- [ ] T095 [US3] Verify frontend is accessible at localhost:3000
- [ ] T096 [US3] Verify backend health endpoint responds with 200 OK
- [ ] T097 [US3] Verify frontend loads successfully in browser
- [ ] T098 [US3] Verify port forwarding establishes within 5 seconds

**Checkpoint**: At this point, services should be accessible via localhost for local testing

---

## Phase 6: User Story 4 - Update Services with Helm Upgrade (Priority: P1)

**Goal**: Enable developers to update deployed services using Helm upgrade for fast iteration

**Independent Test**: Make code changes, run upgrade script, and verify new pods are deployed

### Implementation for User Story 4

- [ ] T099 [P] [US4] Create upgrade-service.sh script in .specify/scripts/minikube/upgrade-service.sh
- [ ] T100 [P] [US4] Create upgrade-service.ps1 script in .specify/scripts/minikube/upgrade-service.ps1
- [ ] T101 [US4] Add service name and image tag parameter validation to upgrade-service.sh
- [ ] T102 [US4] Add service name and image tag parameter validation to upgrade-service.ps1
- [ ] T103 [US4] Add usage instructions to upgrade-service.sh
- [ ] T104 [US4] Add usage instructions to upgrade-service.ps1
- [ ] T105 [US4] Add Docker image build command to upgrade-service.sh
- [ ] T106 [US4] Add Docker image build command to upgrade-service.ps1
- [ ] T107 [US4] Add image loading to Minikube (minikube image load) to upgrade-service.sh
- [ ] T108 [US4] Add image loading to Minikube (minikube image load) to upgrade-service.ps1
- [ ] T109 [US4] Add Helm upgrade command with image tag to upgrade-service.sh
- [ ] T110 [US4] Add Helm upgrade command with image tag to upgrade-service.ps1
- [ ] T111 [US4] Add rollout status monitoring to upgrade-service.sh
- [ ] T112 [US4] Add rollout status monitoring to upgrade-service.ps1
- [ ] T113 [US4] Add new pod verification to upgrade-service.sh
- [ ] T114 [US4] Add new pod verification to upgrade-service.ps1
- [ ] T115 [US4] Add success message to upgrade-service.sh
- [ ] T116 [US4] Add success message to upgrade-service.ps1
- [ ] T117 [US4] Make upgrade-service.sh executable (chmod +x)
- [ ] T118 [US4] Test upgrade-service.sh on Linux with backend service
- [ ] T119 [US4] Test upgrade-service.sh on macOS with backend service
- [ ] T120 [US4] Test upgrade-service.ps1 on Windows with backend service
- [ ] T121 [US4] Verify Docker image builds successfully
- [ ] T122 [US4] Verify image loads to Minikube successfully
- [ ] T123 [US4] Verify Helm upgrade completes within 2 minutes
- [ ] T124 [US4] Verify rolling update keeps old pods running until new pods are ready
- [ ] T125 [US4] Verify new pods pass health checks
- [ ] T126 [US4] Verify old pods are terminated after new pods are ready
- [ ] T127 [US4] Verify new revision is recorded in Helm history

**Checkpoint**: At this point, Helm upgrade workflow should be fully functional for iterative development

---

## Phase 7: User Story 5 - Troubleshoot Deployment Issues (Priority: P2)

**Goal**: Enable developers to troubleshoot deployment issues using kubectl commands for quick problem resolution

**Independent Test**: Intentionally create deployment issues and use troubleshooting commands to identify problems

### Implementation for User Story 5

- [ ] T128 [P] [US5] Create troubleshooting guide section in quickstart.md for pod not starting
- [ ] T129 [P] [US5] Create troubleshooting guide section in quickstart.md for ImagePullBackOff
- [ ] T130 [P] [US5] Create troubleshooting guide section in quickstart.md for CrashLoopBackOff
- [ ] T131 [P] [US5] Create troubleshooting guide section in quickstart.md for Dapr sidecar not injecting
- [ ] T132 [P] [US5] Create troubleshooting guide section in quickstart.md for service not accessible
- [ ] T133 [P] [US5] Create troubleshooting guide section in quickstart.md for insufficient resources
- [ ] T134 [P] [US5] Create troubleshooting guide section in quickstart.md for port forwarding issues
- [ ] T135 [P] [US5] Create troubleshooting guide section in quickstart.md for Helm upgrade failures
- [ ] T136 [US5] Add kubectl describe pod examples to troubleshooting guide
- [ ] T137 [US5] Add kubectl logs examples to troubleshooting guide
- [ ] T138 [US5] Add kubectl get events examples to troubleshooting guide
- [ ] T139 [US5] Add Dapr annotation verification examples to troubleshooting guide
- [ ] T140 [US5] Add resource monitoring examples (kubectl top) to troubleshooting guide
- [ ] T141 [US5] Add service endpoint verification examples to troubleshooting guide
- [ ] T142 [US5] Add image loading verification examples to troubleshooting guide
- [ ] T143 [US5] Add Helm status and history examples to troubleshooting guide
- [ ] T144 [US5] Test troubleshooting commands with intentional ImagePullBackOff error
- [ ] T145 [US5] Test troubleshooting commands with intentional CrashLoopBackOff error
- [ ] T146 [US5] Test troubleshooting commands with missing Dapr annotations
- [ ] T147 [US5] Test troubleshooting commands with insufficient resources
- [ ] T148 [US5] Test troubleshooting commands with port conflicts
- [ ] T149 [US5] Verify kubectl describe shows pod events and errors
- [ ] T150 [US5] Verify kubectl logs shows container error messages
- [ ] T151 [US5] Verify kubectl get events shows recent deployment errors
- [ ] T152 [US5] Verify resource constraint errors are visible in pod status

**Checkpoint**: At this point, troubleshooting guide should cover all common deployment issues

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final documentation

- [ ] T153 [P] Create cleanup.sh script in .specify/scripts/minikube/cleanup.sh
- [ ] T154 [P] Create cleanup.ps1 script in .specify/scripts/minikube/cleanup.ps1
- [ ] T155 [P] Add confirmation prompt to cleanup.sh
- [ ] T156 [P] Add confirmation prompt to cleanup.ps1
- [ ] T157 [P] Add Helm release deletion to cleanup.sh
- [ ] T158 [P] Add Helm release deletion to cleanup.ps1
- [ ] T159 [P] Add namespace deletion to cleanup.sh
- [ ] T160 [P] Add namespace deletion to cleanup.ps1
- [ ] T161 [P] Add port forward cleanup to cleanup.sh
- [ ] T162 [P] Add port forward cleanup to cleanup.ps1
- [ ] T163 [P] Add Minikube stop instructions to cleanup.sh
- [ ] T164 [P] Add Minikube stop instructions to cleanup.ps1
- [ ] T165 [P] Make cleanup.sh executable (chmod +x)
- [ ] T166 [P] Update quickstart.md with prerequisites section
- [ ] T167 [P] Update quickstart.md with platform-specific installation instructions
- [ ] T168 [P] Update quickstart.md with Minikube setup procedure
- [ ] T169 [P] Update quickstart.md with service deployment procedure
- [ ] T170 [P] Update quickstart.md with port forwarding setup
- [ ] T171 [P] Update quickstart.md with Helm upgrade workflow
- [ ] T172 [P] Update quickstart.md with cleanup procedures
- [ ] T173 [P] Add Windows-specific notes to quickstart.md
- [ ] T174 [P] Add macOS-specific notes to quickstart.md
- [ ] T175 [P] Add Linux-specific notes to quickstart.md
- [ ] T176 [P] Add Minikube dashboard access instructions to quickstart.md
- [ ] T177 [P] Add performance optimization tips to quickstart.md
- [ ] T178 [P] Add best practices section to quickstart.md
- [ ] T179 Test cleanup.sh on Linux
- [ ] T180 Test cleanup.sh on macOS
- [ ] T181 Test cleanup.ps1 on Windows
- [ ] T182 Verify cleanup completes within 2 minutes
- [ ] T183 Verify all Helm releases are deleted
- [ ] T184 Verify namespace is deleted
- [ ] T185 Verify port forwards are stopped
- [ ] T186 Run complete end-to-end test on Windows (setup → deploy → access → upgrade → cleanup)
- [ ] T187 Run complete end-to-end test on macOS (setup → deploy → access → upgrade → cleanup)
- [ ] T188 Run complete end-to-end test on Linux (setup → deploy → access → upgrade → cleanup)
- [ ] T189 Verify all scripts have proper error handling
- [ ] T190 Verify all scripts have clear success/failure messages
- [ ] T191 Run quickstart.md validation (follow guide step-by-step)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 (Minikube Setup) must complete before US2 (Service Deployment)
  - US2 (Service Deployment) must complete before US3 (Port Forwarding)
  - US2 (Service Deployment) must complete before US4 (Helm Upgrade)
  - US5 (Troubleshooting) can proceed in parallel with other stories
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on User Story 1 completion (Minikube must be set up first)
- **User Story 3 (P1)**: Depends on User Story 2 completion (Services must be deployed first)
- **User Story 4 (P1)**: Depends on User Story 2 completion (Services must be deployed first)
- **User Story 5 (P2)**: Can start after Foundational (Phase 2) - Documentation can be written in parallel

### Within Each User Story

- Script creation tasks can run in parallel (marked with [P])
- Testing tasks depend on script creation completion
- Verification tasks depend on testing completion
- Each platform (Windows, macOS, Linux) can be tested in parallel

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Script creation for different platforms can run in parallel (setup-minikube.sh and setup-minikube.ps1)
- Troubleshooting documentation tasks can run in parallel with implementation
- Polish tasks marked [P] can run in parallel
- Platform-specific testing can run in parallel (Windows, macOS, Linux)

---

## Parallel Example: User Story 1

```bash
# Launch script creation for both platforms together:
Task: "Create setup-minikube.sh for Linux/macOS in .specify/scripts/minikube/setup-minikube.sh"
Task: "Create setup-minikube.ps1 for Windows in .specify/scripts/minikube/setup-minikube.ps1"

# After scripts are complete, test on all platforms in parallel:
Task: "Test setup-minikube.sh on Linux"
Task: "Test setup-minikube.sh on macOS"
Task: "Test setup-minikube.ps1 on Windows"
```

---

## Implementation Strategy

### MVP First (User Stories 1-3)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Minikube Setup)
4. Complete Phase 4: User Story 2 (Service Deployment)
5. Complete Phase 5: User Story 3 (Port Forwarding)
6. **STOP and VALIDATE**: Test complete local development workflow
7. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Minikube environment ready (MVP!)
3. Add User Story 2 → Test independently → All services deployed
4. Add User Story 3 → Test independently → Services accessible locally
5. Add User Story 4 → Test independently → Upgrade workflow functional
6. Add User Story 5 → Test independently → Troubleshooting guide complete
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Minikube Setup)
   - Developer B: User Story 5 (Troubleshooting Documentation)
3. After US1 completes:
   - Developer A: User Story 2 (Service Deployment)
   - Developer B: Continue User Story 5
4. After US2 completes:
   - Developer A: User Story 3 (Port Forwarding)
   - Developer C: User Story 4 (Helm Upgrade)
5. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Scripts must be cross-platform compatible (Windows, macOS, Linux)
- All scripts must have proper error handling and clear messages
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Tests are optional per specification (not included in this task list)
