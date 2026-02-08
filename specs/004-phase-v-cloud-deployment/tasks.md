# Tasks: Phase V: Advanced Cloud Deployment

**Input**: Design documents from `/specs/004-phase-v-cloud-deployment/`
**Prerequisites**: plan.md (required), spec.md (required for user stories)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**CRITICAL PREREQUISITES**: This feature assumes the following already exist (separate features):
- Helm Charts for all 4 services in `/k8s/charts/`
- Dockerfiles for all 4 services in `/docker/`
- Dapr Components in `/k8s/dapr-components/`
- DOKS clusters (staging and production) provisioned
- DOCR (DigitalOcean Container Registry) created

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Project Infrastructure)

**Purpose**: Initialize CI/CD project structure and documentation

- [ ] T001 Create `.github/workflows/` directory for GitHub Actions workflows
- [ ] T002 Create `scripts/deployment/` directory for deployment scripts
- [ ] T003 [P] Create `.github/workflows/README.md` documenting workflow structure and usage
- [ ] T004 [P] Create `scripts/deployment/README.md` documenting deployment scripts

---

## Phase 2: Foundational (Deployment Scripts - BLOCKING)

**Purpose**: Core deployment scripts that ALL workflows depend on

**⚠️ CRITICAL**: No workflow implementation can begin until these scripts are complete

- [ ] T005 [P] Create `scripts/deployment/create-k8s-secrets.sh` - Creates Kubernetes secrets from GitHub Secrets environment variables
- [ ] T006 [P] Create `scripts/deployment/verify-dapr-sidecars.sh` - Verifies all pods have daprd sidecar container running
- [ ] T007 [P] Create `scripts/deployment/cleanup-kubeconfig.sh` - Deletes kubeconfig file after deployment
- [ ] T008 Create `scripts/deployment/smoke-tests.sh` - Runs all smoke tests (health checks, Dapr pub/sub, database connectivity)

**Checkpoint**: Deployment scripts ready - workflow implementation can now begin

---

## Phase 3: User Story 1 - Automated Build and Push (Priority: P1) 🎯 MVP

**Goal**: Automatically build Docker images for all services and push to DOCR on main branch push

**Independent Test**: Push commit to main branch and verify images appear in DOCR with correct tags (commit SHA and 'latest')

### Implementation for User Story 1

- [ ] T009 [US1] Create `.github/workflows/build-and-deploy-staging.yml` - Main workflow file with build-and-push job
- [ ] T010 [US1] Add workflow trigger for push to main branch in build-and-deploy-staging.yml
- [ ] T011 [US1] Add checkout step to build-and-push job in build-and-deploy-staging.yml
- [ ] T012 [US1] Add Docker Buildx setup step in build-and-push job
- [ ] T013 [US1] Add DOCR login step using DOCR_USERNAME and DOCR_PASSWORD secrets
- [ ] T014 [US1] Add backend image build and push step with commit SHA and latest tags
- [ ] T015 [US1] Add frontend image build and push step with commit SHA and latest tags
- [ ] T016 [US1] Add notification-service image build and push step with commit SHA and latest tags
- [ ] T017 [US1] Add recurring-service image build and push step with commit SHA and latest tags
- [ ] T018 [US1] Add job output for image tags to pass to deployment job
- [ ] T019 [US1] Add retry logic with exponential backoff for DOCR push failures
- [ ] T020 [US1] Add failure notification step for build failures

**Checkpoint**: Build and push workflow should successfully build all 4 services and push to DOCR

---

## Phase 4: User Story 4 - Secret Management and Security (Priority: P1)

**Goal**: Ensure all sensitive credentials are stored in GitHub Secrets and never exposed in logs

**Independent Test**: Review workflow logs to ensure no secrets are printed and verify Kubernetes secrets are created from GitHub Secrets

### Implementation for User Story 4

