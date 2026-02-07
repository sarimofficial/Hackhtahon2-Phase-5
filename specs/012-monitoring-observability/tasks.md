# Tasks: Monitoring & Observability

**Input**: Design documents from `/specs/012-monitoring-observability/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), quickstart.md

**Tests**: Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend services**: `backend/src/`, `services/*/src/`
- **Kubernetes config**: `k8s/monitoring/`
- **Tests**: `backend/tests/`, `services/*/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and monitoring infrastructure setup

- [ ] T001 Create monitoring directory structure: k8s/monitoring/{alerts,dashboards,prometheus}
- [ ] T002 Add prometheus-client==0.19.0 to backend/requirements.txt
- [ ] T003 [P] Add structlog==24.1.0 to backend/requirements.txt
- [ ] T004 [P] Create backend/src/metrics.py for metric definitions
- [ ] T005 [P] Create backend/src/logging_config.py for structured logging setup

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core monitoring infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T006 Deploy Prometheus to Kubernetes cluster in monitoring namespace
- [ ] T007 [P] Deploy Grafana to Kubernetes cluster in monitoring namespace
- [ ] T008 [P] Deploy Loki to Kubernetes cluster for log aggregation
- [ ] T009 Configure Prometheus scrape config in k8s/monitoring/prometheus/prometheus.yaml
- [ ] T010 Add Prometheus data source to Grafana
- [ ] T011 [P] Add Loki data source to Grafana
- [ ] T012 Verify monitoring infrastructure is accessible and healthy

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Monitor Service Health and Performance Metrics (Priority: P1) 🎯 MVP

**Goal**: Expose Prometheus metrics from all services for CPU, memory, request rate, latency, and error rate

**Independent Test**: Deploy services, scrape /metrics endpoint, query metrics in Prometheus, verify all expected metrics are present with correct labels

### Implementation for User Story 1

- [ ] T013 [P] [US1] Define standard metrics in backend/src/metrics.py (service_up, http_requests_total, http_request_duration_seconds)
- [ ] T014 [P] [US1] Define resource metrics in backend/src/metrics.py (process_cpu_seconds_total, process_resident_memory_bytes)
- [ ] T015 [P] [US1] Define business metrics in backend/src/metrics.py (tasks_created_total, tasks_completed_total)
- [ ] T016 [US1] Create metrics middleware in backend/src/middleware/metrics.py for request instrumentation
- [ ] T017 [US1] Mount /metrics endpoint in backend/src/main.py using prometheus-client make_asgi_app
- [ ] T018 [US1] Set service_up gauge to 1 on startup and 0 on shutdown in backend/src/main.py
- [ ] T019 [US1] Add metrics middleware to FastAPI app in backend/src/main.py
- [ ] T020 [US1] Add Prometheus scrape annotations to backend Helm chart templates/deployment.yaml
- [ ] T021 [P] [US1] Copy metrics implementation to notification-service/src/
- [ ] T022 [P] [US1] Copy metrics implementation to recurring-service/src/
- [ ] T023 [P] [US1] Copy metrics implementation to frontend (if applicable)
- [ ] T024 [US1] Verify metrics endpoint returns Prometheus format for all services
- [ ] T025 [US1] Verify Prometheus scrapes metrics from all services every 15 seconds
- [ ] T026 [US1] Test metrics queries in Prometheus UI (service_up, rate(http_requests_total[5m]))

**Checkpoint**: At this point, User Story 1 should be fully functional - all services expose metrics and Prometheus collects them

---

## Phase 4: User Story 2 - Aggregate and Search Logs Across Services (Priority: P1)

**Goal**: Emit structured JSON logs from all services with timestamp, level, message, service, and correlation_id

**Independent Test**: Generate logs from services, search logs in Loki/Grafana by service name and log level, verify JSON structure

### Implementation for User Story 2

