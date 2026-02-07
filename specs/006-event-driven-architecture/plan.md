# Implementation Plan: Event-Driven Architecture

**Feature**: Event-Driven Architecture with Kafka/Redpanda
**Spec**: [specs/006-event-driven-architecture/spec.md](./spec.md)
**Branch**: `006-event-driven-architecture`
**Created**: 2026-02-06

## Technical Context

### What We're Building
Event-driven architecture for Phase V, enabling:
- **Event Publishing**: MCP tools publish events on all CRUD operations (create, update, complete, delete)
- **Event Consumption**: Microservices consume events for notifications, recurring tasks, audit logging
- **Event Schema**: Standardized JSON format with versioning
- **Reliability**: Non-blocking publishing, idempotent handlers, retry logic, dead letter queue

### Technology Stack
- **Event Streaming**: Kafka/Redpanda via Dapr pub/sub
- **Event Publishing**: Dapr HTTP API (localhost:3500)
- **Event Schema**: JSON with event_type, task_id, user_id, task_data, timestamp, correlation_id
- **Backend**: Python FastAPI with httpx for async HTTP calls
- **Microservices**: Python FastAPI for event consumers

### Key Technical Decisions

**Decision 1: Event Publishing Method**
- **Choice**: Dapr HTTP API (not direct Kafka client)
- **Rationale**: Decouples application from Kafka, enables component swapping, built-in retry/circuit breaking
- **Alternatives**: Direct Kafka client (kafka-python, confluent-kafka)
- **Tradeoffs**: Dapr dependency vs direct control, abstraction vs performance

**Decision 2: Event Publishing Pattern**
- **Choice**: Non-blocking (fire-and-forget with error logging)
- **Rationale**: Don't block user operations on event delivery, maintain low latency
- **Alternatives**: Blocking (wait for acknowledgment), transactional outbox pattern
- **Tradeoffs**: Eventual consistency vs guaranteed delivery, latency vs reliability

**Decision 3: Event Schema Format**
- **Choice**: Standardized JSON with required fields (event_type, task_id, user_id, timestamp, correlation_id)
- **Rationale**: Human-readable, flexible, supports versioning, easy to debug
- **Alternatives**: Avro, Protobuf, custom binary format
- **Tradeoffs**: Schema evolution vs performance, readability vs size

**Decision 4: Idempotency Strategy**
- **Choice**: Correlation ID + Task ID as idempotency key
- **Rationale**: Unique per event, enables duplicate detection, supports distributed tracing
- **Alternatives**: Event ID only, timestamp-based, database deduplication
- **Tradeoffs**: Memory overhead vs reliability, complexity vs simplicity

**Decision 5: Retry Strategy**
- **Choice**: 3 retries with exponential backoff (1s, 2s, 4s)
- **Rationale**: Balance between reliability and latency, standard pattern
- **Alternatives**: Fixed delay, no retries, infinite retries
- **Tradeoffs**: Retry budget vs failure handling, latency vs success rate

**Decision 6: Dead Letter Queue**
- **Choice**: Separate Kafka topic (task-events-dlq) for failed events
- **Rationale**: Preserve failed events for manual review, prevent data loss
- **Alternatives**: Log only, database table, external service
- **Tradeoffs**: Storage cost vs data preservation, manual vs automated recovery

### Dependencies
- **External**: Dapr pub/sub component (005-dapr-components), Kafka topics created
- **Internal**: MCP tools (backend), microservices (009, 010)
- **Blocking**: Dapr control plane installed, pubsub.kafka component deployed

### Unknowns & Research Needed
- ✅ Dapr publish endpoint format (confirmed: POST /v1.0/publish/{pubsub-name}/{topic})
- ✅ Event publishing timeout (5 seconds recommended)
- ✅ Correlation ID generation (UUID v4)
- ✅ Idempotency cache storage (in-memory with TTL, Redis for production)

## Constitution Check

### Principle Compliance

**I. Spec-Driven Development**: ✅ PASS
- Comprehensive specification exists at specs/006-event-driven-architecture/spec.md
- All 5 user stories defined with acceptance criteria
- 20 functional requirements documented

**II. Prompt History Records**: ✅ PASS
- PHR created: history/prompts/event-driven-architecture/1-create-event-driven-architecture-specification.spec.prompt.md

**III. Architecture Decision Records**: ⚠️ PENDING
- Significant decisions identified (event publishing method, schema format, idempotency strategy)
- Recommendation: Create ADR for "Event-Driven Architecture Patterns and Reliability"

**IV. Technology Stack Compliance**: ✅ PASS
- Kafka/Redpanda for event streaming as mandated
- Dapr pub/sub for event publishing and consumption
- Python FastAPI for backend and microservices
- Event-driven architecture standards followed

