# Recurring Task Service Quick Start Guide

**Feature**: Event-Driven Recurring Task Microservice
**Last Updated**: 2026-02-06

## Prerequisites

- Backend running with event publishing enabled
- Advanced features deployed (rrule field in Task model)
- Dapr control plane installed on Kubernetes
- Dapr pub/sub component deployed (pubsub.kafka)
- Kafka topics created (task-events)
- PostgreSQL database with recurrence fields
- Redis instance (for production idempotency cache)
- python-dateutil library installed

## Quick Setup (15 Minutes)

### Step 1: Create Service Directory

```bash
mkdir -p services/recurring-task-service/src/{handlers,parsers,creators,storage,models}
cd services/recurring-task-service
```

### Step 2: Install Dependencies

```bash
# Create requirements.txt
cat > requirements.txt << 'EOF'
fastapi==0.109.0
uvicorn[standard]==0.27.0
httpx==0.26.0
redis==5.0.1
python-dateutil==2.8.2
pydantic==2.5.3
python-dotenv==1.0.0
EOF

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Create Configuration

```bash
# Create .env file
cat > .env << 'EOF'
# Backend API
BACKEND_API_URL=http://localhost:8000

# Redis (for idempotency)
REDIS_URL=redis://localhost:6379/0

# Dapr
DAPR_HTTP_PORT=3500
PUBSUB_NAME=kafka-pubsub

# Service
SERVICE_PORT=8002
LOG_LEVEL=info
EOF
```

### Step 4: Create Data Models

Create `src/models/task.py`:
```python
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class Task(BaseModel):
    id: Optional[int] = None
    title: str
    description: Optional[str] = None
    rrule: Optional[str] = None
    priority: str = "medium"
    tags: List[str] = []
    due_at: Optional[datetime] = None
    recurrence_count: int = 0
    parent_task_id: Optional[int] = None
    user_id: str
    completed: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
```

### Step 5: Implement rrule Parser

Create `src/parsers/rrule_parser.py`:
```python
from dateutil.rrule import rrulestr
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def parse_rrule(rrule_str: str, dtstart: datetime = None) -> object:
    """Parse rrule string using python-dateutil"""
    try:
        if dtstart is None:
            dtstart = datetime.utcnow()

        rrule = rrulestr(rrule_str, dtstart=dtstart)
        return rrule

    except Exception as e:
        logger.error(f"rrule parsing failed: {rrule_str} - {str(e)}")
        raise ValueError(f"Invalid rrule pattern: {rrule_str}")

def calculate_next_occurrence(rrule: object, after: datetime) -> datetime:
    """Calculate next occurrence after given datetime"""
    try:
        next_occurrence = rrule.after(after)

        if next_occurrence is None:
            raise ValueError("No next occurrence (series complete)")

        return next_occurrence

    except Exception as e:
        logger.error(f"Next occurrence calculation failed: {str(e)}")
        raise ValueError(f"Cannot calculate next occurrence: {str(e)}")

def should_create_next(rrule: object, recurrence_count: int, completed_at: datetime) -> bool:
    """Check if next instance should be created based on COUNT and UNTIL limits"""
    # Check COUNT limit (takes precedence)
    if hasattr(rrule, '_count') and rrule._count is not None:
        if recurrence_count >= rrule._count:
            logger.info(f"COUNT limit reached: {recurrence_count} >= {rrule._count}")
            return False

    # Check UNTIL limit
    if hasattr(rrule, '_until') and rrule._until is not None:
        next_occurrence = rrule.after(completed_at)
        if next_occurrence is None or next_occurrence > rrule._until:
            logger.info(f"UNTIL limit reached: {next_occurrence} > {rrule._until}")
            return False

    return True
```

### Step 6: Implement Task Creator

Create `src/creators/task_creator.py`:
```python
import httpx
import logging
import os
from models.task import Task

logger = logging.getLogger(__name__)

BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://backend:8000")
API_TIMEOUT = 10.0

