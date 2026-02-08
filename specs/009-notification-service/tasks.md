# Tasks: Notification Service

**Input**: Design documents from `/specs/009-notification-service/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), quickstart.md

**Tests**: Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Service code**: `services/notification-service/src/`
- **Handlers**: `services/notification-service/src/handlers/`
- **Channels**: `services/notification-service/src/channels/`
- **Storage**: `services/notification-service/src/storage/`
- **Tests**: `services/notification-service/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and service directory structure

- [ ] T001 Create notification-service root directory: services/notification-service/
- [ ] T002 Create src directory: services/notification-service/src/
- [ ] T003 [P] Create handlers directory: services/notification-service/src/handlers/
- [ ] T004 [P] Create channels directory: services/notification-service/src/channels/
- [ ] T005 [P] Create storage directory: services/notification-service/src/storage/
- [ ] T006 [P] Create models directory: services/notification-service/src/models/
- [ ] T007 [P] Create tests directory: services/notification-service/tests/
- [ ] T008 Create requirements.txt in services/notification-service/requirements.txt
- [ ] T009 Add fastapi==0.109.0 to requirements.txt
- [ ] T010 Add httpx==0.27.0 to requirements.txt for async HTTP calls
- [ ] T011 Add redis[asyncio]==5.0.1 to requirements.txt for idempotency cache
- [ ] T012 Add sqlmodel==0.0.14 to requirements.txt for database models
- [ ] T013 Add pydantic==2.5.3 to requirements.txt for data validation

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core service infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T014 Create main.py in services/notification-service/src/main.py with FastAPI app initialization
- [ ] T015 Create /dapr/subscribe endpoint in main.py returning subscription config for task-events and task-reminders
- [ ] T016 Create config.py in services/notification-service/src/config.py for environment variable management
- [ ] T017 Add REDIS_URL, DATABASE_URL, SENDGRID_API_KEY, FCM_API_KEY to config.py
- [ ] T018 Create Notification data model in services/notification-service/src/models/notification.py
- [ ] T019 Add fields to Notification model: user_id, event_type, task_id, title, message, data, correlation_id
- [ ] T020 Create UserNotificationPreferences model in services/notification-service/src/models/preferences.py
- [ ] T021 Add JSON preferences field to UserNotificationPreferences model (enabled, channels, event_types, quiet_hours)
- [ ] T022 Create NotificationHistory model in services/notification-service/src/models/history.py
- [ ] T023 Add fields to NotificationHistory: user_id, event_type, task_id, channel, status, error_message, created_at, delivered_at
- [ ] T024 Create database migration for user_notification_preferences table
- [ ] T025 Create database migration for notification_history table
- [ ] T026 Create base NotificationChannel interface in services/notification-service/src/channels/base.py
- [ ] T027 Define abstract send() method in NotificationChannel: async def send(user_id: str, notification: Notification) -> bool
- [ ] T028 Create idempotency module in services/notification-service/src/storage/idempotency.py
- [ ] T029 Implement is_duplicate() function in idempotency.py (check Redis for key existence)
- [ ] T030 Implement mark_processed() function in idempotency.py (set Redis key with 24-hour TTL)
- [ ] T031 Add in-memory fallback for idempotency when Redis unavailable
- [ ] T032 Create logging configuration in services/notification-service/src/logging_config.py with structlog
- [ ] T033 Write unit tests for Notification model in services/notification-service/tests/test_models.py
- [ ] T034 Write unit tests for idempotency functions in services/notification-service/tests/test_idempotency.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Receive Task Creation Notifications (Priority: P1) 🎯 MVP

**Goal**: Send notifications when tasks are created

**Independent Test**: Create task, verify notification delivered within 2 seconds

### Implementation for User Story 1

