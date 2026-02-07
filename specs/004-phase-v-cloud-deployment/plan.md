# Implementation Plan: Phase V: Advanced Cloud Deployment

**Branch**: `004-phase-v-cloud-deployment` | **Date**: 2026-02-05 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/004-phase-v-cloud-deployment/spec.md`

## Summary

Implement automated CI/CD pipeline using GitHub Actions to build Docker images, push to DigitalOcean Container Registry (DOCR), and deploy to DOKS (DigitalOcean Kubernetes) clusters with Helm v4 charts. Pipeline includes automated staging deployment and manual production deployment with approval gates, ensuring all services run with Dapr sidecars and proper secret management.

**Key Deliverables**:
- GitHub Actions workflow for build and push to DOCR
- GitHub Actions workflow for staging deployment (automated)
- GitHub Actions workflow for production deployment (manual approval)
- Smoke test scripts for deployment verification
- Rollback procedures and documentation

## Technical Context

**Language/Version**: YAML (GitHub Actions), Bash (deployment scripts), Python 3.13+ (smoke tests)
**Primary Dependencies**:
- GitHub Actions (workflow orchestration)
- doctl v1.110+ (DigitalOcean CLI for DOKS authentication)
- Helm v4.1.0+ (Kubernetes package manager)
- kubectl v1.29+ (Kubernetes CLI)
- Docker Buildx (multi-platform image builds)

**Storage**: DigitalOcean Container Registry (DOCR) for Docker images
**Testing**: Smoke tests (bash + curl), Helm dry-run validation, kubectl rollout status checks
**Target Platform**: DigitalOcean Kubernetes (DOKS) - staging and production clusters
**Project Type**: Infrastructure/DevOps (GitHub Actions workflows + deployment scripts)
**Performance Goals**:
- Build + push: < 10 minutes for all 4 services
- Staging deployment: < 5 minutes
- Production deployment: < 10 minutes (excluding approval wait)
- Smoke tests: < 2 minutes

**Constraints**:
- Zero downtime for production deployments (rolling updates)
- All secrets must be masked in logs
- Kubeconfig files must be ephemeral (deleted after use)
- Helm rollback must complete within 2 minutes on failure

**Scale/Scope**:
- 4 microservices (backend, frontend, notification-service, recurring-service)
- 2 environments (staging, production)
- 3 workflow files (.github/workflows/)
- ~10 GitHub Secrets to configure

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase V Constitution Compliance

✅ **Event-Driven Architecture**: CI/CD pipeline deploys services that use Dapr pub/sub for event-driven communication. Deployment verification includes smoke tests for Kafka event publishing.

✅ **Dapr Sidecar Requirement**: All Helm charts must include Dapr sidecar annotations (`dapr.io/enabled: "true"`). Deployment verification checks for daprd container in all pods.

✅ **Helm v4 Charts**: Pipeline uses Helm v4.1.0+ for all deployments. Charts located in `/k8s/charts/` per constitution.

✅ **Security - JWT & User Isolation**: Pipeline deploys services with JWT validation. Secret management ensures credentials are never exposed.

✅ **Spec-Driven Development**: This plan follows specification created in `/specs/004-phase-v-cloud-deployment/spec.md`.

✅ **Test-First Development**: Smoke tests are defined before implementation to verify deployment success.

✅ **No Committed Secrets**: All secrets stored in GitHub Secrets, never in code or configuration files.

### Gates Status: ✅ PASS

All Phase V constitution requirements are met. No violations to justify.

## Project Structure

### Documentation (this feature)

```text
specs/004-phase-v-cloud-deployment/
├── spec.md                    # Feature specification (DONE)
├── plan.md                    # This file (IN PROGRESS)
├── research.md                # Phase 0: GitHub Actions + doctl best practices
├── workflow-structure.md      # Phase 1: Workflow design and stages
├── smoke-tests.md             # Phase 1: Smoke test specifications
└── tasks.md                   # Phase 2: Implementation tasks (/sp.tasks)
```

### Source Code (repository root)

```text
.github/
└── workflows/
    ├── build-and-deploy-staging.yml    # Build images + auto deploy to staging
    ├── deploy-production.yml           # Manual production deployment
    └── rollback.yml                    # Manual rollback workflow

scripts/
└── deployment/
    ├── smoke-tests.sh                  # Smoke test suite
    ├── verify-dapr-sidecars.sh         # Verify Dapr injection
    ├── create-k8s-secrets.sh           # Create secrets from GitHub Secrets
    └── cleanup-kubeconfig.sh           # Delete kubeconfig after deployment

k8s/
├── charts/                             # Helm charts (prerequisite - must exist)
│   ├── backend/
│   ├── frontend/
│   ├── notification-service/
│   └── recurring-service/
└── dapr-components/                    # Dapr components (prerequisite - must exist)
    ├── kafka-pubsub.yaml
    ├── state-postgresql.yaml
    ├── bindings-cron.yaml
    └── secretstores-kubernetes.yaml

