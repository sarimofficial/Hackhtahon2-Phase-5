# Event Consumption Patterns

## Overview

This document describes patterns and best practices for consuming events from Kafka in the Todo application's microservices.

## Consumption Architecture

```
Kafka/Redpanda → Dapr Sidecar → Microservice Event Handler
```

## Core Consumption Pattern

### Dapr Subscription Model

**Pattern:**
```python
from fastapi import FastAPI, Request

app = FastAPI()

# 1. Define subscription endpoint
@app.get("/dapr/subscribe")
async def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/task-events"
    }]

# 2. Define event handler endpoint
@app.post("/task-events")
async def handle_task_event(request: Request):
    event = await request.json()

    # Check idempotency
    if await is_duplicate(event):
        return {"status": "SUCCESS", "reason": "duplicate"}

    # Process event
    await process_event(event)

    # Mark as processed
    await mark_processed(event)

    return {"status": "SUCCESS"}
```

**Key Characteristics:**
- Dapr manages Kafka consumer
- HTTP-based event delivery
- Automatic retry on failure
- Consumer group isolation

## Subscription Configuration

### Basic Subscription

```python
@app.get("/dapr/subscribe")
async def subscribe():
    """Tell Dapr which topics to subscribe to."""
    return [{
        "pubsubname": "kafka-pubsub",  # Dapr component name
        "topic": "task-events",         # Kafka topic
        "route": "/task-events"         # Handler endpoint
    }]
```

### Multiple Topics

```python
@app.get("/dapr/subscribe")
async def subscribe():
    """Subscribe to multiple topics."""
    return [
        {
            "pubsubname": "kafka-pubsub",
            "topic": "task-events",
            "route": "/task-events"
        },
        {
            "pubsubname": "kafka-pubsub",
            "topic": "task-reminders",
            "route": "/task-reminders"
        }
    ]
```

### Advanced Configuration

```python
@app.get("/dapr/subscribe")
async def subscribe():
    """Subscribe with advanced options."""
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/task-events",
        "metadata": {
            "rawPayload": "false",      # Use CloudEvents format
            "maxConcurrentHandlers": "10"  # Parallel processing
        }
    }]
```

## Event Handler Pattern

### Standard Handler

```python
@app.post("/task-events")
async def handle_task_event(request: Request):
    """
    Standard event handler with idempotency and error handling.
    """
    try:
        # 1. Parse event data
        event_data = await request.json()
        data = event_data.get("data", event_data)

        # 2. Extract fields
        correlation_id = data.get("correlation_id")
        task_id = data.get("task_id")
        event_type = data.get("event_type")

        logger.info(
            "event_received",
            event_type=event_type,
            task_id=task_id,
            correlation_id=correlation_id
        )

        # 3. Check idempotency
        idempotency_key = f"{correlation_id}:{task_id}"
        if await is_duplicate(idempotency_key):
            logger.info("duplicate_event_skipped", idempotency_key=idempotency_key)
            return {"status": "SUCCESS", "reason": "duplicate"}

        # 4. Process event
        await process_event(data)

        # 5. Mark as processed
        await mark_processed(idempotency_key)

        logger.info("event_processed_successfully", correlation_id=correlation_id)
        return {"status": "SUCCESS"}

    except Exception as e:
        logger.error("event_processing_failed", error=str(e), exc_info=True)
        # Return 500 to trigger Dapr retry
        raise HTTPException(status_code=500, detail=str(e))
```

## Event Processing Patterns

### Pattern 1: Event Type Routing

```python
async def process_event(event: dict):
    """Route event to appropriate handler based on type."""
    event_type = event.get("event_type")

    if event_type == "created":
        await handle_created_event(event)
    elif event_type == "completed":
        await handle_completed_event(event)
    elif event_type == "updated":
        await handle_updated_event(event)
    elif event_type == "deleted":
        await handle_deleted_event(event)
    else:
        logger.warning("unknown_event_type", event_type=event_type)

async def handle_created_event(event: dict):
    """Handle task created event."""
    task_data = event.get("task_data", {})
    user_id = event.get("user_id")

    # Send notification
    await send_notification(
        user_id=user_id,
        title="New Task Created",
        message=f"Task '{task_data.get('title')}' was created"
    )
```

