# Implementation Plan: Dapr Components

**Feature**: Dapr Components for Phase V Event-Driven Architecture
**Spec**: [specs/005-dapr-components/spec.md](./spec.md)
**Branch**: `005-dapr-components`
**Created**: 2026-02-06

## Technical Context

### What We're Building
Dapr component YAML definitions for Phase V event-driven architecture, enabling:
- Kafka/Redpanda pub/sub for event streaming
- PostgreSQL state store for conversation persistence
- Cron bindings for scheduled reminder checks
- Kubernetes secrets for credential management

### Technology Stack
- **Dapr**: v1.16.8+ distributed runtime
- **Kafka/Redpanda**: Event streaming platform
- **PostgreSQL**: Neon Serverless for state storage
- **Kubernetes**: Container orchestration platform
- **YAML**: Component definition format

### Key Technical Decisions

**Decision 1: Redpanda Cloud vs Self-Hosted**
- **Choice**: Redpanda Cloud Serverless (recommended) with self-hosted fallback
- **Rationale**: Serverless tier provides managed Kafka with zero ops overhead
- **Alternatives**: Self-hosted Redpanda, Confluent Cloud, AWS MSK
- **Tradeoffs**: Cloud dependency vs operational complexity

**Decision 2: State Store Backend**
- **Choice**: PostgreSQL (Neon) for state management
- **Rationale**: Reuse existing database, ACID guarantees, familiar tooling
- **Alternatives**: Dapr state store (Redis, Cosmos DB), separate state database
- **Tradeoffs**: Database load vs separate infrastructure

**Decision 3: Secret Management**
- **Choice**: Kubernetes native secrets with secretKeyRef
- **Rationale**: Built-in Kubernetes feature, no additional dependencies
- **Alternatives**: External Secrets Operator, HashiCorp Vault, cloud provider secrets
- **Tradeoffs**: Security features vs complexity

**Decision 4: Component Namespace**
- **Choice**: Deploy all components to `todo` namespace
- **Rationale**: Isolate Phase V resources, align with application namespace
- **Alternatives**: `dapr-system` namespace, separate namespace per component
- **Tradeoffs**: Isolation vs management overhead

### Dependencies
- **External**: Kubernetes cluster, Dapr control plane installed
- **Internal**: Kubernetes secrets created before component deployment
- **Blocking**: Redpanda/Kafka cluster accessible, Neon PostgreSQL connection string

### Unknowns & Research Needed
- ✅ Redpanda Cloud authentication method (SASL_SSL confirmed)
- ✅ Dapr state store schema requirements (auto-created by Dapr)
- ✅ Cron binding schedule format (standard cron expression)
- ✅ Secret rotation strategy (manual rotation via kubectl)

## Constitution Check

### Principle Compliance

**I. Spec-Driven Development**: ✅ PASS
- Comprehensive specification exists at specs/005-dapr-components/spec.md
- All 5 user stories defined with acceptance criteria
- 20 functional requirements documented

**II. Prompt History Records**: ✅ PASS
- PHR created: history/prompts/dapr-components/1-create-dapr-components-specification.spec.prompt.md

**III. Architecture Decision Records**: ⚠️ PENDING
- Significant decisions identified (Redpanda Cloud, state store backend, secret management)
- Recommendation: Create ADR for "Dapr Component Architecture for Phase V"

**IV. Technology Stack Compliance**: ✅ PASS
- Dapr v1.16.8+ as mandated by Phase V constitution
- Redpanda/Kafka for event streaming
- PostgreSQL (Neon) for state management
- Kubernetes secrets for credential management

**V. Test-First Development**: ✅ APPLICABLE
- Component validation tests required
- Integration tests for pub/sub, state, bindings, secrets
- End-to-end tests for event flow

**VI. Clean Code and Simplicity**: ✅ PASS
- YAML configuration over code
- Minimal, declarative component definitions
- Clear naming conventions

**VII. Human as Tool Strategy**: ✅ PASS
- No ambiguous requirements remain
- All technical decisions documented with rationale

**VIII. Monorepo Organization**: ✅ PASS
- Components in infra/dapr-components/ directory (or k8s/dapr-components/)
- Follows Phase V infrastructure organization

### Phase V Specific Compliance

**Event-Driven Architecture Standards**: ✅ PASS
- pubsub.kafka component enables event publishing via Dapr HTTP API
- Non-blocking event publishing supported
- Event schema standardization enforced at application level

**Dapr Integration Standards**: ✅ PASS
- Component specifications in YAML format
- secretKeyRef for sensitive data
- Namespace: `todo` for all components
- Version: v1 for all components

**Cloud Kubernetes Standards**: ✅ PASS
- Components deployable to DOKS/GKE/AKS
- Kubernetes secrets for credential management
- RBAC considerations documented

### Gate Evaluation

**Gate 1: Specification Completeness**: ✅ PASS
- All mandatory sections complete
- User stories with acceptance scenarios
- Functional requirements testable

