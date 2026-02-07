# Event Publishing Patterns

## Overview

This document describes patterns and best practices for publishing events in the Todo application's event-driven architecture.

## Publishing Architecture

```
MCP Tool → Event Publisher → Dapr HTTP API → Kafka/Redpanda
```

## Core Publishing Pattern

### Non-Blocking Fire-and-Forget

**Pattern:**
```python
async def add_task(params: Dict[str, Any], session: AsyncSession):
    # 1. Perform database operation
    task = await task_service.create_task(session, user_id, task_data)

    # 2. Publish event (non-blocking)
    await publish_task_event(
        event_type="created",
        task_id=task.id,
        user_id=user_id,
        task_data=task.dict()
    )

    # 3. Return success (regardless of publishing result)
    return {"status": "success", "task_id": task.id}
```

**Key Characteristics:**
- Database operation completes first
- Event publishing happens after commit
- Publishing failures don't affect user operation
- Errors logged but not raised

**Why This Pattern?**
- **Low Latency**: User operations complete quickly
- **Reliability**: Database changes persist even if publishing fails
- **Resilience**: Service continues working if Kafka is down
- **User Experience**: No user-facing errors from event system

## Publishing Implementation

### Event Publisher Function

```python
async def publish_task_event(
    event_type: str,
    task_id: int,
    user_id: str,
    task_data: Dict[str, Any]
) -> bool:
    """
    Publish task event to Kafka via Dapr (non-blocking).

    Returns:
        bool: True if published successfully, False otherwise
    """
    # Generate correlation ID
    correlation_id = str(uuid.uuid4())

    # Build event payload
    event = {
        "event_type": event_type,
        "task_id": task_id,
        "user_id": user_id,
        "task_data": task_data,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "correlation_id": correlation_id,
        "version": "1.0"
    }

    # Validate event schema
    try:
        TaskEvent(**event)
    except ValidationError as e:
        logger.error("event_validation_failed", error=str(e))
        return False

    # Publish to Dapr
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(
                f"http://localhost:3500/v1.0/publish/kafka-pubsub/task-events",
                json=event
            )
            response.raise_for_status()

            logger.info("event_published", correlation_id=correlation_id)
            return True

    except Exception as e:
        logger.error("event_publishing_failed", error=str(e))
        return False  # Don't raise - non-blocking
```

## Publishing Sequence

### Correct Order

```python
# ✅ CORRECT: Publish AFTER database commit
async def create_task(session, user_id, task_data):
    # 1. Database operation
    task = Task(**task_data)
    session.add(task)
    await session.commit()
    await session.refresh(task)

    # 2. Event publishing (after commit)
    await publish_task_event("created", task.id, user_id, task.dict())

    return task
```

### Incorrect Order

```python
# ❌ WRONG: Publish BEFORE database commit
async def create_task(session, user_id, task_data):
    task = Task(**task_data)
    session.add(task)

    # Publishing before commit - BAD!
    await publish_task_event("created", task.id, user_id, task.dict())

    await session.commit()  # Could fail, but event already published
    return task
```

**Why Order Matters:**
- Event published before commit → Database rollback → Inconsistent state
- Event published after commit → Database persisted → Consistent state

## Error Handling

### Publishing Failures

```python
try:
    response = await client.post(dapr_url, json=event)
    response.raise_for_status()
    return True
except httpx.TimeoutException:
    logger.error("publishing_timeout", timeout=5.0)
    return False
except httpx.HTTPStatusError as e:
    logger.error("publishing_http_error", status=e.response.status_code)
    return False
except Exception as e:
    logger.error("publishing_unexpected_error", error=str(e))
    return False
```

**Error Categories:**
1. **Timeout**: Dapr not responding within 5 seconds
2. **HTTP Error**: Dapr returned error status (4xx, 5xx)
3. **Network Error**: Connection failed
4. **Unexpected**: Any other error

