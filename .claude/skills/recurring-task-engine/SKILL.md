---
name: Recurring Task Engine
description: This skill should be used when implementing recurring task functionality using RFC 5545 rrule patterns, event-driven architecture with Kafka, and automatic next-instance creation upon task completion.
---

# Recurring Task Engine

## Purpose

Implement event-driven recurring task functionality for the Todo application using RFC 5545 recurrence rules (rrule) and Kafka event streaming. When a recurring task is completed, the system automatically creates the next instance based on the recurrence pattern, enabling features like daily reminders, weekly meetings, and monthly reports.

## When to Use This Skill

Invoke this skill when:
- Implementing recurring task functionality in the Todo application
- Adding rrule field to the Task database model
- Setting up event-driven task recurrence via Kafka
- Creating the recurring-service microservice
- Integrating task completion events with automatic next-instance creation
- User requests recurring tasks, scheduled tasks, or repeating reminders
- Implementing Phase V event-driven architecture for task recurrence

## Architecture Overview

### Event-Driven Flow

```
User completes task → Backend publishes "completed" event → Kafka (task-events topic)
                                                                    ↓
                                                          Recurring Service consumes event
                                                                    ↓
                                                    Check if task has rrule (is recurring)
                                                                    ↓
                                                    Calculate next occurrence using rrule
                                                                    ↓
                                                    Create new task instance in database
```

### Components

1. **Database Schema**: Task model with `rrule` and `parent_task_id` fields
2. **Event Publisher**: Backend publishes completion events (via `kafka-event-publisher` skill)
3. **Recurring Service**: Standalone microservice that consumes events and creates next instances
4. **rrule Library**: Python `dateutil.rrule` for RFC 5545 recurrence calculations

## Implementation Workflow

### Step 1: Update Database Schema

Add recurring task support to the Task model by adding two new fields.

**Reference**: See `assets/task_model.py` for the complete model definition.

**Fields to Add**:

1. **rrule** (Optional[str], max_length=500):
   - Stores RFC 5545 recurrence rule string
   - Examples: `"FREQ=DAILY;INTERVAL=1"`, `"FREQ=WEEKLY;BYDAY=MO,WE,FR"`
   - If None, task is not recurring

2. **parent_task_id** (Optional[UUID], foreign_key="tasks.id"):
   - Links to the original recurring task
   - Helps track the chain of recurring instances
   - Optional field for audit trail

**Database Migration**:

If the tasks table already exists, create a migration:

```sql
-- Add rrule column
ALTER TABLE tasks ADD COLUMN rrule VARCHAR(500);

-- Add parent_task_id for tracking recurring chains
ALTER TABLE tasks ADD COLUMN parent_task_id UUID REFERENCES tasks(id);

-- Add index for performance
CREATE INDEX idx_tasks_rrule ON tasks(rrule) WHERE rrule IS NOT NULL;
```

**SQLModel Update**:

Update `backend/models.py` or the appropriate model file:

```python
from sqlmodel import Field, SQLModel
from typing import Optional
import uuid

class Task(SQLModel, table=True):
    # ... existing fields ...

    rrule: Optional[str] = Field(default=None, max_length=500)
    parent_task_id: Optional[uuid.UUID] = Field(default=None, foreign_key="tasks.id")
```

**Validation**: Ensure the rrule field accepts valid RFC 5545 strings. Use the `validate_rrule()` function from `assets/rrule_utils.py` in API validation.

### Step 2: Integrate Event Publishing on Task Completion

Ensure that when a task is completed, a "completed" event is published to Kafka.

**Reference**: Use the `kafka-event-publisher` skill for event publishing implementation.

**Integration Points**:

1. **FastAPI Endpoint** (`backend/routes/tasks.py`):
   ```python
   @router.patch("/tasks/{task_id}/complete")
   async def complete_task(...):
       # Mark task as completed
       task.completed = True
       await session.commit()

       # Publish completion event
       await publish_task_event(
           event_type="completed",
           task_id=str(task.id),
           user_id=str(current_user.id),
           task_data={
               "title": task.title,
               "rrule": task.rrule,  # Include rrule in event
               "due_date": task.due_date.isoformat() if task.due_date else None
           }
       )
   ```

2. **MCP Tool Handler** (`backend/mcp/tools.py`):
   ```python
   async def handle_complete_task(arguments: dict):
       # Complete task in database
       task.completed = True
       await session.commit()

       # Publish event
       await publish_task_event(
           event_type="completed",
           task_id=str(task.id),
           user_id=user_email,
           task_data={
               "title": task.title,
               "rrule": task.rrule
           }
       )
   ```

**Critical**: Always include the `rrule` field in the event payload so the recurring service can determine if the task is recurring.

### Step 3: Create Recurring Service Microservice

