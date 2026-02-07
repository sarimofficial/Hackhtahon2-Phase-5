# Feature Specification: Phase V: Advanced Cloud Deployment

**Feature Branch**: `004-phase-v-cloud-deployment`
**Created**: 2026-02-05
**Status**: Draft
**Input**: User description: "Create GitHub Actions workflow for DOKS deployment: build & push images to DOCR, helm upgrade with short-lived kubeconfig via doctl, environment: production"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Automated Build and Push (Priority: P1)

As a developer, when I push code to the main branch, the system automatically builds Docker images for all services and pushes them to DigitalOcean Container Registry (DOCR) with proper tagging.

**Why this priority**: Foundation for all deployment automation. Without automated builds, no deployment can happen.

**Independent Test**: Can be fully tested by pushing a commit to main branch and verifying images appear in DOCR with correct tags (commit SHA and 'latest').

**Acceptance Scenarios**:

1. **Given** code is pushed to main branch, **When** GitHub Actions workflow triggers, **Then** Docker images are built for backend, frontend, notification-service, and recurring-service
2. **Given** Docker images are built successfully, **When** build completes, **Then** images are pushed to DOCR with tags: `<service>:<commit-sha>` and `<service>:latest`
3. **Given** build fails for any service, **When** failure occurs, **Then** workflow stops and notifies team via GitHub Actions failure notification
4. **Given** images are pushed to DOCR, **When** push completes, **Then** image digests are captured for deployment verification

---

### User Story 2 - Automated Staging Deployment (Priority: P2)

As a developer, when images are successfully built and pushed, the system automatically deploys to staging environment on DOKS using Helm charts with Dapr sidecars enabled.

**Why this priority**: Enables continuous testing in staging environment before production release.

**Independent Test**: Can be fully tested by triggering staging deployment and verifying all pods are running with Dapr sidecars in staging namespace.

**Acceptance Scenarios**:

1. **Given** images are pushed to DOCR, **When** staging deployment triggers, **Then** doctl authenticates with DIGITALOCEAN_ACCESS_TOKEN and generates short-lived kubeconfig
2. **Given** kubeconfig is generated, **When** Helm upgrade executes, **Then** all services (backend, frontend, notification-service, recurring-service) are deployed to staging namespace
3. **Given** Helm charts are applied, **When** deployment completes, **Then** all pods have Dapr sidecar containers running (daprd)
4. **Given** deployment completes, **When** health checks run, **Then** all service health endpoints return 200 OK
5. **Given** deployment fails, **When** failure occurs, **Then** Helm automatically rolls back to previous release

---

### User Story 3 - Manual Production Deployment with Approval (Priority: P1)

As a DevOps engineer, I can manually trigger production deployment after staging validation, requiring explicit approval before deploying to production DOKS cluster.

**Why this priority**: Critical for production safety - prevents accidental deployments and ensures human oversight.

**Independent Test**: Can be fully tested by triggering production workflow, approving deployment, and verifying production pods are updated with new images.

**Acceptance Scenarios**:

1. **Given** staging deployment is successful, **When** production workflow is triggered, **Then** GitHub Actions pauses and requests approval from designated approvers
2. **Given** approval is granted, **When** deployment proceeds, **Then** production kubeconfig is generated using DIGITALOCEAN_ACCESS_TOKEN_PROD
3. **Given** production deployment starts, **When** Helm upgrade executes, **Then** rolling update strategy deploys new pods while keeping old pods running
4. **Given** new pods are deployed, **When** health checks pass, **Then** old pods are terminated and deployment is marked successful
5. **Given** health checks fail, **When** failure is detected, **Then** Helm automatically rolls back to previous stable release

---

### User Story 4 - Secret Management and Security (Priority: P1)

As a security-conscious team, all sensitive credentials (DIGITALOCEAN_ACCESS_TOKEN, DOCR credentials, Kubernetes secrets) are stored in GitHub Secrets and never exposed in logs or code.

