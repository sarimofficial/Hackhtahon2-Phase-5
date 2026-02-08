---
name: Evolve MCP Tools for Events
description: This skill should be used when retrofitting existing MCP tool handlers with Kafka event publishing via Dapr to enable event-driven workflows for notifications, recurring tasks, and audit logging.
---

# Evolve MCP Tools for Events

## Purpose

Retrofit existing MCP tool handlers with Kafka event publishing capabilities to enable event-driven architecture. This skill provides patterns and utilities for adding Dapr pub/sub event publishing to MCP tools without breaking existing functionality, allowing downstream services to react to task lifecycle events.

## When to Use This Skill

Invoke this skill when:
- Adding event publishing to existing MCP tools (add_task, complete_task, update_task, delete_task)
- Migrating from synchronous to event-driven architecture
- Enabling downstream services (recurring-service, notification-service) to react to task changes
- Implementing Phase V event-driven capabilities in existing MCP server
- User requests event integration, Kafka publishing, or event-driven workflows
- Retrofitting tools without rewriting core logic

## Architecture Overview

### Event Publishing Pattern

```
MCP Tool Handler → Database Operation → Commit → Publish Event → Return Response
                                                      ↓
                                                   Kafka Topic
                                                      ↓
                                            Downstream Consumers
```

**Key Principle**: Event publishing happens AFTER successful database operations and should NEVER block or fail the tool execution.

### Event Flow

1. **Tool receives request** from OpenAI Agents SDK
2. **Validate arguments** and check permissions
3. **Perform database operation** (create, update, delete)
4. **Commit transaction** to database
5. **Publish event** to Kafka via Dapr (non-blocking)
6. **Return success response** to agent

## Implementation Workflow

### Step 1: Identify Tools Requiring Events

Determine which MCP tools need event publishing based on downstream requirements.

**Tools That Should Publish Events**:

1. **add_task** → `created` event
   - Triggers: Audit logging, initial notifications
   - Consumers: Notification service, audit service

2. **complete_task** → `completed` event
   - Triggers: Recurring task creation, completion notifications
   - Consumers: Recurring service, notification service

3. **update_task** → `updated` event
   - Triggers: Change notifications, audit logging
   - Consumers: Notification service, audit service

4. **delete_task** → `deleted` event
   - Triggers: Deletion notifications, cleanup tasks
   - Consumers: Notification service, audit service

**Tools That May NOT Need Events**:
- **list_tasks** - Read-only, no state change
- **get_task** - Read-only, no state change

### Step 2: Add Event Publisher Utility

Create a reusable event publishing utility that all tools can use.

**Reference**: See `assets/event_publisher.py` for complete implementation.

**File Location**: `backend/utils/event_publisher.py` or `backend/events.py`

**Key Functions**:

1. **publish_task_event()**: Publishes events to Kafka via Dapr
   ```python
   async def publish_task_event(
       event_type: str,
       task_id: str,
       user_id: str,
       task_data: Optional[Dict[str, Any]] = None
   ) -> bool:
       url = f"http://localhost:3500/v1.0/publish/kafka-pubsub/task-events"
       # ... publish logic
   ```

2. **create_task_data()**: Extracts relevant task data for events
   ```python
   def create_task_data(task) -> Dict[str, Any]:
       return {
           "title": task.title,
           "description": task.description,
           "completed": task.completed,
           # ... other fields
       }
   ```

**Configuration**:
- **DAPR_HTTP_PORT**: 3500 (default Dapr sidecar port)
- **PUBSUB_NAME**: "kafka-pubsub" (Dapr component name)
- **TOPIC_NAME**: "task-events" (Kafka topic)

### Step 3: Update MCP Tool Handlers

Retrofit each tool handler with event publishing after database operations.

**Pattern for All Tools**:

```python
async def handle_TOOL_NAME(arguments: dict) -> dict:
    # 1. Extract and validate arguments
    # 2. Perform database operation
    # 3. Commit transaction
    # 4. ✨ Publish event (NEW)
    # 5. Return response
```

#### Example: add_task Tool

**Before** (see `assets/before_add_task.py`):
```python
async def handle_add_task(arguments: dict) -> dict:
    # ... validation ...

    async with get_db_session() as session:
        task = Task(...)
        session.add(task)
        await session.commit()

        return {"success": True, "task_id": str(task.id)}
```

**After** (see `assets/after_add_task.py`):
```python
from backend.events import publish_task_event, create_task_data

async def handle_add_task(arguments: dict) -> dict:
    # ... validation ...

    async with get_db_session() as session:
        task = Task(...)
        session.add(task)
        await session.commit()
        await session.refresh(task)

        # ✨ NEW: Publish creation event
        await publish_task_event(
            event_type="created",
            task_id=str(task.id),
            user_id=user_email,
            task_data=create_task_data(task)
        )

        return {"success": True, "task_id": str(task.id)}
```

**Key Changes**:
1. Import event publisher functions
2. Add `await session.refresh(task)` to ensure task has all fields
3. Call `publish_task_event()` after commit
4. Pass appropriate event_type and task data

#### Example: complete_task Tool

**Reference**: See `assets/after_complete_task.py` for complete implementation.

**Key Addition**:
```python
# Mark as completed
task.completed = True
await session.commit()

# ✨ Publish completion event
await publish_task_event(
    event_type="completed",
    task_id=str(task.id),
    user_id=user_email,
    task_data=create_task_data(task)
)
```

**Important**: Include `rrule` field in task_data for recurring task support:
```python
task_data = {
    "title": task.title,
    "rrule": task.rrule,  # Critical for recurring-service
    "due_date": task.due_date.isoformat() if task.due_date else None
}
```

#### Example: update_task Tool

**Reference**: See `assets/after_update_delete.py` for complete implementation.

**Key Addition**:
```python
# Update fields
if title:
    task.title = title
await session.commit()

# ✨ Publish update event
await publish_task_event(
    event_type="updated",
    task_id=str(task.id),
    user_id=user_email,
    task_data=create_task_data(task)
)
```

#### Example: delete_task Tool

**Reference**: See `assets/after_update_delete.py` for complete implementation.

**Key Addition**:
```python
# Store task data BEFORE deletion
task_data = create_task_data(task)

# Delete task
await session.delete(task)
await session.commit()

# ✨ Publish deletion event
await publish_task_event(
    event_type="deleted",
    task_id=task_id,
    user_id=user_email,
    task_data=task_data  # Use stored data
)
```

**Critical**: Capture task data BEFORE deleting from database.

### Step 4: Handle Event Publishing Failures

Ensure event publishing failures don't break tool functionality.

**Error Handling Pattern**:

```python
async def publish_task_event(...) -> bool:
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(url, json=payload, timeout=5.0)
            response.raise_for_status()
            logger.info(f"Published {event_type} event")
            return True
    except httpx.HTTPError as e:
        logger.error(f"Failed to publish event: {e}")
        # ⚠️ DON'T RAISE - log and continue
        return False
```

**Key Principles**:
- **Non-blocking**: Event failures don't fail the tool
- **Logging**: Always log failures for debugging
- **Timeout**: Set reasonable timeout (5 seconds)
- **Return bool**: Indicate success/failure for monitoring

**Why Non-blocking?**
- Database operation already succeeded
- User's action should complete successfully
- Event publishing is "best effort"
- Downstream services should handle missing events gracefully

### Step 5: Update Tool Imports

Ensure all tools import the event publisher utility.

**Add to Tool Handler File** (e.g., `backend/mcp/tools.py`):

```python
from backend.events import publish_task_event, create_task_data
import logging

logger = logging.getLogger(__name__)
```

**Dependencies** (add to `requirements.txt` if not present):
```
httpx>=0.25.0
```