docker/                                 # Dockerfiles (prerequisite - must exist)
├── backend.Dockerfile
├── frontend.Dockerfile
├── notification-service.Dockerfile
└── recurring-service.Dockerfile
```

**Structure Decision**: Infrastructure-focused project with GitHub Actions workflows as primary artifacts. Deployment scripts in `/scripts/deployment/` for reusability. Prerequisites (Helm charts, Dockerfiles, Dapr components) must exist before CI/CD implementation.

## Complexity Tracking

> No constitution violations - this section is not needed.

## Phase 0: Research & Best Practices

### Research Tasks

1. **GitHub Actions Best Practices for Multi-Service Builds**
   - Research: Parallel vs sequential builds for 4 services
   - Research: Docker layer caching strategies in GitHub Actions
   - Research: DOCR authentication methods (token vs registry credentials)
   - Decision: Build services in parallel using matrix strategy

2. **doctl Authentication & Kubeconfig Management**
   - Research: Short-lived kubeconfig generation with doctl
   - Research: Kubeconfig cleanup and security best practices
   - Research: doctl version compatibility with DOKS
   - Decision: Generate kubeconfig per deployment, delete immediately after

3. **Helm v4 Deployment Patterns**
   - Research: Helm v4 atomic upgrades and rollback behavior
   - Research: Helm hooks for pre/post deployment tasks
   - Research: Helm values override strategies for different environments
   - Decision: Use `--atomic` flag for automatic rollback on failure

4. **Smoke Test Strategies**
   - Research: Health check patterns for Kubernetes services
   - Research: Dapr pub/sub verification methods
   - Research: Database connectivity testing in CI/CD
   - Decision: Bash scripts with curl for HTTP checks, kubectl exec for Dapr tests

5. **Secret Management in GitHub Actions**
   - Research: GitHub Secrets best practices
   - Research: Kubernetes secret creation from CI/CD
   - Research: Dapr secretstore integration
   - Decision: Create K8s secrets via kubectl before Helm deployment

### Research Output: research.md

**File**: `specs/004-phase-v-cloud-deployment/research.md`

**Contents**:
- GitHub Actions workflow structure for multi-service builds
- doctl authentication flow and kubeconfig lifecycle
- Helm v4 deployment commands and flags
- Smoke test implementation patterns
- Secret injection strategies
- Rollback procedures and best practices

## Phase 1: Design & Contracts

### Workflow Structure Design

**File**: `specs/004-phase-v-cloud-deployment/workflow-structure.md`

**Contents**:
1. **Build and Deploy to Staging Workflow**
   - Trigger: Push to main branch
   - Jobs: build-and-push, deploy-staging
   - Outputs: Image tags, deployment status
   - Environment: staging

2. **Deploy to Production Workflow**
   - Trigger: Manual (workflow_dispatch)
   - Jobs: deploy-production
   - Inputs: Image tag to deploy
   - Environment: production (with approval)
   - Approval: Required from designated team members

3. **Rollback Workflow**
   - Trigger: Manual (workflow_dispatch)
   - Jobs: rollback-service
   - Inputs: Service name, target revision
   - Environment: production (with approval)

### Smoke Test Specifications

**File**: `specs/004-phase-v-cloud-deployment/smoke-tests.md`

**Contents**:
1. **Health Check Tests**
   - Test all service /health endpoints
   - Verify 200 OK response within 30 seconds
   - Exit code 1 on any failure

2. **Dapr Sidecar Verification**
   - Check all pods have daprd container
   - Verify Dapr control plane is healthy
   - Confirm Dapr components are loaded

3. **Event Publishing Test**
   - Publish test event to task-events topic via Dapr
   - Verify event is accepted (200 OK)
   - Confirm no Dapr pub/sub errors

4. **Database Connectivity Test**
   - Execute simple query from backend pod
   - Verify Neon PostgreSQL connection
   - Confirm connection pool is healthy

### Deployment Scripts Design

**File**: `specs/004-phase-v-cloud-deployment/deployment-scripts.md`

**Contents**:
1. **create-k8s-secrets.sh**
   - Input: GitHub Secrets as environment variables
   - Output: Kubernetes secrets in target namespace
   - Logic: kubectl create secret generic with --from-literal

2. **verify-dapr-sidecars.sh**
   - Input: Namespace
   - Output: Exit 0 if all pods have daprd, exit 1 otherwise
   - Logic: kubectl get pods -o jsonpath, grep for daprd

3. **smoke-tests.sh**
   - Input: Namespace, service list
   - Output: Test results, exit code
   - Logic: Run all smoke tests sequentially, fail fast

4. **cleanup-kubeconfig.sh**
   - Input: Kubeconfig path
   - Output: Deleted kubeconfig file
   - Logic: rm -f with verification

### No Data Model

CI/CD pipeline does not involve database entities. This section is not applicable.

### No API Contracts

CI/CD pipeline does not expose APIs. Workflow structure serves as the "contract" for deployment automation.

### Quickstart Guide

**File**: `specs/004-phase-v-cloud-deployment/quickstart.md`

**Contents**:
1. **Prerequisites**
   - DOKS clusters (staging, production) provisioned
   - Dapr v1.16.8 installed on clusters
   - DOCR created and accessible
   - Helm charts exist in `/k8s/charts/`
   - Dockerfiles exist in `/docker/`

2. **GitHub Secrets Configuration**
   - List of required secrets with descriptions
   - How to add secrets to GitHub repository
   - Secret rotation procedures

3. **First Deployment**
   - Push code to main branch
   - Monitor GitHub Actions workflow
   - Verify staging deployment
   - Trigger production deployment manually

4. **Rollback Procedure**
   - How to trigger rollback workflow
   - How to find previous Helm revision
   - Verification steps after rollback

5. **Troubleshooting**
   - Common failure scenarios
   - How to read workflow logs
   - How to debug deployment issues

## Dependencies & Implementation Sequence

### Prerequisites (Must Exist Before CI/CD)

1. **Helm Charts** (BLOCKING)
   - All 4 service charts must exist in `/k8s/charts/`
   - Charts must include Dapr sidecar annotations
   - Charts must reference Kubernetes secrets correctly
   - **Action**: Create Helm charts first (separate feature)

2. **Dockerfiles** (BLOCKING)
   - Multi-stage Dockerfiles for all 4 services
   - Dockerfiles must be optimized for build speed
   - **Action**: Create Dockerfiles first (separate feature)

3. **Dapr Components** (BLOCKING)
   - Component YAML files in `/k8s/dapr-components/`
   - Components must be tested on Minikube first
   - **Action**: Create Dapr components first (separate feature)

4. **DOKS Clusters** (BLOCKING)
   - Staging and production clusters provisioned
   - Dapr control plane installed
   - Ingress controller configured
   - **Action**: Provision infrastructure (manual or Terraform)

5. **DOCR** (BLOCKING)
   - Container registry created
   - Access credentials generated
   - **Action**: Create DOCR via DigitalOcean console

### Implementation Sequence

**Phase 1: Build Pipeline** (Can start immediately if Dockerfiles exist)
1. Create build-and-push workflow
2. Test Docker builds locally
3. Configure DOCR authentication
4. Test image push to DOCR
5. Verify image tags are correct

**Phase 2: Staging Deployment** (Requires Helm charts + Dapr components)
1. Create deployment scripts (secrets, verification, smoke tests)
2. Add staging deployment job to workflow
3. Test doctl authentication
4. Test Helm deployment to staging
5. Run smoke tests manually
6. Integrate smoke tests into workflow

**Phase 3: Production Deployment** (Requires successful staging)
1. Create production deployment workflow
2. Configure approval gates
3. Test production deployment to separate namespace first
4. Verify rolling update behavior
5. Test rollback procedure
6. Enable production workflow

**Phase 4: Rollback Workflow** (After production is stable)
1. Create rollback workflow
2. Test rollback on staging
3. Document rollback procedures
4. Enable rollback workflow for production

## Risks & Mitigation

### Risk 1: Helm Charts Don't Exist Yet
**Impact**: HIGH - Blocks entire CI/CD implementation
**Mitigation**: Create Helm charts as separate feature first. Use `/sp.specify` to create Helm chart specifications.
**Timeline**: Must be completed before starting CI/CD work.

### Risk 2: DOKS Cluster Not Provisioned
**Impact**: HIGH - Cannot test deployments
**Mitigation**: Provision DOKS clusters manually or via Terraform. Test on Minikube first as fallback.
**Timeline**: Can be done in parallel with workflow development.

### Risk 3: GitHub Secrets Not Configured
**Impact**: MEDIUM - Workflows will fail on first run
**Mitigation**: Document all required secrets clearly. Create setup checklist.
**Timeline**: Configure before first deployment attempt.

### Risk 4: Dapr Sidecars Not Injecting
**Impact**: MEDIUM - Services won't have event-driven capabilities
**Mitigation**: Verify Dapr control plane is healthy. Check Helm chart annotations. Test on Minikube first.
**Timeline**: Resolve during staging deployment testing.

### Risk 5: Smoke Tests Fail Due to Timing
**Impact**: LOW - False negatives on deployment success
**Mitigation**: Add retry logic with exponential backoff. Increase timeout for health checks.
**Timeline**: Tune during initial deployments.

### Risk 6: Rollback Doesn't Work
**Impact**: HIGH - Cannot recover from bad deployments
**Mitigation**: Test rollback procedure thoroughly on staging. Document manual rollback steps as backup.
**Timeline**: Test before enabling production deployments.

## Security Considerations

### Secret Management
- All secrets stored in GitHub Secrets (never in code)
- GitHub Actions automatically masks secret values in logs
- Kubernetes secrets created dynamically per deployment
- Kubeconfig files deleted immediately after use
- DOCR credentials rotated every 90 days

### Access Control
- Production deployments require approval from designated team members
- GitHub repository requires branch protection on main
- DOKS clusters use RBAC for least-privilege access
- Service accounts have minimal permissions

### Image Security
- Docker images built from trusted base images
- Multi-stage builds minimize attack surface
- Image tags include commit SHA for traceability
- Future: Add image scanning (Trivy, Snyk)

### Network Security
- GitHub Actions runners use HTTPS for all connections
- DOKS clusters use private networking where possible
- Dapr mTLS enabled for service-to-service communication
- Secrets transmitted over TLS only

## Effort Breakdown

### Small Tasks (< 2 hours each)
- Create smoke test scripts (health checks, Dapr verification)
- Create secret creation script
- Create kubeconfig cleanup script
- Configure GitHub Secrets
- Write quickstart documentation

### Medium Tasks (2-8 hours each)
- Create build-and-push workflow
- Create staging deployment workflow
- Create production deployment workflow
- Create rollback workflow
- Test deployments on staging
- Debug and fix deployment issues

### Large Tasks (> 8 hours)
- **PREREQUISITE**: Create all Helm charts (separate feature)
- **PREREQUISITE**: Create all Dockerfiles (separate feature)
- **PREREQUISITE**: Create Dapr components (separate feature)
- End-to-end testing (build → staging → production)
- Production deployment validation
- Rollback procedure testing

**Total Estimated Effort**:
- CI/CD workflows: 16-24 hours
- Prerequisites (Helm, Docker, Dapr): 40-60 hours (separate features)
- Testing and validation: 8-16 hours

## Testing Strategy

### Local Testing (Minikube)
1. Test Helm charts on Minikube first
2. Verify Dapr sidecars inject correctly
3. Test smoke tests against Minikube deployments
4. Validate rollback procedure

### Staging Testing (DOKS)
1. Test full build-and-deploy workflow
2. Verify all 4 services deploy successfully
3. Run smoke tests after each deployment
4. Test rollback on staging
5. Verify zero-downtime rolling updates

### Production Testing (DOKS)
1. Deploy to production with approval
2. Monitor deployment closely
3. Run smoke tests immediately
4. Verify no downtime during rolling update
5. Test rollback procedure (if safe)

### Smoke Test Coverage
- ✅ Service health endpoints (HTTP 200)
- ✅ Dapr sidecar presence (daprd container)
- ✅ Dapr pub/sub functionality (event publishing)
- ✅ Database connectivity (Neon PostgreSQL)
- ✅ Kubernetes pod status (all running)
- ✅ Helm release status (deployed)

## Next Steps

### Immediate Actions

1. **Create Prerequisites First** (BLOCKING)
   - Use `/sp.specify` to create Helm chart specifications
   - Use `/sp.specify` to create Dockerfile specifications
   - Use `/sp.specify` to create Dapr component specifications

2. **After Prerequisites Exist**
   - Approve this plan
   - Run `/sp.tasks` to generate implementation tasks
   - Begin with Phase 1: Build Pipeline

### Recommended Specification Order

1. **FIRST**: Dapr Components Specification
   - File: `specs/2-dapr-components/spec.md`
   - Why: Foundation for all services, needed for Helm charts

2. **SECOND**: Helm Charts Specification
   - File: `specs/3-helm-charts/spec.md`
   - Why: Needed for CI/CD deployment

3. **THIRD**: Dockerfiles Specification
   - File: `specs/4-dockerfiles/spec.md`
   - Why: Needed for CI/CD build pipeline

4. **FOURTH**: CI/CD Implementation (this feature)
   - After all prerequisites exist
   - Run `/sp.tasks` on this plan

## Conclusion

This CI/CD pipeline implementation follows Phase V constitution requirements for event-driven, Dapr-enabled, Helm-based deployments to DOKS. The plan prioritizes security (secret management, approval gates) and reliability (automated rollback, smoke tests, zero-downtime deployments).

**Critical Path**: Dapr Components → Helm Charts → Dockerfiles → CI/CD Pipeline

**Next Action**: Create Dapr Components specification first using:
```
/sp.specify Define and create all required Dapr components: pubsub.kafka (Redpanda serverless config), bindings.cron (*/5 * * * * for reminder checks), state.postgresql (Neon fallback), secretstores.kubernetes
```
