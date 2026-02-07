# Tasks: Event-Driven Architecture

**Input**: Design documents from `/specs/006-event-driven-architecture/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), quickstart.md

**Tests**: Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend events**: `backend/src/events/`
- **MCP tools**: `backend/src/mcp_tools/`
- **Microservices**: `services/*/src/`
- **Tests**: `backend/tests/`, `services/*/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and event infrastructure setup

- [ ] T001 Create events directory structure: backend/src/events/
- [ ] T002 Add httpx==0.27.0 to backend/requirements.txt for async HTTP calls
- [ ] T003 [P] Create backend/src/events/__init__.py module file
- [ ] T004 [P] Create backend/src/events/publisher.py for event publishing logic
- [ ] T005 [P] Create backend/src/events/schema.py for event schema definitions

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core event publishing infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T006 Define TaskEvent Pydantic model in backend/src/events/schema.py with all required fields
- [ ] T007 Add event_type validator to TaskEvent model (created, updated, completed, deleted, reminder)
- [ ] T008 Add task_id validator to TaskEvent model (must be positive integer)
- [ ] T009 Add correlation_id validator to TaskEvent model (UUID v4 format check)
- [ ] T010 Add timestamp field to TaskEvent model (ISO 8601 UTC format)
- [ ] T011 Implement publish_task_event function in backend/src/events/publisher.py
- [ ] T012 Add correlation ID generation (UUID v4) in publish_task_event function
- [ ] T013 Add event schema validation before publishing in publish_task_event
- [ ] T014 Add Dapr HTTP API call in publish_task_event (POST /v1.0/publish/kafka-pubsub/task-events)
- [ ] T015 Add 5-second timeout to httpx client in publish_task_event
- [ ] T016 Add non-blocking error handling in publish_task_event (try-except, log errors, return False)
- [ ] T017 Add structured logging for successful event publishing with correlation_id
- [ ] T018 Add structured logging for failed event publishing with error details
- [ ] T019 Write unit tests for TaskEvent schema validation in backend/tests/test_event_schema.py
- [ ] T020 Write unit tests for publish_task_event function in backend/tests/test_event_publisher.py
- [ ] T021 Write integration test for Dapr event publishing in backend/tests/integration/test_dapr_publishing.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Automatic Event Publishing on Task Creation (Priority: P1) 🎯 MVP

**Goal**: Publish events to Kafka after all task CRUD operations via MCP tools

**Independent Test**: Create task via add_task, verify "created" event appears in task-events topic within 100ms

### Implementation for User Story 1

- [ ] T022 [US1] Import publish_task_event in backend/src/mcp_tools/add_task.py
- [ ] T023 [US1] Add event publishing call after database commit in add_task tool
- [ ] T024 [US1] Pass event_type="created" to publish_task_event in add_task
- [ ] T025 [US1] Pass task.id, user_id, and task.dict() to publish_task_event in add_task
- [ ] T026 [US1] Verify add_task does not raise exceptions on publishing failures
- [ ] T027 [P] [US1] Import publish_task_event in backend/src/mcp_tools/update_task.py
- [ ] T028 [P] [US1] Add event publishing call after database commit in update_task tool
- [ ] T029 [P] [US1] Pass event_type="updated" to publish_task_event in update_task
- [ ] T030 [P] [US1] Import publish_task_event in backend/src/mcp_tools/complete_task.py
- [ ] T031 [P] [US1] Add event publishing call after database commit in complete_task tool
- [ ] T032 [P] [US1] Pass event_type="completed" to publish_task_event in complete_task
- [ ] T033 [P] [US1] Import publish_task_event in backend/src/mcp_tools/delete_task.py
- [ ] T034 [P] [US1] Add event publishing call after database commit in delete_task tool
- [ ] T035 [P] [US1] Pass event_type="deleted" to publish_task_event in delete_task
- [ ] T036 [US1] Write integration test for add_task event publishing in backend/tests/integration/test_add_task_events.py
- [ ] T037 [US1] Write integration test for update_task event publishing in backend/tests/integration/test_update_task_events.py
- [ ] T038 [US1] Write integration test for complete_task event publishing in backend/tests/integration/test_complete_task_events.py
- [ ] T039 [US1] Write integration test for delete_task event publishing in backend/tests/integration/test_delete_task_events.py
- [ ] T040 [US1] Test event publishing latency is under 100ms (p95) in backend/tests/performance/test_event_latency.py
- [ ] T041 [US1] Verify all events include correlation_id, timestamp, and version fields
- [ ] T042 [US1] Verify events are published AFTER database commit (not before)
- [ ] T043 [US1] Test that database transactions are not rolled back on publishing failures