async def create_task(task: Task) -> Task:
    """Create task via backend API"""
    try:
        async with httpx.AsyncClient(timeout=API_TIMEOUT) as client:
            response = await client.post(
                f"{BACKEND_API_URL}/api/tasks",
                json=task.dict(exclude_none=True),
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()

            created_task_data = response.json()
            created_task = Task(**created_task_data)

            logger.info(f"Task created: {created_task.id}")
            return created_task

    except Exception as e:
        logger.error(f"Task creation error: {task.title} - {str(e)}")
        raise Exception(f"Task creation error: {str(e)}")
```

### Step 7: Implement Event Handler

Create `src/handlers/task_events.py`:
```python
from fastapi import HTTPException
import logging
from storage.idempotency import is_duplicate, mark_processed
from parsers.rrule_parser import parse_rrule, calculate_next_occurrence, should_create_next
from creators.task_creator import create_task
from models.task import Task

logger = logging.getLogger(__name__)

async def handle_task_event(event: dict):
    """Handle task events with idempotency"""
    correlation_id = event.get("correlation_id")
    task_id = event.get("task_id")
    event_type = event.get("event_type")
    task_data = event.get("task_data", {})

    # Only process "completed" events
    if event_type != "completed":
        return {"status": "SUCCESS"}

    # Check idempotency
    idempotency_key = f"{correlation_id}:{task_id}"
    if await is_duplicate(idempotency_key):
        logger.info(f"Duplicate event skipped: {idempotency_key}")
        return {"status": "SUCCESS"}

    # Check if task has rrule
    rrule_str = task_data.get("rrule")
    if not rrule_str:
        await mark_processed(idempotency_key)
        return {"status": "SUCCESS"}

    try:
        # Parse rrule pattern
        rrule = parse_rrule(rrule_str, task_data.get("created_at"))

        # Check if next instance should be created
        recurrence_count = task_data.get("recurrence_count", 0)
        completed_at = event.get("timestamp")

        if not should_create_next(rrule, recurrence_count, completed_at):
            logger.info(f"Recurring series complete: {task_id}")
            await mark_processed(idempotency_key)
            return {"status": "SUCCESS"}

        # Calculate next occurrence
        next_occurrence = calculate_next_occurrence(rrule, completed_at)

        # Create next task instance
        original_task = Task(**task_data)
        new_task = Task(
            title=original_task.title,
            description=original_task.description,
            rrule=original_task.rrule,
            priority=original_task.priority,
            tags=original_task.tags,
            due_at=next_occurrence,
            recurrence_count=recurrence_count + 1,
            parent_task_id=task_id,
            user_id=original_task.user_id
        )

        created_task = await create_task(new_task)
        await mark_processed(idempotency_key)

        logger.info(
            f"Next instance created: {created_task.id}",
            extra={
                "original_task_id": task_id,
                "next_occurrence": next_occurrence.isoformat(),
                "recurrence_count": recurrence_count + 1
            }
        )
        return {"status": "SUCCESS"}

    except ValueError as e:
        # Invalid rrule pattern - log and acknowledge (no retry)
        logger.error(f"Invalid rrule pattern: {task_id} - {str(e)}")
        await mark_processed(idempotency_key)
        return {"status": "SUCCESS"}

    except Exception as e:
        # Task creation failed - raise for retry
        logger.error(f"Task creation failed: {task_id} - {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
```

### Step 8: Implement Idempotency Cache

Create `src/storage/idempotency.py`:
```python
import redis.asyncio as redis
import os
from typing import Optional

redis_client: Optional[redis.Redis] = None

async def init_redis():
    """Initialize Redis connection"""
    global redis_client
    redis_url = os.getenv("REDIS_URL")
    if redis_url:
        redis_client = await redis.from_url(redis_url)

async def is_duplicate(idempotency_key: str) -> bool:
    """Check if event has been processed"""
    if redis_client:
        return await redis_client.exists(idempotency_key)
    else:
        return idempotency_key in _memory_cache

async def mark_processed(idempotency_key: str):
    """Mark event as processed with 24-hour TTL"""
    if redis_client:
        await redis_client.setex(idempotency_key, 86400, "1")
    else:
        _memory_cache.add(idempotency_key)

_memory_cache = set()
```

### Step 9: Create FastAPI Application

Create `src/main.py`:
```python
from fastapi import FastAPI
from handlers.task_events import handle_task_event
from storage.idempotency import init_redis
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Recurring Task Service")

@app.on_event("startup")
async def startup():
    await init_redis()
    logger.info("Recurring task service started")

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/dapr/subscribe")
def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/task-events"
    }]