- [ ] T027 [US2] Configure structlog in backend/src/logging_config.py with JSON renderer
- [ ] T028 [US2] Add timestamp processor to structlog in backend/src/logging_config.py
- [ ] T029 [US2] Add log level processor to structlog in backend/src/logging_config.py
- [ ] T030 [US2] Add service and instance info processor in backend/src/logging_config.py
- [ ] T031 [US2] Create context variable for correlation_id in backend/src/logging_config.py
- [ ] T032 [US2] Add correlation_id processor to structlog in backend/src/logging_config.py
- [ ] T033 [US2] Initialize structlog configuration on module import in backend/src/logging_config.py
- [ ] T034 [US2] Replace all logging.getLogger() calls with structlog.get_logger() in backend/src/
- [ ] T035 [US2] Update log statements to use structured format (logger.info("message", key=value))
- [ ] T036 [P] [US2] Copy logging configuration to notification-service/src/logging_config.py
- [ ] T037 [P] [US2] Copy logging configuration to recurring-service/src/logging_config.py
- [ ] T038 [US2] Update all services to use structlog for logging
- [ ] T039 [US2] Verify logs are emitted in JSON format with all required fields
- [ ] T040 [US2] Verify logs are searchable in Loki within 10 seconds
- [ ] T041 [US2] Test log search by service name in Grafana Explore
- [ ] T042 [US2] Test log search by log level (error, warn, info) in Grafana Explore

**Checkpoint**: At this point, User Story 2 should be fully functional - all services emit structured JSON logs searchable in Loki

---

## Phase 5: User Story 3 - Trace Requests Across Microservices (Priority: P1)

**Goal**: Generate and propagate correlation IDs across all services to enable distributed tracing

**Independent Test**: Make request with custom X-Correlation-ID header, search logs by correlation_id, verify all services in request path include the same correlation_id

### Implementation for User Story 3

- [ ] T043 [US3] Create correlation ID middleware in backend/src/middleware/correlation.py
- [ ] T044 [US3] Generate UUID v4 correlation ID if not present in request headers
- [ ] T045 [US3] Extract X-Correlation-ID from request headers in middleware
- [ ] T046 [US3] Set correlation_id in context variable for logging
- [ ] T047 [US3] Add X-Correlation-ID to response headers in middleware
- [ ] T048 [US3] Add correlation ID middleware to FastAPI app in backend/src/main.py (before metrics middleware)
- [ ] T049 [US3] Propagate X-Correlation-ID header in httpx client calls to other services
- [ ] T050 [US3] Propagate correlation_id in Dapr pub/sub metadata
- [ ] T051 [P] [US3] Copy correlation ID middleware to notification-service/src/middleware/correlation.py
- [ ] T052 [P] [US3] Copy correlation ID middleware to recurring-service/src/middleware/correlation.py
- [ ] T053 [US3] Add correlation ID middleware to all services
- [ ] T054 [US3] Verify correlation_id appears in all log entries
- [ ] T055 [US3] Test end-to-end trace: create task, verify correlation_id in backend and notification-service logs
- [ ] T056 [US3] Test correlation ID propagation with custom header value
- [ ] T057 [US3] Verify missing correlation_id generates new UUID and logs warning

**Checkpoint**: At this point, User Story 3 should be fully functional - correlation IDs enable distributed tracing across all services

---

## Phase 6: User Story 4 - Receive Alerts for Critical Issues (Priority: P1)

**Goal**: Configure alert rules for critical issues (service down, high error rate, high latency) with delivery to on-call engineers

**Independent Test**: Trigger alert conditions (scale service to 0, generate errors), verify alerts fire in AlertManager, verify alert includes runbook link

### Implementation for User Story 4

- [ ] T058 [P] [US4] Create critical alerts file in k8s/monitoring/alerts/critical.yaml
- [ ] T059 [P] [US4] Create warning alerts file in k8s/monitoring/alerts/warning.yaml
- [ ] T060 [US4] Define ServiceDown alert rule in k8s/monitoring/alerts/critical.yaml (service_up == 0 for 2m)
- [ ] T061 [US4] Define HighErrorRate alert rule in k8s/monitoring/alerts/critical.yaml (error_rate > 5% for 5m)
- [ ] T062 [US4] Define HighLatency alert rule in k8s/monitoring/alerts/critical.yaml (p95 > 2s for 5m)
- [ ] T063 [US4] Define DeadLetterQueueGrowing alert rule in k8s/monitoring/alerts/critical.yaml (dlq_messages > 10 for 5m)
- [ ] T064 [US4] Add runbook_url annotations to all critical alerts
- [ ] T065 [US4] Define HighCPUUsage alert rule in k8s/monitoring/alerts/warning.yaml (cpu > 80% for 10m)
- [ ] T066 [US4] Define HighMemoryUsage alert rule in k8s/monitoring/alerts/warning.yaml (memory > 80% for 10m)
- [ ] T067 [US4] Create ConfigMap from alert rules: kubectl create configmap prometheus-alerts --from-file=k8s/monitoring/alerts/
- [ ] T068 [US4] Configure Prometheus to load alert rules from ConfigMap
- [ ] T069 [US4] Deploy AlertManager with routing configuration
- [ ] T070 [US4] Configure alert delivery channels (Slack, PagerDuty, email)
- [ ] T071 [US4] Test ServiceDown alert by scaling backend to 0 replicas
- [ ] T072 [US4] Test HighErrorRate alert by generating 500 errors
- [ ] T073 [US4] Verify alerts appear in AlertManager UI
- [ ] T074 [US4] Verify alert delivery to configured channels
- [ ] T075 [US4] Verify alert deduplication (no duplicates within 15 minutes)