- [ ] T035 [US1] Create task events handler in services/notification-service/src/handlers/task_events.py
- [ ] T036 [US1] Create POST /task-events endpoint in main.py
- [ ] T037 [US1] Extract correlation_id, task_id, user_id, event_type from event in handler
- [ ] T038 [US1] Create idempotency key format: f"{correlation_id}:{task_id}"
- [ ] T039 [US1] Check idempotency: if is_duplicate(key), return {"status": "SUCCESS"}
- [ ] T040 [US1] Filter events: only process event_type="created" in this handler
- [ ] T041 [US1] Create get_user_preferences() function in services/notification-service/src/storage/preferences.py
- [ ] T042 [US1] Query user_notification_preferences table by user_id
- [ ] T043 [US1] Return default preferences if user has no preferences set
- [ ] T044 [US1] Check if notifications enabled for "created" event type in preferences
- [ ] T045 [US1] Skip notification if disabled, but mark event as processed
- [ ] T046 [US1] Create create_notification() function to build Notification object from event
- [ ] T047 [US1] Extract task title, description from event.task_data
- [ ] T048 [US1] Build notification message: "New task created: {title}"
- [ ] T049 [US1] Create EmailChannel implementation in services/notification-service/src/channels/email.py
- [ ] T050 [US1] Initialize EmailChannel with SendGrid API key from config
- [ ] T051 [US1] Implement send() method in EmailChannel using httpx to call SendGrid API
- [ ] T052 [US1] Build SendGrid JSON payload with to, from, subject, content
- [ ] T053 [US1] Add 10-second timeout to SendGrid API call
- [ ] T054 [US1] Return True on success, False on failure (log errors, don't raise)
- [ ] T055 [US1] Create channel factory in services/notification-service/src/channels/__init__.py
- [ ] T056 [US1] Implement get_channel(channel_name) function returning appropriate channel instance
- [ ] T057 [US1] Iterate over user's enabled channels and send notification via each
- [ ] T058 [US1] Log notification success/failure for each channel
- [ ] T059 [US1] Save notification attempt to notification_history table
- [ ] T060 [US1] Mark event as processed after all channels attempted
- [ ] T061 [US1] Return {"status": "SUCCESS"} to acknowledge event
- [ ] T062 [US1] Add error handling: raise HTTPException(500) on processing failure (triggers Dapr retry)
- [ ] T063 [US1] Add structured logging for event received, processed, and failed
- [ ] T064 [US1] Write unit tests for task events handler in services/notification-service/tests/test_task_events_handler.py
- [ ] T065 [US1] Write unit tests for EmailChannel in services/notification-service/tests/test_email_channel.py
- [ ] T066 [US1] Write integration test for end-to-end "created" event flow
- [ ] T067 [US1] Test idempotency: publish duplicate event, verify only one notification sent
- [ ] T068 [US1] Test notification delivery within 2 seconds (p95 latency)
- [ ] T069 [US1] Verify event acknowledged and Kafka offset committed

**Checkpoint**: At this point, User Story 1 should be fully functional - task creation notifications work

---

## Phase 4: User Story 2 - Receive Task Completion Notifications (Priority: P1)

**Goal**: Send notifications when tasks are completed

**Independent Test**: Complete task, verify notification delivered within 2 seconds

### Implementation for User Story 2

- [ ] T070 [US2] Add "completed" event handling to task events handler
- [ ] T071 [US2] Filter events: process event_type="completed"
- [ ] T072 [US2] Check if notifications enabled for "completed" event type
- [ ] T073 [US2] Build completion notification message: "Task completed: {title}"
- [ ] T074 [US2] Extract completion time from event.timestamp
- [ ] T075 [US2] Check if task is recurring (event.task_data.rrule exists)
- [ ] T076 [US2] If recurring, add next instance info to notification message
- [ ] T077 [US2] Send notification via user's enabled channels
- [ ] T078 [US2] Save notification attempt to history table
- [ ] T079 [US2] Mark event as processed
- [ ] T080 [US2] Write unit tests for "completed" event handling
- [ ] T081 [US2] Write integration test for completion notification flow
- [ ] T082 [US2] Test recurring task completion notification includes next instance info
- [ ] T083 [US2] Test user preference: disable completion notifications, verify skipped

**Checkpoint**: At this point, User Story 2 should be fully functional - task completion notifications work

---

## Phase 5: User Story 3 - Receive Task Reminder Notifications (Priority: P1)

**Goal**: Send reminder notifications for tasks due soon

**Independent Test**: Create task with due date, wait for reminder trigger, verify notification delivered

### Implementation for User Story 3

- [ ] T084 [US3] Create reminders handler in services/notification-service/src/handlers/reminders.py
- [ ] T085 [US3] Create POST /task-reminders endpoint in main.py
- [ ] T086 [US3] Extract correlation_id, task_id, user_id from reminder event
- [ ] T087 [US3] Create idempotency key for reminder: f"{correlation_id}:{task_id}:reminder"
- [ ] T088 [US3] Check idempotency: skip if already reminded
- [ ] T089 [US3] Check if notifications enabled for "reminder" event type
- [ ] T090 [US3] Extract due_at from event.task_data
- [ ] T091 [US3] Build reminder notification message: "Task due soon: {title} at {due_at}"
- [ ] T092 [US3] Send notification via user's enabled channels
- [ ] T093 [US3] Mark task as reminded in database (update task.reminder_sent = True)
- [ ] T094 [US3] Save notification attempt to history table
- [ ] T095 [US3] Mark event as processed
- [ ] T096 [US3] Check if task is already completed before sending reminder
- [ ] T097 [US3] Skip reminder if task.completed = True
- [ ] T098 [US3] Write unit tests for reminders handler
- [ ] T099 [US3] Write integration test for reminder notification flow
- [ ] T100 [US3] Test duplicate reminder prevention (idempotency)
- [ ] T101 [US3] Test reminder skipped for completed tasks

**Checkpoint**: At this point, User Story 3 should be fully functional - reminder notifications work

---

## Phase 6: User Story 4 - Configure Notification Preferences (Priority: P2)

**Goal**: Users can configure notification preferences

**Independent Test**: Update preferences, verify notifications respect settings

### Implementation for User Story 4

- [ ] T102 [US4] Create preferences storage module in services/notification-service/src/storage/preferences.py
- [ ] T103 [US4] Implement get_user_preferences(user_id) function
- [ ] T104 [US4] Query user_notification_preferences table by user_id
- [ ] T105 [US4] Return default preferences if no record found
- [ ] T106 [US4] Default preferences: all notifications enabled, all channels enabled, no quiet hours
- [ ] T107 [US4] Implement update_user_preferences(user_id, preferences) function
- [ ] T108 [US4] Upsert preferences to user_notification_preferences table
- [ ] T109 [US4] Create is_enabled(event_type) method on preferences object
- [ ] T110 [US4] Check if event_type is in preferences.event_types list
- [ ] T111 [US4] Create is_quiet_hours() method on preferences object
- [ ] T112 [US4] Parse quiet_hours.start and quiet_hours.end from preferences
- [ ] T113 [US4] Check if current time is within quiet hours range
- [ ] T114 [US4] Handle quiet hours spanning midnight (e.g., 22:00-08:00)
- [ ] T115 [US4] If quiet hours, queue notification instead of sending immediately
- [ ] T116 [US4] Create notification queue table for delayed notifications
- [ ] T117 [US4] Create background job to process queued notifications after quiet hours
- [ ] T118 [US4] Write unit tests for preferences storage
- [ ] T119 [US4] Write unit tests for is_enabled() method
- [ ] T120 [US4] Write unit tests for is_quiet_hours() method
- [ ] T121 [US4] Test quiet hours spanning midnight
- [ ] T122 [US4] Test notification queued during quiet hours
- [ ] T123 [US4] Test notification sent after quiet hours end

**Checkpoint**: At this point, User Story 4 should be fully functional - notification preferences work

---

## Phase 7: User Story 5 - Monitor Notification Delivery Status (Priority: P2)

**Goal**: Log and monitor notification delivery status

**Independent Test**: Trigger notifications, verify delivery status logged correctly

### Implementation for User Story 5

- [ ] T124 [US5] Create history storage module in services/notification-service/src/storage/history.py
- [ ] T125 [US5] Implement save_notification_attempt() function
- [ ] T126 [US5] Insert record into notification_history table with all fields
- [ ] T127 [US5] Set status to "sent" on success, "failed" on failure, "skipped" if disabled
- [ ] T128 [US5] Set delivered_at timestamp on successful delivery
- [ ] T129 [US5] Store error_message on failure
- [ ] T130 [US5] Create metrics endpoint in main.py at GET /metrics
- [ ] T131 [US5] Query notification_history for success rate (sent / total)
- [ ] T132 [US5] Calculate average delivery latency (delivered_at - created_at)
- [ ] T133 [US5] Count failures by channel and event_type
- [ ] T134 [US5] Return metrics as JSON response
- [ ] T135 [US5] Add Prometheus metrics using prometheus-client library
- [ ] T136 [US5] Create Counter for notifications_sent_total (labels: event_type, channel, status)
- [ ] T137 [US5] Create Histogram for notification_delivery_duration_seconds
- [ ] T138 [US5] Increment counters on each notification attempt
- [ ] T139 [US5] Observe delivery duration in histogram
- [ ] T140 [US5] Create alerting rule: delivery_rate < 95% triggers alert
- [ ] T141 [US5] Write unit tests for history storage
- [ ] T142 [US5] Write unit tests for metrics endpoint
- [ ] T143 [US5] Test metrics calculation (success rate, latency, failure count)
- [ ] T144 [US5] Test alerting threshold (simulate low delivery rate)

**Checkpoint**: At this point, User Story 5 should be fully functional - monitoring and metrics work

---

## Phase 8: Additional Channels and Polish

**Purpose**: Implement remaining notification channels and cross-cutting concerns

- [ ] T145 [P] Create PushChannel implementation in services/notification-service/src/channels/push.py
- [ ] T146 [P] Initialize PushChannel with FCM API key from config
- [ ] T147 [P] Implement send() method in PushChannel using httpx to call FCM API
- [ ] T148 [P] Build FCM JSON payload with device token, notification, and data fields
- [ ] T149 [P] Query user's device tokens from database
- [ ] T150 [P] Send push notification to all registered devices
- [ ] T151 [P] Create InAppChannel implementation in services/notification-service/src/channels/in_app.py
- [ ] T152 [P] Implement send() method in InAppChannel by inserting into database
- [ ] T153 [P] Create in_app_notifications table for storing notifications
- [ ] T154 [P] Insert notification record with user_id, message, read status, created_at
- [ ] T155 [P] Write unit tests for PushChannel
- [ ] T156 [P] Write unit tests for InAppChannel
- [ ] T157 Create retry logic with exponential backoff in event handlers
- [ ] T158 Configure Dapr retry policy: 3 attempts with delays 1s, 2s, 4s
- [ ] T159 Test retry logic: simulate failure, verify 3 retry attempts
- [ ] T160 Test dead letter queue: after 3 failures, verify event sent to DLQ
- [ ] T161 Create Dockerfile in services/notification-service/Dockerfile
- [ ] T162 Use Python 3.11 slim base image
- [ ] T163 Copy requirements.txt and install dependencies
- [ ] T164 Copy src/ directory to /app
- [ ] T165 Set CMD to run uvicorn main:app
- [ ] T166 Build Docker image: docker build -t notification-service:latest .
- [ ] T167 Test Docker image locally: docker run -p 8001:8001 notification-service:latest
- [ ] T168 Create README.md in services/notification-service/README.md
- [ ] T169 Document service architecture and components
- [ ] T170 Document notification channel setup (SendGrid, FCM)
- [ ] T171 Document user preferences schema
- [ ] T172 Document deployment instructions
- [ ] T173 Create troubleshooting guide for common issues
- [ ] T174 Update quickstart.md with actual deployment steps
- [ ] T175 Test service deployment to Minikube
- [ ] T176 Verify Dapr sidecar injection (2/2 containers)
- [ ] T177 Verify service subscribes to task-events and task-reminders topics
- [ ] T178 Test end-to-end flow: create task, verify notification received
- [ ] T179 Test horizontal scaling: deploy multiple replicas, verify load balancing
- [ ] T180 Test graceful shutdown: send SIGTERM, verify current events finish processing
- [ ] T181 Run quickstart.md validation end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P1 → P1 → P2 → P2)
- **Additional Channels & Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1) - Task Creation Notifications**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1) - Task Completion Notifications**: Depends on User Story 1 (reuses handler and channel infrastructure)
- **User Story 3 (P1) - Task Reminder Notifications**: Depends on User Story 1 (reuses channel infrastructure)
- **User Story 4 (P2) - Notification Preferences**: Depends on User Story 1 (preferences checked in handler)
- **User Story 5 (P2) - Monitoring**: Depends on User Story 1 (monitors notification attempts)

