---
name: Kafka Event Publisher
description: This skill should be used when adding event publishing to task CRUD operations (create, update, complete, delete) using Dapr pub/sub to trigger downstream processes like notifications, recurring tasks, and audit logging.
---

# Kafka Event Publisher

## Purpose

Integrate event publishing into task CRUD operations using Dapr's pub/sub HTTP API. This skill provides patterns and utilities for publishing task lifecycle events to Kafka without direct kafka-python dependencies, enabling event-driven architecture for notifications, recurring task scheduling, and audit trails.

## When to Use This Skill

Invoke this skill when:
- Implementing or modifying task CRUD endpoints in FastAPI (`backend/routes/tasks.py`)
- Adding event publishing to MCP tool handlers (`add_task`, `update_task`, `complete_task`, `delete_task`)
- Setting up event-driven workflows that react to task state changes
- Integrating notification systems, recurring task schedulers, or audit logging
- User requests event publishing, Kafka integration, or pub/sub functionality
- Implementing Phase V event-driven architecture for the Todo application

## Event Publishing Architecture

### Dapr Pub/Sub Approach

Use Dapr's HTTP API instead of direct Kafka client libraries for several advantages:
- **Sidecar Pattern**: Dapr handles Kafka connection pooling, retries, and resilience
- **No Direct Dependencies**: Avoid kafka-python or confluent-kafka in application code
- **Consistent Interface**: Same API works across different message brokers
- **Built-in Observability**: Dapr provides metrics and tracing out of the box

### Event Flow

```
Task CRUD Operation → Publish Event via Dapr HTTP → Kafka Topic → Downstream Consumers
                                                                    ├─ Notification Service
                                                                    ├─ Recurring Task Scheduler
                                                                    └─ Audit Logger
```

## Implementation Workflow

### Step 1: Create Event Publisher Utility

Add the Dapr event publisher utility to the backend codebase. Use the template from `assets/dapr_publisher.py` as a starting point.

**File Location**: `backend/events.py` or `backend/utils/events.py`

**Key Configuration**:
- **Dapr HTTP Port**: `3500` (default Dapr sidecar port)
- **Pubsub Name**: `kafka-pubsub` (must match Dapr component name)
- **Topic Name**: `task-events` (Kafka topic for all task events)

**Event Payload Structure**:
```python
{
    "event_type": "created" | "updated" | "completed" | "deleted",
    "task_id": "uuid-string",
    "user_id": "user-email-or-id",
    "task_data": {
        "title": "Task title",
        "description": "Task description",
        "completed": false,
        # Additional task fields as needed
    }
}
```

### Step 2: Integrate with FastAPI Endpoints

For REST API endpoints in `backend/routes/tasks.py`, add event publishing after successful database operations.

**Pattern**:
1. Perform database operation (create, update, delete)
2. Commit transaction
3. Publish event via Dapr
4. Return response to client

**Reference**: See `assets/fastapi_integration_example.py` for complete examples of:
- Creating tasks with event publishing
- Completing tasks with event publishing
- Updating and deleting tasks (follow same pattern)

**Important**: Always publish events AFTER the database commit succeeds. If the commit fails, no event should be published to maintain consistency.

### Step 3: Integrate with MCP Tool Handlers

For MCP tools in the chatbot backend, add event publishing within tool handler functions.

**Pattern**:
1. Validate tool arguments
2. Perform database operation
3. Publish event via Dapr
4. Return success response with confirmation message

**Reference**: See `assets/mcp_integration_example.py` for complete examples of:
- `add_task` tool with event publishing
- `complete_task` tool with event publishing
- Other CRUD tools (follow same pattern)

**User Experience**: Include event publishing confirmation in tool response messages:
```python
return {
    "success": True,
    "message": "Task 'Buy groceries' created and event published"
}
```

### Step 4: Verify Dapr Component Configuration

Ensure the Dapr pub/sub component is properly configured before implementing event publishing.

**Required Component**: `kafka-pubsub` (created via `dapr-component-generator` skill)

**Verification**:
```bash
kubectl get components -n todo | grep kafka-pubsub
```

If the component doesn't exist, use the `dapr-component-generator` skill to create it:
- Component type: `pubsub.kafka`
- Target: Redpanda cluster
- Authentication: SASL_SSL with Kubernetes secrets

### Step 5: Test Event Publishing

After implementation, verify events are being published correctly.

**Local Testing** (with Dapr sidecar):
```bash
# Start FastAPI with Dapr sidecar
dapr run --app-id todo-backend --app-port 8000 --dapr-http-port 3500 -- uvicorn backend.main:app

# Create a task and check logs for event publishing
curl -X POST http://localhost:8000/api/tasks -H "Authorization: Bearer <token>" -d '{"title": "Test task"}'
```