**Checkpoint**: At this point, User Story 1 should be fully functional - all MCP tools publish events to Kafka

---

## Phase 4: User Story 2 - Event Consumption for Notifications (Priority: P1)

**Goal**: Notification service receives and processes task events from Kafka

**Independent Test**: Publish test event to task-events topic, verify notification service receives and processes it

### Implementation for User Story 2

- [ ] T044 [US2] Create subscription endpoint in services/notification-service/src/main.py at GET /dapr/subscribe
- [ ] T045 [US2] Return subscription config for kafka-pubsub, task-events topic, route /task-events
- [ ] T046 [US2] Create event handler endpoint in services/notification-service/src/main.py at POST /task-events
- [ ] T047 [US2] Extract correlation_id, task_id, event_type from event in handler
- [ ] T048 [US2] Create idempotency key format: f"{correlation_id}:{task_id}"
- [ ] T049 [US2] Implement in-memory idempotency cache (set) in services/notification-service/src/main.py
- [ ] T050 [US2] Check if idempotency_key exists in cache before processing
- [ ] T051 [US2] Return {"status": "SUCCESS"} if duplicate event detected
- [ ] T052 [US2] Implement process_event function for event_type routing
- [ ] T053 [US2] Implement handle_created_event function to send creation notification
- [ ] T054 [US2] Implement handle_completed_event function to send completion notification
- [ ] T055 [US2] Add idempotency_key to cache after successful processing
- [ ] T056 [US2] Add structured logging for received events with correlation_id
- [ ] T057 [US2] Add structured logging for duplicate events skipped
- [ ] T058 [US2] Add structured logging for successfully processed events
- [ ] T059 [US2] Add error handling with HTTPException for processing failures
- [ ] T060 [US2] Write unit tests for subscription endpoint in services/notification-service/tests/test_subscription.py
- [ ] T061 [US2] Write unit tests for idempotency checking in services/notification-service/tests/test_idempotency.py
- [ ] T062 [US2] Write unit tests for event handler in services/notification-service/tests/test_event_handler.py
- [ ] T063 [US2] Write integration test for end-to-end event flow in services/notification-service/tests/integration/test_event_flow.py
- [ ] T064 [US2] Test duplicate event handling (publish same event twice)
- [ ] T065 [US2] Test retry logic (simulate failure, verify 3 retries)
- [ ] T066 [US2] Verify notification service acknowledges events with 200 OK

**Checkpoint**: At this point, User Story 2 should be fully functional - notification service consumes and processes events

---

## Phase 5: User Story 3 - Recurring Task Creation on Completion (Priority: P1)

**Goal**: Recurring service receives "completed" events and creates next task instance for recurring tasks

**Independent Test**: Complete recurring task, verify next instance is created automatically

### Implementation for User Story 3

