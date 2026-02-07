# Feature Specification: Event-Driven Architecture with Kafka

**Feature Branch**: `006-event-driven-architecture`
**Created**: 2026-02-05
**Status**: Draft
**Input**: User description: "Create comprehensive event-driven architecture specification for Phase V Todo application: Event-Driven Architecture with Kafka/Redpanda"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Automatic Event Publishing on Task Creation (Priority: P1)

As a backend developer, when I create a task via MCP tool, the system automatically publishes a "created" event to Kafka after successful database operation.

**Why this priority**: Foundation for event-driven architecture. All downstream services depend on receiving task events.

**Independent Test**: Can be fully tested by creating a task via add_task MCP tool and verifying "created" event appears in task-events Kafka topic within 100ms.

**Acceptance Scenarios**:

1. **Given** task is created successfully in database, **When** add_task MCP tool completes, **Then** "created" event is published to task-events topic with event_type="created"
2. **Given** event publishing succeeds, **When** event is published, **Then** event includes task_id, user_id, task_data, timestamp, and correlation_id
3. **Given** event publishing fails, **When** failure occurs, **Then** failure is logged but does not crash service or rollback database transaction
4. **Given** event is published, **When** publishing completes, **Then** publishing latency is under 100ms (p95)

---

### User Story 2 - Event Consumption for Notifications (Priority: P1)

As a notification service, I receive task events from Kafka and send notifications to users when tasks are created, updated, or completed.

**Why this priority**: Core functionality for user engagement. Users need to know when tasks change.

**Independent Test**: Can be fully tested by publishing test event to task-events topic and verifying notification service receives and processes it.

**Acceptance Scenarios**:

1. **Given** "created" event is published to task-events, **When** notification service receives event, **Then** service sends creation notification to user
2. **Given** "completed" event is published, **When** notification service receives event, **Then** service sends completion notification to user
3. **Given** notification service processes event successfully, **When** processing completes, **Then** service acknowledges event and Kafka commits offset
4. **Given** notification service fails to process event, **When** failure occurs, **Then** service retries 3 times with exponential backoff before sending to dead letter queue
5. **Given** duplicate event is received, **When** service processes event, **Then** service detects duplicate via idempotency key and skips processing

---

### User Story 3 - Recurring Task Creation on Completion (Priority: P1)

As a recurring task service, I receive "completed" events from Kafka and automatically create the next task instance for recurring tasks.

**Why this priority**: Critical for recurring task functionality. Without this, recurring tasks don't work.

**Independent Test**: Can be fully tested by completing a recurring task and verifying next instance is created automatically.

**Acceptance Scenarios**:

1. **Given** task with rrule is completed, **When** recurring service receives "completed" event, **Then** service calculates next occurrence and creates new task
2. **Given** next task is created, **When** creation completes, **Then** new task has same title, description, and rrule as original
3. **Given** recurring service fails to create next task, **When** failure occurs, **Then** service retries 3 times before sending to dead letter queue
4. **Given** completed task is not recurring, **When** recurring service receives event, **Then** service ignores event (no action taken)

---

### User Story 4 - Scheduled Reminder Event Publishing (Priority: P2)

As a system, reminder checks are triggered every 5 minutes via Dapr cron, and reminder events are published to task-reminders topic for tasks due soon.

**Why this priority**: Required for reminder functionality but not blocking for basic event-driven architecture.

**Independent Test**: Can be fully tested by creating task with due date, waiting for cron trigger, and verifying reminder event is published.

**Acceptance Scenarios**:

1. **Given** cron triggers every 5 minutes, **When** backend checks for tasks due within 15 minutes, **Then** backend publishes "reminder" event for each task
2. **Given** reminder event is published to task-reminders topic, **When** notification service receives event, **Then** service sends reminder notification to user
3. **Given** task has already been reminded, **When** cron checks again, **Then** backend does not publish duplicate reminder event
4. **Given** no tasks are due soon, **When** cron triggers, **Then** no reminder events are published

---

### User Story 5 - Audit Logging via Event Consumption (Priority: P2)