@app.post("/task-events")
async def task_events_endpoint(event: dict):
    return await handle_task_event(event)
```

### Step 10: Run Service with Dapr

```bash
# Start service with Dapr sidecar
dapr run \
  --app-id recurring-task-service \
  --app-port 8002 \
  --dapr-http-port 3502 \
  -- uvicorn src.main:app --port 8002
```

## rrule Pattern Examples

### Daily Recurring Task

```bash
# Create daily task for 5 days
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Daily standup",
    "description": "Team standup meeting",
    "rrule": "FREQ=DAILY;COUNT=5",
    "due_at": "2026-02-07T09:00:00Z"
  }'

# Complete the task
curl -X PATCH http://localhost:8000/api/tasks/1/complete

# Check logs - next instance should be created
dapr logs --app-id recurring-task-service | grep "Next instance created"
```

### Weekly Recurring Task

```bash
# Create weekly task for 4 weeks
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Weekly review",
    "description": "Review weekly progress",
    "rrule": "FREQ=WEEKLY;COUNT=4",
    "due_at": "2026-02-10T17:00:00Z"
  }'
```

### Monthly Recurring Task

```bash
# Create monthly task for 6 months
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Monthly report",
    "description": "Submit monthly report",
    "rrule": "FREQ=MONTHLY;COUNT=6",
    "due_at": "2026-02-28T23:59:59Z"
  }'
```

### Recurring Task with UNTIL Date

```bash
# Create daily task until specific date
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Daily exercise",
    "description": "30 minutes of exercise",
    "rrule": "FREQ=DAILY;UNTIL=20261231T235959Z",
    "due_at": "2026-02-07T06:00:00Z"
  }'
```

## Testing Recurring Task Creation

### Test COUNT Limit

```bash
# Create task with COUNT=3
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test COUNT limit",
    "rrule": "FREQ=DAILY;COUNT=3",
    "due_at": "2026-02-07T10:00:00Z"
  }'

# Complete first instance (recurrence_count=0)
curl -X PATCH http://localhost:8000/api/tasks/1/complete
# Expected: Second instance created (recurrence_count=1)

# Complete second instance
curl -X PATCH http://localhost:8000/api/tasks/2/complete
# Expected: Third instance created (recurrence_count=2)

# Complete third instance
curl -X PATCH http://localhost:8000/api/tasks/3/complete
# Expected: No fourth instance created (COUNT limit reached)

# Verify in logs
dapr logs --app-id recurring-task-service | grep "COUNT limit reached"
```

### Test UNTIL Limit

```bash
# Create task with UNTIL date tomorrow
TOMORROW=$(date -u -d "+1 day" +"%Y%m%dT%H%M%SZ")

curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d "{
    \"title\": \"Test UNTIL limit\",
    \"rrule\": \"FREQ=DAILY;UNTIL=${TOMORROW}\",
    \"due_at\": \"$(date -u +"%Y-%m-%dT%H:%M:%SZ")\"
  }"

# Complete task today
curl -X PATCH http://localhost:8000/api/tasks/1/complete
# Expected: Next instance created (due tomorrow)

# Complete task tomorrow (after UNTIL date)
curl -X PATCH http://localhost:8000/api/tasks/2/complete
# Expected: No next instance created (UNTIL limit reached)

