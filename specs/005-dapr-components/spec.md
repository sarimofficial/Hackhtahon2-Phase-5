# Feature Specification: Dapr Component Configuration

**Feature Branch**: `005-dapr-components`
**Created**: 2026-02-05
**Status**: Draft
**Input**: User description: "Create comprehensive Dapr components specification for Phase V Todo application: Dapr Component Configuration for Event-Driven Todo System"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Kafka Event Publishing via Dapr (Priority: P1)

As a backend developer, I can publish events to Kafka topics via Dapr HTTP API without importing kafka-python or managing Kafka client connections directly.

**Why this priority**: Foundation for event-driven architecture. All task CRUD operations need to publish events, making this the most critical component.

**Independent Test**: Can be fully tested by deploying pubsub.kafka component, publishing a test event via Dapr HTTP API, and verifying the event appears in the Kafka topic.

**Acceptance Scenarios**:

1. **Given** pubsub.kafka component is deployed to Kubernetes, **When** backend service publishes event via `POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events`, **Then** event is successfully published to Redpanda Kafka topic
2. **Given** Kafka credentials are stored in Kubernetes secrets, **When** Dapr loads pubsub.kafka component, **Then** component authenticates with Redpanda using SASL_SSL and credentials from secretKeyRef
3. **Given** multiple services publish to same topic, **When** events are published, **Then** each service uses its own consumer group for isolation
4. **Given** Redpanda is temporarily unavailable, **When** event publishing fails, **Then** Dapr returns error without crashing the service

---

### User Story 2 - Kafka Event Consumption via Dapr (Priority: P1)

As a microservice (notification-service, recurring-service), I can consume events from Kafka topics via Dapr subscriptions without managing Kafka consumer clients directly.

**Why this priority**: Required for all event-driven microservices to function. Without this, services cannot react to task events.

**Independent Test**: Can be fully tested by deploying pubsub.kafka component, configuring Dapr subscription, publishing test event, and verifying microservice receives the event.

**Acceptance Scenarios**:

1. **Given** microservice defines `/dapr/subscribe` endpoint, **When** Dapr sidecar starts, **Then** Dapr automatically subscribes microservice to configured Kafka topics
2. **Given** event is published to task-events topic, **When** Dapr receives event, **Then** Dapr delivers event to microservice via HTTP POST to configured endpoint
3. **Given** microservice processes event successfully, **When** microservice returns 200 OK, **Then** Dapr commits offset and marks event as processed
4. **Given** microservice fails to process event, **When** microservice returns error, **Then** Dapr retries delivery with exponential backoff
5. **Given** multiple instances of microservice are running, **When** events are published, **Then** Dapr distributes events across instances using consumer group

---

### User Story 3 - Secure Secret Access via Dapr (Priority: P1)

As a service, I can access secrets (DATABASE_URL, API keys) securely via Dapr secrets API without direct Kubernetes API calls or environment variables.

**Why this priority**: Security is non-negotiable. All services need secure access to credentials for database, Kafka, and external APIs.

**Independent Test**: Can be fully tested by deploying secretstores.kubernetes component, storing secret in Kubernetes, and retrieving it via Dapr secrets API.

**Acceptance Scenarios**:

1. **Given** secretstores.kubernetes component is deployed, **When** service requests secret via `GET http://localhost:3500/v1.0/secrets/kubernetes-secrets/DATABASE_URL`, **Then** Dapr returns secret value from Kubernetes secret
2. **Given** secrets are stored in Kubernetes namespace "todo", **When** Dapr loads secretstores component, **Then** component has access to all secrets in that namespace
3. **Given** service requests non-existent secret, **When** Dapr processes request, **Then** Dapr returns 404 error without exposing secret names
4. **Given** multiple services request same secret, **When** requests are made, **Then** each service receives the secret value securely via its own Dapr sidecar

---

### User Story 4 - Scheduled Reminder Checks via Dapr Cron (Priority: P2)

As a system, reminder checks are triggered automatically every 5 minutes via Dapr cron binding without requiring external cron jobs or schedulers.