As an audit service, I receive all task events from Kafka and log them for compliance and debugging purposes.

**Why this priority**: Important for compliance but not critical for MVP functionality.

**Independent Test**: Can be fully tested by performing task operations and verifying all events are logged by audit service.

**Acceptance Scenarios**:

1. **Given** any task event is published, **When** audit service receives event, **Then** service logs event with timestamp, user_id, event_type, and task_data
2. **Given** audit service logs event, **When** logging completes, **Then** service acknowledges event and Kafka commits offset
3. **Given** audit service is temporarily down, **When** service restarts, **Then** service resumes consuming from last committed offset (no events lost)
4. **Given** audit log storage fails, **When** failure occurs, **Then** service retries logging before sending to dead letter queue

---

### Edge Cases

- What happens when Kafka is unavailable during event publishing? → Event publishing fails, error is logged, service continues (non-blocking)
- What happens when consumer processes same event twice? → Idempotent handler detects duplicate via correlation_id and skips processing
- What happens when event schema is invalid? → Event validation fails before publishing, error is logged, event is not published
- What happens when consumer fails to process event after 3 retries? → Event is sent to dead letter queue for manual review
- What happens when multiple consumers subscribe to same topic? → Each consumer has its own consumer group, all receive events independently
- What happens when event publishing times out after 5 seconds? → Publishing fails, error is logged, service continues
- What happens when dead letter queue is full? → Oldest messages are dropped (configurable retention policy)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST publish events to task-events topic for all task CRUD operations (created, updated, completed, deleted)
- **FR-002**: System MUST publish events AFTER successful database operations (not before)
- **FR-003**: Event publishing MUST be non-blocking (failures logged, not raised)
- **FR-004**: All events MUST follow standardized JSON schema with: event_type, task_id, user_id, task_data, timestamp, correlation_id
- **FR-005**: All timestamps MUST use ISO 8601 format in UTC
- **FR-006**: System MUST publish events via Dapr HTTP API (not direct Kafka clients)
- **FR-007**: Event publishing MUST timeout after 5 seconds
- **FR-008**: System MUST include correlation_id in all events for distributed tracing
- **FR-009**: Consumers MUST implement idempotent event handlers (handle duplicates gracefully)
- **FR-010**: Consumers MUST use at-least-once delivery semantics
- **FR-011**: Consumers MUST retry failed events 3 times with exponential backoff
- **FR-012**: Failed events MUST be sent to dead letter queue after 3 retries
- **FR-013**: Each microservice MUST use its own consumer group for event consumption
- **FR-014**: System MUST publish reminder events to task-reminders topic for tasks due within 15 minutes
- **FR-015**: System MUST publish sync events to task-updates topic for real-time client updates
- **FR-016**: All events MUST be validated against schema before publishing
- **FR-017**: Event publishing failures MUST NOT crash the service
- **FR-018**: Event publishing failures MUST NOT rollback database transactions
- **FR-019**: Consumers MUST log all received events with structured logging
- **FR-020**: System MUST support event versioning for schema evolution

### Key Entities

- **Event**: Message published to Kafka topic with standardized schema
- **task-events Topic**: Kafka topic for all task CRUD operations
- **task-reminders Topic**: Kafka topic for scheduled reminder notifications
- **task-updates Topic**: Kafka topic for real-time client synchronization
- **Event Schema**: Standardized JSON structure for all events
- **Event Producer**: Service that publishes events (backend MCP tools)
- **Event Consumer**: Service that subscribes to and processes events (notification-service, recurring-service, audit-service)
- **Consumer Group**: Kafka consumer group for each microservice
- **Dead Letter Queue**: Kafka topic for failed events after retries
- **Correlation ID**: Unique identifier for distributed tracing across services

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Events are published within 100ms of database operation completion (p95)
- **SC-002**: Consumers receive events within 500ms of publication (end-to-end latency)
- **SC-003**: 100% of task CRUD operations publish events successfully
- **SC-004**: Event publishing success rate exceeds 99.9%
- **SC-005**: Failed events are retried 3 times before dead letter queue
- **SC-006**: Zero service crashes due to event publishing failures
- **SC-007**: All events include correlation IDs for distributed tracing
- **SC-008**: Duplicate events are detected and skipped by consumers (idempotency)
- **SC-009**: Event schema validation catches 100% of invalid events before publishing
- **SC-010**: Dead letter queue contains less than 0.1% of total events

