# Feature Specification: Recurring Task Service

**Feature Branch**: `010-recurring-task-service`
**Created**: 2026-02-06
**Status**: Draft
**Input**: User description: "Create comprehensive recurring task service specification for Phase V Todo application: Event-driven microservice for automatic recurring task instance creation"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Automatic Next Instance Creation on Completion (Priority: P1)

As a system, when a recurring task is completed, the next task instance is automatically created based on the rrule pattern so that users don't need to manually recreate recurring tasks.

**Why this priority**: Core functionality for recurring tasks. Without automatic creation, recurring tasks don't work.

**Independent Test**: Can be fully tested by completing a recurring task and verifying next instance is created within 5 seconds.

**Acceptance Scenarios**:

1. **Given** recurring task with rrule "FREQ=DAILY;COUNT=5" is completed, **When** "completed" event is published, **Then** recurring service receives event within 500ms
2. **Given** recurring service receives "completed" event, **When** task has rrule pattern, **Then** service calculates next occurrence date using rrule library
3. **Given** next occurrence is calculated, **When** calculation succeeds, **Then** service creates new task with same title, description, rrule, and calculated due_at
4. **Given** new task is created successfully, **When** creation completes, **Then** service acknowledges event and Kafka commits offset
5. **Given** task creation fails, **When** failure occurs, **Then** service retries 3 times with exponential backoff before sending to dead letter queue
6. **Given** duplicate "completed" event is received, **When** service checks idempotency key, **Then** duplicate is detected and skipped (no duplicate task created)

---

### User Story 2 - Respect COUNT Limit for Recurring Tasks (Priority: P1)

As a system, recurring tasks with COUNT limit stop creating new instances after the specified count is reached so that finite recurring tasks complete correctly.

**Why this priority**: Essential for COUNT-based recurring tasks. Users need finite recurrence patterns.

**Independent Test**: Can be fully tested by creating recurring task with COUNT=3, completing all instances, and verifying no 4th instance is created.

**Acceptance Scenarios**:

1. **Given** recurring task has rrule "FREQ=DAILY;COUNT=3", **When** first instance is completed, **Then** second instance is created with recurrence_count=1
2. **Given** second instance is completed, **When** event is processed, **Then** third instance is created with recurrence_count=2
3. **Given** third instance is completed, **When** event is processed, **Then** no fourth instance is created (COUNT limit reached)
4. **Given** COUNT limit is reached, **When** service processes event, **Then** service logs completion of recurring series
5. **Given** task has recurrence_count >= COUNT, **When** event is received, **Then** service skips instance creation and acknowledges event

---

### User Story 3 - Respect UNTIL Date for Recurring Tasks (Priority: P1)

As a system, recurring tasks with UNTIL date stop creating new instances after the specified date so that time-bounded recurring tasks complete correctly.

**Why this priority**: Essential for UNTIL-based recurring tasks. Users need time-bounded recurrence patterns.

**Independent Test**: Can be fully tested by creating recurring task with UNTIL date, completing instances, and verifying no instances are created after UNTIL date.

**Acceptance Scenarios**:

1. **Given** recurring task has rrule "FREQ=DAILY;UNTIL=20261231T235959Z", **When** instance is completed before UNTIL date, **Then** next instance is created
2. **Given** next occurrence is after UNTIL date, **When** service calculates occurrence, **Then** no instance is created (UNTIL limit reached)
3. **Given** UNTIL limit is reached, **When** service processes event, **Then** service logs completion of recurring series
4. **Given** next occurrence equals UNTIL date, **When** service calculates occurrence, **Then** final instance is created with due_at = UNTIL date
5. **Given** task has next occurrence > UNTIL, **When** event is received, **Then** service skips instance creation and acknowledges event

---

### User Story 4 - Handle Invalid rrule Patterns Gracefully (Priority: P1)

As a system, tasks with invalid rrule patterns are handled gracefully without crashing the service so that one bad task doesn't break recurring task processing.

**Why this priority**: Critical for service reliability. Invalid data should not crash the service.

**Independent Test**: Can be fully tested by completing task with invalid rrule and verifying service logs error and continues processing.

**Acceptance Scenarios**:

1. **Given** completed task has invalid rrule pattern, **When** service attempts to parse rrule, **Then** parsing fails with exception
2. **Given** rrule parsing fails, **When** exception is caught, **Then** service logs error with task_id and invalid rrule
3. **Given** error is logged, **When** service continues, **Then** service acknowledges event (no retry, no crash)
4. **Given** invalid rrule is encountered, **When** service processes event, **Then** service sends alert to monitoring system
5. **Given** service encounters invalid rrule, **When** processing continues, **Then** other recurring tasks are not affected

---

### User Story 5 - Monitor Recurring Task Creation Status (Priority: P2)

As a system, recurring task creation status is logged and monitored so that failures can be detected and resolved.

**Why this priority**: Important for reliability but not critical for MVP. Manual monitoring works initially.

**Independent Test**: Can be fully tested by completing recurring tasks and verifying creation status is logged correctly.

**Acceptance Scenarios**:

1. **Given** next instance is created successfully, **When** creation completes, **Then** success is logged with task_id, user_id, next_occurrence, and recurrence_count
2. **Given** instance creation fails, **When** failure occurs, **Then** failure is logged with error message and retry count
3. **Given** recurring series completes (COUNT or UNTIL reached), **When** completion is detected, **Then** series completion is logged
4. **Given** service is queried for metrics, **When** metrics endpoint is called, **Then** creation success rate, latency, and failure count are returned
5. **Given** creation success rate drops below 95%, **When** threshold is breached, **Then** alert is triggered for on-call team

---

### Edge Cases

- What happens when completed task has no rrule? → Service skips processing (not a recurring task) and acknowledges event
- What happens when rrule calculation fails? → Service logs error, acknowledges event (no retry), and sends alert
- What happens when task creation API fails? → Service retries 3 times with exponential backoff, then sends to DLQ
- What happens when duplicate event has different correlation_id? → Treated as new event (idempotency based on correlation_id + task_id)
- What happens when recurring service is down? → Kafka retains events, service processes backlog when restarted
- What happens when both COUNT and UNTIL are specified? → COUNT takes precedence (stop after N instances)
- What happens when next occurrence is in the past? → Service creates task with due_at in the past (user can see overdue task)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Service MUST subscribe to task-events topic for "completed" events
- **FR-002**: Service MUST process events within 5 seconds of receipt (p95)
- **FR-003**: Service MUST implement idempotent event handlers (detect duplicates via correlation_id + task_id)
- **FR-004**: Service MUST retry failed task creation 3 times with exponential backoff (1s, 2s, 4s)
- **FR-005**: Service MUST send failed events to dead letter queue after 3 retries
- **FR-006**: Service MUST acknowledge events only after successful processing or DLQ delivery
- **FR-007**: Service MUST parse rrule patterns using RFC 5545 compliant library
- **FR-008**: Service MUST calculate next occurrence date based on rrule pattern
- **FR-009**: Service MUST create new task with same title, description, rrule, priority, and tags as original
- **FR-010**: Service MUST set due_at of new task to calculated next occurrence
- **FR-011**: Service MUST increment recurrence_count of new task
- **FR-012**: Service MUST set parent_task_id of new task to original task_id
- **FR-013**: Service MUST respect COUNT limit (stop creating instances when recurrence_count >= COUNT)
- **FR-014**: Service MUST respect UNTIL limit (stop creating instances when next occurrence > UNTIL)
- **FR-015**: Service MUST handle invalid rrule patterns gracefully (log error, acknowledge event, no crash)
- **FR-016**: Service MUST skip processing for non-recurring tasks (tasks without rrule)
- **FR-017**: Service MUST use Dapr pub/sub for event consumption (not direct Kafka clients)
- **FR-018**: Service MUST run as Kubernetes pod with Dapr sidecar
- **FR-019**: Service MUST scale horizontally (multiple instances with consumer group load balancing)
- **FR-020**: Service MUST handle graceful shutdown (finish processing current events before terminating)

### Key Entities