# Verify in logs
dapr logs --app-id recurring-task-service | grep "UNTIL limit reached"
```

### Test Invalid rrule Pattern

```bash
# Create task with invalid rrule
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test invalid rrule",
    "rrule": "INVALID_PATTERN",
    "due_at": "2026-02-07T10:00:00Z"
  }'

# Complete task
curl -X PATCH http://localhost:8000/api/tasks/1/complete

# Check logs - error should be logged, service should not crash
dapr logs --app-id recurring-task-service | grep "Invalid rrule pattern"
```

### Test Idempotency

```bash
# Publish same event twice
CORRELATION_ID="test-correlation-id"

for i in {1..2}; do
  curl -X POST http://localhost:3502/v1.0/publish/kafka-pubsub/task-events \
    -H "Content-Type: application/json" \
    -d "{
      \"event_type\": \"completed\",
      \"task_id\": 123,
      \"user_id\": \"test-user\",
      \"task_data\": {
        \"title\": \"Test task\",
        \"rrule\": \"FREQ=DAILY;COUNT=5\",
        \"recurrence_count\": 0
      },
      \"timestamp\": \"2026-02-06T10:00:00Z\",
      \"correlation_id\": \"${CORRELATION_ID}\",
      \"version\": \"1.0\"
    }"
done

# Check logs - second event should be skipped
dapr logs --app-id recurring-task-service | grep "Duplicate event skipped"
```

## Monitoring Recurring Task Creation

### Check Creation Status

```bash
# View service logs
kubectl logs <recurring-pod> -c recurring-task-service -n todo

# Filter for successful creations
kubectl logs <recurring-pod> -c recurring-task-service -n todo | grep "Next instance created"

# Filter for failures
kubectl logs <recurring-pod> -c recurring-task-service -n todo | grep "Task creation failed"

# Filter for series completions
kubectl logs <recurring-pod> -c recurring-task-service -n todo | grep "Recurring series complete"
```

### Check Metrics

```bash
# Query Prometheus metrics (if configured)
curl http://localhost:9090/metrics | grep recurring_tasks_created_total

# Expected metrics:
# recurring_tasks_created_total{status="success"} 150
# recurring_tasks_created_total{status="failure"} 2
# recurring_task_creation_duration_seconds_sum 45.2
# recurring_task_creation_duration_seconds_count 152
```

### Check Dead Letter Queue

```bash
# View DLQ messages
kafka-console-consumer --bootstrap-server <broker> \
  --topic task-events-dlq \
  --from-beginning

# Count DLQ messages
kafka-run-class kafka.tools.GetOffsetShell \
  --broker-list <broker> \
  --topic task-events-dlq
```

## Troubleshooting

### Next Instance Not Created

**Check event publishing**:
```bash
# Verify backend publishes "completed" events
dapr logs --app-id backend | grep "Event published: completed"
```

**Check Dapr subscription**:
```bash
# Verify subscription is registered
curl http://localhost:8002/dapr/subscribe

# Expected response:
# [{"pubsubname": "kafka-pubsub", "topic": "task-events", "route": "/task-events"}]
```

**Check service logs**:
```bash
# View recurring service logs
dapr logs --app-id recurring-task-service

# Look for event processing
# "Event processed: completed"
```

### rrule Parsing Errors

**Check rrule format**:
```python
# Test rrule parsing locally
from dateutil.rrule import rrulestr
from datetime import datetime

rrule_str = "FREQ=DAILY;COUNT=5"
rrule = rrulestr(rrule_str, dtstart=datetime.utcnow())
print(rrule.after(datetime.utcnow()))
```

**Check service logs**:
```bash
# View parsing errors
kubectl logs <recurring-pod> -c recurring-task-service -n todo | grep "rrule parsing failed"
```

### Task Creation Failures

**Check backend API**:
```bash
# Test backend API directly
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test task",
    "user_id": "test-user"
  }'