Create a new standalone microservice that consumes task completion events and creates next recurring instances.

**Service Structure**:
```
recurring-service/
├── main.py              # FastAPI application (from assets/fastapi_app.py)
├── event_consumer.py    # Event handling logic (from assets/event_consumer.py)
├── rrule_utils.py       # rrule parsing utilities (from assets/rrule_utils.py)
├── requirements.txt     # Dependencies
└── Dockerfile           # Container image (optional)
```

**Implementation Steps**:

1. **Create Service Directory**:
   ```bash
   mkdir -p recurring-service
   ```

2. **Copy Asset Files**:
   - Copy `assets/fastapi_app.py` to `recurring-service/main.py`
   - Copy `assets/event_consumer.py` to `recurring-service/event_consumer.py`
   - Copy `assets/rrule_utils.py` to `recurring-service/rrule_utils.py`

3. **Create requirements.txt**:
   ```
   fastapi==0.104.1
   uvicorn[standard]==0.24.0
   sqlmodel==0.0.14
   asyncpg==0.29.0
   python-dateutil==2.8.2
   httpx==0.25.2
   ```

4. **Configure Database Connection**:
   - Reuse the database connection logic from backend
   - Ensure async session management is properly configured
   - Use environment variable for `DATABASE_URL`

5. **Set Up Dapr Subscription**:
   - The service exposes `/dapr/subscribe` endpoint
   - Dapr automatically routes `task-events` to `/task-events` endpoint
   - No manual Kafka consumer code needed (Dapr handles it)

### Step 4: Implement rrule Calculation Logic

Use the `dateutil.rrule` library to calculate next occurrences.

**Reference**: See `assets/rrule_utils.py` for complete implementation.

**Key Functions**:

1. **parse_rrule(rrule_string, dtstart)**: Parse rrule string into rrule object
2. **calculate_next_occurrence(rrule_string, completed_at, original_due_date)**: Calculate next due date
3. **validate_rrule(rrule_string)**: Validate rrule syntax

**Common rrule Patterns**:

```python
COMMON_PATTERNS = {
    "daily": "FREQ=DAILY;INTERVAL=1",
    "weekly": "FREQ=WEEKLY;INTERVAL=1",
    "biweekly": "FREQ=WEEKLY;INTERVAL=2",
    "monthly": "FREQ=MONTHLY;INTERVAL=1",
    "yearly": "FREQ=YEARLY;INTERVAL=1",
    "weekdays": "FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR",
    "weekends": "FREQ=WEEKLY;BYDAY=SA,SU",
}
```

**Example Usage**:

```python
from datetime import datetime, timezone
from rrule_utils import calculate_next_occurrence

# Task completed today, was due today, recurs weekly
next_due = calculate_next_occurrence(
    rrule_string="FREQ=WEEKLY;INTERVAL=1",
    completed_at=datetime.now(timezone.utc),
    original_due_date=datetime.now(timezone.utc)
)
# Returns: 7 days from now
```

### Step 5: Handle Event Consumption and Task Creation

Implement the event handler that creates the next recurring task instance.

**Reference**: See `assets/event_consumer.py` for complete implementation.

**Event Handler Logic**:

```python
async def handle_task_completed_event(event_data: Dict[str, Any]):
    # 1. Extract event data
    event_type = event_data.get("event_type")
    if event_type != "completed":
        return {"status": "ignored"}

    task_id = event_data.get("task_id")
    user_id = event_data.get("user_id")
    task_data = event_data.get("task_data", {})
    rrule_string = task_data.get("rrule")

    # 2. Check if recurring
    if not rrule_string:
        return {"status": "ignored", "reason": "Not recurring"}

    # 3. Fetch completed task from database
    completed_task = await session.get(Task, task_id)

    # 4. Calculate next occurrence
    next_due_date = calculate_next_occurrence(
        rrule_string=rrule_string,
        completed_at=datetime.now(timezone.utc),
        original_due_date=completed_task.due_date
    )

    if not next_due_date:
        return {"status": "completed", "reason": "No more occurrences"}

    # 5. Create next task instance
    next_task = Task(
        title=completed_task.title,
        description=completed_task.description,
        user_id=user_id,
        completed=False,
        due_date=next_due_date,
        rrule=rrule_string,  # Preserve for future recurrences
        parent_task_id=task_id  # Link to original
    )

    session.add(next_task)
    await session.commit()

    return {"status": "success", "next_task_id": str(next_task.id)}
```

### Step 6: Deploy Recurring Service

Deploy the recurring-service as a separate microservice with Dapr sidecar.

**Deployment Options**:

1. **Local Development** (with Dapr):
   ```bash
   dapr run --app-id recurring-service --app-port 8002 --dapr-http-port 3502 \
     -- uvicorn main:app --host 0.0.0.0 --port 8002
   ```