- **Recurring Task**: Task with rrule pattern that repeats on schedule
- **rrule Pattern**: RFC 5545 recurrence rule (e.g., "FREQ=DAILY;COUNT=5")
- **Next Occurrence**: Calculated date/time for next task instance
- **recurrence_count**: Number of instances created so far
- **parent_task_id**: ID of original recurring task
- **Idempotency Key**: Unique identifier for deduplication (correlation_id + task_id)
- **Dead Letter Queue**: Kafka topic for failed events after max retries

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Next task instance is created within 5 seconds of completion event (p95)
- **SC-002**: Task creation success rate exceeds 99%
- **SC-003**: Duplicate events are detected and skipped 100% of the time
- **SC-004**: Failed task creations are retried 3 times before DLQ
- **SC-005**: Service processes 100 events/second minimum
- **SC-006**: Service scales horizontally to handle increased load
- **SC-007**: COUNT limits are respected 100% of the time
- **SC-008**: UNTIL limits are respected 100% of the time
- **SC-009**: Invalid rrule patterns are handled without service crashes
- **SC-010**: Service recovers from crashes without losing events (Kafka offset management)

## Scope *(mandatory)*

### In Scope

- Event consumption from task-events topic ("completed" events only)
- Idempotent event handling with deduplication
- rrule pattern parsing using RFC 5545 compliant library
- Next occurrence calculation based on rrule pattern
- Automatic task creation with same properties as original
- COUNT limit enforcement
- UNTIL limit enforcement
- Invalid rrule pattern handling
- Retry logic with exponential backoff (3 attempts)
- Dead letter queue for failed events
- Dapr pub/sub integration
- Kubernetes deployment with Dapr sidecar
- Horizontal scaling with consumer group load balancing
- Graceful shutdown handling
- Logging and metrics for monitoring

### Out of Scope

- Task creation API implementation - handled by backend MCP tools
- rrule pattern validation - handled by backend before saving
- User notification of recurring task creation - handled by notification service
- Recurring task editing - handled by frontend and backend
- Recurring task deletion - handled by backend
- Complex rrule patterns (BYSETPOS, WKST) - future enhancement
- Recurring task templates - future enhancement
- Recurring task history tracking - future enhancement

## Assumptions *(mandatory)*

1. **Kafka Topics Exist**: task-events topic is created before deployment
2. **Dapr Pub/Sub Configured**: pubsub.kafka Dapr component is deployed and working
3. **rrule Library Available**: Python-dateutil or similar library is available for rrule parsing
4. **Task Creation API Available**: Backend MCP tools provide API for creating tasks
5. **Database Supports Recurrence Fields**: Task model includes rrule, recurrence_count, parent_task_id columns
6. **Correlation IDs Unique**: Events include unique correlation_id for idempotency
7. **Consumer Group Configured**: Service uses dedicated consumer group for load balancing
8. **Dead Letter Queue Exists**: DLQ topic is created for failed events
9. **Metrics Endpoint Accessible**: Prometheus or similar monitoring tool can scrape metrics
10. **User Timezone Stored**: User timezone is stored for calculating next occurrence in user's local time

## Dependencies *(mandatory)*

### Internal Dependencies

- **Event-Driven Architecture**: Service depends on "completed" events from task-events topic (006-event-driven-architecture)
- **Dapr Pub/Sub Component**: Service requires pubsub.kafka component (005-dapr-components)
- **Advanced Features**: Service depends on rrule field in Task model (008-advanced-features)
- **Backend MCP Tools**: Service calls add_task tool to create new instances

### External Dependencies

- **Kafka/Redpanda**: Event streaming platform for pub/sub messaging
- **Dapr Runtime**: Dapr sidecar for event consumption
- **Kubernetes**: Container orchestration for service deployment
- **rrule Library**: Python-dateutil (backend) for recurrence calculations

## Non-Functional Requirements *(optional)*

### Performance

- Event processing latency: < 5 seconds (p95)
- Task creation latency: < 2 seconds (p95)
- Event throughput: 100 events/second minimum
- Horizontal scaling: Support up to 5 service instances
- Memory usage: < 256Mi per instance

### Reliability

- Task creation success rate: > 99%
- Event processing success rate: > 99.9%
- Automatic retry with exponential backoff (3 attempts)
- Dead letter queue for failed events
- Graceful shutdown (finish processing before terminating)
- Crash recovery (resume from last committed offset)

### Observability

