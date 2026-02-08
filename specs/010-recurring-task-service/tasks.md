# Tasks: Recurring Task Service

**Input**: Design documents from `/specs/010-recurring-task-service/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), quickstart.md

**Tests**: Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Service code**: `services/recurring-task-service/src/`
- **Handlers**: `services/recurring-task-service/src/handlers/`
- **Parsers**: `services/recurring-task-service/src/parsers/`
- **Creators**: `services/recurring-task-service/src/creators/`
- **Storage**: `services/recurring-task-service/src/storage/`
- **Tests**: `services/recurring-task-service/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and service directory structure

- [X] T001 Create recurring-task-service root directory: services/recurring-task-service/
- [X] T002 Create src directory: services/recurring-task-service/src/
- [X] T003 [P] Create handlers directory: services/recurring-task-service/src/handlers/
- [X] T004 [P] Create parsers directory: services/recurring-task-service/src/parsers/
- [X] T005 [P] Create creators directory: services/recurring-task-service/src/creators/
- [X] T006 [P] Create storage directory: services/recurring-task-service/src/storage/
- [X] T007 [P] Create models directory: services/recurring-task-service/src/models/
- [X] T008 [P] Create tests directory: services/recurring-task-service/tests/
- [X] T009 Create requirements.txt in services/recurring-task-service/requirements.txt
- [X] T010 Add fastapi==0.109.0 to requirements.txt
- [X] T011 Add httpx==0.27.0 to requirements.txt for async HTTP calls
- [X] T012 Add python-dateutil==2.8.2 to requirements.txt for rrule parsing
- [X] T013 Add redis[asyncio]==5.0.1 to requirements.txt for idempotency cache
- [X] T014 Add pydantic==2.5.3 to requirements.txt for data validation

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core service infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T015 Create main.py in services/recurring-task-service/src/main.py with FastAPI app initialization
- [X] T016 Create /dapr/subscribe endpoint in main.py returning subscription config for task-events topic
- [X] T017 Create /health endpoint in main.py for liveness checks
- [X] T018 Create /ready endpoint in main.py for readiness checks
- [X] T019 Create config.py in services/recurring-task-service/src/config.py for environment variable management
- [X] T020 Add REDIS_URL, BACKEND_API_URL to config.py
- [X] T021 Create Task data model in services/recurring-task-service/src/models/task.py
- [X] T022 Add fields to Task model: id, title, description, rrule, priority, tags, due_at, recurrence_count, parent_task_id, user_id
- [X] T023 Create TaskEvent data model in services/recurring-task-service/src/models/task.py
- [X] T024 Add fields to TaskEvent: event_type, task_id, user_id, task_data, timestamp, correlation_id, version
- [X] T025 Create idempotency module in services/recurring-task-service/src/storage/idempotency.py
- [X] T026 Implement is_duplicate() function in idempotency.py (check Redis for key existence)
- [X] T027 Implement mark_processed() function in idempotency.py (set Redis key with 24-hour TTL)
- [X] T028 Add in-memory fallback for idempotency when Redis unavailable
- [X] T029 Create logging configuration in services/recurring-task-service/src/logging_config.py with structlog
- [ ] T030 Write unit tests for Task model in services/recurring-task-service/tests/test_models.py
- [ ] T031 Write unit tests for idempotency functions in services/recurring-task-service/tests/test_idempotency.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Automatic Next Instance Creation on Completion (Priority: P1) 🎯 MVP

**Goal**: Automatically create next task instance when recurring task is completed

**Independent Test**: Complete recurring task, verify next instance created within 5 seconds

### Implementation for User Story 1