- [ ] T067 [US3] Create subscription endpoint in services/recurring-service/src/main.py at GET /dapr/subscribe
- [ ] T068 [US3] Return subscription config for kafka-pubsub, task-events topic, route /task-events
- [ ] T069 [US3] Create event handler endpoint in services/recurring-service/src/main.py at POST /task-events
- [ ] T070 [US3] Extract correlation_id, task_id, event_type, task_data from event
- [ ] T071 [US3] Create idempotency key format: f"{correlation_id}:{task_id}"
- [ ] T072 [US3] Implement in-memory idempotency cache in services/recurring-service/src/main.py
- [ ] T073 [US3] Check if idempotency_key exists in cache before processing
- [ ] T074 [US3] Filter events: only process event_type="completed"
- [ ] T075 [US3] Check if task_data contains rrule field (is recurring)
- [ ] T076 [US3] Return early if task is not recurring (no action needed)
- [ ] T077 [US3] Parse rrule from task_data using python-dateutil
- [ ] T078 [US3] Calculate next occurrence using rrule.after(datetime.utcnow())
- [ ] T079 [US3] Create new task with same title, description, rrule as original
- [ ] T080 [US3] Set due_at to next occurrence datetime
- [ ] T081 [US3] Save new task to database via async session
- [ ] T082 [US3] Add idempotency_key to cache after successful processing
- [ ] T083 [US3] Add structured logging for recurring task creation with correlation_id
- [ ] T084 [US3] Add error handling with retry logic for database failures
- [ ] T085 [US3] Write unit tests for rrule parsing in services/recurring-service/tests/test_rrule_parsing.py
- [ ] T086 [US3] Write unit tests for next occurrence calculation in services/recurring-service/tests/test_next_occurrence.py
- [ ] T087 [US3] Write unit tests for recurring task creation in services/recurring-service/tests/test_recurring_creation.py
- [ ] T088 [US3] Write integration test for end-to-end recurring flow in services/recurring-service/tests/integration/test_recurring_flow.py
- [ ] T089 [US3] Test non-recurring task handling (verify no action taken)
- [ ] T090 [US3] Test recurring task with COUNT limit (verify stops after count)
- [ ] T091 [US3] Test recurring task with UNTIL limit (verify stops after date)

**Checkpoint**: At this point, User Story 3 should be fully functional - recurring tasks automatically create next instance

---

## Phase 6: User Story 4 - Scheduled Reminder Event Publishing (Priority: P2)

**Goal**: Cron triggers reminder checks every 5 minutes, publish reminder events for tasks due soon

**Independent Test**: Create task with due date, wait for cron trigger, verify reminder event published

### Implementation for User Story 4

- [ ] T092 [US4] Create Dapr cron binding component in k8s/dapr-components/cron-reminder.yaml
- [ ] T093 [US4] Configure cron schedule: "*/5 * * * *" (every 5 minutes)
- [ ] T094 [US4] Set route to /cron/check-reminders in cron binding
- [ ] T095 [US4] Create cron handler endpoint in backend/src/api/cron.py at POST /cron/check-reminders
- [ ] T096 [US4] Query database for tasks with due_at within next 15 minutes
- [ ] T097 [US4] Filter tasks: only include incomplete tasks
- [ ] T098 [US4] Filter tasks: exclude tasks already reminded (check reminder_sent flag)
- [ ] T099 [US4] For each task due soon, publish reminder event to task-reminders topic
- [ ] T100 [US4] Pass event_type="reminder" to publish_task_event
- [ ] T101 [US4] Update task.reminder_sent = True after publishing reminder
- [ ] T102 [US4] Add structured logging for reminder checks with task count
- [ ] T103 [US4] Add structured logging for each reminder event published
- [ ] T104 [US4] Add error handling for database query failures
- [ ] T105 [US4] Write unit tests for reminder query logic in backend/tests/test_reminder_query.py
- [ ] T106 [US4] Write unit tests for reminder publishing in backend/tests/test_reminder_publishing.py
- [ ] T107 [US4] Write integration test for cron trigger in backend/tests/integration/test_cron_reminders.py
- [ ] T108 [US4] Test that no reminders are published when no tasks due soon
- [ ] T109 [US4] Test that duplicate reminders are not sent (reminder_sent flag)
- [ ] T110 [US4] Update notification service to handle reminder events from task-reminders topic

**Checkpoint**: At this point, User Story 4 should be fully functional - scheduled reminders work via cron

---

## Phase 7: User Story 5 - Audit Logging via Event Consumption (Priority: P2)

