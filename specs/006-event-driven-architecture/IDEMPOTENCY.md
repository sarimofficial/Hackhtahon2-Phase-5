# Idempotency Strategy

## Overview

Idempotency ensures that processing the same event multiple times has the same effect as processing it once. This is critical in distributed systems where events may be delivered more than once due to retries, network issues, or service restarts.

## Why Idempotency Matters

### At-Least-Once Delivery
Kafka and Dapr provide **at-least-once delivery** guarantees, meaning:
- Events are guaranteed to be delivered
- Events may be delivered multiple times
- Consumers must handle duplicates gracefully

### Common Duplicate Scenarios
1. **Network Retries**: Timeout causes retry, but original request succeeded
2. **Service Restarts**: Consumer crashes after processing but before acknowledging
3. **Dapr Retries**: Failed processing triggers automatic retry
4. **Consumer Group Rebalancing**: Event redelivered during rebalance

## Idempotency Key Design

### Key Format
```
{correlation_id}:{task_id}
```

**Example:**
```
550e8400-e29b-41d4-a716-446655440000:123
```

### Why This Format?
- **correlation_id**: Unique per event (UUID v4)
- **task_id**: Identifies the task being operated on
- **Combined**: Guarantees uniqueness across all events

### Alternative Formats Considered
| Format | Pros | Cons | Decision |
|--------|------|------|----------|
| `correlation_id` only | Simple | Doesn't handle same task in multiple events | ❌ Rejected |
| `task_id` only | Simple | Same task can have multiple events | ❌ Rejected |
| `correlation_id:task_id` | Unique, traceable | Slightly more complex | ✅ **Selected** |
| `event_type:task_id:timestamp` | Detailed | Timestamp precision issues | ❌ Rejected |

## Implementation Patterns

### Pattern 1: In-Memory Cache (Development)

**Use Case**: Development, testing, single-instance deployments

**Implementation:**
```python
from typing import Set

# In-memory idempotency cache
processed_events: Set[str] = set()

def create_idempotency_key(correlation_id: str, task_id: int) -> str:
    return f"{correlation_id}:{task_id}"

async def is_duplicate(idempotency_key: str) -> bool:
    return idempotency_key in processed_events

async def mark_processed(idempotency_key: str):
    processed_events.add(idempotency_key)
```

**Pros:**
- Simple implementation
- No external dependencies
- Fast lookups (O(1))

**Cons:**
- Lost on service restart
- Not shared across instances
- Memory grows unbounded

**When to Use:**
- Development and testing
- Single-instance deployments
- Short-lived services

### Pattern 2: Redis Cache (Production)

**Use Case**: Production, multi-instance deployments

**Implementation:**
```python
import redis.asyncio as redis
from datetime import timedelta

# Redis client
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)

IDEMPOTENCY_TTL = timedelta(hours=24)

async def is_duplicate(idempotency_key: str) -> bool:
    exists = await redis_client.exists(idempotency_key)
    return exists > 0

async def mark_processed(idempotency_key: str):
    await redis_client.setex(
        idempotency_key,
        IDEMPOTENCY_TTL,
        "processed"
    )
```

**Pros:**
- Survives service restarts
- Shared across all instances
- Automatic expiration (TTL)
- Distributed consistency

**Cons:**
- External dependency (Redis)
- Network latency
- Additional infrastructure

**When to Use:**
- Production deployments
- Multi-instance services
- High availability requirements

### Pattern 3: Database-Based (Audit Trail)

**Use Case**: Compliance, audit requirements

**Implementation:**
```python
from sqlalchemy import select
from sqlmodel import Field, SQLModel

class ProcessedEvent(SQLModel, table=True):
    idempotency_key: str = Field(primary_key=True)
    processed_at: datetime = Field(default_factory=datetime.utcnow)
    event_type: str
    task_id: int
    correlation_id: str

async def is_duplicate(session: AsyncSession, idempotency_key: str) -> bool:
    result = await session.execute(
        select(ProcessedEvent).where(
            ProcessedEvent.idempotency_key == idempotency_key
        )
    )
    return result.scalar_one_or_none() is not None

async def mark_processed(session: AsyncSession, idempotency_key: str, event_data: dict):
    processed_event = ProcessedEvent(
        idempotency_key=idempotency_key,
        event_type=event_data["event_type"],
        task_id=event_data["task_id"],
        correlation_id=event_data["correlation_id"]
    )
    session.add(processed_event)
    await session.commit()
```

**Pros:**
- Permanent audit trail
- Queryable history
- No separate cache infrastructure

**Cons:**
- Slower than cache
- Database load
- Requires cleanup/archival

**When to Use:**
- Compliance requirements
- Audit trail needed
- Long-term event tracking

## Event Handler Pattern

### Standard Idempotent Handler

```python
@app.post("/task-events")
async def handle_task_event(request: Request):
    """Idempotent event handler."""
    event = await request.json()

    # Extract event data
    correlation_id = event.get("correlation_id")
    task_id = event.get("task_id")

    # Create idempotency key
    idempotency_key = create_idempotency_key(correlation_id, task_id)

    # Check if already processed
    if await is_duplicate(idempotency_key):
        logger.info("duplicate_event_skipped", idempotency_key=idempotency_key)
        return {"status": "SUCCESS", "reason": "duplicate"}

    try:
        # Process event
        await process_event(event)

        # Mark as processed AFTER successful processing
        await mark_processed(idempotency_key)

        return {"status": "SUCCESS"}

    except Exception as e:
        logger.error("event_processing_failed", error=str(e))
        # Don't mark as processed - allow retry
        raise
```

### Key Points

1. **Check Before Processing**
   - Always check idempotency before doing work
   - Return success immediately for duplicates