**Why this priority**: Required for reminder functionality but can be implemented after basic event publishing works. Not blocking for MVP.

**Independent Test**: Can be fully tested by deploying bindings.cron component, configuring backend endpoint, and verifying endpoint is called every 5 minutes.

**Acceptance Scenarios**:

1. **Given** bindings.cron component is deployed with schedule `*/5 * * * *`, **When** cron schedule triggers, **Then** Dapr calls backend endpoint `/reminder-cron` via HTTP POST
2. **Given** backend endpoint processes reminder check, **When** endpoint returns 200 OK, **Then** Dapr waits for next scheduled trigger
3. **Given** backend endpoint fails to respond, **When** timeout occurs, **Then** Dapr logs error and continues with next scheduled trigger
4. **Given** multiple backend replicas are running, **When** cron triggers, **Then** Dapr calls only one replica (not all replicas)

---

### User Story 5 - Conversation State Management via Dapr (Priority: P2)

As a developer, I can store and retrieve conversation state via Dapr state API without writing direct database queries or managing connection pools.

**Why this priority**: Useful for caching and state management but not critical for MVP. Can use direct database access initially.

**Independent Test**: Can be fully tested by deploying state.postgresql component, saving state via Dapr API, and retrieving it successfully.

**Acceptance Scenarios**:

1. **Given** state.postgresql component is deployed, **When** service saves state via `POST http://localhost:3500/v1.0/state/statestore`, **Then** state is persisted to Neon PostgreSQL database
2. **Given** state is saved with key "conversation-123", **When** service retrieves state via `GET http://localhost:3500/v1.0/state/statestore/conversation-123`, **Then** Dapr returns saved state value
3. **Given** database connection string is in Kubernetes secret, **When** Dapr loads state.postgresql component, **Then** component connects to Neon using credentials from secretKeyRef
4. **Given** multiple services access same state key, **When** concurrent updates occur, **Then** Dapr handles optimistic concurrency with ETags

---

### Edge Cases

- What happens when Redpanda Kafka is unavailable during event publishing? → Dapr returns error to service, service logs failure and continues (non-blocking)
- What happens when Kubernetes secret doesn't exist? → Dapr fails to load component and logs error, pod fails readiness check
- What happens when Dapr control plane is not running? → Components cannot be loaded, services fail to start with clear error message
- What happens when cron binding triggers but backend is not ready? → Dapr retries with timeout, logs error if backend doesn't respond
- What happens when state database connection is lost? → Dapr returns error on state operations, service handles gracefully
- What happens when multiple Dapr components reference same secret? → Each component gets independent access to secret via secretKeyRef
- What happens when component YAML has invalid configuration? → kubectl apply fails with validation error before deployment

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide pubsub.kafka component for Redpanda Cloud Serverless Kafka integration
- **FR-002**: pubsub.kafka component MUST support SASL_SSL authentication with username/password from Kubernetes secrets
- **FR-003**: pubsub.kafka component MUST support topics: task-events, task-reminders, task-updates
- **FR-004**: pubsub.kafka component MUST support consumer groups for each microservice
- **FR-005**: System MUST provide state.postgresql component for Neon Serverless PostgreSQL state management
- **FR-006**: state.postgresql component MUST retrieve connection string from Kubernetes secret via secretKeyRef
- **FR-007**: System MUST provide bindings.cron component for scheduled reminder checks
- **FR-008**: bindings.cron component MUST trigger every 5 minutes (schedule: `*/5 * * * *`)
- **FR-009**: bindings.cron component MUST call backend endpoint `/reminder-cron` via HTTP POST
- **FR-010**: System MUST provide secretstores.kubernetes component for secure secret access
- **FR-011**: secretstores.kubernetes component MUST provide access to secrets in "todo" namespace
- **FR-012**: All components MUST use namespace "todo" for deployment
- **FR-013**: All components MUST use secretKeyRef for sensitive data (no hardcoded credentials)
- **FR-014**: All components MUST be idempotent (can be reapplied safely with kubectl apply)
- **FR-015**: Components MUST work on both Minikube (local) and DOKS/GKE/AKS (cloud)
- **FR-016**: pubsub.kafka component MUST support at-least-once delivery semantics
- **FR-017**: state.postgresql component MUST support optimistic concurrency with ETags
- **FR-018**: All components MUST be validated by Dapr control plane before loading
- **FR-019**: Component failures MUST be logged and visible in Kubernetes events
- **FR-020**: Service invocation MUST use Dapr sidecar for automatic service discovery and mTLS