- Structured logging for all events and task creations
- Metrics endpoint for monitoring (success rate, latency, failure count)
- Correlation IDs for distributed tracing
- Alert on creation success rate < 95%
- Alert on DLQ message count > 10

### Scalability

- Horizontal scaling with consumer group load balancing
- Independent scaling from other services
- Support up to 10,000 recurring tasks
- Support up to 1,000 task creations/hour

## Service Architecture

### Dapr Subscription Configuration

```json
[
  {
    "pubsubname": "kafka-pubsub",
    "topic": "task-events",
    "route": "/task-events"
  }
]
```

### Event Handler Flow

1. Dapr receives "completed" event from Kafka
2. Dapr delivers event to service via HTTP POST
3. Service checks idempotency (correlation_id + task_id)
4. If duplicate: Return 200 OK and skip processing
5. If new: Check if task has rrule pattern
6. If no rrule: Return 200 OK and skip (not recurring)
7. If has rrule: Parse rrule pattern
8. If parsing fails: Log error, return 200 OK (no retry)
9. If parsing succeeds: Calculate next occurrence
10. If COUNT/UNTIL limit reached: Log completion, return 200 OK
11. If limit not reached: Create new task via add_task API
12. If creation succeeds: Log success and return 200 OK
13. If creation fails: Raise exception (Dapr retries)
14. After 3 retries: Dapr sends to DLQ

### Idempotency Strategy

- **Idempotency Key**: `{correlation_id}:{task_id}`
- **Storage**: In-memory cache (Redis in production) with 24-hour TTL
- **Check**: Before processing, check if key exists in cache
- **Store**: After successful processing, store key in cache

### Retry Strategy

- **Attempt 1**: Immediate (0s delay)
- **Attempt 2**: 1 second delay
- **Attempt 3**: 2 seconds delay
- **Attempt 4**: 4 seconds delay
- **After 3 retries**: Send to DLQ

### Next Occurrence Calculation

```python
from dateutil.rrule import rrulestr
from datetime import datetime

def calculate_next_occurrence(rrule_str: str, completed_at: datetime) -> datetime:
    """Calculate next occurrence based on rrule pattern"""
    rrule = rrulestr(rrule_str, dtstart=completed_at)
    next_occurrence = rrule.after(completed_at)
    return next_occurrence
```

### Task Creation Logic

```python
async def create_next_instance(original_task: dict, next_occurrence: datetime):
    """Create next task instance with same properties"""
    new_task = {
        "title": original_task["title"],
        "description": original_task["description"],
        "rrule": original_task["rrule"],
        "priority": original_task["priority"],
        "tags": original_task["tags"],
        "due_at": next_occurrence.isoformat(),
        "recurrence_count": original_task["recurrence_count"] + 1,
        "parent_task_id": original_task["id"],
        "user_id": original_task["user_id"]
    }

    # Call add_task MCP tool via API
    response = await add_task_api(new_task)
    return response
```

### Metrics Exposed

- `recurring_tasks_created_total{status}` - Counter
- `recurring_task_creation_duration_seconds` - Histogram
- `events_processed_total{event_type, status}` - Counter
- `dlq_messages_total{topic}` - Counter
- `idempotency_cache_hits_total` - Counter
- `rrule_parsing_errors_total` - Counter

## Deployment Configuration

### Kubernetes Resources

- **Deployment**: recurring-task-service with Dapr sidecar
- **Service**: ClusterIP for internal communication
- **ConfigMap**: Service configuration (Kafka topics, retry settings)
- **Secret**: Backend API credentials
- **HPA**: Horizontal Pod Autoscaler (min 2, max 5 replicas)

### Dapr Annotations

```yaml
dapr.io/enabled: "true"
dapr.io/app-id: "recurring-task-service"
dapr.io/app-port: "8000"
dapr.io/log-level: "info"
```

### Resource Limits

- **Requests**: 100m CPU, 128Mi memory
- **Limits**: 500m CPU, 256Mi memory

### Health Checks

- **Liveness**: `/health` endpoint (checks service is running)
- **Readiness**: `/ready` endpoint (checks Dapr sidecar is ready)
- **Startup**: `/startup` endpoint (checks service initialization complete)