### Within Each User Story

- Data models before handlers
- Idempotency before event processing
- Channels before notification sending
- Handler before endpoint
- Implementation before verification
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks (T003-T007) can run in parallel
- Data model creation (T018-T023) can run in parallel
- Channel implementations (T145-T156) can run in parallel
- Documentation tasks (T168-T173) can run in parallel
- Unit tests can run in parallel after implementation

---

## Parallel Example: Phase 8 (Additional Channels)

```bash
# Implement all channels in parallel:
Task T145: "Create PushChannel implementation"
Task T151: "Create InAppChannel implementation"

# Write tests in parallel:
Task T155: "Write unit tests for PushChannel"
Task T156: "Write unit tests for InAppChannel"
```

## Parallel Example: Foundational Phase (Data Models)

```bash
# Create all data models in parallel:
Task T018: "Create Notification data model"
Task T020: "Create UserNotificationPreferences model"
Task T022: "Create NotificationHistory model"
```

---

## Implementation Strategy

### MVP First (User Stories 1-3 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Task Creation Notifications)
4. Complete Phase 4: User Story 2 (Task Completion Notifications)
5. Complete Phase 5: User Story 3 (Task Reminder Notifications)
6. **STOP and VALIDATE**: Test all P1 stories independently
7. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Service infrastructure ready
2. Add User Story 1 (Creation Notifications) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (Completion Notifications) → Test independently → Deploy/Demo
4. Add User Story 3 (Reminder Notifications) → Test independently → Deploy/Demo
5. Add User Story 4 (Preferences) → Test independently → Deploy/Demo
6. Add User Story 5 (Monitoring) → Test independently → Deploy/Demo
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Creation Notifications)
3. After US1 completes:
   - Developer A: User Story 2 (Completion Notifications)
   - Developer B: User Story 3 (Reminder Notifications)
   - Developer C: User Story 4 (Preferences)
   - Developer D: User Story 5 (Monitoring)