### Step 6: Test Updated Tools

Verify that tools work correctly with event publishing.

**Testing Checklist**:

1. **Tool Functionality**: Ensure tool still works without Dapr
   ```python
   # Test add_task
   result = await handle_add_task({
       "title": "Test task",
       "user_email": "user@example.com"
   })
   assert result["success"] == True
   ```

2. **Event Publishing**: Verify events are published when Dapr is available
   ```bash
   # Check backend logs
   kubectl logs -n todo <backend-pod> | grep "Published created event"
   ```

3. **Event Payload**: Verify event structure is correct
   ```json
   {
     "event_type": "created",
     "task_id": "uuid",
     "user_id": "user@example.com",
     "task_data": {
       "title": "Test task",
       "completed": false
     }
   }
   ```

4. **Failure Handling**: Verify tool works when Dapr is unavailable
   ```bash
   # Stop Dapr sidecar temporarily
   # Tool should still succeed, just log event publishing failure
   ```

5. **Downstream Consumers**: Verify events are received
   ```bash
   # Check recurring-service logs
   kubectl logs -n todo <recurring-pod> | grep "Received event: completed"
   ```

## Event Types and Payloads

### Event Type: `created`

**When**: New task is created via add_task tool

**Payload**:
```json
{
  "event_type": "created",
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user@example.com",
  "task_data": {
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "completed": false,
    "due_date": "2024-01-15T10:00:00Z",
    "rrule": null
  }
}
```

**Consumers**: Notification service (creation notification), audit service

### Event Type: `completed`

**When**: Task is marked as completed via complete_task tool

**Payload**:
```json
{
  "event_type": "completed",
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user@example.com",
  "task_data": {
    "title": "Weekly meeting",
    "completed": true,
    "rrule": "FREQ=WEEKLY;BYDAY=MO",
    "due_date": "2024-01-15T10:00:00Z"
  }
}
```

**Consumers**: Recurring service (creates next instance), notification service (completion notification)

**Critical Field**: `rrule` must be included for recurring task support

### Event Type: `updated`

**When**: Task fields are modified via update_task tool

**Payload**:
```json
{
  "event_type": "updated",
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user@example.com",
  "task_data": {
    "title": "Updated title",
    "description": "Updated description",
    "completed": false
  }
}
```

**Consumers**: Notification service (update notification), audit service

### Event Type: `deleted`

**When**: Task is permanently deleted via delete_task tool

**Payload**:
```json
{
  "event_type": "deleted",
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user@example.com",
  "task_data": {
    "title": "Deleted task",
    "description": "Task that was deleted"
  }
}
```

**Consumers**: Notification service (deletion notification), audit service

## Best Practices

### Event Publishing

- **After Commit**: Always publish events AFTER database commit succeeds
- **Non-blocking**: Event failures should not fail the tool
- **Async**: Use async HTTP client for event publishing
- **Timeout**: Set reasonable timeout (5 seconds recommended)
- **Logging**: Log both successes and failures

### Data Consistency

- **Refresh Task**: Call `await session.refresh(task)` after commit to get all fields
- **Capture Before Delete**: Store task data before deletion
- **Include All Fields**: Ensure task_data includes all fields needed by consumers
- **UTC Timestamps**: Use UTC for all datetime fields

### Error Handling

- **Try-Except**: Wrap event publishing in try-except
- **Don't Raise**: Log errors but don't raise exceptions
- **Return Bool**: Return success/failure for monitoring
- **Graceful Degradation**: Tool should work without Dapr

### Testing

- **Unit Tests**: Test tools with mocked event publisher
- **Integration Tests**: Test with real Dapr sidecar
- **Failure Tests**: Test behavior when Dapr is unavailable
- **Event Validation**: Verify event payload structure
- **Consumer Tests**: Verify downstream services receive events

### Performance