**Why this priority**: Security is non-negotiable in Phase V. Credential leaks would compromise entire infrastructure.

**Independent Test**: Can be fully tested by reviewing workflow logs to ensure no secrets are printed and verifying Kubernetes secrets are created from GitHub Secrets.

**Acceptance Scenarios**:

1. **Given** workflow runs, **When** secrets are used, **Then** GitHub Actions masks all secret values in logs
2. **Given** deployment to DOKS, **When** Kubernetes secrets are needed, **Then** secrets are created from GitHub Secrets using kubectl create secret
3. **Given** Helm charts reference secrets, **When** pods start, **Then** secrets are mounted as environment variables via Dapr secretstore
4. **Given** workflow completes, **When** kubeconfig is generated, **Then** kubeconfig is deleted after deployment and never committed to repository

---

### User Story 5 - Deployment Verification and Smoke Tests (Priority: P2)

As a DevOps engineer, after deployment completes, automated smoke tests verify that all services are operational and event-driven architecture is functioning.

**Why this priority**: Ensures deployment actually works before considering it successful. Catches integration issues early.

**Independent Test**: Can be fully tested by deploying and running smoke tests that verify API endpoints, Dapr pub/sub, and database connectivity.

**Acceptance Scenarios**:

1. **Given** deployment completes, **When** smoke tests run, **Then** all service health endpoints return 200 OK within 30 seconds
2. **Given** backend is deployed, **When** smoke test publishes event to Dapr, **Then** event is successfully published to Redpanda Kafka topic
3. **Given** notification-service is deployed, **When** smoke test checks Dapr subscription, **Then** service is subscribed to task-events topic
4. **Given** database connectivity test runs, **When** backend connects to Neon, **Then** connection succeeds and query returns expected result
5. **Given** any smoke test fails, **When** failure is detected, **Then** deployment is marked as failed and rollback is triggered

---

### Edge Cases

- What happens when DOCR is unavailable during image push? → Workflow retries 3 times with exponential backoff, then fails with notification
- What happens when DOKS cluster is unreachable? → doctl authentication fails, workflow stops before attempting deployment
- What happens when Helm upgrade times out? → Helm automatically rolls back after 10-minute timeout
- What happens when multiple deployments are triggered simultaneously? → GitHub Actions queues deployments, only one runs at a time per environment
- What happens when approval is not granted within 24 hours? → Production workflow times out and must be re-triggered
- What happens when Docker build fails for one service but succeeds for others? → Entire workflow fails, no partial deployments
- What happens when Dapr sidecar fails to inject? → Pod fails readiness check, Helm rollback is triggered

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST build Docker images for all four services (backend, frontend, notification-service, recurring-service) on every push to main branch
- **FR-002**: System MUST push built images to DigitalOcean Container Registry with tags: `<service>:<commit-sha>` and `<service>:latest`
- **FR-003**: System MUST authenticate with DOKS using doctl and DIGITALOCEAN_ACCESS_TOKEN stored in GitHub Secrets
- **FR-004**: System MUST deploy to staging environment automatically after successful image build
- **FR-005**: System MUST require manual approval before deploying to production environment
- **FR-006**: System MUST use Helm v4.1.0+ for all Kubernetes deployments
- **FR-007**: System MUST generate short-lived kubeconfig using doctl and delete it after deployment
- **FR-008**: System MUST deploy all services with Dapr sidecar annotations enabled (dapr.io/enabled: "true")
- **FR-009**: System MUST create Kubernetes secrets from GitHub Secrets before Helm deployment
- **FR-010**: System MUST perform rolling updates with zero downtime for production deployments
- **FR-011**: System MUST automatically rollback on deployment failure or failed health checks
- **FR-012**: System MUST run smoke tests after deployment to verify service health
- **FR-013**: System MUST mask all sensitive values (tokens, passwords) in GitHub Actions logs
- **FR-014**: System MUST support separate workflows for staging and production environments
- **FR-015**: System MUST tag images with commit SHA for traceability and rollback capability
- **FR-016**: System MUST verify Dapr control plane is running before deploying services
- **FR-017**: System MUST apply Dapr components (pubsub.kafka, state.postgresql, bindings.cron, secretstores.kubernetes) before service deployment
- **FR-018**: System MUST notify team on deployment success or failure via GitHub Actions status
- **FR-019**: System MUST support manual rollback to any previous release via Helm history
- **FR-020**: System MUST validate Helm charts with `helm lint` before deployment