## Scope *(mandatory)*

### In Scope

- Event schema definition for task-events, task-reminders, task-updates topics
- Event publishing logic in MCP tools (add_task, update_task, complete_task, delete_task)
- Event publishing via Dapr HTTP API
- Event validation before publishing
- Non-blocking event publishing with error logging
- Correlation ID generation and propagation
- Event consumption patterns for microservices
- Idempotent event handler implementation
- Retry logic with exponential backoff
- Dead letter queue for failed events
- Consumer group configuration for each microservice
- Structured logging for all events
- Event versioning strategy

### Out of Scope

- Kafka/Redpanda cluster provisioning (assumed to exist)
- Kafka topic creation (handled separately)
- Dapr pub/sub component configuration (separate feature: 005-dapr-components)
- Microservice implementation (separate features)
- Monitoring and alerting setup (separate feature)
- Event replay functionality (future enhancement)
- Event schema registry (future enhancement)
- Exactly-once delivery semantics (using at-least-once)

## Assumptions *(mandatory)*

1. **Kafka Topics Exist**: task-events, task-reminders, task-updates topics are created before deployment
2. **Dapr Pub/Sub Configured**: pubsub.kafka Dapr component is deployed and working
3. **Database Operations Succeed**: Events are only published after successful database operations
4. **Network Reliability**: Network between services and Kafka is generally reliable
5. **Consumer Groups Configured**: Each microservice has its own consumer group
6. **Dead Letter Queue Exists**: DLQ topic is created for failed events
7. **Correlation ID Generation**: Services can generate unique correlation IDs (UUID)
8. **Event Schema Documented**: Event schema is documented and shared across services
9. **Retry Budget**: Services have sufficient resources for retry logic
10. **Idempotency Keys**: Events include sufficient data for idempotency checks (correlation_id, task_id)

## Dependencies *(mandatory)*

### Internal Dependencies

- **Dapr Pub/Sub Component**: Event publishing requires pubsub.kafka component (005-dapr-components)
- **MCP Tools**: Event publishing integrated into existing MCP tools
- **Database Operations**: Events published after successful database operations
- **Microservices**: Event consumers require notification-service, recurring-service, audit-service

### External Dependencies

- **Kafka/Redpanda**: Event streaming platform for pub/sub messaging
- **Dapr Runtime**: Dapr sidecar for event publishing and consumption
- **Kubernetes**: Container orchestration for microservices

## Non-Functional Requirements *(optional)*

### Performance

- Event publishing latency: < 100ms (p95)
- End-to-end event delivery: < 500ms (p95)
- Event throughput: 1000 events/second minimum
- Consumer processing latency: < 200ms per event
- Dead letter queue processing: < 1 minute for manual review

### Reliability

- Event publishing success rate: > 99.9%
- At-least-once delivery guarantee
- Automatic retry with exponential backoff (3 attempts)
- Dead letter queue for failed events
- Consumer offset management for crash recovery

### Scalability

- Horizontal scaling of event consumers
- Consumer group load balancing
- Topic partitioning for parallel processing
- Independent scaling of producers and consumers

### Observability

- Structured logging for all events
- Correlation IDs for distributed tracing
- Event publishing metrics (success rate, latency)
- Consumer processing metrics (lag, throughput)
- Dead letter queue monitoring

## Event Schema Specification

### Standard Event Structure

```json
{
  "event_type": "created|updated|completed|deleted|reminder|sync",
  "task_id": 123,
  "user_id": "user-uuid",
  "task_data": {
    "title": "Task title",
    "description": "Task description",
    "completed": false,
    "due_at": "2026-02-10T15:00:00Z",
    "rrule": "FREQ=DAILY;COUNT=5"
  },
  "timestamp": "2026-02-05T10:30:00Z",
  "correlation_id": "uuid-v4",
  "version": "1.0"
}
```