- [X] T032 [US1] Create rrule parser module in services/recurring-task-service/src/parsers/rrule_parser.py
- [X] T033 [US1] Import dateutil.rrule.rrulestr for RFC 5545 compliant parsing
- [X] T034 [US1] Implement parse_rrule(rrule_str, dtstart) function
- [X] T035 [US1] Call rrulestr(rrule_str, dtstart=dtstart) to parse rrule string
- [X] T036 [US1] Add error handling: catch exceptions and raise ValueError for invalid rrule
- [X] T037 [US1] Implement calculate_next_occurrence(rrule, after) function
- [X] T038 [US1] Call rrule.after(after) to get next occurrence after given datetime
- [X] T039 [US1] Return next occurrence datetime, raise ValueError if None
- [ ] T040 [US1] Write unit tests for parse_rrule in services/recurring-task-service/tests/test_parsers.py
- [ ] T041 [US1] Test valid rrule patterns: FREQ=DAILY, FREQ=WEEKLY, FREQ=MONTHLY
- [ ] T042 [US1] Test invalid rrule patterns: verify ValueError raised
- [ ] T043 [US1] Write unit tests for calculate_next_occurrence
- [ ] T044 [US1] Test next occurrence calculation for various patterns
- [X] T045 [US1] Create task creator module in services/recurring-task-service/src/creators/task_creator.py
- [X] T046 [US1] Import httpx for async HTTP calls to backend API
- [X] T047 [US1] Implement create_task(task) function
- [X] T048 [US1] Get BACKEND_API_URL from config (default: http://backend:8000)
- [X] T049 [US1] Build POST request to {BACKEND_API_URL}/api/tasks with task JSON
- [X] T050 [US1] Add Content-Type: application/json header
- [X] T051 [US1] Set 10-second timeout for API call
- [X] T052 [US1] Parse response JSON and return created Task object
- [X] T053 [US1] Add error handling: catch TimeoutException, HTTPStatusError, generic Exception
- [X] T054 [US1] Log errors with task details
- [X] T055 [US1] Raise Exception on failure (triggers Dapr retry)
- [ ] T056 [US1] Write unit tests for create_task in services/recurring-task-service/tests/test_creators.py
- [ ] T057 [US1] Mock httpx client and test successful task creation
- [ ] T058 [US1] Test timeout handling
- [ ] T059 [US1] Test HTTP error handling
- [X] T060 [US1] Create task events handler in services/recurring-task-service/src/handlers/task_events.py
- [X] T061 [US1] Create POST /task-events endpoint in main.py
- [X] T062 [US1] Implement handle_task_event(event) function in handler
- [X] T063 [US1] Extract correlation_id, task_id, event_type, task_data from event
- [X] T064 [US1] Filter events: only process event_type="completed"
- [X] T065 [US1] Return {"status": "SUCCESS"} for non-completed events
- [X] T066 [US1] Create idempotency key: f"{correlation_id}:{task_id}"
- [X] T067 [US1] Check idempotency: if is_duplicate(key), return {"status": "SUCCESS"}
- [X] T068 [US1] Extract rrule from task_data.get("rrule")
- [X] T069 [US1] If no rrule, mark processed and return SUCCESS (non-recurring task)
- [X] T070 [US1] Parse rrule using parse_rrule(rrule_str, task_data.get("created_at"))
- [X] T071 [US1] Calculate next occurrence using calculate_next_occurrence(rrule, event.timestamp)
- [X] T072 [US1] Build new Task object with same title, description, rrule, priority, tags
- [X] T073 [US1] Set due_at to next_occurrence
- [X] T074 [US1] Set recurrence_count to task_data.recurrence_count + 1
- [X] T075 [US1] Set parent_task_id to original task_id
- [X] T076 [US1] Set user_id to original user_id
- [X] T077 [US1] Call create_task(new_task) to create next instance
- [X] T078 [US1] Mark event as processed after successful creation
- [X] T079 [US1] Return {"status": "SUCCESS"}
- [X] T080 [US1] Add error handling: catch ValueError for invalid rrule, log and acknowledge (no retry)
- [X] T081 [US1] Add error handling: catch Exception for task creation failure, log and raise HTTPException(500)
- [X] T082 [US1] Add structured logging for event received, processed, and failed
- [ ] T083 [US1] Write unit tests for handle_task_event in services/recurring-task-service/tests/test_handlers.py
- [ ] T084 [US1] Test completed event processing with valid rrule
- [ ] T085 [US1] Test non-completed event skipping
- [ ] T086 [US1] Test non-recurring task skipping
- [ ] T087 [US1] Test idempotency: duplicate event skipped
- [ ] T088 [US1] Write integration test for end-to-end flow
- [ ] T089 [US1] Test: complete recurring task, verify next instance created within 5 seconds
- [ ] T090 [US1] Verify next instance has correct due_at, recurrence_count, parent_task_id

**Checkpoint**: At this point, User Story 1 should be fully functional - automatic next instance creation works

---

## Phase 4: User Story 2 - Respect COUNT Limit for Recurring Tasks (Priority: P1)

**Goal**: Stop creating instances after COUNT limit reached

**Independent Test**: Create task with COUNT=3, complete all instances, verify no 4th instance created

### Implementation for User Story 2

- [X] T091 [US2] Implement should_create_next(rrule, recurrence_count, completed_at) function in rrule_parser.py
- [X] T092 [US2] Check if rrule has _count attribute: hasattr(rrule, '_count')
- [X] T093 [US2] If _count exists and recurrence_count >= _count, return False
- [X] T094 [US2] Log COUNT limit reached with recurrence_count and _count values
- [X] T095 [US2] Return True if COUNT limit not reached
- [X] T096 [US2] Add should_create_next check to handle_task_event before calculating next occurrence
- [X] T097 [US2] If should_create_next returns False, log series completion and mark processed
- [X] T098 [US2] Return {"status": "SUCCESS"} without creating next instance
- [ ] T099 [US2] Write unit tests for should_create_next with COUNT limit
- [ ] T100 [US2] Test COUNT=3: recurrence_count=0,1,2 should return True, recurrence_count=3 should return False
- [ ] T101 [US2] Test COUNT=1: recurrence_count=0 should return True, recurrence_count=1 should return False
- [ ] T102 [US2] Write integration test for COUNT limit enforcement
- [ ] T103 [US2] Create task with rrule "FREQ=DAILY;COUNT=3"
- [ ] T104 [US2] Complete first instance, verify second created with recurrence_count=1
- [ ] T105 [US2] Complete second instance, verify third created with recurrence_count=2
- [ ] T106 [US2] Complete third instance, verify no fourth instance created
- [ ] T107 [US2] Verify series completion logged

**Checkpoint**: At this point, User Story 2 should be fully functional - COUNT limits respected

---

## Phase 5: User Story 3 - Respect UNTIL Date for Recurring Tasks (Priority: P1)

**Goal**: Stop creating instances after UNTIL date

**Independent Test**: Create task with UNTIL date, complete instances, verify no instances after UNTIL

### Implementation for User Story 3

- [X] T108 [US3] Add UNTIL limit check to should_create_next function
- [X] T109 [US3] Check if rrule has _until attribute: hasattr(rrule, '_until')
- [X] T110 [US3] If _until exists, calculate next_occurrence using rrule.after(completed_at)
- [X] T111 [US3] If next_occurrence is None or next_occurrence > _until, return False
- [X] T112 [US3] Log UNTIL limit reached with next_occurrence and _until values
- [X] T113 [US3] Return True if UNTIL limit not reached
- [X] T114 [US3] Ensure COUNT check happens before UNTIL check (COUNT takes precedence)
- [ ] T115 [US3] Write unit tests for should_create_next with UNTIL limit
- [ ] T116 [US3] Test UNTIL=2026-12-31: next occurrence before UNTIL should return True
- [ ] T117 [US3] Test UNTIL=2026-12-31: next occurrence after UNTIL should return False
- [ ] T118 [US3] Test UNTIL=2026-12-31: next occurrence equals UNTIL should return True
- [ ] T119 [US3] Write integration test for UNTIL limit enforcement
- [ ] T120 [US3] Create task with rrule "FREQ=DAILY;UNTIL=20261210T235959Z"
- [ ] T121 [US3] Complete instances before UNTIL date, verify next instances created
- [ ] T122 [US3] Complete instance where next occurrence would be after UNTIL, verify no instance created
- [ ] T123 [US3] Verify series completion logged

**Checkpoint**: At this point, User Story 3 should be fully functional - UNTIL limits respected

---

## Phase 6: User Story 4 - Handle Invalid rrule Patterns Gracefully (Priority: P1)

**Goal**: Invalid rrule patterns don't crash service

**Independent Test**: Complete task with invalid rrule, verify service logs error and continues

### Implementation for User Story 4

- [X] T124 [US4] Verify parse_rrule raises ValueError for invalid rrule patterns
- [X] T125 [US4] Verify handle_task_event catches ValueError from parse_rrule
- [X] T126 [US4] Log error with task_id, user_id, and invalid rrule string
- [X] T127 [US4] Mark event as processed (acknowledge, no retry)
- [X] T128 [US4] Return {"status": "SUCCESS"} after logging error
- [ ] T129 [US4] Add alert/metric for invalid rrule patterns
- [ ] T130 [US4] Write unit tests for invalid rrule handling
- [ ] T131 [US4] Test invalid rrule: "INVALID_PATTERN"
- [ ] T132 [US4] Test malformed rrule: "FREQ=INVALID"
- [ ] T133 [US4] Test empty rrule: ""
- [ ] T134 [US4] Verify ValueError caught and logged
- [ ] T135 [US4] Verify event acknowledged (no retry)
- [ ] T136 [US4] Write integration test for invalid rrule handling
- [ ] T137 [US4] Complete task with invalid rrule
- [ ] T138 [US4] Verify error logged
- [ ] T139 [US4] Verify service continues processing other events
- [ ] T140 [US4] Verify no crash or service disruption

**Checkpoint**: At this point, User Story 4 should be fully functional - invalid rrule patterns handled gracefully

---

## Phase 7: User Story 5 - Monitor Recurring Task Creation Status (Priority: P2)

**Goal**: Log and monitor recurring task creation status

**Independent Test**: Complete recurring tasks, verify creation status logged correctly

### Implementation for User Story 5

- [X] T141 [US5] Add structured logging for successful instance creation
- [X] T142 [US5] Log: task_id, user_id, next_occurrence, recurrence_count, parent_task_id
- [X] T143 [US5] Add structured logging for instance creation failure
- [X] T144 [US5] Log: task_id, user_id, error message, retry count
- [X] T145 [US5] Add structured logging for series completion (COUNT/UNTIL reached)
- [X] T146 [US5] Log: task_id, user_id, completion reason (COUNT or UNTIL)
- [X] T147 [US5] Create metrics endpoint in main.py at GET /metrics
- [X] T148 [US5] Add Prometheus metrics using prometheus-client library
- [X] T149 [US5] Create Counter for recurring_tasks_created_total (labels: status)
- [X] T150 [US5] Create Histogram for task_creation_duration_seconds
- [X] T151 [US5] Create Counter for recurring_series_completed_total (labels: reason)
- [X] T152 [US5] Increment counters on each task creation attempt
- [X] T153 [US5] Observe creation duration in histogram
- [X] T154 [US5] Calculate creation success rate: created / (created + failed)
- [X] T155 [US5] Return metrics as JSON from /metrics endpoint
- [ ] T156 [US5] Create alerting rule: creation_success_rate < 95% triggers alert
- [ ] T157 [US5] Write unit tests for metrics collection
- [ ] T158 [US5] Test metrics incremented correctly
- [ ] T159 [US5] Test success rate calculation
- [ ] T160 [US5] Write integration test for monitoring
- [ ] T161 [US5] Complete recurring tasks, verify metrics updated
- [ ] T162 [US5] Query /metrics endpoint, verify correct values

**Checkpoint**: At this point, User Story 5 should be fully functional - monitoring and metrics work

---

## Phase 8: Deployment and Polish

**Purpose**: Docker, Kubernetes deployment, and cross-cutting concerns

- [ ] T163 [P] Configure Dapr retry policy: 3 attempts with exponential backoff (1s, 2s, 4s)
- [ ] T164 [P] Test retry logic: simulate task creation failure, verify 3 retry attempts
- [ ] T165 [P] Test dead letter queue: after 3 failures, verify event sent to DLQ
- [ ] T166 Create Dockerfile in services/recurring-task-service/Dockerfile
- [ ] T167 Use Python 3.11 slim base image
- [ ] T168 Copy requirements.txt and install dependencies
- [ ] T169 Copy src/ directory to /app
- [ ] T170 Set CMD to run uvicorn main:app --host 0.0.0.0 --port 8002
- [ ] T171 Build Docker image: docker build -t recurring-task-service:latest .
- [ ] T172 Test Docker image locally: docker run -p 8002:8002 recurring-task-service:latest
- [ ] T173 Create README.md in services/recurring-task-service/README.md
- [ ] T174 Document service architecture and components
- [ ] T175 Document rrule parsing logic and supported patterns
- [ ] T176 Document COUNT and UNTIL limit enforcement
- [ ] T177 Document task creation flow
- [ ] T178 Document deployment instructions
- [ ] T179 Create troubleshooting guide for common issues
- [ ] T180 Document invalid rrule handling
- [ ] T181 Update quickstart.md with actual deployment steps
- [ ] T182 Test service deployment to Minikube
- [ ] T183 Verify Dapr sidecar injection (2/2 containers)
- [ ] T184 Verify service subscribes to task-events topic
- [ ] T185 Test end-to-end flow: complete recurring task, verify next instance created
- [ ] T186 Test COUNT limit: complete task with COUNT=2, verify stops after 2 instances
- [ ] T187 Test UNTIL limit: complete task with UNTIL date, verify stops after date
- [ ] T188 Test invalid rrule: complete task with invalid rrule, verify error logged and service continues
- [ ] T189 Test horizontal scaling: deploy multiple replicas, verify load balancing
- [ ] T190 Test graceful shutdown: send SIGTERM, verify current events finish processing
- [ ] T191 Run quickstart.md validation end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P1 → P1 → P1 → P2)
- **Deployment & Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1) - Automatic Next Instance Creation**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1) - COUNT Limit**: Depends on User Story 1 (extends should_create_next function)
- **User Story 3 (P1) - UNTIL Limit**: Depends on User Story 2 (adds to should_create_next function)
- **User Story 4 (P1) - Invalid rrule Handling**: Depends on User Story 1 (error handling in parser)
- **User Story 5 (P2) - Monitoring**: Depends on User Story 1 (monitors task creation)