4. Stories complete and integrate independently

---

## Task Summary

**Total Tasks**: 181
- Phase 1 (Setup): 13 tasks
- Phase 2 (Foundational): 21 tasks
- Phase 3 (US1 - Task Creation Notifications): 35 tasks
- Phase 4 (US2 - Task Completion Notifications): 14 tasks
- Phase 5 (US3 - Task Reminder Notifications): 18 tasks
- Phase 6 (US4 - Notification Preferences): 22 tasks
- Phase 7 (US5 - Monitoring): 21 tasks
- Phase 8 (Additional Channels & Polish): 37 tasks

**Parallel Opportunities**: 28 tasks marked [P] can run in parallel within their phase

**Independent Test Criteria**:
- US1: Create task, verify notification delivered within 2 seconds
- US2: Complete task, verify notification delivered within 2 seconds
- US3: Create task with due date, wait for reminder, verify notification delivered
- US4: Update preferences, verify notifications respect settings
- US5: Trigger notifications, verify delivery status logged correctly

**Suggested MVP Scope**: User Stories 1-3 (Creation, Completion, Reminder Notifications)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Foundational phase (Phase 2) is critical and blocks all user stories
- User Stories 2-5 all depend on User Story 1 (notification infrastructure)
- Idempotency prevents duplicate notifications
- Retry logic leverages Dapr built-in retry mechanism
- Service is stateless and horizontally scalable
- All notification attempts are logged for audit trail