```

**Check authentication**:
```bash
# Verify service account credentials
kubectl get secret recurring-service-credentials -n todo -o yaml
```

**Check retry attempts**:
```bash
# View retry logs
kubectl logs <recurring-pod> -c recurring-task-service -n todo | grep "Task creation failed"

# Should see 3 retry attempts before DLQ
```

### Redis Connection Issues

**Check Redis connectivity**:
```bash
# Test Redis connection
redis-cli -u $REDIS_URL ping

# Expected: PONG
```

**Check Redis logs**:
```bash
# View Redis logs
kubectl logs <redis-pod> -n todo
```

**Fallback to in-memory cache**:
```bash
# If Redis unavailable, service uses in-memory cache
# Check logs: "Using in-memory idempotency cache"
```

### High Latency

**Check event processing time**:
```bash
# Monitor processing duration
kubectl logs <recurring-pod> -c recurring-task-service -n todo | grep "duration"
```

**Check backend API latency**:
```bash
# Test API response time
time curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "user_id": "test"}'
```

**Check Kafka lag**:
```bash
# Check consumer group lag
kafka-consumer-groups --bootstrap-server <broker> \
  --group recurring-task-service \
  --describe
```

## Performance Optimization

### Connection Pooling

```python
# Reuse HTTP client for backend API
class TaskCreator:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)

    async def create_task(self, task: Task) -> Task:
        response = await self.client.post(...)
        return Task(**response.json())

    async def close(self):
        await self.client.aclose()
```

### Batch Processing

```python
# Process multiple events in parallel (if needed)
async def process_events_batch(events: List[dict]):
    tasks = [handle_task_event(event) for event in events]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results
```

### Redis Connection Pool

```python
# Configure Redis connection pool
redis_client = await redis.from_url(
    redis_url,
    max_connections=50,
    decode_responses=True
)
```

## Best Practices

### rrule Pattern Design
- ✅ Use COUNT for finite recurrence (e.g., "FREQ=DAILY;COUNT=5")
- ✅ Use UNTIL for time-bounded recurrence (e.g., "FREQ=WEEKLY;UNTIL=20261231T235959Z")
- ✅ Test rrule patterns before deploying
- ✅ Document rrule patterns in task descriptions
- ❌ Don't use both COUNT and UNTIL (COUNT takes precedence)

### Event Handling
- ✅ Implement idempotent event handlers
- ✅ Use correlation IDs for deduplication
- ✅ Log all received events with structured logging
- ✅ Return 200 OK to acknowledge successful processing
- ✅ Raise exceptions for retry-able failures
- ❌ Don't process duplicate events

### Task Creation
- ✅ Reuse backend API for task creation
- ✅ Include all original task properties (title, description, priority, tags)
- ✅ Increment recurrence_count for each instance
- ✅ Set parent_task_id to original task ID
- ✅ Calculate due_at from completion time (not original due_at)
- ❌ Don't create tasks directly in database

### Error Handling
- ✅ Log all failures with correlation IDs
- ✅ Use retry logic with exponential backoff
- ✅ Send failed events to dead letter queue
- ✅ Monitor DLQ for manual review
- ✅ Handle invalid rrule patterns gracefully (no crash)

## Next Steps

1. **Deploy to Kubernetes**: Create Helm chart and deploy with Dapr sidecar
2. **Add Monitoring**: Configure metrics and alerting
3. **Test Edge Cases**: Test complex rrule patterns (BYDAY, BYMONTH)
4. **Optimize Performance**: Tune connection pools and timeouts
5. **Document Patterns**: Create rrule pattern library for users

## Resources

- [RFC 5545 (iCalendar)](https://tools.ietf.org/html/rfc5545)
- [python-dateutil Documentation](https://dateutil.readthedocs.io/en/stable/rrule.html)
- [Dapr Pub/Sub Documentation](https://docs.dapr.io/developing-applications/building-blocks/pubsub/)
- [rrule Pattern Examples](https://icalendar.org/rrule-tool.html)