**Checkpoint**: At this point, User Story 4 should be fully functional - critical alerts fire and deliver to on-call engineers

---

## Phase 7: User Story 5 - Visualize Metrics in Dashboards (Priority: P2)

**Goal**: Create Grafana dashboards for visualizing service health, performance metrics, and business metrics

**Independent Test**: Open dashboards in Grafana, verify all panels display data, verify dashboard refreshes every 15 seconds

### Implementation for User Story 5

- [ ] T076 [P] [US5] Create overview dashboard JSON in k8s/monitoring/dashboards/overview.json
- [ ] T077 [P] [US5] Create backend dashboard JSON in k8s/monitoring/dashboards/backend.json
- [ ] T078 [P] [US5] Create frontend dashboard JSON in k8s/monitoring/dashboards/frontend.json
- [ ] T079 [P] [US5] Create notification-service dashboard JSON in k8s/monitoring/dashboards/notification-service.json
- [ ] T080 [P] [US5] Create recurring-service dashboard JSON in k8s/monitoring/dashboards/recurring-service.json
- [ ] T081 [P] [US5] Create event processing dashboard JSON in k8s/monitoring/dashboards/event-processing.json
- [ ] T082 [US5] Add service health panel to overview dashboard (service_up gauge)
- [ ] T083 [US5] Add request rate panel to overview dashboard (rate(http_requests_total[5m]))
- [ ] T084 [US5] Add error rate panel to overview dashboard (error rate percentage)
- [ ] T085 [US5] Add latency panel to overview dashboard (p50, p95, p99 histograms)
- [ ] T086 [US5] Add CPU usage panel to overview dashboard
- [ ] T087 [US5] Add memory usage panel to overview dashboard
- [ ] T088 [US5] Add request rate by endpoint panel to backend dashboard
- [ ] T089 [US5] Add latency by endpoint panel to backend dashboard
- [ ] T090 [US5] Add business metrics panels (tasks created, completed, notifications sent)
- [ ] T091 [US5] Configure dashboard refresh interval to 15 seconds
- [ ] T092 [US5] Configure default time range to last 24 hours
- [ ] T093 [US5] Import all dashboards to Grafana via API or UI
- [ ] T094 [US5] Verify all dashboard panels display data correctly
- [ ] T095 [US5] Verify dashboard auto-refresh works
- [ ] T096 [US5] Test time range selection and zoom functionality

**Checkpoint**: At this point, User Story 5 should be fully functional - all dashboards visualize metrics in real-time

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T097 [P] Document metrics specification in k8s/monitoring/README.md
- [ ] T098 [P] Document log format specification in k8s/monitoring/LOGGING.md
- [ ] T099 [P] Document alert rules and runbooks in k8s/monitoring/ALERTS.md
- [ ] T100 [P] Create runbook templates for each alert type
- [ ] T101 [P] Document dashboard usage in k8s/monitoring/DASHBOARDS.md
- [ ] T102 Update quickstart.md with actual deployment steps
- [ ] T103 Add monitoring best practices to project documentation
- [ ] T104 [P] Add unit tests for metrics middleware in backend/tests/test_metrics.py
- [ ] T105 [P] Add unit tests for logging configuration in backend/tests/test_logging.py
- [ ] T106 [P] Add unit tests for correlation ID middleware in backend/tests/test_correlation.py
- [ ] T107 Verify all services have consistent monitoring implementation
- [ ] T108 Performance test: verify metrics collection overhead is < 5ms per request
- [ ] T109 Load test: verify log aggregation handles 10,000 logs/second
- [ ] T110 Verify 30-day retention for metrics and logs
- [ ] T111 Run quickstart.md validation end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P1 → P1 → P1 → P2)
- **Polish (Phase 8)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1) - Metrics**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1) - Logging**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 3 (P1) - Tracing**: Depends on User Story 2 (logging must be configured first)
- **User Story 4 (P1) - Alerting**: Depends on User Story 1 (metrics must be collected first)
- **User Story 5 (P2) - Dashboards**: Depends on User Story 1 (metrics must be collected first)