**Goal**: Audit service receives all task events and logs them for compliance

**Independent Test**: Perform task operations, verify all events are logged by audit service

### Implementation for User Story 5

- [ ] T111 [US5] Create subscription endpoint in services/audit-service/src/main.py at GET /dapr/subscribe
- [ ] T112 [US5] Return subscription config for kafka-pubsub, task-events topic, route /task-events
- [ ] T113 [US5] Create event handler endpoint in services/audit-service/src/main.py at POST /task-events
- [ ] T114 [US5] Extract all fields from event (event_type, task_id, user_id, task_data, timestamp, correlation_id)
- [ ] T115 [US5] Create AuditLog model in services/audit-service/src/models.py
- [ ] T116 [US5] Add fields: event_type, task_id, user_id, task_data (JSON), timestamp, correlation_id
- [ ] T117 [US5] Save audit log entry to database via async session
- [ ] T118 [US5] Add structured logging for audit log creation with correlation_id
- [ ] T119 [US5] Add error handling with retry logic for database failures
- [ ] T120 [US5] Implement consumer offset management for crash recovery
- [ ] T121 [US5] Write unit tests for AuditLog model in services/audit-service/tests/test_audit_model.py
- [ ] T122 [US5] Write unit tests for audit logging in services/audit-service/tests/test_audit_logging.py
- [ ] T123 [US5] Write integration test for audit service in services/audit-service/tests/integration/test_audit_flow.py
- [ ] T124 [US5] Test that audit service resumes from last offset after restart
- [ ] T125 [US5] Test that all event types are logged (created, updated, completed, deleted)
- [ ] T126 [US5] Test audit log storage failure handling (retry and DLQ)

**Checkpoint**: At this point, User Story 5 should be fully functional - all events are audited

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T127 [P] Document event schema in specs/006-event-driven-architecture/EVENT_SCHEMA.md
- [ ] T128 [P] Document event publishing patterns in specs/006-event-driven-architecture/PUBLISHING.md
- [ ] T129 [P] Document event consumption patterns in specs/006-event-driven-architecture/CONSUMPTION.md
- [ ] T130 [P] Document idempotency strategy in specs/006-event-driven-architecture/IDEMPOTENCY.md
- [ ] T131 [P] Document retry and DLQ handling in specs/006-event-driven-architecture/RETRY_DLQ.md
- [ ] T132 Update quickstart.md with actual deployment steps and verification
- [ ] T133 Add event-driven architecture best practices to project documentation
- [ ] T134 [P] Configure Dapr retry policy: 3 attempts with exponential backoff (1s, 2s, 4s)
- [ ] T135 [P] Create dead letter queue topic: task-events-dlq in Kafka
- [ ] T136 [P] Configure DLQ routing in Dapr pub/sub component
- [ ] T137 [P] Add DLQ monitoring alerts (alert when > 10 messages)
- [ ] T138 [P] Document DLQ processing procedures in runbook
- [ ] T139 [P] Add event publishing metrics (success rate, latency) to backend
- [ ] T140 [P] Add event consumption metrics (lag, throughput) to microservices
- [ ] T141 [P] Add correlation ID to all structured logs for distributed tracing
- [ ] T142 Verify all services have consistent event handling implementation
- [ ] T143 Performance test: verify event publishing latency < 100ms (p95)
- [ ] T144 Performance test: verify end-to-end event delivery < 500ms (p95)
- [ ] T145 Load test: verify system handles 1000 events/second
- [ ] T146 Test event schema versioning (publish v1.0 and v1.1 events)
- [ ] T147 Test consumer group isolation (multiple consumers receive same events)
- [ ] T148 Run quickstart.md validation end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P1 → P1 → P2 → P2)
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1) - Event Publishing**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1) - Notification Consumption**: Depends on User Story 1 (events must be published first)
- **User Story 3 (P1) - Recurring Tasks**: Depends on User Story 1 (events must be published first)
- **User Story 4 (P2) - Scheduled Reminders**: Depends on User Story 1 (event publishing infrastructure)
- **User Story 5 (P2) - Audit Logging**: Depends on User Story 1 (events must be published first)