### Key Entities

- **GitHub Actions Workflow**: Defines automated CI/CD pipeline with jobs for build, push, deploy, and verify
- **Docker Image**: Containerized service with multi-stage build, tagged with commit SHA and latest
- **DOCR (DigitalOcean Container Registry)**: Private container registry storing all service images
- **DOKS Cluster**: DigitalOcean Kubernetes cluster running staging and production environments
- **Helm Release**: Versioned deployment of service using Helm chart, supports rollback
- **Kubernetes Secret**: Sensitive configuration (API keys, database URLs) injected into pods
- **Dapr Component**: Infrastructure component (pubsub, state, bindings, secrets) deployed before services
- **Kubeconfig**: Short-lived Kubernetes authentication config generated by doctl
- **Smoke Test**: Automated verification script that checks service health and connectivity

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Developers can deploy code to staging within 10 minutes of pushing to main branch
- **SC-002**: Production deployments complete within 15 minutes from approval to verified deployment
- **SC-003**: Zero-downtime deployments achieve 99.9% uptime during rolling updates
- **SC-004**: Automated rollback completes within 2 minutes when deployment failures occur
- **SC-005**: 100% of deployments have traceable image tags linked to specific commits
- **SC-006**: All sensitive credentials are masked in logs with 0% exposure rate
- **SC-007**: Smoke tests detect 95% of deployment issues before marking deployment successful
- **SC-008**: Deployment success rate exceeds 90% (excluding intentional rollbacks)
- **SC-009**: Manual approval for production deployments prevents 100% of accidental deployments
- **SC-010**: All services deploy with Dapr sidecars running (100% sidecar injection rate)

## Scope *(mandatory)*

### In Scope

- GitHub Actions workflows for staging and production deployment
- Docker image build and push to DOCR for all four services
- Helm v4 chart deployment with Dapr sidecar annotations
- Authentication with DOKS using doctl and short-lived kubeconfig
- Kubernetes secret creation from GitHub Secrets
- Automated staging deployment on main branch push
- Manual approval gate for production deployment
- Rolling update strategy with zero downtime
- Automated rollback on deployment failure
- Smoke tests for service health verification
- Dapr component deployment before service deployment
- Deployment notifications and status reporting

### Out of Scope

- Infrastructure provisioning (DOKS cluster creation) - assumed to exist
- Redpanda Cloud setup - assumed to be configured separately
- Monitoring and observability setup (Prometheus, Grafana) - separate feature
- Log aggregation and centralized logging - separate feature
- Automated testing (unit, integration, e2e) - separate feature
- Database migrations - handled by backend service on startup
- SSL/TLS certificate management - handled by cert-manager separately
- Multi-region deployment - Phase V focuses on single region (DOKS)
- Canary deployments or blue-green deployments - future enhancement
- Cost optimization and resource scaling policies - separate feature

## Assumptions *(mandatory)*

1. **DOKS Cluster Exists**: DigitalOcean Kubernetes cluster is already provisioned with adequate resources (3+ nodes)
2. **Dapr Installed**: Dapr control plane (v1.16.8) is already installed on DOKS cluster via `dapr init -k`
3. **DOCR Configured**: DigitalOcean Container Registry is created and accessible with provided credentials
4. **GitHub Secrets Configured**: All required secrets are stored in GitHub repository settings:
   - DIGITALOCEAN_ACCESS_TOKEN (staging)
   - DIGITALOCEAN_ACCESS_TOKEN_PROD (production)
   - DOCR_USERNAME and DOCR_PASSWORD
   - CLUSTER_NAME_STAGING and CLUSTER_NAME_PROD