- **Connection Pooling**: Reuse HTTP client when possible
- **Async Operations**: Use async for both DB and HTTP
- **Batch Events**: Consider batching for bulk operations
- **Monitor Latency**: Track event publishing latency

## Troubleshooting

### Events Not Published

**Symptoms**: Tool succeeds but no events in Kafka

**Checks**:
1. Verify Dapr sidecar is running: `kubectl get pods -n todo`
2. Check Dapr pubsub component exists: `kubectl get components -n todo | grep kafka-pubsub`
3. Verify DAPR_HTTP_PORT is correct (default: 3500)
4. Check backend logs for event publishing errors
5. Verify Kafka broker is accessible

**Common Causes**:
- Dapr sidecar not injected (missing annotations)
- Pubsub component misconfigured
- Kafka broker unreachable
- Network policy blocking Dapr communication

### Tool Failures After Adding Events

**Symptoms**: Tool fails after adding event publishing

**Cause**: Event publishing error is being raised instead of logged

**Solution**:
```python
# ❌ BAD - raises exception
await publish_task_event(...)  # If this fails, tool fails

# ✅ GOOD - logs error and continues
try:
    await publish_task_event(...)
except Exception as e:
    logger.error(f"Event publishing failed: {e}")
    # Continue - don't raise
```

### Missing Fields in Events

**Symptoms**: Downstream services fail due to missing data

**Cause**: task_data doesn't include required fields

**Solution**:
- Ensure `create_task_data()` includes all necessary fields
- For recurring tasks, include `rrule` field
- For reminders, include `due_date` field
- Call `await session.refresh(task)` before creating task_data

### Duplicate Events

**Symptoms**: Same event published multiple times

**Cause**: Tool called multiple times or retry logic

**Solution**:
- Implement idempotency in downstream consumers
- Add event ID for deduplication
- Check for duplicate tool calls in agent logic

## Migration Checklist

Before marking event integration as complete, verify:

- [ ] Event publisher utility created (`backend/events.py`)
- [ ] All CRUD tools updated (add, complete, update, delete)
- [ ] Event publishing happens AFTER database commit
- [ ] Error handling prevents event failures from breaking tools
- [ ] Logging tracks event publishing successes and failures
- [ ] Dependencies added (`httpx` in requirements.txt)
- [ ] Unit tests updated to mock event publisher
- [ ] Integration tests verify events are published
- [ ] Dapr pubsub component exists (`kafka-pubsub`)
- [ ] Downstream consumers ready (recurring-service, notification-service)
- [ ] End-to-end test passes (tool → event → consumer)
- [ ] Documentation updated with event types and payloads
- [ ] Monitoring configured for event publishing metrics

## Example: Complete Migration

**User Request**: "Add event publishing to all MCP tools"

**Agent Actions**:

1. Create event publisher utility:
   - Copy `assets/event_publisher.py` to `backend/events.py`
   - Configure Dapr settings (port, pubsub name, topic)

2. Update add_task tool:
   - Import event publisher functions
   - Add event publishing after commit
   - Test tool functionality

3. Update complete_task tool:
   - Add completion event publishing
   - Include rrule field for recurring tasks
   - Test with recurring task

4. Update update_task tool:
   - Add update event publishing
   - Test field updates

5. Update delete_task tool:
   - Capture task data before deletion
   - Add deletion event publishing
   - Test deletion

6. Test end-to-end:
   - Create task → verify created event
   - Complete task → verify completed event → verify recurring-service creates next instance
   - Update task → verify updated event
   - Delete task → verify deleted event

## Integration with Other Skills

This skill works in conjunction with:
- **kafka-event-publisher**: Provides the event publishing pattern
- **recurring-task-engine**: Consumes completion events
- **dapr-cron-reminder**: Works with task events
- **mcp-server**: Defines the MCP tools being updated

Ensure Dapr components (kafka-pubsub) exist before adding event publishing to tools.