### Pattern 2: Filter and Process

```python
async def process_event(event: dict):
    """Filter events and process only relevant ones."""
    event_type = event.get("event_type")

    # Filter: Only process "completed" events
    if event_type != "completed":
        logger.debug("event_skipped_not_completed", event_type=event_type)
        return

    # Check if task is recurring
    task_data = event.get("task_data", {})
    rrule = task_data.get("rrule")

    if not rrule:
        logger.debug("event_skipped_non_recurring")
        return

    # Process recurring task
    await create_next_instance(event)
```

### Pattern 3: Async Processing

```python
async def process_event(event: dict):
    """Process event with async operations."""
    task_id = event.get("task_id")
    user_id = event.get("user_id")

    # Multiple async operations
    results = await asyncio.gather(
        send_email_notification(user_id, task_id),
        send_push_notification(user_id, task_id),
        update_analytics(task_id),
        return_exceptions=True  # Don't fail all if one fails
    )

    # Check results
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            logger.error(f"operation_{i}_failed", error=str(result))
```

## Idempotency Implementation

### In-Memory Cache (Development)

```python
processed_events: Set[str] = set()

async def is_duplicate(idempotency_key: str) -> bool:
    return idempotency_key in processed_events

async def mark_processed(idempotency_key: str):
    processed_events.add(idempotency_key)
```

### Redis Cache (Production)

```python
import redis.asyncio as redis

redis_client = redis.Redis(host='localhost', port=6379)

async def is_duplicate(idempotency_key: str) -> bool:
    exists = await redis_client.exists(idempotency_key)
    return exists > 0

async def mark_processed(idempotency_key: str):
    await redis_client.setex(
        idempotency_key,
        timedelta(hours=24),
        "processed"
    )
```

## Error Handling

### Return Codes

| Status Code | Meaning | Dapr Action |
|-------------|---------|-------------|
| 200 OK | Success | Commit offset, no retry |
| 400 Bad Request | Invalid event | Commit offset, no retry |
| 500 Internal Server Error | Processing failed | Retry with backoff |

### Success Response

```python
# Event processed successfully
return {"status": "SUCCESS"}

# Duplicate event (also success)
return {"status": "SUCCESS", "reason": "duplicate"}
```

### Error Response

```python
# Trigger retry
raise HTTPException(
    status_code=500,
    detail="Failed to process event"
)
```

### Partial Failure Handling

```python
async def process_event(event: dict):
    """Handle partial failures gracefully."""
    try:
        # Critical operation - must succeed
        await save_to_database(event)

        # Non-critical operations - log failures but don't retry
        try:
            await send_notification(event)
        except Exception as e:
            logger.error("notification_failed", error=str(e))
            # Don't raise - notification failure shouldn't retry entire event

        return {"status": "SUCCESS"}

    except Exception as e:
        # Critical failure - trigger retry
        logger.error("critical_operation_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
```

## Consumer Groups

### Isolation

Each microservice uses its own consumer group:

```yaml
# notification-service
metadata:
  - name: consumerGroup
    value: "notification-service-group"

# recurring-service
metadata:
  - name: consumerGroup
    value: "recurring-service-group"

# audit-service
metadata:
  - name: consumerGroup
    value: "audit-service-group"
```

**Benefits:**
- Independent consumption
- No message stealing
- Parallel processing
- Service isolation

### Offset Management

Dapr automatically manages consumer offsets:
- Commits offset after successful processing (200 OK)
- Doesn't commit on failure (500 error)
- Resumes from last committed offset after restart

## CloudEvents Format

### Dapr Wrapping

Dapr wraps events in CloudEvents format:

```json
{
  "specversion": "1.0",
  "type": "com.dapr.event.sent",
  "source": "kafka-pubsub",
  "id": "unique-event-id",
  "time": "2026-02-07T10:30:00Z",
  "datacontenttype": "application/json",
  "data": {
    "event_type": "created",
    "task_id": 123,
    "user_id": "user-123",
    "task_data": {...},
    "timestamp": "2026-02-07T10:30:00Z",
    "correlation_id": "550e8400-...",
    "version": "1.0"
  }
}
```