5. **Helm Charts Exist**: Helm v4 charts for all services are already created in `/k8s/charts/` directory
6. **Dapr Components Defined**: Dapr component YAML files exist in `/k8s/dapr-components/` directory
7. **Dockerfiles Exist**: Multi-stage Dockerfiles for all services are present in `/docker/` directory
8. **Network Connectivity**: GitHub Actions runners can reach DOCR and DOKS cluster
9. **doctl Installed**: doctl CLI is available in GitHub Actions runner environment
10. **Approval Team Defined**: GitHub repository has designated approvers for production deployments

## Dependencies *(mandatory)*

### Internal Dependencies

- **Helm Charts**: All service Helm charts must be created before CI/CD can deploy them
- **Dockerfiles**: Multi-stage Dockerfiles must exist for all services
- **Dapr Components**: Component YAML files must be defined before deployment
- **Database Schema**: Database must be initialized with required tables before backend deployment
- **Environment Variables**: All required environment variables must be documented in Helm values

### External Dependencies

- **DigitalOcean Account**: Active account with credits and API access
- **DOKS Cluster**: Provisioned Kubernetes cluster with Dapr installed
- **DOCR**: Container registry created and accessible
- **GitHub Actions**: Repository must have Actions enabled
- **doctl CLI**: DigitalOcean CLI tool for Kubernetes authentication
- **Helm v4**: Latest Helm version installed in GitHub Actions runner
- **kubectl**: Kubernetes CLI for cluster operations

## Non-Functional Requirements *(optional)*

### Performance

- Docker image builds complete within 5 minutes per service
- Image push to DOCR completes within 2 minutes per service
- Helm deployment completes within 3 minutes per service
- Smoke tests complete within 1 minute
- Total staging deployment time: < 10 minutes
- Total production deployment time: < 15 minutes (excluding approval wait)

### Security

- All secrets stored in GitHub Secrets, never in code or logs
- Kubeconfig files are ephemeral and deleted after use
- DOCR credentials are rotated every 90 days
- Kubernetes secrets use Dapr secretstore for secure injection
- Image scanning for vulnerabilities before deployment (future enhancement)
- RBAC configured for least-privilege access to DOKS cluster

### Reliability

- Automated rollback on any deployment failure
- Health checks verify service readiness before traffic routing
- Rolling updates maintain at least 1 replica during deployment
- Retry logic for transient failures (network, registry)
- Deployment history maintained for 10 releases via Helm

### Observability

- GitHub Actions logs capture all deployment steps
- Deployment status visible in GitHub Actions UI
- Helm release history shows all deployments and rollbacks
- Kubernetes events logged for pod lifecycle
- Deployment notifications sent to team on success/failure

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         GitHub Repository                        │
│  ┌────────────┐  ┌────────────┐  ┌──────────────┐              │
│  │   Code     │  │   Helm     │  │    Dapr      │              │
│  │  Changes   │  │  Charts    │  │  Components  │              │
│  └─────┬──────┘  └────────────┘  └──────────────┘              │
└────────┼────────────────────────────────────────────────────────┘
         │ Push to main
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      GitHub Actions Workflow                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Job 1: Build & Push                                      │  │
│  │  ├─ Build Docker images (backend, frontend, notif, recur)│  │
│  │  ├─ Tag with commit SHA and latest                       │  │
│  │  └─ Push to DOCR                                         │  │
│  └────────────────┬─────────────────────────────────────────┘  │
│                   │                                              │
│  ┌────────────────▼─────────────────────────────────────────┐  │
│  │  Job 2: Deploy to Staging (auto)                         │  │
│  │  ├─ Authenticate with doctl (DIGITALOCEAN_ACCESS_TOKEN)  │  │
│  │  ├─ Generate kubeconfig                                  │  │
│  │  ├─ Create Kubernetes secrets                            │  │
│  │  ├─ Apply Dapr components                                │  │
│  │  ├─ Helm upgrade (all services)                          │  │
│  │  ├─ Verify Dapr sidecars running                         │  │
│  │  └─ Run smoke tests                                      │  │
│  └────────────────┬─────────────────────────────────────────┘  │
│                   │                                              │
│  ┌────────────────▼─────────────────────────────────────────┐  │
│  │  Job 3: Deploy to Production (manual approval)           │  │
│  │  ├─ Wait for approval from designated approvers          │  │
│  │  ├─ Authenticate with doctl (PROD token)                 │  │
│  │  ├─ Generate production kubeconfig                       │  │
│  │  ├─ Create Kubernetes secrets                            │  │
│  │  ├─ Apply Dapr components                                │  │
│  │  ├─ Helm upgrade with rolling update                     │  │
│  │  ├─ Verify Dapr sidecars running                         │  │
│  │  ├─ Run smoke tests                                      │  │
│  │  └─ Notify team on success/failure                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
         │                                    │
         ▼                                    ▼