2. **Mark After Success**
   - Only mark as processed after successful completion
   - Don't mark on failure (allow retry)

3. **Return Success for Duplicates**
   - Return 200 OK for duplicate events
   - Prevents Dapr from retrying

4. **Raise on Failure**
   - Raise exception on processing failure
   - Triggers Dapr retry mechanism

## TTL Configuration

### Recommended TTL Values

| Scenario | TTL | Rationale |
|----------|-----|-----------|
| Development | 1 hour | Short-lived, frequent restarts |
| Staging | 6 hours | Testing retry scenarios |
| Production | 24 hours | Balance memory vs. safety |
| Compliance | Permanent | Audit requirements |

### TTL Calculation

```python
# Base TTL: 24 hours
BASE_TTL = timedelta(hours=24)

# Add buffer for clock skew and retries
CLOCK_SKEW_BUFFER = timedelta(minutes=15)
RETRY_BUFFER = timedelta(minutes=30)

# Total TTL
IDEMPOTENCY_TTL = BASE_TTL + CLOCK_SKEW_BUFFER + RETRY_BUFFER
# = 24 hours 45 minutes
```

## Testing Idempotency

### Unit Test Example

```python
async def test_duplicate_event_handling():
    """Test that duplicate events are detected and skipped."""
    event = {
        "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
        "task_id": 123,
        "event_type": "created"
    }

    # First request - should process
    response1 = await handle_task_event(event)
    assert response1["status"] == "SUCCESS"
    assert "reason" not in response1

    # Second request - should detect duplicate
    response2 = await handle_task_event(event)
    assert response2["status"] == "SUCCESS"
    assert response2["reason"] == "duplicate"
```

### Integration Test Example

```python
async def test_idempotency_across_service_restart():
    """Test that idempotency survives service restart."""
    event = create_test_event()

    # Process event
    await handle_task_event(event)

    # Simulate service restart (if using Redis)
    # Redis cache persists

    # Try processing again
    response = await handle_task_event(event)
    assert response["reason"] == "duplicate"
```

## Monitoring and Metrics

### Key Metrics

```python
from prometheus_client import Counter

duplicate_events_total = Counter(
    'duplicate_events_total',
    'Total number of duplicate events detected',
    ['service', 'event_type']
)

# Record duplicate
duplicate_events_total.labels(
    service='notification-service',
    event_type='created'
).inc()
```

### Alerting Thresholds

| Metric | Threshold | Action |
|--------|-----------|--------|
| Duplicate rate | > 5% | Investigate retry logic |
| Duplicate rate | > 20% | Critical - check Dapr config |
| Cache hit rate | < 95% | Check TTL configuration |
| Cache errors | > 0.1% | Check Redis connectivity |

## Best Practices

### ✅ DO

1. **Check idempotency first**
   - Before any processing
   - Before database operations

2. **Use correlation_id + task_id**
   - Guarantees uniqueness
   - Enables tracing

3. **Return success for duplicates**
   - Prevents unnecessary retries
   - Acknowledges event to Dapr

4. **Mark processed after success**
   - Only after all operations complete
   - Ensures consistency

5. **Use appropriate TTL**
   - Balance memory vs. safety
   - Consider retry windows

6. **Log duplicate events**
   - Track duplicate rate
   - Debug retry issues

### ❌ DON'T

1. **Don't skip idempotency checks**
   - Always check, even if "unlikely"
   - Duplicates will happen

2. **Don't mark processed on failure**
   - Prevents retry
   - Causes data loss

3. **Don't use unbounded cache**
   - Memory leak
   - Use TTL or cleanup

4. **Don't rely on timestamps**
   - Clock skew issues
   - Not guaranteed unique

5. **Don't ignore duplicate metrics**
   - High rate indicates problems
   - Monitor and alert

## Troubleshooting

### High Duplicate Rate

**Symptoms:**
- Duplicate events > 5% of total
- Logs show many "duplicate_event_skipped"

**Causes:**
- Dapr retry configuration too aggressive
- Network timeouts too short
- Service processing too slow

**Solutions:**
1. Increase Dapr retry backoff
2. Increase timeout values
3. Optimize event processing
4. Scale service horizontally

### Cache Misses After Restart

**Symptoms:**
- Duplicates processed after restart
- In-memory cache lost

**Causes:**
- Using in-memory cache in production
- Service restart clears cache

**Solutions:**
1. Switch to Redis cache
2. Implement database-based tracking
3. Accept duplicates (if idempotent operations)

### Memory Growth

**Symptoms:**
- Service memory increasing over time
- OOM errors

**Causes:**
- No TTL on cache entries
- Unbounded cache growth

**Solutions:**
1. Implement TTL
2. Use Redis with automatic expiration
3. Periodic cache cleanup

## Migration Guide

### From In-Memory to Redis

```python
# Before (in-memory)
processed_events: Set[str] = set()

async def is_duplicate(key: str) -> bool:
    return key in processed_events

# After (Redis)
import redis.asyncio as redis

redis_client = redis.Redis(host='localhost', port=6379)

async def is_duplicate(key: str) -> bool:
    return await redis_client.exists(key) > 0
```

### Deployment Strategy

1. **Deploy Redis**: Set up Redis cluster
2. **Update Code**: Switch to Redis implementation
3. **Deploy Services**: Rolling update
4. **Monitor**: Watch duplicate rates
5. **Cleanup**: Remove in-memory cache code

## References

- [Idempotency Patterns](https://martinfowler.com/articles/patterns-of-distributed-systems/idempotent-receiver.html)
- [Kafka At-Least-Once Delivery](https://kafka.apache.org/documentation/#semantics)
- [Dapr Pub/Sub Guarantees](https://docs.dapr.io/developing-applications/building-blocks/pubsub/)