- [ ] T021 [US4] Document required GitHub Secrets in `.github/workflows/README.md` (DIGITALOCEAN_ACCESS_TOKEN, DIGITALOCEAN_ACCESS_TOKEN_PROD, DOCR_USERNAME, DOCR_PASSWORD, CLUSTER_NAME_STAGING, CLUSTER_NAME_PROD, DATABASE_URL, COHERE_API_KEY, BETTER_AUTH_SECRET, REDPANDA_SASL_USERNAME, REDPANDA_SASL_PASSWORD)
- [ ] T022 [US4] Add secret masking verification to `scripts/deployment/create-k8s-secrets.sh` - Ensure no secrets are echoed
- [ ] T023 [US4] Add kubeconfig deletion verification to `scripts/deployment/cleanup-kubeconfig.sh` - Verify file is deleted and not committed
- [ ] T024 [US4] Add Dapr secretstore reference documentation in `scripts/deployment/README.md` - Document how secrets are mounted via Dapr

**Checkpoint**: Secret management is documented and scripts ensure no credential leakage

---

## Phase 5: User Story 2 - Automated Staging Deployment (Priority: P2)

**Goal**: Automatically deploy to staging environment on DOKS after successful image build

**Independent Test**: Trigger staging deployment and verify all pods are running with Dapr sidecars in staging namespace

### Implementation for User Story 2

- [ ] T025 [US2] Add deploy-staging job to `.github/workflows/build-and-deploy-staging.yml` with dependency on build-and-push job
- [ ] T026 [US2] Add staging environment configuration to deploy-staging job
- [ ] T027 [US2] Add doctl installation step in deploy-staging job
- [ ] T028 [US2] Add doctl authentication step using DIGITALOCEAN_ACCESS_TOKEN secret
- [ ] T029 [US2] Add kubeconfig generation step using doctl and CLUSTER_NAME_STAGING
- [ ] T030 [US2] Add Helm v4 installation step in deploy-staging job
- [ ] T031 [US2] Add Kubernetes secrets creation step calling `scripts/deployment/create-k8s-secrets.sh`
- [ ] T032 [US2] Add Dapr components application step - Apply all YAML files from k8s/dapr-components/
- [ ] T033 [US2] Add Dapr control plane verification step - Check Dapr is running before deployment
- [ ] T034 [US2] Add Helm upgrade step for backend service with --atomic flag for auto-rollback
- [ ] T035 [US2] Add Helm upgrade step for frontend service with --atomic flag
- [ ] T036 [US2] Add Helm upgrade step for notification-service with --atomic flag
- [ ] T037 [US2] Add Helm upgrade step for recurring-service with --atomic flag
- [ ] T038 [US2] Add Dapr sidecar verification step calling `scripts/deployment/verify-dapr-sidecars.sh`
- [ ] T039 [US2] Add health check verification step - Verify all service /health endpoints return 200 OK
- [ ] T040 [US2] Add kubeconfig cleanup step calling `scripts/deployment/cleanup-kubeconfig.sh`
- [ ] T041 [US2] Add rollback handling for deployment failures - Helm automatic rollback on failure

**Checkpoint**: Staging deployment should successfully deploy all 4 services with Dapr sidecars to DOKS staging namespace

---

## Phase 6: User Story 5 - Deployment Verification and Smoke Tests (Priority: P2)

**Goal**: Run automated smoke tests after deployment to verify all services are operational

**Independent Test**: Deploy and run smoke tests that verify API endpoints, Dapr pub/sub, and database connectivity

### Implementation for User Story 5

- [ ] T042 [US5] Add health check test to `scripts/deployment/smoke-tests.sh` - Verify all service /health endpoints return 200 OK within 30 seconds
- [ ] T043 [US5] Add Dapr pub/sub test to `scripts/deployment/smoke-tests.sh` - Publish test event to task-events topic via Dapr
- [ ] T044 [US5] Add Dapr subscription verification to `scripts/deployment/smoke-tests.sh` - Verify notification-service is subscribed to task-events topic
- [ ] T045 [US5] Add database connectivity test to `scripts/deployment/smoke-tests.sh` - Verify backend can connect to Neon PostgreSQL
- [ ] T046 [US5] Add Kubernetes pod status check to `scripts/deployment/smoke-tests.sh` - Verify all pods are running
- [ ] T047 [US5] Add Helm release status check to `scripts/deployment/smoke-tests.sh` - Verify all Helm releases are deployed
- [ ] T048 [US5] Add smoke test execution step to deploy-staging job in `.github/workflows/build-and-deploy-staging.yml`
- [ ] T049 [US5] Add smoke test failure handling - Trigger rollback if any smoke test fails
- [ ] T050 [US5] Add smoke test timeout configuration - Fail if tests don't complete within 2 minutes