**Gate 2: Constitutional Compliance**: ✅ PASS
- All principles satisfied
- Phase V standards met
- ADR recommendation noted

**Gate 3: Technical Feasibility**: ✅ PASS
- All components supported by Dapr v1.16.8+
- Redpanda Cloud Serverless available
- Neon PostgreSQL compatible with Dapr state store

**Gate 4: Dependency Clarity**: ✅ PASS
- External dependencies identified
- Blocking dependencies documented
- Setup order defined

## Phase 0: Research & Decisions

### Research Completed

**R1: Redpanda Cloud Serverless Setup**
- **Finding**: Redpanda Cloud provides Serverless tier with SASL_SSL authentication
- **Configuration**: Requires bootstrap servers, SASL username/password
- **Connection**: Standard Kafka protocol, compatible with Dapr pubsub.kafka
- **Credentials**: Stored in Kubernetes secret, referenced via secretKeyRef

**R2: Dapr State Store with PostgreSQL**
- **Finding**: Dapr state.postgresql component auto-creates state table
- **Schema**: `state` table with key, value, etag, metadata columns
- **Connection**: Standard PostgreSQL connection string
- **Compatibility**: Works with Neon Serverless PostgreSQL

**R3: Dapr Cron Bindings**
- **Finding**: bindings.cron component supports standard cron expressions
- **Schedule**: `*/5 * * * *` for every 5 minutes
- **Direction**: `input` for triggering application endpoint
- **Endpoint**: Application defines `/dapr/subscribe` for binding configuration

**R4: Kubernetes Secret Management**
- **Finding**: Dapr components support secretKeyRef for Kubernetes secrets
- **Format**: `secretKeyRef: {name: secret-name, key: key-name}`
- **Rotation**: Manual rotation via `kubectl create secret` with `--dry-run=client -o yaml | kubectl apply`
- **Best Practice**: Use separate secrets per component for isolation

### Decisions Finalized

**D1: Component File Organization**
- **Decision**: Create separate YAML file per component
- **Location**: `k8s/dapr-components/` directory
- **Naming**: `{component-type}-{name}.yaml` (e.g., `pubsub-kafka.yaml`)
- **Rationale**: Clear separation, easier to manage and version

**D2: Kafka Topic Creation**
- **Decision**: Create topics manually before component deployment
- **Topics**: task-events, task-reminders, task-updates
- **Configuration**: 3 partitions, replication factor 3 (cloud default)
- **Rationale**: Explicit control over topic configuration

**D3: Secret Naming Convention**
- **Decision**: Use descriptive secret names with component prefix
- **Examples**: `kafka-credentials`, `neon-credentials`
- **Keys**: Descriptive keys (username, password, connectionString)
- **Rationale**: Clear intent, easy to audit

**D4: Component Testing Strategy**
- **Decision**: Test each component independently before integration
- **Approach**: Deploy component, verify with Dapr CLI, test with sample app
- **Tools**: `dapr components`, `dapr publish`, `dapr invoke`
- **Rationale**: Isolate component issues from application issues

## Phase 1: Design & Contracts

### Data Model

**Component Definitions** (YAML Schema):

```yaml
# pubsub-kafka.yaml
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
    value: "<redpanda-bootstrap-servers>"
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
  - name: saslMechanism
    value: "SCRAM-SHA-256"
  - name: securityProtocol
    value: "SASL_SSL"
```

```yaml
# state-postgresql.yaml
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
  - name: tableName
    value: "dapr_state"
  - name: metadataTableName
    value: "dapr_metadata"
```

```yaml
# cron-reminder.yaml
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

```yaml
# secret-store.yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kubernetes-secrets
  namespace: todo
spec:
  type: secretstores.kubernetes
  version: v1
  metadata:
  - name: vaultName
    value: "todo"
```

### Kubernetes Secrets Schema

```yaml
# kafka-credentials secret
apiVersion: v1
kind: Secret
metadata:
  name: kafka-credentials
  namespace: todo
type: Opaque
stringData:
  username: "<redpanda-username>"
  password: "<redpanda-password>"
  brokers: "<redpanda-bootstrap-servers>"
```

```yaml
# neon-credentials secret
apiVersion: v1
kind: Secret
metadata:
  name: neon-credentials
  namespace: todo
type: Opaque
stringData:
  connectionString: "postgresql://user:password@host:5432/database?sslmode=require"
```

### Component Contracts

**pubsub.kafka Contract**:
- **Input**: Application publishes events via Dapr HTTP API
- **Output**: Events delivered to Kafka topics
- **Endpoint**: `POST http://localhost:3500/v1.0/publish/kafka-pubsub/{topic}`
- **Payload**: JSON event data
- **Response**: 204 No Content on success