┌──────────────────────┐          ┌──────────────────────┐
│  DOCR (Container     │          │  DOKS Cluster        │
│  Registry)           │          │  ┌────────────────┐  │
│  ├─ backend:sha      │          │  │  Staging NS    │  │
│  ├─ frontend:sha     │          │  │  ├─ backend    │  │
│  ├─ notification:sha │          │  │  ├─ frontend   │  │
│  └─ recurring:sha    │          │  │  ├─ notif-svc  │  │
└──────────────────────┘          │  │  └─ recur-svc  │  │
                                  │  ├────────────────┤  │
                                  │  │  Production NS │  │
                                  │  │  ├─ backend    │  │
                                  │  │  ├─ frontend   │  │
                                  │  │  ├─ notif-svc  │  │
                                  │  │  └─ recur-svc  │  │
                                  │  └────────────────┘  │
                                  │  All pods have       │
                                  │  Dapr sidecars       │
                                  └──────────────────────┘
```

## GitHub Actions Workflow Structure

### Workflow 1: Build and Deploy to Staging

```yaml
name: Build and Deploy to Staging
on:
  push:
    branches: [main]

jobs:
  build-and-push:
    runs-on: ubuntu-latest
    outputs:
      image-tag: ${{ steps.meta.outputs.tags }}
    steps:
      - Checkout code
      - Set up Docker Buildx
      - Login to DOCR
      - Build and push backend
      - Build and push frontend
      - Build and push notification-service
      - Build and push recurring-service
      - Tag images with commit SHA and latest

  deploy-staging:
    needs: build-and-push
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - Checkout code
      - Install doctl
      - Authenticate with DOKS (staging)
      - Generate kubeconfig
      - Install Helm v4
      - Create Kubernetes secrets
      - Apply Dapr components
      - Helm upgrade backend
      - Helm upgrade frontend
      - Helm upgrade notification-service
      - Helm upgrade recurring-service
      - Verify Dapr sidecars
      - Run smoke tests
      - Cleanup kubeconfig
```

### Workflow 2: Deploy to Production

```yaml
name: Deploy to Production
on:
  workflow_dispatch:
    inputs:
      image-tag:
        description: 'Image tag to deploy (commit SHA)'
        required: true

jobs:
  deploy-production:
    runs-on: ubuntu-latest
    environment:
      name: production
      url: https://todo.yourdomain.com
    steps:
      - Checkout code
      - Wait for approval (GitHub Environment protection)
      - Install doctl
      - Authenticate with DOKS (production)
      - Generate kubeconfig
      - Install Helm v4
      - Create Kubernetes secrets
      - Apply Dapr components
      - Helm upgrade backend (rolling update)
      - Helm upgrade frontend (rolling update)
      - Helm upgrade notification-service (rolling update)
      - Helm upgrade recurring-service (rolling update)
      - Verify Dapr sidecars
      - Run smoke tests
      - Notify team on success
      - Cleanup kubeconfig