### Within Each User Story

- Data models before handlers
- Parser before handler
- Creator before handler
- Idempotency before event processing
- Handler before endpoint
- Implementation before verification
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks (T003-T008) can run in parallel
- Data model creation (T021-T024) can run in parallel
- Parser and Creator (T032-T059) can run in parallel
- Documentation tasks (T173-T180) can run in parallel
- Unit tests can run in parallel after implementation

---

## Parallel Example: Foundational Phase (Parser and Creator)

```bash
# Implement parser and creator in parallel:
Task T032: "Create rrule parser module"
Task T045: "Create task creator module"

# Write tests in parallel:
Task T040: "Write unit tests for parse_rrule"
Task T056: "Write unit tests for create_task"
```

## Parallel Example: Phase 8 (Documentation)

```bash
# Create all documentation in parallel:
Task T173: "Create README.md"
Task T174: "Document service architecture"
Task T175: "Document rrule parsing logic"
Task T176: "Document COUNT and UNTIL limits"
Task T177: "Document task creation flow"
```

---

## Implementation Strategy

### MVP First (User Stories 1-4 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Automatic Next Instance Creation)
4. Complete Phase 4: User Story 2 (COUNT Limit)
5. Complete Phase 5: User Story 3 (UNTIL Limit)
6. Complete Phase 6: User Story 4 (Invalid rrule Handling)
7. **STOP and VALIDATE**: Test all P1 stories independently
8. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Service infrastructure ready
2. Add User Story 1 (Next Instance Creation) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (COUNT Limit) → Test independently → Deploy/Demo
4. Add User Story 3 (UNTIL Limit) → Test independently → Deploy/Demo
5. Add User Story 4 (Invalid rrule) → Test independently → Deploy/Demo
6. Add User Story 5 (Monitoring) → Test independently → Deploy/Demo
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Next Instance Creation)
3. After US1 completes:
   - Developer A: User Story 2 (COUNT Limit)
   - Developer B: User Story 4 (Invalid rrule Handling)
   - Developer C: User Story 5 (Monitoring)
