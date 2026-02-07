# Event-Driven Architecture Quick Start Guide

**Feature**: Event Publishing and Consumption with Kafka/Redpanda
**Last Updated**: 2026-02-06

## Prerequisites

- Backend running with FastAPI and MCP tools
- Dapr control plane installed on Kubernetes
- Dapr pub/sub component deployed (pubsub.kafka)
- Kafka topics created (task-events, task-reminders, task-updates)
- httpx library installed: `pip install httpx`

## Quick Setup (15 Minutes)

### Step 1: Install Dependencies

```bash
cd backend
pip install httpx
```

### Step 2: Create Event Publisher Utility

```bash
# Create events directory
mkdir -p backend/src/events

# Create publisher module
touch backend/src/events/__init__.py
touch backend/src/events/publisher.py
```

### Step 3: Implement Event Publisher

Create `backend/src/events/publisher.py`:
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
        async with httpx.AsyncClient(timeout=PUBLISH_TIMEOUT) as client:
            response = await client.post(
                f"http://localhost:{DAPR_HTTP_PORT}/v1.0/publish/{PUBSUB_NAME}/{TOPIC_NAME}",
                json=event
            )
            response.raise_for_status()
            logger.info(f"Event published: {event_type}", extra={"correlation_id": event["correlation_id"]})
            return True
    except Exception as e:
        logger.error(f"Event publishing failed: {event_type}", extra={"error": str(e)})
        return False
```

### Step 4: Update MCP Tools

Update `add_task` tool:
```python
from events.publisher import publish_task_event

async def add_task(title: str, description: str = None, **kwargs):
    # Create task in database
    task = Task(title=title, description=description, user_id=user_id, **kwargs)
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

### Step 5: Test Event Publishing

```bash
# Start backend with Dapr sidecar
dapr run --app-id backend --app-port 8000 --dapr-http-port 3500 -- uvicorn main:app

# Create task via API
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Test task", "description": "Testing events"}'

# Check Dapr logs for event publishing
dapr logs --app-id backend
```

### Step 6: Verify Event in Kafka

```bash
# Using Redpanda Console (if available)
# Navigate to Topics → task-events → Messages

# Or use kafka-console-consumer
kafka-console-consumer --bootstrap-server <broker> \
  --topic task-events \
  --from-beginning
```

## Event Publishing Examples

### Publish "created" Event

```python
await publish_task_event(
    event_type="created",
    task_id=123,
    user_id="user-uuid",
    task_data={
        "title": "New task",
        "description": "Task description",
        "completed": False,
        "priority": "high",
        "tags": ["work", "urgent"]
    }
)
```

### Publish "completed" Event

```python
await publish_task_event(
    event_type="completed",
    task_id=123,
    user_id="user-uuid",
    task_data={
        "title": "Completed task",
        "completed": True,
        "rrule": "FREQ=DAILY;COUNT=5"  # For recurring tasks
    }
)
```

### Publish "reminder" Event

```python
await publish_task_event(
    event_type="reminder",
    task_id=123,
    user_id="user-uuid",
    task_data={
        "title": "Task due soon",
        "due_at": "2026-02-07T09:00:00Z"
    }
)
```

## Event Consumption Examples

### Create Event Consumer Service

**Step 1: Define Subscription**:
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/dapr/subscribe")
def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/task-events"
    }]
```

**Step 2: Implement Event Handler**:
```python
import logging

logger = logging.getLogger(__name__)
processed_events = set()  # In-memory cache (use Redis in production)

@app.post("/task-events")
async def handle_task_event(event: dict):
    correlation_id = event.get("correlation_id")
    task_id = event.get("task_id")
    event_type = event.get("event_type")

    # Idempotency check
    idempotency_key = f"{correlation_id}:{task_id}"
    if idempotency_key in processed_events:
        logger.info(f"Duplicate event skipped: {idempotency_key}")
        return {"status": "SUCCESS"}

    try:
        # Process event based on type
        if event_type == "created":
            await handle_created_event(event)
        elif event_type == "completed":
            await handle_completed_event(event)
        elif event_type == "reminder":
            await handle_reminder_event(event)

        # Mark as processed
        processed_events.add(idempotency_key)
        logger.info(f"Event processed: {event_type}", extra={"correlation_id": correlation_id})
        return {"status": "SUCCESS"}

    except Exception as e:
        logger.error(f"Event processing failed: {event_type}", extra={"error": str(e)})
        raise