**state.postgresql Contract**:
- **Input**: Application saves/retrieves state via Dapr HTTP API
- **Output**: State persisted in PostgreSQL
- **Endpoints**:
  - Save: `POST http://localhost:3500/v1.0/state/task-state-store`
  - Get: `GET http://localhost:3500/v1.0/state/task-state-store/{key}`
  - Delete: `DELETE http://localhost:3500/v1.0/state/task-state-store/{key}`
- **Payload**: JSON state data with key-value pairs

**bindings.cron Contract**:
- **Input**: Cron schedule triggers at specified intervals
- **Output**: HTTP POST to application endpoint
- **Endpoint**: Application defines in `/dapr/subscribe` response
- **Payload**: Empty JSON object `{}`
- **Response**: 200 OK to acknowledge

**secretstores.kubernetes Contract**:
- **Input**: Application requests secret via Dapr HTTP API
- **Output**: Secret value from Kubernetes
- **Endpoint**: `GET http://localhost:3500/v1.0/secrets/kubernetes-secrets/{secret-name}/{key}`
- **Response**: JSON with secret value

### Validation Rules

**Component YAML Validation**:
- apiVersion must be `dapr.io/v1alpha1`
- kind must be `Component`
- metadata.name must be unique within namespace
- metadata.namespace must be `todo`
- spec.type must be valid Dapr component type
- spec.version must be `v1`
- All secretKeyRef must reference existing secrets

**Secret Validation**:
- Secret must exist before component deployment
- Secret must be in same namespace as component
- Secret keys must match secretKeyRef references
- Connection strings must be valid format

**Integration Validation**:
- Kafka brokers must be reachable from cluster
- PostgreSQL connection must be successful
- Cron schedule must be valid cron expression
- Kubernetes RBAC must allow secret access

## Phase 2: Implementation Tasks

### Task Breakdown

**Setup Tasks**:
1. Create `k8s/dapr-components/` directory
2. Create `k8s/secrets/` directory for secret templates
3. Document Redpanda Cloud setup in README
4. Document Neon PostgreSQL connection string format

**Component Creation Tasks**:
5. Create `pubsub-kafka.yaml` component definition
6. Create `state-postgresql.yaml` component definition
7. Create `cron-reminder.yaml` component definition
8. Create `secret-store.yaml` component definition

**Secret Management Tasks**:
9. Create `kafka-credentials-template.yaml` secret template
10. Create `neon-credentials-template.yaml` secret template
11. Document secret creation process in README
12. Document secret rotation process

**Validation Tasks**:
13. Validate YAML syntax for all components
14. Test pubsub component with sample publish
15. Test state component with sample save/get
16. Test cron binding with sample trigger
17. Test secret store with sample secret retrieval

**Integration Tasks**:
18. Deploy all components to Kubernetes
19. Verify components are loaded by Dapr
20. Test end-to-end event publishing flow
21. Test end-to-end state management flow
22. Test end-to-end cron trigger flow

**Documentation Tasks**:
23. Create deployment guide in README
24. Document troubleshooting steps
25. Create component testing guide
26. Document monitoring and observability

### Dependencies Between Tasks
- Tasks 1-4 (Setup) must complete before component creation
- Tasks 5-8 (Components) can run in parallel
- Tasks 9-12 (Secrets) can run in parallel with components
- Tasks 13-17 (Validation) depend on component creation
- Tasks 18-22 (Integration) depend on validation passing
- Tasks 23-26 (Documentation) can run in parallel with integration

### Estimated Complexity
- **Setup**: Low (directory creation, documentation)
- **Component Creation**: Low (YAML configuration)
- **Secret Management**: Medium (credential handling, security)
- **Validation**: Medium (testing each component)
- **Integration**: High (end-to-end testing, troubleshooting)
- **Documentation**: Medium (comprehensive guides)

## Next Steps

1. **Create ADR**: Document Dapr component architecture decisions
2. **Run `/sp.tasks`**: Generate detailed task list with test cases
3. **Setup Redpanda Cloud**: Create Serverless cluster and topics
4. **Create Kubernetes Secrets**: Add credentials to cluster
5. **Deploy Components**: Apply YAML files to Kubernetes
6. **Validate Components**: Test each component independently
7. **Integration Testing**: Test complete event-driven flow

## Success Criteria

- ✅ All 4 Dapr components created and validated
- ✅ Components deployed to Kubernetes successfully
- ✅ Kafka pub/sub working (publish and subscribe)
- ✅ PostgreSQL state store working (save and retrieve)
- ✅ Cron binding triggering on schedule
- ✅ Secret store providing credentials securely
- ✅ All validation tests passing
- ✅ Documentation complete and accurate
- ✅ Ready for application integration (event publishing in MCP tools)

## Notes

- Components are infrastructure configuration, not application code
- Testing requires Kubernetes cluster with Dapr installed
- Redpanda Cloud Serverless tier is free for development
- Neon PostgreSQL connection string must include `sslmode=require`
- Cron binding requires application to define subscription endpoint
- Secret rotation requires manual kubectl commands (no automation yet)