**Kubernetes Testing**:
```bash
# Check Dapr sidecar logs for pub/sub activity
kubectl logs -n todo <pod-name> -c daprd | grep publish

# Verify events in Kafka topic (if consumer is available)
kubectl exec -n todo <kafka-pod> -- kafka-console-consumer --topic task-events --from-beginning
```

## Event Types and Use Cases

### Event Type: `created`
**Triggered When**: New task is created
**Downstream Actions**:
- Send creation notification to user
- Initialize recurring task schedule (if applicable)
- Log task creation in audit trail

### Event Type: `updated`
**Triggered When**: Task fields are modified (title, description, due date)
**Downstream Actions**:
- Send update notification to user
- Update recurring task schedule
- Log modification in audit trail

### Event Type: `completed`
**Triggered When**: Task is marked as completed
**Downstream Actions**:
- Send completion notification
- Trigger recurring task creation (if task is recurring)
- Update user statistics/achievements
- Archive task in audit system

### Event Type: `deleted`
**Triggered When**: Task is permanently deleted
**Downstream Actions**:
- Send deletion notification
- Cancel recurring task schedule
- Log deletion in audit trail

## Best Practices

### Error Handling
- **Non-Blocking**: Event publishing failures should NOT fail the CRUD operation
- **Logging**: Always log event publishing failures for debugging
- **Retry Logic**: Dapr handles retries automatically; don't implement custom retry in application code

**Example**:
```python
try:
    await publish_task_event(...)
except Exception as e:
    logger.error(f"Event publishing failed: {e}")
    # Continue - don't raise exception to client
```

### Event Payload Design
- **Minimal Data**: Include only essential task fields in `task_data`
- **Immutable IDs**: Always include `task_id` and `user_id` for traceability
- **Timestamps**: Consider adding `timestamp` field for event ordering
- **Idempotency**: Include event ID if consumers need idempotent processing

### Performance Considerations
- **Async Publishing**: Always use async HTTP client (httpx.AsyncClient)
- **Timeout**: Set reasonable timeout (5 seconds recommended)
- **Connection Pooling**: Reuse HTTP client instances when possible

### Security
- **User Isolation**: Always include `user_id` to enable multi-tenant event filtering
- **Sensitive Data**: Avoid including passwords, tokens, or PII in event payloads
- **Authorization**: Downstream consumers should verify user permissions before acting on events

## Troubleshooting

### Events Not Publishing
**Symptoms**: No errors, but events don't appear in Kafka
**Checks**:
1. Verify Dapr sidecar is running: `kubectl get pods -n todo` (should see `daprd` container)
2. Check Dapr component exists: `kubectl get components -n todo`
3. Verify pubsub name matches: `kafka-pubsub` in code and component YAML
4. Check Dapr logs: `kubectl logs -n todo <pod> -c daprd`

### Connection Refused Errors
**Symptoms**: `httpx.ConnectError: Connection refused to localhost:3500`
**Cause**: Dapr sidecar not running or wrong port
**Solution**:
- Local: Start app with `dapr run` command
- Kubernetes: Ensure pod has Dapr annotations for sidecar injection

### Event Publishing Timeout
**Symptoms**: `httpx.TimeoutException` after 5 seconds
**Cause**: Dapr sidecar or Kafka broker unreachable
**Solution**:
- Check Dapr component configuration (broker addresses, authentication)
- Verify network connectivity to Kafka cluster
- Check Kafka broker health

### Duplicate Events
**Symptoms**: Same event appears multiple times in Kafka
**Cause**: Application retries or Dapr retry policy
**Solution**:
- Implement idempotency in downstream consumers
- Add unique event ID to payload for deduplication
- Review Dapr component retry configuration

## Integration Checklist

Before marking event publishing implementation as complete, verify:

- [ ] Event publisher utility created in `backend/events.py`
- [ ] FastAPI endpoints publish events after successful CRUD operations
- [ ] MCP tool handlers publish events after database changes
- [ ] Event payload includes `event_type`, `task_id`, `user_id`, and `task_data`
- [ ] Error handling prevents event failures from breaking CRUD operations
- [ ] Dapr `kafka-pubsub` component exists and is configured correctly
- [ ] Local testing confirms events are published (check logs)
- [ ] Kubernetes deployment includes Dapr sidecar annotations
- [ ] Downstream consumers are ready to process events (or planned)
- [ ] Documentation updated with event schema and consumer expectations

## Example: Complete Implementation

For a complete working example combining all patterns, see:
- `assets/dapr_publisher.py` - Core event publishing utility
- `assets/fastapi_integration_example.py` - FastAPI endpoint integration
- `assets/mcp_integration_example.py` - MCP tool handler integration

Adapt these examples to match the project's specific database models, authentication, and error handling patterns.