```

**Step 3: Run Consumer with Dapr**:
```bash
dapr run --app-id notification-service \
  --app-port 8001 \
  --dapr-http-port 3501 \
  -- uvicorn main:app --port 8001
```

## Testing Event Flow

### End-to-End Test

**Step 1: Start Services**:
```bash
# Terminal 1: Start backend
dapr run --app-id backend --app-port 8000 --dapr-http-port 3500 -- uvicorn main:app

# Terminal 2: Start consumer
dapr run --app-id notification-service --app-port 8001 --dapr-http-port 3501 -- uvicorn consumer:app --port 8001
```

**Step 2: Create Task**:
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Test event flow", "description": "End-to-end test"}'
```

**Step 3: Verify Event Published**:
```bash
# Check backend logs
dapr logs --app-id backend | grep "Event published"
```

**Step 4: Verify Event Consumed**:
```bash
# Check consumer logs
dapr logs --app-id notification-service | grep "Event processed"
```

### Test Idempotency

**Publish Duplicate Event**:
```python
# Publish same event twice
correlation_id = "test-correlation-id"
for i in range(2):
    await publish_task_event(
        event_type="created",
        task_id=123,
        user_id="user-uuid",
        task_data={"title": "Duplicate test"}
    )
```

**Expected Behavior**:
- First event: Processed successfully
- Second event: Skipped (duplicate detected)

### Test Retry Logic

**Simulate Failure**:
```python
@app.post("/task-events")
async def handle_task_event(event: dict):
    # Simulate failure on first attempt
    if event.get("task_id") == 999:
        raise Exception("Simulated failure")

    # Process normally
    return {"status": "SUCCESS"}
```

**Expected Behavior**:
- Dapr retries 3 times with exponential backoff
- After 3 failures, event sent to dead letter queue

## Troubleshooting

### Event Not Publishing

**Check Dapr Sidecar**:
```bash
# Verify Dapr is running
dapr list

# Check Dapr logs
dapr logs --app-id backend
```

**Check Pub/Sub Component**:
```bash
# Verify component is loaded
kubectl get components -n todo

# Check component configuration
kubectl describe component kafka-pubsub -n todo
```

**Check Kafka Connectivity**:
```bash
# Test from pod
kubectl exec -it <backend-pod> -n todo -- curl http://localhost:3500/v1.0/metadata
```

### Event Not Consumed

**Check Subscription Endpoint**:
```bash
# Verify subscription is registered
curl http://localhost:8001/dapr/subscribe

# Expected response:
# [{"pubsubname": "kafka-pubsub", "topic": "task-events", "route": "/task-events"}]
```

**Check Consumer Logs**:
```bash
# View consumer logs
kubectl logs <consumer-pod> -c <app-container> -n todo

# View Dapr sidecar logs
kubectl logs <consumer-pod> -c daprd -n todo
```

**Check Kafka Topic**:
```bash
# Verify topic exists
kafka-topics --bootstrap-server <broker> --list

# Check topic messages
kafka-console-consumer --bootstrap-server <broker> --topic task-events --from-beginning
```

### Duplicate Events

**Check Idempotency Cache**:
```python
# Log cache size
logger.info(f"Idempotency cache size: {len(processed_events)}")

# Clear cache (for testing only)
processed_events.clear()
```

**Use Redis for Production**:
```python
import redis

redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

def is_duplicate(idempotency_key: str) -> bool:
    return redis_client.exists(idempotency_key)

def mark_processed(idempotency_key: str):
    redis_client.setex(idempotency_key, 86400, "1")  # 24 hour TTL
```

### High Latency

**Check Event Publishing Timeout**:
```python
# Reduce timeout for faster failure
PUBLISH_TIMEOUT = 2.0  # 2 seconds instead of 5
```

**Monitor Publishing Metrics**:
```python
import time

start_time = time.time()
success = await publish_task_event(...)
duration = time.time() - start_time

logger.info(f"Event publishing took {duration:.2f}s")
```