```

## Smoke Test Examples

### Health Check Test
```bash
# Verify all service health endpoints
curl -f http://backend:8000/health || exit 1
curl -f http://frontend:3000/api/health || exit 1
curl -f http://notification-service:8001/health || exit 1
curl -f http://recurring-service:8002/health || exit 1
```

### Dapr Pub/Sub Test
```bash
# Publish test event to verify Dapr pub/sub
curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{"event_type":"test","task_id":"smoke-test"}' || exit 1
```

### Database Connectivity Test
```bash
# Verify backend can connect to Neon database
kubectl exec -n production deployment/backend -- \
  python -c "from backend.database import test_connection; test_connection()" || exit 1
```

### Dapr Sidecar Verification
```bash
# Verify all pods have daprd sidecar container
kubectl get pods -n production -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].name}{"\n"}{end}' | \
  grep -q "daprd" || exit 1
```

## Rollback Procedure

### Automatic Rollback (on failure)
```bash
# Helm automatically rolls back on failure
helm upgrade backend ./k8s/charts/backend \
  --atomic \
  --timeout 10m \
  --wait
```

### Manual Rollback (to specific release)
```bash
# List release history
helm history backend -n production

# Rollback to previous release
helm rollback backend -n production

# Rollback to specific revision
helm rollback backend 5 -n production
```

## Security Considerations

### GitHub Secrets Required

- `DIGITALOCEAN_ACCESS_TOKEN`: DigitalOcean API token for staging cluster access
- `DIGITALOCEAN_ACCESS_TOKEN_PROD`: DigitalOcean API token for production cluster access
- `DOCR_USERNAME`: DigitalOcean Container Registry username
- `DOCR_PASSWORD`: DigitalOcean Container Registry password
- `CLUSTER_NAME_STAGING`: Name of staging DOKS cluster
- `CLUSTER_NAME_PROD`: Name of production DOKS cluster
- `DATABASE_URL`: Neon PostgreSQL connection string
- `COHERE_API_KEY`: Cohere API key for chatbot
- `BETTER_AUTH_SECRET`: Better Auth JWT secret
- `REDPANDA_SASL_USERNAME`: Redpanda Kafka SASL username
- `REDPANDA_SASL_PASSWORD`: Redpanda Kafka SASL password

### Secret Injection Pattern

```yaml
# In GitHub Actions workflow
- name: Create Kubernetes Secrets
  run: |
    kubectl create secret generic backend-secrets \
      --from-literal=DATABASE_URL=${{ secrets.DATABASE_URL }} \
      --from-literal=COHERE_API_KEY=${{ secrets.COHERE_API_KEY }} \
      --from-literal=BETTER_AUTH_SECRET=${{ secrets.BETTER_AUTH_SECRET }} \
      --dry-run=client -o yaml | kubectl apply -f -
```

## Monitoring and Notifications

### Deployment Status Notifications

- GitHub Actions sends status to GitHub UI (visible in Actions tab)
- On failure: GitHub sends email notification to commit author
- On success: Green checkmark appears on commit in GitHub
- Slack/Discord webhook integration (future enhancement)

### Deployment Metrics to Track

- Deployment frequency (deployments per day)
- Deployment success rate (successful / total deployments)
- Mean time to deploy (commit to production)
- Mean time to recovery (failure to rollback)
- Change failure rate (deployments causing incidents)

## Future Enhancements (Out of Scope for Phase V)

- Automated security scanning of Docker images (Trivy, Snyk)
- Canary deployments with traffic splitting
- Blue-green deployment strategy
- Multi-region deployment to multiple DOKS clusters
- Automated performance testing before production
- Integration with monitoring (Prometheus, Grafana)
- Cost optimization with cluster autoscaling
- Automated database migration verification
- Deployment approval via Slack/Discord
- Rollback automation based on error rate metrics