**V. Test-First Development**: ✅ APPLICABLE
- Unit tests for event publishing logic
- Integration tests for event consumption
- End-to-end tests for complete event flow
- Idempotency tests for duplicate handling

**VI. Clean Code and Simplicity**: ✅ PASS
- Simple event publisher utility
- Standardized event schema
- Minimal code changes to MCP tools
- Reusable event consumer pattern

**VII. Human as Tool Strategy**: ✅ PASS
- No ambiguous requirements remain
- All technical decisions documented with rationale

**VIII. Monorepo Organization**: ✅ PASS
- Event publisher in backend/src/events/
- Event consumers in services/*/src/
- Event schema documented in specs/

### Phase V Specific Compliance

**Event-Driven Architecture Standards**: ✅ PASS
- All task CRUD operations publish events
- Event producers: MCP tools
- Event consumers: Notification Service, Recurring Task Service
- Event schema: Standardized JSON with required fields
- Event types: created, updated, completed, deleted, reminder
- Dapr HTTP API for event publishing
- Non-blocking event publishing

**Dapr Integration Standards**: ✅ PASS
- Pub/sub via Dapr HTTP API
- Component-based configuration
- Sidecar pattern for all services
- Built-in retry and circuit breaking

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
- Dapr pub/sub supports Kafka/Redpanda
- httpx library supports async HTTP calls
- Event schema is simple and extensible
- Idempotency pattern is well-established

**Gate 4: Dependency Clarity**: ✅ PASS
- Dapr pub/sub component must be deployed first
- Kafka topics must be created before publishing
- Microservices must implement subscription endpoints

## Phase 0: Research & Decisions

### Research Completed

**R1: Dapr Pub/Sub API**
- **Finding**: Dapr provides HTTP API for publishing events
- **Endpoint**: `POST http://localhost:3500/v1.0/publish/{pubsub-name}/{topic}`
- **Headers**: `Content-Type: application/json`
- **Response**: 204 No Content on success, error on failure
- **Timeout**: Configurable, 5 seconds recommended

**R2: Event Schema Best Practices**
- **Finding**: Standardized schema improves interoperability and debugging
- **Required Fields**: event_type, task_id, user_id, timestamp, correlation_id
- **Optional Fields**: task_data (full task object), metadata
- **Versioning**: Include version field for schema evolution
- **Timestamps**: ISO 8601 format in UTC

**R3: Idempotency Patterns**
- **Finding**: Correlation ID + Task ID provides unique idempotency key
- **Storage**: In-memory cache with TTL (24 hours), Redis for production
- **Check**: Before processing, check if key exists in cache
- **Store**: After successful processing, store key in cache
- **Cleanup**: Automatic expiration via TTL

**R4: Retry Strategies**
- **Finding**: Exponential backoff balances reliability and latency
- **Pattern**: 3 retries with delays: 1s, 2s, 4s
- **Total Time**: Max 7 seconds for all retries
- **Failure Handling**: After 3 retries, send to dead letter queue
- **Logging**: Log each retry attempt with correlation ID

### Decisions Finalized

**D1: Event Publisher Implementation**
- **Decision**: Create reusable event publisher utility in backend
- **Location**: `backend/src/events/publisher.py`
- **Interface**: `async def publish_event(event_type, task_id, user_id, task_data)`
- **Rationale**: DRY principle, consistent event publishing across MCP tools

**D2: Event Schema Validation**
- **Decision**: Validate event schema before publishing
- **Implementation**: Pydantic model for event schema
- **Validation**: Required fields, data types, format
- **Rationale**: Fail fast, prevent invalid events in Kafka

**D3: Non-Blocking Publishing**
- **Decision**: Don't raise exceptions on publishing failures
- **Implementation**: Try-except block, log errors, continue execution
- **Rationale**: User operations should not fail due to event publishing issues
- **Monitoring**: Track publishing failures via metrics

**D4: Correlation ID Generation**
- **Decision**: Generate UUID v4 for each event
- **Implementation**: `str(uuid.uuid4())`
- **Propagation**: Include in all logs and traces
- **Rationale**: Standard format, globally unique, supports distributed tracing

**D5: Event Consumer Pattern**
- **Decision**: Standardized consumer pattern for all microservices
- **Components**: Subscription endpoint, idempotency check, event handler, error handling
- **Rationale**: Consistent pattern, easier to maintain, reusable code

## Phase 1: Design & Contracts

### Event Schema

**Standard Event Structure**:
```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, Any

class TaskEvent(BaseModel):
    event_type: str  # created, updated, completed, deleted, reminder
    task_id: int
    user_id: str
    task_data: Dict[str, Any]  # Full task object
    timestamp: datetime  # ISO 8601 UTC
    correlation_id: str  # UUID v4
    version: str = "1.0"  # Schema version
```

**Event Types**:
- `created`: Task created via add_task
- `updated`: Task updated via update_task
- `completed`: Task marked complete via complete_task
- `deleted`: Task deleted via delete_task
- `reminder`: Reminder notification for task due soon

**Example Event**:
```json
{
  "event_type": "created",
  "task_id": 123,
  "user_id": "user-uuid",
  "task_data": {
    "title": "Task title",
    "description": "Task description",
    "completed": false,
    "priority": "high",
    "tags": ["work", "urgent"],
    "due_at": "2026-02-10T15:00:00Z",
    "rrule": "FREQ=DAILY;COUNT=5"
  },
  "timestamp": "2026-02-06T10:30:00Z",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
  "version": "1.0"
}
```

### Event Publisher Implementation

**Publisher Utility** (`backend/src/events/publisher.py`):
```python
import httpx
import uuid
import logging
from datetime import datetime
from typing import Dict, Any

logger = logging.getLogger(__name__)

DAPR_HTTP_PORT = 3500
PUBSUB_NAME = "kafka-pubsub"
TOPIC_NAME = "task-events"
PUBLISH_TIMEOUT = 5.0

async def publish_task_event(
    event_type: str,
    task_id: int,
    user_id: str,
    task_data: Dict[str, Any]
) -> bool:
    """
    Publish task event to Kafka via Dapr (non-blocking).

    Returns True if published successfully, False otherwise.
    Does not raise exceptions - logs errors instead.
    """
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
        async with httpx.AsyncClient(timeout=PUBLISH_TIMEOUT) as client:
            response = await client.post(
                f"http://localhost:{DAPR_HTTP_PORT}/v1.0/publish/{PUBSUB_NAME}/{TOPIC_NAME}",
                json=event
            )
            response.raise_for_status()

            logger.info(
                f"Event published: {event_type}",
                extra={
                    "correlation_id": event["correlation_id"],
                    "task_id": task_id,
                    "user_id": user_id
                }
            )
            return True

    except httpx.TimeoutException:
        logger.error(
            f"Event publishing timeout: {event_type}",
            extra={"event": event}
        )
        return False

    except httpx.HTTPStatusError as e:
        logger.error(
            f"Event publishing failed: {event_type} - {e.response.status_code}",
            extra={"event": event, "error": str(e)}
        )
        return False

    except Exception as e:
        logger.error(
            f"Event publishing error: {event_type}",
            extra={"event": event, "error": str(e)}
        )
        return False
```

### MCP Tool Integration

**add_task Tool Update**:
```python
async def add_task(title: str, description: str = None, **kwargs):
    # Create task in database
    task = Task(
        title=title,
        description=description,
        user_id=user_id,
        **kwargs
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    # Publish event (non-blocking)
    await publish_task_event(
        event_type="created",
        task_id=task.id,
        user_id=user_id,
        task_data=task.dict()
    )

    return task
```

**complete_task Tool Update**:
```python
async def complete_task(task_id: int):
    # Update task in database
    task = session.get(Task, task_id)
    task.completed = True
    task.updated_at = datetime.utcnow()
    session.commit()
    session.refresh(task)

    # Publish event (non-blocking)
    await publish_task_event(
        event_type="completed",
        task_id=task.id,
        user_id=task.user_id,
        task_data=task.dict()
    )

    return task
```

### Event Consumer Pattern

**Subscription Endpoint** (`/dapr/subscribe`):
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/dapr/subscribe")
def subscribe():
    """Define Dapr subscriptions"""
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/task-events"
    }]
```

**Event Handler with Idempotency**:
```python
from fastapi import FastAPI, HTTPException
import logging

app = FastAPI()
logger = logging.getLogger(__name__)

# In-memory idempotency cache (use Redis in production)
processed_events = set()

@app.post("/task-events")
async def handle_task_event(event: dict):
    """Handle task events with idempotency"""
    correlation_id = event.get("correlation_id")
    task_id = event.get("task_id")
    event_type = event.get("event_type")

    # Create idempotency key
    idempotency_key = f"{correlation_id}:{task_id}"

    # Check if already processed
    if idempotency_key in processed_events:
        logger.info(f"Duplicate event skipped: {idempotency_key}")
        return {"status": "SUCCESS"}

    try:
        # Process event
        await process_event(event)

        # Mark as processed
        processed_events.add(idempotency_key)

        logger.info(
            f"Event processed: {event_type}",
            extra={"correlation_id": correlation_id, "task_id": task_id}
        )
        return {"status": "SUCCESS"}

    except Exception as e:
        logger.error(
            f"Event processing failed: {event_type}",
            extra={"event": event, "error": str(e)}
        )
        raise HTTPException(status_code=500, detail=str(e))
```

### Validation Rules

**Event Schema Validation**:
```python
from pydantic import BaseModel, validator
from datetime import datetime

class TaskEvent(BaseModel):
    event_type: str
    task_id: int
    user_id: str
    task_data: dict
    timestamp: datetime
    correlation_id: str
    version: str = "1.0"

    @validator('event_type')
    def validate_event_type(cls, v):
        valid_types = ['created', 'updated', 'completed', 'deleted', 'reminder']
        if v not in valid_types:
            raise ValueError(f'Invalid event_type: {v}')
        return v

    @validator('task_id')
    def validate_task_id(cls, v):
        if v <= 0:
            raise ValueError('task_id must be positive')
        return v

    @validator('correlation_id')
    def validate_correlation_id(cls, v):
        # Basic UUID format check
        if len(v) != 36:
            raise ValueError('Invalid correlation_id format')
        return v
```

## Phase 2: Implementation Tasks

### Task Breakdown

**Event Publisher Tasks**:
1. Create event publisher utility module
2. Implement publish_task_event function
3. Add event schema validation with Pydantic
4. Add correlation ID generation
5. Add error handling and logging
6. Write unit tests for publisher
7. Write integration tests for Dapr publishing

**MCP Tool Integration Tasks**:
8. Update add_task to publish "created" events
9. Update update_task to publish "updated" events
10. Update complete_task to publish "completed" events
11. Update delete_task to publish "deleted" events
12. Ensure all tools include full task_data in events
13. Write integration tests for event publishing in tools

**Event Consumer Pattern Tasks**:
14. Create event consumer template/example
15. Implement subscription endpoint (/dapr/subscribe)
16. Implement idempotency checking logic
17. Implement event handler with error handling
18. Add structured logging for events
19. Write unit tests for consumer pattern

**Idempotency Implementation Tasks**:
20. Design idempotency key format
21. Implement in-memory cache for development
22. Document Redis integration for production
23. Add TTL for cache entries (24 hours)
24. Write tests for duplicate detection

**Retry and DLQ Tasks**:
25. Configure Dapr retry policy (3 attempts, exponential backoff)
26. Create dead letter queue topic (task-events-dlq)
27. Implement DLQ monitoring and alerting
28. Document DLQ processing procedures
29. Write tests for retry behavior

**Documentation Tasks**:
30. Document event schema with examples
31. Document event publishing patterns
32. Document event consumption patterns
33. Create troubleshooting guide
34. Document monitoring and observability

### Dependencies Between Tasks
- Tasks 1-7 (Publisher) must complete before MCP tool integration
- Tasks 8-13 (MCP Tools) depend on publisher utility
- Tasks 14-19 (Consumer Pattern) can run in parallel with publisher
- Tasks 20-24 (Idempotency) can run in parallel with consumer pattern
- Tasks 25-29 (Retry/DLQ) depend on Dapr configuration
- Tasks 30-34 (Documentation) can run in parallel with implementation

### Estimated Complexity
- **Event Publisher**: Medium (async HTTP, error handling, validation)
- **MCP Tool Integration**: Low (simple function calls to publisher)
- **Event Consumer Pattern**: Medium (idempotency, error handling)
- **Idempotency**: Medium (cache management, TTL)
- **Retry/DLQ**: Low (Dapr configuration)
- **Documentation**: Medium (comprehensive examples needed)

## Next Steps

1. **Create ADR**: Document event-driven architecture decisions
2. **Run `/sp.tasks`**: Generate detailed task list with test cases
3. **Implement Publisher**: Create event publisher utility
4. **Update MCP Tools**: Add event publishing to all CRUD operations
5. **Create Consumer Template**: Build reusable event consumer pattern
6. **Test End-to-End**: Verify events flow from publisher to consumer
7. **Deploy Microservices**: Implement notification and recurring services
8. **Monitor Events**: Set up logging and metrics for event flow

## Success Criteria

- ✅ Event publisher utility created and tested
- ✅ All MCP tools publish events on CRUD operations
- ✅ Event schema validated before publishing
- ✅ Non-blocking publishing working (no user impact on failures)
- ✅ Event consumer pattern documented and tested
- ✅ Idempotency working (duplicates detected and skipped)
- ✅ Retry logic configured (3 attempts with exponential backoff)
- ✅ Dead letter queue created and monitored
- ✅ End-to-end event flow tested
- ✅ Documentation complete and accurate
- ✅ Ready for microservice implementation

## Notes

- Event publishing is non-blocking to maintain low latency
- Correlation IDs enable distributed tracing across services
- Idempotency prevents duplicate processing of events
- Dead letter queue preserves failed events for manual review
- Event schema versioning supports future evolution
- Dapr abstraction enables component swapping (Kafka → RabbitMQ)
- All events include full task_data for consumer convenience
- Structured logging with correlation IDs for debugging