### Within Each User Story

- Metric definitions before middleware
- Middleware before endpoint mounting
- Configuration before usage
- Implementation before verification
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- User Stories 1 and 2 can start in parallel after Foundational phase
- User Stories 4 and 5 can run in parallel after User Story 1 completes
- Metric definitions (T013-T015) can run in parallel
- Service implementations (T021-T023, T036-T037, T051-T052) can run in parallel
- Dashboard creation (T076-T081) can run in parallel
- Documentation tasks (T097-T101) can run in parallel

---

## Parallel Example: User Story 1 (Metrics)

```bash
# Launch all metric definitions together:
Task T013: "Define standard metrics in backend/src/metrics.py"
Task T014: "Define resource metrics in backend/src/metrics.py"
Task T015: "Define business metrics in backend/src/metrics.py"

# After middleware is complete, copy to all services in parallel:
Task T021: "Copy metrics implementation to notification-service/src/"
Task T022: "Copy metrics implementation to recurring-service/src/"
Task T023: "Copy metrics implementation to frontend"
```

## Parallel Example: User Story 5 (Dashboards)

```bash
# Launch all dashboard creation together:
Task T076: "Create overview dashboard JSON"
Task T077: "Create backend dashboard JSON"
Task T078: "Create frontend dashboard JSON"
Task T079: "Create notification-service dashboard JSON"
Task T080: "Create recurring-service dashboard JSON"
Task T081: "Create event processing dashboard JSON"
```

---

## Implementation Strategy

### MVP First (User Stories 1-4 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Metrics)
4. Complete Phase 4: User Story 2 (Logging)
5. Complete Phase 5: User Story 3 (Tracing)
6. Complete Phase 6: User Story 4 (Alerting)
7. **STOP and VALIDATE**: Test all P1 stories independently
8. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Monitoring infrastructure ready
2. Add User Story 1 (Metrics) → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 (Logging) → Test independently → Deploy/Demo
4. Add User Story 3 (Tracing) → Test independently → Deploy/Demo
5. Add User Story 4 (Alerting) → Test independently → Deploy/Demo
6. Add User Story 5 (Dashboards) → Test independently → Deploy/Demo
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Metrics)
   - Developer B: User Story 2 (Logging)
3. After US1 and US2 complete:
   - Developer A: User Story 4 (Alerting) - depends on US1
   - Developer B: User Story 3 (Tracing) - depends on US2
   - Developer C: User Story 5 (Dashboards) - depends on US1
4. Stories complete and integrate independently

---

## Task Summary

**Total Tasks**: 111
- Phase 1 (Setup): 5 tasks
- Phase 2 (Foundational): 7 tasks
- Phase 3 (US1 - Metrics): 14 tasks
- Phase 4 (US2 - Logging): 16 tasks
- Phase 5 (US3 - Tracing): 15 tasks
- Phase 6 (US4 - Alerting): 18 tasks
- Phase 7 (US5 - Dashboards): 21 tasks
- Phase 8 (Polish): 15 tasks

**Parallel Opportunities**: 45 tasks marked [P] can run in parallel within their phase

**Independent Test Criteria**:
- US1: Query metrics in Prometheus, verify all expected metrics present
- US2: Search logs in Loki by service and level, verify JSON structure
- US3: Search logs by correlation_id, verify same ID across services
- US4: Trigger alert conditions, verify alerts fire and deliver
- US5: Open dashboards, verify panels display data and refresh

**Suggested MVP Scope**: User Stories 1-4 (Metrics, Logging, Tracing, Alerting)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Monitoring infrastructure (Phase 2) is critical and blocks all user stories
- User Story 3 (Tracing) depends on User Story 2 (Logging) being complete
- User Stories 4 and 5 depend on User Story 1 (Metrics) being complete
- All services must implement the same monitoring patterns for consistency