2. **Kubernetes** (use `helm-chart-microservice` skill):
   - Create Helm chart for recurring-service
   - Include Dapr annotations: `dapr.io/app-id: "recurring-service"`
   - Set app port: `dapr.io/app-port: "8002"`
   - Deploy to `todo` namespace

**Environment Variables**:
```bash
DATABASE_URL=postgresql+asyncpg://user:pass@host/db
DAPR_HTTP_PORT=3502
LOG_LEVEL=info
```

**Health Check**:
```bash
curl http://localhost:8002/health
# Expected: {"status": "healthy", "service": "recurring-service"}
```

### Step 7: Verify End-to-End Flow

Test the complete recurring task workflow.

**Test Scenario**:

1. **Create a recurring task**:
   ```bash
   curl -X POST http://localhost:8000/api/tasks \
     -H "Authorization: Bearer <token>" \
     -d '{
       "title": "Daily standup",
       "rrule": "FREQ=DAILY;INTERVAL=1",
       "due_date": "2024-01-15T09:00:00Z"
     }'
   ```

2. **Complete the task**:
   ```bash
   curl -X PATCH http://localhost:8000/api/tasks/{task_id}/complete \
     -H "Authorization: Bearer <token>"
   ```

3. **Verify event published**:
   - Check backend logs for "Published completed event"
   - Check Dapr logs: `kubectl logs -n todo <backend-pod> -c daprd | grep publish`

4. **Verify recurring service received event**:
   - Check recurring-service logs: `kubectl logs -n todo <recurring-pod> -c recurring-service`
   - Look for "Received event: completed for task {task_id}"

5. **Verify next instance created**:
   ```bash
   curl http://localhost:8000/api/tasks \
     -H "Authorization: Bearer <token>"
   # Should see new task with due_date = tomorrow at 09:00
   ```

## rrule Pattern Reference

### RFC 5545 Recurrence Rule Format

**Basic Structure**: `FREQ=frequency;INTERVAL=n;[additional rules]`

### Frequency Types

- **DAILY**: Every day
- **WEEKLY**: Every week
- **MONTHLY**: Every month
- **YEARLY**: Every year

### Common Patterns

**Daily Tasks**:
```
FREQ=DAILY;INTERVAL=1           # Every day
FREQ=DAILY;INTERVAL=2           # Every 2 days
FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR  # Weekdays only
```

**Weekly Tasks**:
```
FREQ=WEEKLY;INTERVAL=1          # Every week
FREQ=WEEKLY;BYDAY=MO            # Every Monday
FREQ=WEEKLY;BYDAY=MO,WE,FR      # Mon, Wed, Fri
FREQ=WEEKLY;INTERVAL=2;BYDAY=TU # Every other Tuesday
```

**Monthly Tasks**:
```
FREQ=MONTHLY;INTERVAL=1         # Every month (same day)
FREQ=MONTHLY;BYMONTHDAY=1       # First day of every month
FREQ=MONTHLY;BYMONTHDAY=-1      # Last day of every month
FREQ=MONTHLY;BYDAY=1MO          # First Monday of every month
```

**Yearly Tasks**:
```
FREQ=YEARLY;INTERVAL=1          # Every year (same date)
FREQ=YEARLY;BYMONTH=1;BYMONTHDAY=1  # Every January 1st
FREQ=YEARLY;BYMONTH=12;BYDAY=-1FR   # Last Friday of December
```

### Advanced Patterns

**Count-Limited Recurrence**:
```
FREQ=DAILY;COUNT=10             # Repeat 10 times, then stop
FREQ=WEEKLY;COUNT=4;BYDAY=MO    # Next 4 Mondays only
```

**Until-Date Recurrence**:
```
FREQ=DAILY;UNTIL=20241231T235959Z  # Repeat until Dec 31, 2024
```

**Complex Patterns**:
```
FREQ=MONTHLY;BYDAY=MO,TU,WE,TH,FR;BYSETPOS=1  # First weekday of month
FREQ=YEARLY;BYMONTH=3,6,9,12;BYMONTHDAY=15    # Quarterly on 15th
```

## Best Practices

### Database Design

- **Index rrule field**: Add index for queries filtering recurring tasks
- **Soft delete**: Consider soft deletes to preserve recurring task history
- **Audit trail**: Use `parent_task_id` to track recurring task chains
- **Due date required**: Always set `due_date` for recurring tasks (used as dtstart)

### Event Processing

- **Idempotency**: Handle duplicate events gracefully (check if next instance already exists)
- **Error handling**: Log failures but don't crash the service
- **Retry logic**: Dapr handles retries automatically; don't implement custom retry
- **Event ordering**: Process events in order to avoid race conditions

### rrule Validation