### Key Entities

- **Dapr Component**: YAML configuration file defining infrastructure integration (pubsub, state, bindings, secrets)
- **pubsub.kafka Component**: Dapr component for Kafka/Redpanda pub/sub messaging
- **state.postgresql Component**: Dapr component for PostgreSQL state storage
- **bindings.cron Component**: Dapr component for scheduled task execution
- **secretstores.kubernetes Component**: Dapr component for Kubernetes secret access
- **Kubernetes Secret**: Sensitive configuration stored in Kubernetes (credentials, connection strings)
- **Consumer Group**: Kafka consumer group for microservice event consumption
- **Dapr Sidecar**: Dapr runtime container running alongside application container
- **Dapr Control Plane**: Dapr system services managing component lifecycle

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Services can publish events to Kafka without importing Kafka client libraries
- **SC-002**: Event publishing latency is under 100ms (p95) via Dapr HTTP API
- **SC-003**: Microservices receive events within 500ms of publication
- **SC-004**: 100% of secrets are accessed via Dapr API (zero hardcoded credentials)
- **SC-005**: Cron binding triggers backend endpoint every 5 minutes with 99% reliability
- **SC-006**: State operations complete within 50ms (p95) via Dapr API
- **SC-007**: All components load successfully on Dapr control plane startup
- **SC-008**: Component configuration changes can be applied without service restart
- **SC-009**: Services can switch between Minikube and cloud Kubernetes without component changes
- **SC-010**: Zero credential leaks in logs or component configurations

## Scope *(mandatory)*

### In Scope

- pubsub.kafka component YAML for Redpanda Cloud Serverless Kafka
- state.postgresql component YAML for Neon Serverless PostgreSQL
- bindings.cron component YAML for scheduled reminder checks
- secretstores.kubernetes component YAML for Kubernetes secret access
- Component configuration for both Minikube (local) and DOKS/GKE/AKS (cloud)
- Secret reference configuration using secretKeyRef
- Consumer group configuration for microservices
- Component validation and error handling
- Documentation for component deployment and usage

### Out of Scope

- Redpanda Cloud cluster provisioning (assumed to exist)
- Neon PostgreSQL database provisioning (assumed to exist)
- Kubernetes cluster setup (assumed to exist)
- Dapr control plane installation (assumed to be installed via `dapr init -k`)
- Kubernetes secret creation (handled by CI/CD pipeline)
- Microservice implementation (separate features)
- Event schema definitions (separate feature)
- Monitoring and observability setup (separate feature)

## Assumptions *(mandatory)*

1. **Dapr Installed**: Dapr control plane (v1.16.8+) is already installed on Kubernetes cluster
2. **Redpanda Cloud Configured**: Redpanda Cloud Serverless cluster exists with topics created
3. **Neon Database Exists**: Neon Serverless PostgreSQL database is provisioned and accessible
4. **Kubernetes Secrets Exist**: Required secrets are created in "todo" namespace before component deployment
5. **Namespace Created**: Kubernetes namespace "todo" exists before component deployment
6. **Network Connectivity**: Kubernetes cluster can reach Redpanda Cloud and Neon PostgreSQL
7. **RBAC Configured**: Dapr service account has permissions to access Kubernetes secrets
8. **Component Directory**: Components will be stored in `k8s/dapr-components/` directory
9. **Helm Charts Reference Components**: Helm charts will apply Dapr components before deploying services
10. **Multiple Environments**: Same component configurations work for Minikube, DOKS, GKE, and AKS

## Dependencies *(mandatory)*

### Internal Dependencies

