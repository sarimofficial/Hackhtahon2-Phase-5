# Tasks: Dapr Components

**Input**: Design documents from `/specs/005-dapr-components/`
**Prerequisites**: plan.md, spec.md, quickstart.md

**Tests**: Tests are optional per specification (not included in this task list)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Dapr components: `k8s/dapr-components/`
- Secret templates: `k8s/secrets/`
- Documentation: `specs/005-dapr-components/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and directory structure

- [ ] T001 Create k8s/dapr-components/ directory for Dapr component YAML files
- [ ] T002 [P] Create k8s/secrets/ directory for Kubernetes secret templates
- [ ] T003 [P] Create README.md in k8s/dapr-components/ documenting component deployment

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Document Redpanda Cloud Serverless setup in k8s/dapr-components/README.md
- [ ] T005 [P] Document Neon PostgreSQL connection string format in k8s/dapr-components/README.md
- [ ] T006 [P] Document Kubernetes secret creation process in k8s/dapr-components/README.md
- [ ] T007 [P] Create namespace verification script to check "todo" namespace exists
- [ ] T008 [P] Document Dapr control plane installation verification (dapr init -k)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Kafka Event Publishing via Dapr (Priority: P1) 🎯 MVP

**Goal**: Enable backend services to publish events to Kafka via Dapr HTTP API without Kafka client libraries

**Independent Test**: Deploy pubsub.kafka component, publish test event via Dapr HTTP API, verify event appears in Kafka topic

### Implementation for User Story 1

- [ ] T009 [P] [US1] Create pubsub-kafka.yaml component definition in k8s/dapr-components/pubsub-kafka.yaml
- [ ] T010 [US1] Add apiVersion: dapr.io/v1alpha1 to pubsub-kafka.yaml
- [ ] T011 [US1] Add kind: Component to pubsub-kafka.yaml
- [ ] T012 [US1] Add metadata.name: kafka-pubsub to pubsub-kafka.yaml
- [ ] T013 [US1] Add metadata.namespace: todo to pubsub-kafka.yaml
- [ ] T014 [US1] Add spec.type: pubsub.kafka to pubsub-kafka.yaml
- [ ] T015 [US1] Add spec.version: v1 to pubsub-kafka.yaml
- [ ] T016 [US1] Add brokers metadata with placeholder value to pubsub-kafka.yaml
- [ ] T017 [US1] Add authType: password metadata to pubsub-kafka.yaml
- [ ] T018 [US1] Add saslUsername with secretKeyRef to kafka-credentials secret in pubsub-kafka.yaml
- [ ] T019 [US1] Add saslPassword with secretKeyRef to kafka-credentials secret in pubsub-kafka.yaml
- [ ] T020 [US1] Add saslMechanism: SCRAM-SHA-256 metadata to pubsub-kafka.yaml
- [ ] T021 [US1] Add securityProtocol: SASL_SSL metadata to pubsub-kafka.yaml
- [ ] T022 [US1] Add consumerGroup metadata with default value to pubsub-kafka.yaml
- [ ] T023 [P] [US1] Create kafka-credentials-template.yaml secret template in k8s/secrets/kafka-credentials-template.yaml
- [ ] T024 [US1] Add username key placeholder to kafka-credentials-template.yaml
- [ ] T025 [US1] Add password key placeholder to kafka-credentials-template.yaml
- [ ] T026 [US1] Add brokers key placeholder to kafka-credentials-template.yaml
- [ ] T027 [US1] Validate pubsub-kafka.yaml YAML syntax with kubectl --dry-run=client
- [ ] T028 [US1] Document Kafka topic creation (task-events, task-reminders, task-updates) in README.md
- [ ] T029 [US1] Document event publishing endpoint format in README.md
- [ ] T030 [US1] Create example curl command for publishing test event in README.md
- [ ] T031 [US1] Deploy pubsub-kafka.yaml to Kubernetes (kubectl apply -f k8s/dapr-components/pubsub-kafka.yaml)
- [ ] T032 [US1] Verify component is loaded by Dapr (kubectl get components -n todo)
- [ ] T033 [US1] Test event publishing via Dapr HTTP API with sample event
- [ ] T034 [US1] Verify event appears in Kafka topic (Redpanda Console or kafka-console-consumer)
- [ ] T035 [US1] Verify Dapr returns 204 No Content on successful publish
- [ ] T036 [US1] Test error handling when Kafka is unavailable
- [ ] T037 [US1] Document troubleshooting steps for pub/sub issues in README.md

**Checkpoint**: At this point, Kafka event publishing should be fully functional via Dapr

---

## Phase 4: User Story 2 - Kafka Event Consumption via Dapr (Priority: P1)

**Goal**: Enable microservices to consume events from Kafka via Dapr subscriptions without Kafka consumer clients

**Independent Test**: Deploy pubsub.kafka component, configure Dapr subscription, publish test event, verify microservice receives event

### Implementation for User Story 2

- [ ] T038 [US2] Document Dapr subscription endpoint format (/dapr/subscribe) in README.md
- [ ] T039 [US2] Create example subscription response JSON in README.md
- [ ] T040 [US2] Document event handler endpoint format in README.md
- [ ] T041 [US2] Create example event handler implementation in README.md
- [ ] T042 [US2] Document consumer group configuration per microservice in README.md
- [ ] T043 [US2] Document event delivery semantics (at-least-once) in README.md
- [ ] T044 [US2] Document retry behavior on event processing failure in README.md
- [ ] T045 [US2] Create example Python FastAPI subscription endpoint in README.md
- [ ] T046 [US2] Create example event handler with success response in README.md
- [ ] T047 [US2] Create example event handler with error response in README.md
- [ ] T048 [US2] Document how Dapr distributes events across service instances in README.md
- [ ] T049 [US2] Test subscription endpoint registration with sample microservice
- [ ] T050 [US2] Test event delivery to microservice endpoint
- [ ] T051 [US2] Test event acknowledgment (200 OK response)
- [ ] T052 [US2] Test event retry on failure (non-200 response)
- [ ] T053 [US2] Test consumer group isolation between microservices
- [ ] T054 [US2] Verify offset commit after successful processing
- [ ] T055 [US2] Document troubleshooting steps for subscription issues in README.md

**Checkpoint**: At this point, Kafka event consumption should be fully functional via Dapr subscriptions

---

## Phase 5: User Story 3 - Secure Secret Access via Dapr (Priority: P1)

**Goal**: Enable services to access secrets securely via Dapr secrets API without direct Kubernetes API calls

**Independent Test**: Deploy secretstores.kubernetes component, store secret in Kubernetes, retrieve via Dapr secrets API

### Implementation for User Story 3

- [ ] T056 [P] [US3] Create secret-store.yaml component definition in k8s/dapr-components/secret-store.yaml
- [ ] T057 [US3] Add apiVersion: dapr.io/v1alpha1 to secret-store.yaml
- [ ] T058 [US3] Add kind: Component to secret-store.yaml
- [ ] T059 [US3] Add metadata.name: kubernetes-secrets to secret-store.yaml
- [ ] T060 [US3] Add metadata.namespace: todo to secret-store.yaml
- [ ] T061 [US3] Add spec.type: secretstores.kubernetes to secret-store.yaml
- [ ] T062 [US3] Add spec.version: v1 to secret-store.yaml
- [ ] T063 [US3] Add vaultName: todo metadata to secret-store.yaml
- [ ] T064 [P] [US3] Create neon-credentials-template.yaml secret template in k8s/secrets/neon-credentials-template.yaml
- [ ] T065 [US3] Add connectionString key placeholder to neon-credentials-template.yaml
- [ ] T066 [US3] Validate secret-store.yaml YAML syntax with kubectl --dry-run=client
- [ ] T067 [US3] Document secret retrieval endpoint format in README.md
- [ ] T068 [US3] Create example curl command for retrieving secret in README.md
- [ ] T069 [US3] Document secret naming conventions in README.md
- [ ] T070 [US3] Document secret rotation process in README.md
- [ ] T071 [US3] Deploy secret-store.yaml to Kubernetes (kubectl apply -f k8s/dapr-components/secret-store.yaml)
- [ ] T072 [US3] Verify component is loaded by Dapr (kubectl get components -n todo)
- [ ] T073 [US3] Create test secret in Kubernetes (kubectl create secret generic test-secret)
- [ ] T074 [US3] Test secret retrieval via Dapr HTTP API
- [ ] T075 [US3] Verify Dapr returns secret value in JSON format
- [ ] T076 [US3] Test error handling for non-existent secret (404 response)
- [ ] T077 [US3] Verify RBAC permissions for secret access
- [ ] T078 [US3] Document troubleshooting steps for secret access issues in README.md

**Checkpoint**: At this point, secure secret access should be fully functional via Dapr

---

## Phase 6: User Story 4 - Scheduled Reminder Checks via Dapr Cron (Priority: P2)

**Goal**: Enable automatic reminder checks every 5 minutes via Dapr cron binding without external schedulers

**Independent Test**: Deploy bindings.cron component, configure backend endpoint, verify endpoint is called every 5 minutes

### Implementation for User Story 4

- [ ] T079 [P] [US4] Create cron-reminder.yaml component definition in k8s/dapr-components/cron-reminder.yaml
- [ ] T080 [US4] Add apiVersion: dapr.io/v1alpha1 to cron-reminder.yaml
- [ ] T081 [US4] Add kind: Component to cron-reminder.yaml
- [ ] T082 [US4] Add metadata.name: reminder-cron to cron-reminder.yaml
- [ ] T083 [US4] Add metadata.namespace: todo to cron-reminder.yaml
- [ ] T084 [US4] Add spec.type: bindings.cron to cron-reminder.yaml
- [ ] T085 [US4] Add spec.version: v1 to cron-reminder.yaml
- [ ] T086 [US4] Add schedule: "*/5 * * * *" metadata to cron-reminder.yaml
- [ ] T087 [US4] Add direction: input metadata to cron-reminder.yaml
- [ ] T088 [US4] Validate cron-reminder.yaml YAML syntax with kubectl --dry-run=client
- [ ] T089 [US4] Document cron schedule format in README.md
- [ ] T090 [US4] Document binding subscription endpoint format in README.md
- [ ] T091 [US4] Create example binding subscription response in README.md
- [ ] T092 [US4] Create example cron handler endpoint in README.md
- [ ] T093 [US4] Document cron trigger behavior (single replica only) in README.md
- [ ] T094 [US4] Deploy cron-reminder.yaml to Kubernetes (kubectl apply -f k8s/dapr-components/cron-reminder.yaml)
- [ ] T095 [US4] Verify component is loaded by Dapr (kubectl get components -n todo)
- [ ] T096 [US4] Create test application with cron binding subscription
- [ ] T097 [US4] Test cron trigger calls application endpoint
- [ ] T098 [US4] Verify cron triggers every 5 minutes
- [ ] T099 [US4] Test error handling when endpoint is unavailable
- [ ] T100 [US4] Verify only one replica receives cron trigger
- [ ] T101 [US4] Document troubleshooting steps for cron binding issues in README.md

**Checkpoint**: At this point, scheduled reminder checks should be fully functional via Dapr cron binding

---

## Phase 7: User Story 5 - Conversation State Management via Dapr (Priority: P2)

**Goal**: Enable services to store and retrieve conversation state via Dapr state API without direct database queries

**Independent Test**: Deploy state.postgresql component, save state via Dapr API, retrieve successfully

### Implementation for User Story 5

- [ ] T102 [P] [US5] Create state-postgresql.yaml component definition in k8s/dapr-components/state-postgresql.yaml
- [ ] T103 [US5] Add apiVersion: dapr.io/v1alpha1 to state-postgresql.yaml
- [ ] T104 [US5] Add kind: Component to state-postgresql.yaml
- [ ] T105 [US5] Add metadata.name: task-state-store to state-postgresql.yaml
- [ ] T106 [US5] Add metadata.namespace: todo to state-postgresql.yaml
- [ ] T107 [US5] Add spec.type: state.postgresql to state-postgresql.yaml
- [ ] T108 [US5] Add spec.version: v1 to state-postgresql.yaml
- [ ] T109 [US5] Add connectionString with secretKeyRef to neon-credentials secret in state-postgresql.yaml
- [ ] T110 [US5] Add tableName: dapr_state metadata to state-postgresql.yaml
- [ ] T111 [US5] Add metadataTableName: dapr_metadata metadata to state-postgresql.yaml
- [ ] T112 [US5] Add timeout: 20 metadata to state-postgresql.yaml
- [ ] T113 [US5] Validate state-postgresql.yaml YAML syntax with kubectl --dry-run=client
- [ ] T114 [US5] Document state save endpoint format in README.md
- [ ] T115 [US5] Document state get endpoint format in README.md
- [ ] T116 [US5] Document state delete endpoint format in README.md
- [ ] T117 [US5] Create example curl command for saving state in README.md
- [ ] T118 [US5] Create example curl command for retrieving state in README.md
- [ ] T119 [US5] Document ETag-based optimistic concurrency in README.md
- [ ] T120 [US5] Document state table schema (auto-created by Dapr) in README.md
- [ ] T121 [US5] Deploy state-postgresql.yaml to Kubernetes (kubectl apply -f k8s/dapr-components/state-postgresql.yaml)
- [ ] T122 [US5] Verify component is loaded by Dapr (kubectl get components -n todo)
- [ ] T123 [US5] Verify Dapr creates state table in PostgreSQL
- [ ] T124 [US5] Test state save via Dapr HTTP API
- [ ] T125 [US5] Test state retrieval via Dapr HTTP API
- [ ] T126 [US5] Test state delete via Dapr HTTP API
- [ ] T127 [US5] Test optimistic concurrency with ETags
- [ ] T128 [US5] Test concurrent state updates from multiple services
- [ ] T129 [US5] Verify state persists across service restarts
- [ ] T130 [US5] Document troubleshooting steps for state store issues in README.md

**Checkpoint**: At this point, conversation state management should be fully functional via Dapr state API

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final documentation

- [ ] T131 [P] Create comprehensive deployment guide in k8s/dapr-components/README.md
- [ ] T132 [P] Document prerequisites (Kubernetes, Dapr, namespace, secrets) in README.md
- [ ] T133 [P] Create step-by-step deployment instructions in README.md
- [ ] T134 [P] Document component verification commands in README.md
- [ ] T135 [P] Create troubleshooting section for common issues in README.md
- [ ] T136 [P] Document component testing procedures in README.md
- [ ] T137 [P] Create monitoring and observability guide in README.md
- [ ] T138 [P] Document best practices for component management in README.md
- [ ] T139 [P] Document security best practices (secretKeyRef, RBAC) in README.md
- [ ] T140 [P] Document performance considerations in README.md
- [ ] T141 [P] Document reliability patterns (retry, circuit breaker) in README.md
- [ ] T142 [P] Create component configuration reference in README.md
- [ ] T143 [P] Document Redpanda Cloud setup steps in README.md
- [ ] T144 [P] Document Neon PostgreSQL setup steps in README.md
- [ ] T145 [P] Create secret rotation guide in README.md
- [ ] T146 [P] Document component update procedures in README.md
- [ ] T147 [P] Create component rollback procedures in README.md
- [ ] T148 Test all components together in integrated environment
- [ ] T149 Test end-to-end event flow (publish → consume)
- [ ] T150 Test end-to-end state flow (save → retrieve → delete)
- [ ] T151 Test end-to-end secret flow (create → retrieve)
- [ ] T152 Test end-to-end cron flow (trigger → handle)
- [ ] T153 Verify all components work on Minikube
- [ ] T154 Verify all components work on cloud Kubernetes (DOKS/GKE/AKS)
- [ ] T155 Test component failure scenarios (Kafka down, database down)
- [ ] T156 Test secret rotation without service restart
- [ ] T157 Test component updates without service restart
- [ ] T158 Verify component configurations are idempotent (safe to reapply)
- [ ] T159 Run quickstart.md validation (follow guide step-by-step)
- [ ] T160 Create component architecture diagram in README.md
- [ ] T161 Document integration with application services in README.md
- [ ] T162 Create example application using all components in README.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 (Kafka Publishing) can start after Foundational - No dependencies on other stories
  - US2 (Kafka Consumption) depends on US1 (pubsub.kafka component must exist)
  - US3 (Secret Access) can start after Foundational - No dependencies on other stories
  - US4 (Cron Binding) can start after Foundational - No dependencies on other stories
  - US5 (State Management) can start after Foundational - No dependencies on other stories
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Depends on User Story 1 completion (pubsub.kafka component must be deployed)
- **User Story 3 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 5 (P2)**: Can start after Foundational (Phase 2) - No dependencies on other stories

### Within Each User Story

- Component YAML creation before validation
- Validation before deployment
- Deployment before testing
- Testing before documentation
- Secret templates can be created in parallel with component YAML

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes:
  - US1, US3, US4, US5 can all start in parallel
  - US2 must wait for US1 to complete
- Component YAML files can be created in parallel (US1, US3, US4, US5)
- Secret templates can be created in parallel
- Documentation tasks marked [P] can run in parallel
- Polish tasks marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch component and secret template creation together:
Task: "Create pubsub-kafka.yaml component definition in k8s/dapr-components/pubsub-kafka.yaml"
Task: "Create kafka-credentials-template.yaml secret template in k8s/secrets/kafka-credentials-template.yaml"

# After component is created, add all metadata fields in sequence:
Task: "Add apiVersion: dapr.io/v1alpha1 to pubsub-kafka.yaml"
Task: "Add kind: Component to pubsub-kafka.yaml"
# ... (sequential metadata additions)
```

---

## Implementation Strategy

### MVP First (User Stories 1-3)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Kafka Publishing)
4. Complete Phase 4: User Story 2 (Kafka Consumption)
5. Complete Phase 5: User Story 3 (Secret Access)
6. **STOP and VALIDATE**: Test event publishing and consumption flow
7. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Kafka publishing works (MVP!)
3. Add User Story 2 → Test independently → Kafka consumption works
4. Add User Story 3 → Test independently → Secret access works
5. Add User Story 4 → Test independently → Cron binding works
6. Add User Story 5 → Test independently → State management works
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Kafka Publishing)
   - Developer B: User Story 3 (Secret Access)
   - Developer C: User Story 4 (Cron Binding)
   - Developer D: User Story 5 (State Management)
3. After US1 completes:
   - Developer A: User Story 2 (Kafka Consumption)
4. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- All components use namespace "todo"
- All credentials use secretKeyRef (no hardcoded values)
- Components are infrastructure configuration, not application code
- Testing requires Kubernetes cluster with Dapr installed
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Tests are optional per specification (not included in this task list)