**Handling Strategy:**
- Log all errors with structured logging
- Return False (don't raise exception)
- Include correlation_id in logs for tracing
- Monitor error rates via metrics

### Database Transaction Safety

```python
async def update_task(session, user_id, task_id, task_data):
    try:
        # Database operation
        task = await session.get(Task, task_id)
        task.title = task_data.title
        await session.commit()

        # Event publishing (after commit)
        await publish_task_event("updated", task.id, user_id, task.dict())

        return task

    except Exception as e:
        # Rollback database on error
        await session.rollback()
        raise  # Re-raise database errors
```

**Key Points:**
- Database errors trigger rollback
- Event publishing errors don't trigger rollback
- User sees database errors, not publishing errors

## Event Data Patterns

### Complete Task Data

```python
# ✅ GOOD: Include all task fields
task_data = {
    "id": task.id,
    "title": task.title,
    "description": task.description,
    "completed": task.completed,
    "due_at": task.due_at.isoformat() if task.due_at else None,
    "priority": task.priority,
    "rrule": task.rrule,
    "reminder_sent": task.reminder_sent,
    "created_at": task.created_at.isoformat(),
    "updated_at": task.updated_at.isoformat()
}
```

**Why Complete Data?**
- Consumers don't need additional queries
- Self-contained events
- Easier debugging
- Supports event replay

### Deleted Task Data

```python
# Special case: Capture data BEFORE deletion
async def delete_task(session, user_id, task_id):
    # 1. Get task before deletion
    task = await session.get(Task, task_id)

    # 2. Capture task data
    task_data_snapshot = task.dict()

    # 3. Delete from database
    await session.delete(task)
    await session.commit()

    # 4. Publish event with captured data
    await publish_task_event("deleted", task_id, user_id, task_data_snapshot)
```

## Correlation ID Strategy

### Generation

```python
import uuid

correlation_id = str(uuid.uuid4())
# Example: "550e8400-e29b-41d4-a716-446655440000"
```

### Usage

```python
# Include in event
event = {
    "correlation_id": correlation_id,
    # ... other fields
}

# Include in all logs
logger.info("event_published", correlation_id=correlation_id)
logger.error("event_failed", correlation_id=correlation_id)
```

### Benefits
- **Distributed Tracing**: Track event across services
- **Debugging**: Find all logs for specific event
- **Idempotency**: Detect duplicate events
- **Monitoring**: Measure end-to-end latency

## Configuration

### Dapr HTTP Port

```python
DAPR_HTTP_PORT = 3500  # Default Dapr sidecar port
```

### Pub/Sub Component

```python
PUBSUB_NAME = "kafka-pubsub"  # Dapr component name
TOPIC_NAME = "task-events"     # Kafka topic
```

### Timeout

```python
PUBLISH_TIMEOUT = 5.0  # 5 seconds
```

**Why 5 seconds?**
- Balance between reliability and latency
- Dapr typically responds in < 100ms
- Allows for network delays
- Prevents hanging operations

## Monitoring

### Metrics

```python
from prometheus_client import Counter, Histogram

# Success/failure counters
events_published_total = Counter(
    'events_published_total',
    'Total events published',
    ['event_type', 'status']
)

# Latency histogram
publishing_duration_seconds = Histogram(
    'publishing_duration_seconds',
    'Event publishing duration',
    ['event_type']
)

# Usage
events_published_total.labels(event_type='created', status='success').inc()
publishing_duration_seconds.labels(event_type='created').observe(0.045)
```

### Logging

```python
# Success
logger.info(
    "event_published",
    event_type="created",
    task_id=123,
    user_id="user-123",
    correlation_id="550e8400-...",
    duration_ms=45
)

# Failure
logger.error(
    "event_publishing_failed",
    event_type="created",
    task_id=123,
    user_id="user-123",
    correlation_id="550e8400-...",
    error="Timeout",
    duration_ms=5000
)
```

## Testing

### Unit Test

```python
async def test_publish_task_event_success():
    with patch('httpx.AsyncClient') as mock_client:
        mock_response = MagicMock()
        mock_response.status_code = 204
        mock_client.return_value.__aenter__.return_value.post.return_value = mock_response

        result = await publish_task_event("created", 123, "user-123", {})

        assert result is True
```

### Integration Test

```python
async def test_mcp_tool_publishes_event():
    # Create task
    result = await add_task({"title": "Test"}, session)

    # Verify event was published
    assert_event_published(
        event_type="created",
        task_id=result["task_id"]
    )
```

## Best Practices

### ✅ DO

1. **Publish after database commit**
2. **Use non-blocking pattern**
3. **Validate events before publishing**
4. **Generate correlation IDs**
5. **Include complete task data**
6. **Log all publishing attempts**
7. **Monitor success rates**
8. **Set appropriate timeouts**

### ❌ DON'T

1. **Don't publish before commit**
2. **Don't raise exceptions on failure**
3. **Don't skip validation**
4. **Don't reuse correlation IDs**
5. **Don't include sensitive data**
6. **Don't ignore publishing errors**
7. **Don't use infinite timeouts**
8. **Don't block user operations**

## Troubleshooting

### High Failure Rate

**Symptoms:**
- Publishing success rate < 95%
- Many timeout errors in logs

**Solutions:**
1. Check Dapr sidecar health
2. Verify Kafka connectivity
3. Increase timeout if needed
4. Scale Kafka brokers

### Slow Publishing

**Symptoms:**
- Publishing latency > 100ms (p95)
- User operations feel slow

**Solutions:**
1. Check network latency
2. Verify Dapr performance
3. Optimize event payload size
4. Consider async publishing

### Missing Events

**Symptoms:**
- Events not appearing in Kafka
- Consumers not receiving events

**Solutions:**
1. Check Dapr pub/sub configuration
2. Verify topic exists
3. Check Kafka broker health
4. Review Dapr logs