- **Kubernetes Cluster**: Components require Kubernetes cluster (Minikube or cloud)
- **Dapr Control Plane**: Components require Dapr installed on Kubernetes
- **Kubernetes Secrets**: Components require secrets to be created before deployment
- **Namespace**: Components require "todo" namespace to exist

### External Dependencies

- **Redpanda Cloud**: pubsub.kafka component requires Redpanda Cloud Serverless cluster
- **Neon PostgreSQL**: state.postgresql component requires Neon database
- **Kubernetes API**: secretstores.kubernetes component requires Kubernetes API access
- **Dapr Runtime**: All components require Dapr sidecar running in pods

## Non-Functional Requirements *(optional)*

### Performance

- Event publishing via Dapr: < 100ms latency (p95)
- Event consumption via Dapr: < 500ms end-to-end latency
- State operations via Dapr: < 50ms latency (p95)
- Secret retrieval via Dapr: < 10ms latency (cached)
- Component loading time: < 5 seconds on Dapr startup

### Reliability

- Component configuration must be idempotent (safe to reapply)
- Component failures must not crash Dapr control plane
- Invalid component configuration must fail fast with clear error
- Component updates must not require service restart
- At-least-once delivery for Kafka events

### Security

- All credentials stored in Kubernetes secrets (never in component YAML)
- All secrets accessed via secretKeyRef (no plaintext values)
- Kafka communication uses SASL_SSL encryption
- Database connections use TLS encryption
- Service-to-service communication uses Dapr mTLS

### Portability

- Components work on Minikube without modification
- Components work on DOKS without modification
- Components work on GKE without modification
- Components work on AKS without modification
- Only environment-specific values: broker URLs, connection strings (stored in secrets)

## Component YAML Examples

### pubsub.kafka Component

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
    value: "your-cluster.cloud.redpanda.com:9092"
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
  - name: consumerGroup
    value: "backend-service"
```

### state.postgresql Component

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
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

### bindings.cron Component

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
    value: "*/5 * * * *"
  - name: direction
    value: "input"
```

### secretstores.kubernetes Component

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kubernetes-secrets
  namespace: todo
spec:
  type: secretstores.kubernetes
  version: v1
  metadata: []
```

## Usage Examples

### Publishing Event via Dapr

```python
import httpx

# Publish event to Kafka via Dapr (no kafka-python needed!)
await httpx.post(
    "http://localhost:3500/v1.0/publish/kafka-pubsub/task-events",
    json={"event_type": "created", "task_id": 1, "user_id": "user123"}
)
```

### Consuming Events via Dapr Subscription

```python
from fastapi import FastAPI

app = FastAPI()

# Define subscription endpoint
@app.get("/dapr/subscribe")
def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/task-events"
    }]

# Handle incoming events
@app.post("/task-events")
async def handle_task_event(event: dict):
    # Process event
    return {"status": "SUCCESS"}
```

### Accessing Secrets via Dapr

```python
import httpx

# Get secret via Dapr (no Kubernetes API calls needed!)
response = await httpx.get(
    "http://localhost:3500/v1.0/secrets/kubernetes-secrets/DATABASE_URL"
)
database_url = response.json()["DATABASE_URL"]
```

### Saving State via Dapr

```python
import httpx

# Save state via Dapr
await httpx.post(
    "http://localhost:3500/v1.0/state/statestore",
    json=[{
        "key": "conversation-123",
        "value": {"messages": [...]}
    }]
)
```

## Deployment Instructions

### Prerequisites

1. Kubernetes cluster running (Minikube or cloud)
2. Dapr control plane installed: `dapr init -k`
3. Namespace created: `kubectl create namespace todo`
4. Secrets created in "todo" namespace

### Deploy Components

```bash
# Apply all Dapr components
kubectl apply -f k8s/dapr-components/

# Verify components are loaded
kubectl get components -n todo

# Check Dapr control plane logs
kubectl logs -n dapr-system -l app=dapr-operator
```

### Verify Components

```bash
# Check component status
kubectl describe component kafka-pubsub -n todo

# Test event publishing (from pod with Dapr sidecar)
kubectl exec -n todo deployment/backend -- \
  curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{"event_type":"test","task_id":1}'
```