4. After US2 completes:
   - Developer A: User Story 3 (UNTIL Limit)
5. Stories complete and integrate independently

---

## Task Summary

**Total Tasks**: 191
- Phase 1 (Setup): 14 tasks
- Phase 2 (Foundational): 17 tasks
- Phase 3 (US1 - Automatic Next Instance Creation): 59 tasks
- Phase 4 (US2 - COUNT Limit): 17 tasks
- Phase 5 (US3 - UNTIL Limit): 16 tasks
- Phase 6 (US4 - Invalid rrule Handling): 17 tasks
- Phase 7 (US5 - Monitoring): 22 tasks
- Phase 8 (Deployment & Polish): 29 tasks

**Parallel Opportunities**: 18 tasks marked [P] can run in parallel within their phase

**Independent Test Criteria**:
- US1: Complete recurring task, verify next instance created within 5 seconds
- US2: Create task with COUNT=3, complete all, verify no 4th instance
- US3: Create task with UNTIL date, complete instances, verify stops after date
- US4: Complete task with invalid rrule, verify error logged and service continues
- US5: Complete recurring tasks, verify creation status logged correctly

**Suggested MVP Scope**: User Stories 1-4 (Next Instance Creation, COUNT, UNTIL, Invalid rrule)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Foundational phase (Phase 2) is critical and blocks all user stories
- User Stories 2-5 all depend on User Story 1 (recurring task infrastructure)
- rrule parsing uses python-dateutil (RFC 5545 compliant)
- Next occurrence calculated from completion time (not original due_at)
- COUNT takes precedence over UNTIL when both specified
- Invalid rrule patterns logged but don't crash service
- Task creation uses backend API (reuses validation and business logic)
- Service is stateless and horizontally scalable