### Extracting Data

```python
event_data = await request.json()

# Extract actual event from CloudEvents wrapper
data = event_data.get("data", event_data)

# Now access event fields
event_type = data.get("event_type")
task_id = data.get("task_id")
```

## Performance Optimization

### Parallel Processing

```python
# Configure max concurrent handlers
@app.get("/dapr/subscribe")
async def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/task-events",
        "metadata": {
            "maxConcurrentHandlers": "10"  # Process 10 events in parallel
        }
    }]
```

### Batch Processing

```python
# Not directly supported by Dapr, but can batch internally
pending_events = []

async def process_event(event: dict):
    pending_events.append(event)

    if len(pending_events) >= 10:
        await process_batch(pending_events)
        pending_events.clear()
```

### Connection Pooling

```python
# Reuse database connections
from sqlalchemy.ext.asyncio import create_async_engine

engine = create_async_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

## Monitoring

### Metrics

```python
from prometheus_client import Counter, Histogram

events_received_total = Counter(
    'events_received_total',
    'Total events received',
    ['service', 'event_type']
)

events_processed_total = Counter(
    'events_processed_total',
    'Total events processed',
    ['service', 'event_type', 'status']
)

processing_duration_seconds = Histogram(
    'processing_duration_seconds',
    'Event processing duration',
    ['service', 'event_type']
)

duplicate_events_total = Counter(
    'duplicate_events_total',
    'Total duplicate events detected',
    ['service', 'event_type']
)
```

### Logging

```python
# Event received
logger.info(
    "event_received",
    event_type="created",
    task_id=123,
    correlation_id="550e8400-..."
)

# Event processed
logger.info(
    "event_processed",
    event_type="created",
    task_id=123,
    correlation_id="550e8400-...",
    duration_ms=45
)

# Duplicate detected
logger.info(
    "duplicate_event_skipped",
    idempotency_key="550e8400-...:123"
)

# Processing failed
logger.error(
    "event_processing_failed",
    event_type="created",
    task_id=123,
    error="Database connection failed",
    exc_info=True
)
```

## Testing

### Unit Test

```python
async def test_handle_task_event():
    event = {
        "data": {
            "event_type": "created",
            "task_id": 123,
            "user_id": "user-123",
            "task_data": {},
            "timestamp": "2026-02-07T10:30:00Z",
            "correlation_id": "550e8400-..."
        }
    }

    response = await handle_task_event(event)
    assert response["status"] == "SUCCESS"
```

### Integration Test

```python
async def test_end_to_end_event_flow():
    # Publish event
    await publish_event("created", 123, "user-123", {})

    # Wait for processing
    await asyncio.sleep(1)

    # Verify event was processed
    assert await was_processed("550e8400-...:123")
```

## Best Practices

### ✅ DO

1. **Implement idempotency**
2. **Return 200 for duplicates**
3. **Return 500 for retryable errors**
4. **Log all events with correlation IDs**
5. **Use consumer groups**
6. **Handle partial failures**
7. **Monitor processing metrics**
8. **Test duplicate handling**

### ❌ DON'T

1. **Don't skip idempotency checks**
2. **Don't return 200 on failure**
3. **Don't process duplicates**
4. **Don't ignore errors**
5. **Don't share consumer groups**
6. **Don't block event processing**
7. **Don't lose correlation IDs**
8. **Don't skip error logging**

## Troubleshooting

### Events Not Received

**Check:**
1. Dapr subscription endpoint returns correct config
2. Topic name matches publisher
3. Dapr sidecar is running
4. Consumer group is configured

### High Processing Latency

**Solutions:**
1. Increase parallel handlers
2. Optimize database queries
3. Use connection pooling
4. Profile slow operations

### Consumer Lag

**Symptoms:**
- Events delayed
- Offset lag increasing

**Solutions:**
1. Scale service horizontally
2. Increase parallel processing
3. Optimize event handlers
4. Check database performance