**Checkpoint**: Smoke tests should detect deployment issues before marking deployment successful

---

## Phase 7: User Story 3 - Manual Production Deployment with Approval (Priority: P1)

**Goal**: Deploy to production environment with manual approval gate

**Independent Test**: Trigger production workflow, approve deployment, and verify production pods are updated with new images

### Implementation for User Story 3

- [ ] T051 [US3] Create `.github/workflows/deploy-production.yml` - Production deployment workflow file
- [ ] T052 [US3] Add workflow_dispatch trigger with image-tag input parameter in deploy-production.yml
- [ ] T053 [US3] Add production environment configuration with approval requirement in deploy-production.yml
- [ ] T054 [US3] Add production environment URL configuration (https://todo.yourdomain.com) in deploy-production.yml
- [ ] T055 [US3] Add checkout step to deploy-production job
- [ ] T056 [US3] Add doctl installation step in deploy-production job
- [ ] T057 [US3] Add doctl authentication step using DIGITALOCEAN_ACCESS_TOKEN_PROD secret
- [ ] T058 [US3] Add production kubeconfig generation step using doctl and CLUSTER_NAME_PROD
- [ ] T059 [US3] Add Helm v4 installation step in deploy-production job
- [ ] T060 [US3] Add Kubernetes secrets creation step for production namespace
- [ ] T061 [US3] Add Dapr components application step for production namespace
- [ ] T062 [US3] Add Dapr control plane verification for production
- [ ] T063 [US3] Add Helm upgrade step for backend with rolling update strategy and --atomic flag
- [ ] T064 [US3] Add Helm upgrade step for frontend with rolling update strategy and --atomic flag
- [ ] T065 [US3] Add Helm upgrade step for notification-service with rolling update strategy and --atomic flag
- [ ] T066 [US3] Add Helm upgrade step for recurring-service with rolling update strategy and --atomic flag
- [ ] T067 [US3] Add Dapr sidecar verification for production pods
- [ ] T068 [US3] Add smoke test execution for production deployment
- [ ] T069 [US3] Add deployment success notification step - Notify team on successful production deployment
- [ ] T070 [US3] Add deployment failure notification step - Notify team on production deployment failure
- [ ] T071 [US3] Add kubeconfig cleanup step for production
- [ ] T072 [US3] Add zero-downtime verification - Ensure rolling update maintains at least 1 replica

**Checkpoint**: Production deployment should require approval and deploy with zero downtime

---

## Phase 8: Rollback Workflow (Additional Feature)

**Goal**: Enable manual rollback to previous Helm release

**Independent Test**: Trigger rollback workflow and verify service rolls back to previous version

### Implementation for Rollback

- [ ] T073 Create `.github/workflows/rollback.yml` - Manual rollback workflow file
- [ ] T074 Add workflow_dispatch trigger with service-name and revision inputs in rollback.yml
- [ ] T075 Add production environment configuration with approval requirement in rollback.yml
- [ ] T076 Add doctl authentication and kubeconfig generation for production
- [ ] T077 Add Helm rollback command for specified service and revision
- [ ] T078 Add rollback verification step - Verify pods are running after rollback
- [ ] T079 Add smoke test execution after rollback
- [ ] T080 Add rollback notification step - Notify team of rollback completion
- [ ] T081 Add kubeconfig cleanup after rollback

**Checkpoint**: Rollback workflow should successfully revert to previous Helm release

---

## Phase 9: Polish & Documentation

**Purpose**: Final improvements and documentation

- [ ] T082 [P] Create `specs/004-phase-v-cloud-deployment/quickstart.md` - Document prerequisites, GitHub Secrets setup, first deployment, and troubleshooting
- [ ] T083 [P] Update `.github/workflows/README.md` with workflow usage examples and troubleshooting guide
- [ ] T084 [P] Update `scripts/deployment/README.md` with script usage examples
- [ ] T085 [P] Add workflow diagram to documentation showing build → staging → production flow
- [ ] T086 [P] Document rollback procedures in quickstart.md
- [ ] T087 [P] Add deployment metrics tracking documentation (deployment frequency, success rate, MTTR)
- [ ] T088 Validate all workflows with `helm lint` for Helm charts
- [ ] T089 Test complete deployment flow: commit → build → staging → production
- [ ] T090 Test rollback procedure on staging environment

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 (Build and Push) → US4 (Secret Management) → US2 (Staging) → US5 (Smoke Tests) → US3 (Production)
  - Logical dependency chain due to deployment flow
- **Rollback (Phase 8)**: Depends on US3 (Production) being complete
- **Polish (Phase 9)**: Depends on all user stories being complete

### User Story Dependencies

- **US1 - Build and Push (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **US4 - Secret Management (P1)**: Can start after US1 - Needed for deployments
- **US2 - Staging Deployment (P2)**: Depends on US1 and US4 - Needs images and secrets
- **US5 - Smoke Tests (P2)**: Depends on US2 - Needs staging deployment to test
- **US3 - Production Deployment (P1)**: Depends on US2 and US5 - Needs staging validated first
- **Rollback**: Depends on US3 - Needs production deployment to exist

### Within Each User Story

- Workflow structure before job implementation
- Job configuration before step implementation
- Core steps before verification steps
- Verification before cleanup

### Parallel Opportunities

- All Setup tasks (T001-T004) can run in parallel
- All Foundational scripts (T005-T008) can run in parallel
- Within US1: Image build steps (T014-T017) can be parallelized in workflow using matrix strategy
- Within US2: Helm upgrade steps (T034-T037) can be parallelized if using separate jobs
- Within US5: Smoke test implementations (T042-T047) can be written in parallel
- Within US3: Helm upgrade steps (T063-T066) can be parallelized if using separate jobs
- All Polish documentation tasks (T082-T087) can run in parallel

---

## Parallel Example: User Story 1 (Build and Push)

```yaml
# In .github/workflows/build-and-deploy-staging.yml
# Use matrix strategy to build all services in parallel:
strategy:
  matrix:
    service: [backend, frontend, notification-service, recurring-service]
steps:
  - name: Build and push ${{ matrix.service }}
    # Build and push logic here
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Build and Push)
4. **STOP and VALIDATE**: Test that images are built and pushed to DOCR
5. Verify image tags are correct (commit SHA and latest)

### Incremental Delivery

1. Complete Setup + Foundational → Scripts ready
2. Add US1 (Build and Push) → Test independently → Verify images in DOCR (MVP!)
3. Add US4 (Secret Management) → Test independently → Verify secrets are masked
4. Add US2 (Staging Deployment) → Test independently → Verify staging pods running
5. Add US5 (Smoke Tests) → Test independently → Verify tests detect issues
6. Add US3 (Production Deployment) → Test independently → Verify production deployment with approval
7. Add Rollback → Test independently → Verify rollback works
8. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: US1 (Build and Push)
   - Developer B: US4 (Secret Management) - can start in parallel
3. After US1 and US4 complete:
   - Developer A: US2 (Staging Deployment)
   - Developer B: US5 (Smoke Tests) - can start after US2 begins
4. After US2 and US5 complete:
   - Developer A: US3 (Production Deployment)
   - Developer B: Rollback workflow
5. Both developers: Polish and documentation

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- **CRITICAL**: Verify prerequisites exist before starting (Helm charts, Dockerfiles, Dapr components, DOKS clusters, DOCR)
- Test workflows on staging before enabling production
- Always test rollback procedure before relying on it in production
- Monitor GitHub Actions logs for secret masking verification
- Ensure Dapr control plane is healthy before deploying services

---

## Validation Checklist

Before considering this feature complete:

- [ ] All 4 services build successfully and push to DOCR
- [ ] Images are tagged with commit SHA and latest
- [ ] Staging deployment completes within 10 minutes
- [ ] All pods have Dapr sidecars running (daprd container)
- [ ] Smoke tests pass after staging deployment
- [ ] Production deployment requires manual approval
- [ ] Production deployment completes with zero downtime
- [ ] Rollback procedure works on staging
- [ ] All secrets are masked in GitHub Actions logs
- [ ] Kubeconfig files are deleted after deployment
- [ ] Deployment notifications are sent on success/failure
- [ ] Documentation is complete and accurate