### Within Each User Story

- Event schema before publisher implementation
- Publisher before MCP tool integration
- Subscription endpoint before event handler
- Idempotency check before event processing
- Implementation before verification
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational unit tests (T019-T021) can run in parallel after implementation
- MCP tool updates (T027-T035) can run in parallel after add_task is complete
- User Stories 2, 3, 4, 5 can start in parallel after User Story 1 completes
- Documentation tasks (T127-T131) can run in parallel
- Metrics and monitoring tasks (T139-T141) can run in parallel
- Performance and load tests (T143-T147) can run in parallel

---

## Parallel Example: User Story 1 (Event Publishing)

```bash
# After add_task is complete, update all other tools in parallel:
Task T027: "Import publish_task_event in update_task.py"
Task T030: "Import publish_task_event in complete_task.py"
Task T033: "Import publish_task_event in delete_task.py"

# After all tools updated, run integration tests in parallel:
Task T036: "Write integration test for add_task event publishing"
Task T037: "Write integration test for update_task event publishing"
Task T038: "Write integration test for complete_task event publishing"
Task T039: "Write integration test for delete_task event publishing"
```

## Parallel Example: User Stories 2-5 (Event Consumption)

```bash
# After User Story 1 complete, implement all consumers in parallel:
Task T044: "Create subscription endpoint in notification-service"
Task T067: "Create subscription endpoint in recurring-service"
Task T111: "Create subscription endpoint in audit-service"

# Each consumer team works independently on their service
```

---

## Implementation Strategy

### MVP First (User Stories 1-3 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Event Publishing)
4. Complete Phase 4: User Story 2 (Notification Consumption)
5. Complete Phase 5: User Story 3 (Recurring Tasks)
6. **STOP and VALIDATE**: Test all P1 stories independently
7. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Event infrastructure ready
2. Add User Story 1 (Event Publishing) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (Notifications) → Test independently → Deploy/Demo
4. Add User Story 3 (Recurring Tasks) → Test independently → Deploy/Demo
5. Add User Story 4 (Reminders) → Test independently → Deploy/Demo
6. Add User Story 5 (Audit Logging) → Test independently → Deploy/Demo
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Event Publishing)
3. After US1 completes:
   - Developer A: User Story 2 (Notification Consumption)
   - Developer B: User Story 3 (Recurring Tasks)
   - Developer C: User Story 4 (Scheduled Reminders)
   - Developer D: User Story 5 (Audit Logging)
4. Stories complete and integrate independently

---

## Task Summary

**Total Tasks**: 148
- Phase 1 (Setup): 5 tasks
- Phase 2 (Foundational): 16 tasks
- Phase 3 (US1 - Event Publishing): 22 tasks
- Phase 4 (US2 - Notification Consumption): 23 tasks
- Phase 5 (US3 - Recurring Tasks): 25 tasks
- Phase 6 (US4 - Scheduled Reminders): 19 tasks
- Phase 7 (US5 - Audit Logging): 16 tasks
- Phase 8 (Polish): 22 tasks

**Parallel Opportunities**: 38 tasks marked [P] can run in parallel within their phase

**Independent Test Criteria**:
- US1: Create task, verify "created" event in task-events topic within 100ms
- US2: Publish test event, verify notification service receives and processes it
- US3: Complete recurring task, verify next instance created automatically
- US4: Create task with due date, wait for cron, verify reminder event published
- US5: Perform task operations, verify all events logged by audit service

**Suggested MVP Scope**: User Stories 1-3 (Event Publishing, Notifications, Recurring Tasks)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Event publishing infrastructure (Phase 2) is critical and blocks all user stories
- User Stories 2-5 all depend on User Story 1 (Event Publishing) being complete
- All consumers must implement idempotent event handlers
- Correlation IDs enable distributed tracing across all services
- Non-blocking event publishing ensures user operations are not impacted by event failures