## Performance Optimization

### Batch Event Publishing

```python
async def publish_events_batch(events: List[dict]):
    """Publish multiple events in parallel"""
    tasks = [
        publish_task_event(
            event_type=event["event_type"],
            task_id=event["task_id"],
            user_id=event["user_id"],
            task_data=event["task_data"]
        )
        for event in events
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results
```

### Connection Pooling

```python
# Reuse HTTP client for better performance
class EventPublisher:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=PUBLISH_TIMEOUT)

    async def publish(self, event_type, task_id, user_id, task_data):
        # Use self.client instead of creating new client each time
        response = await self.client.post(...)
        return response

    async def close(self):
        await self.client.aclose()
```

### Async Event Processing

```python
@app.post("/task-events")
async def handle_task_event(event: dict):
    # Process event asynchronously (don't block)
    asyncio.create_task(process_event_async(event))

    # Return immediately
    return {"status": "ACCEPTED"}

async def process_event_async(event: dict):
    # Long-running processing
    await asyncio.sleep(5)
    # Process event
```

## Monitoring and Observability

### Event Publishing Metrics

```python
from prometheus_client import Counter, Histogram

events_published = Counter('events_published_total', 'Total events published', ['event_type', 'status'])
publish_duration = Histogram('event_publish_duration_seconds', 'Event publishing duration')

async def publish_task_event(...):
    with publish_duration.time():
        try:
            # Publish event
            events_published.labels(event_type=event_type, status='success').inc()
        except Exception:
            events_published.labels(event_type=event_type, status='failure').inc()
```

### Event Consumption Metrics

```python
events_processed = Counter('events_processed_total', 'Total events processed', ['event_type', 'status'])
processing_duration = Histogram('event_processing_duration_seconds', 'Event processing duration')

@app.post("/task-events")
async def handle_task_event(event: dict):
    with processing_duration.time():
        try:
            # Process event
            events_processed.labels(event_type=event['event_type'], status='success').inc()
        except Exception:
            events_processed.labels(event_type=event['event_type'], status='failure').inc()
```

### Structured Logging

```python
import structlog

logger = structlog.get_logger()

logger.info(
    "event_published",
    event_type=event_type,
    task_id=task_id,
    user_id=user_id,
    correlation_id=correlation_id,
    duration_ms=duration * 1000
)
```

## Best Practices

### Event Publishing
- ✅ Publish events AFTER successful database operations
- ✅ Use non-blocking publishing (don't raise exceptions)
- ✅ Include correlation IDs for distributed tracing
- ✅ Validate event schema before publishing
- ✅ Set reasonable timeout (5 seconds)
- ❌ Don't block user operations on event failures

### Event Consumption
- ✅ Implement idempotent event handlers
- ✅ Use correlation IDs for deduplication
- ✅ Log all received events with structured logging
- ✅ Return 200 OK to acknowledge successful processing
- ✅ Raise exceptions for retry-able failures
- ❌ Don't process duplicate events

### Error Handling
- ✅ Log all publishing failures with correlation IDs
- ✅ Use retry logic with exponential backoff
- ✅ Send failed events to dead letter queue
- ✅ Monitor DLQ for manual review
- ✅ Set up alerts for high failure rates

### Testing
- ✅ Test event publishing in unit tests
- ✅ Test event consumption with mock events
- ✅ Test idempotency with duplicate events
- ✅ Test retry logic with simulated failures
- ✅ Test end-to-end event flow

## Next Steps

1. **Implement Microservices**: Build notification and recurring task services
2. **Add Monitoring**: Set up metrics and logging for events
3. **Production Deployment**: Deploy to Kubernetes with Dapr
4. **Load Testing**: Test event throughput and latency
5. **Documentation**: Create runbooks for event troubleshooting

## Resources

- [Dapr Pub/Sub Documentation](https://docs.dapr.io/developing-applications/building-blocks/pubsub/)
- [Dapr Pub/Sub API Reference](https://docs.dapr.io/reference/api/pubsub_api/)
- [Event-Driven Architecture Patterns](https://martinfowler.com/articles/201701-event-driven.html)
- [Idempotency Patterns](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)