### Event Types

- **created**: Task created via add_task
- **updated**: Task updated via update_task
- **completed**: Task marked complete via complete_task
- **deleted**: Task deleted via delete_task
- **reminder**: Reminder notification for task due soon
- **sync**: Real-time sync event for client updates

### Event Validation Rules

- event_type: Required, must be one of defined types
- task_id: Required, must be positive integer
- user_id: Required, must be non-empty string
- task_data: Required, must be valid JSON object
- timestamp: Required, must be ISO 8601 UTC format
- correlation_id: Required, must be UUID v4
- version: Required, must be semantic version (e.g., "1.0")

## Event Publishing Pattern

### Publishing Flow

1. MCP tool performs database operation (create, update, complete, delete)
2. Database operation succeeds and commits
3. MCP tool generates event with correlation_id
4. MCP tool validates event against schema
5. MCP tool publishes event via Dapr HTTP API with 5-second timeout
6. If publishing succeeds: Log success and continue
7. If publishing fails: Log error and continue (non-blocking)

### Publishing Code Example

```python
import httpx
import uuid
from datetime import datetime

async def publish_task_event(event_type: str, task_id: int, user_id: str, task_data: dict):
    """Publish task event to Kafka via Dapr (non-blocking)"""
    event = {
        "event_type": event_type,
        "task_id": task_id,
        "user_id": user_id,
        "task_data": task_data,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "correlation_id": str(uuid.uuid4()),
        "version": "1.0"
    }

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(
                "http://localhost:3500/v1.0/publish/kafka-pubsub/task-events",
                json=event
            )
            response.raise_for_status()
            logger.info(f"Event published: {event_type}", extra={"correlation_id": event["correlation_id"]})
    except Exception as e:
        logger.error(f"Event publishing failed: {e}", extra={"event": event})
        # Non-blocking: do not raise, continue execution
```

## Event Consumption Pattern

### Consumption Flow

1. Consumer defines Dapr subscription endpoint (`/dapr/subscribe`)
2. Dapr subscribes consumer to configured topics
3. Dapr receives event from Kafka
4. Dapr delivers event to consumer via HTTP POST
5. Consumer checks idempotency (correlation_id + task_id)
6. If duplicate: Return 200 OK and skip processing
7. If new: Process event and return 200 OK
8. If processing fails: Return error, Dapr retries with backoff
9. After 3 retries: Dapr sends event to dead letter queue

### Consumption Code Example

```python
from fastapi import FastAPI
import logging

app = FastAPI()
processed_events = set()  # In-memory idempotency cache (use Redis in production)

@app.get("/dapr/subscribe")
def subscribe():
    """Define Dapr subscriptions"""
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/task-events"
    }]

@app.post("/task-events")
async def handle_task_event(event: dict):
    """Handle task events with idempotency"""
    correlation_id = event.get("correlation_id")
    task_id = event.get("task_id")
    idempotency_key = f"{correlation_id}:{task_id}"

    # Check idempotency
    if idempotency_key in processed_events:
        logger.info(f"Duplicate event skipped: {idempotency_key}")
        return {"status": "SUCCESS"}

    try:
        # Process event
        await process_event(event)

        # Mark as processed
        processed_events.add(idempotency_key)

        logger.info(f"Event processed: {event['event_type']}", extra={"correlation_id": correlation_id})
        return {"status": "SUCCESS"}
    except Exception as e:
        logger.error(f"Event processing failed: {e}", extra={"event": event})
        raise  # Dapr will retry
```

## Dead Letter Queue Handling

### DLQ Topic

- **Topic Name**: task-events-dlq
- **Purpose**: Store events that failed after 3 retries
- **Retention**: 7 days
- **Monitoring**: Alert when DLQ has > 10 messages

### DLQ Processing

1. Monitor DLQ for failed events
2. Investigate failure reason (logs, correlation_id)
3. Fix underlying issue (code bug, data issue)
4. Manually replay event or discard if invalid
5. Track DLQ metrics for system health