- **Validate on creation**: Check rrule syntax when task is created
- **Provide presets**: Offer common patterns (daily, weekly, monthly) in UI
- **User-friendly errors**: Convert rrule errors to readable messages
- **Test edge cases**: Leap years, DST transitions, month-end dates

### Performance

- **Async processing**: Use async database operations in event handler
- **Batch operations**: If processing many events, consider batching database writes
- **Connection pooling**: Reuse database connections across events
- **Monitoring**: Track event processing latency and failure rates

### Security

- **User isolation**: Always verify `user_id` matches the task owner
- **Rate limiting**: Prevent abuse of recurring task creation
- **Validation**: Sanitize rrule strings to prevent injection attacks
- **Authorization**: Ensure only task owner can create recurring tasks

## Troubleshooting

### Next Instance Not Created

**Symptoms**: Task completed but no new instance appears

**Checks**:
1. Verify event was published: Check backend logs for "Published completed event"
2. Verify recurring service received event: Check recurring-service logs
3. Check rrule field: Ensure task has valid rrule string
4. Verify Dapr subscription: `kubectl get subscriptions -n todo`
5. Check database connection: Ensure recurring-service can access database

**Common Causes**:
- rrule field is null or empty
- Event not published (kafka-event-publisher not integrated)
- Recurring service not running or not subscribed to topic
- Database connection failure in recurring service

### Invalid rrule Errors

**Symptoms**: `ValueError` or `ParserError` when parsing rrule

**Solution**:
- Validate rrule on task creation using `validate_rrule()`
- Provide user-friendly error messages
- Offer rrule presets to avoid manual entry
- Test rrule patterns before deployment

### Duplicate Task Instances

**Symptoms**: Multiple next instances created for same completion

**Cause**: Event processed multiple times (Kafka retry or duplicate)

**Solution**:
- Implement idempotency check: Query for existing next instance before creating
- Use unique constraint on (parent_task_id, due_date) if appropriate
- Log duplicate detection for monitoring

### Incorrect Next Occurrence Date

**Symptoms**: Next task due date is wrong

**Checks**:
1. Verify rrule pattern is correct
2. Check `dtstart` (original due date) is set correctly
3. Verify timezone handling (use UTC consistently)
4. Test rrule calculation with `calculate_next_occurrence()`

**Common Issues**:
- Missing or incorrect `due_date` on original task
- Timezone mismatch between completion time and due date
- rrule pattern doesn't match user expectation (e.g., BYMONTHDAY=31 skips short months)

## Integration Checklist

Before marking recurring task implementation as complete, verify:

- [ ] Task model includes `rrule` and `parent_task_id` fields
- [ ] Database migration applied successfully
- [ ] Event publishing integrated in complete_task endpoint/tool
- [ ] Event payload includes `rrule` field
- [ ] Recurring service created with all asset files
- [ ] rrule_utils.py correctly calculates next occurrences
- [ ] Event consumer handles completion events
- [ ] Dapr subscription configured (`/dapr/subscribe` endpoint)
- [ ] Service deployed with Dapr sidecar annotations
- [ ] End-to-end test passes (create → complete → verify next instance)
- [ ] Common rrule patterns tested (daily, weekly, monthly)
- [ ] Error handling for invalid rrule strings
- [ ] Logging and monitoring in place
- [ ] Documentation updated with rrule pattern examples

## Example: Complete Implementation

**User Request**: "Implement recurring tasks with daily and weekly patterns"

**Agent Actions**:

1. Update Task model:
   - Add `rrule: Optional[str]` field
   - Add `parent_task_id: Optional[UUID]` field
   - Run database migration

2. Integrate event publishing:
   - Update `complete_task` endpoint to publish events with rrule
   - Update MCP `complete_task` tool handler

3. Create recurring-service:
   - Copy `assets/fastapi_app.py` to `recurring-service/main.py`
   - Copy `assets/event_consumer.py` and `assets/rrule_utils.py`
   - Create `requirements.txt` with dependencies
   - Configure database connection

4. Deploy service:
   - Use `helm-chart-microservice` skill to create Helm chart
   - Deploy to Kubernetes with Dapr annotations
   - Verify health endpoint

5. Test workflow:
   - Create daily recurring task: `"FREQ=DAILY;INTERVAL=1"`
   - Complete task
   - Verify next instance created with tomorrow's due date

## Integration with Other Skills

This skill works in conjunction with:
- **kafka-event-publisher**: Publishes completion events that trigger recurrence
- **helm-chart-microservice**: Deploys recurring-service to Kubernetes
- **dapr-component-generator**: Creates kafka-pubsub component for event streaming
- **sqlmodel-task-models**: Defines base Task model structure

Ensure these skills are used in the correct order: database schema → event publishing → recurring service deployment.
