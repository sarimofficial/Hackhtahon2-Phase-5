# Event Schema Documentation

## Overview

All events in the Todo application follow a standardized JSON schema to ensure consistency across services and enable reliable event processing.

## Standard Event Structure

```json
{
  "event_type": "created|updated|completed|deleted|reminder",
  "task_id": 123,
  "user_id": "user-uuid",
  "task_data": {
    "id": 123,
    "title": "Task title",
    "description": "Task description",
    "completed": false,
    "due_at": "2026-02-10T15:00:00Z",
    "priority": "high",
    "rrule": "FREQ=DAILY;COUNT=5",
    "reminder_sent": false,
    "created_at": "2026-02-07T10:30:00Z",
    "updated_at": "2026-02-07T10:30:00Z"
  },
  "timestamp": "2026-02-07T10:30:00Z",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
  "version": "1.0"
}
```

## Field Definitions

### Required Fields

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| `event_type` | string | Type of event | Must be one of: created, updated, completed, deleted, reminder |
| `task_id` | integer | Task identifier | Must be positive integer (> 0) |
| `user_id` | string | User identifier | Non-empty string |
| `task_data` | object | Complete task object | Valid JSON object |
| `timestamp` | string | Event timestamp | ISO 8601 UTC format (YYYY-MM-DDTHH:MM:SSZ) |
| `correlation_id` | string | Unique event identifier | UUID v4 format |
| `version` | string | Schema version | Semantic version (default: "1.0") |

### Event Types

#### created
Published when a new task is created via `add_task` MCP tool.

**Example:**
```json
{
  "event_type": "created",
  "task_id": 123,
  "user_id": "user-uuid-123",
  "task_data": {
    "id": 123,
    "title": "New task",
    "description": "Task description",
    "completed": false,
    "priority": "medium",
    "created_at": "2026-02-07T10:30:00Z",
    "updated_at": "2026-02-07T10:30:00Z"
  },
  "timestamp": "2026-02-07T10:30:00Z",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
  "version": "1.0"
}
```

#### updated
Published when a task is updated via `update_task` MCP tool.

**Example:**
```json
{
  "event_type": "updated",
  "task_id": 123,
  "user_id": "user-uuid-123",
  "task_data": {
    "id": 123,
    "title": "Updated task title",
    "description": "Updated description",
    "completed": false,
    "updated_at": "2026-02-07T10:35:00Z"
  },
  "timestamp": "2026-02-07T10:35:00Z",
  "correlation_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
  "version": "1.0"
}
```

#### completed
Published when a task is marked complete via `complete_task` MCP tool.

**Example:**
```json
{
  "event_type": "completed",
  "task_id": 123,
  "user_id": "user-uuid-123",
  "task_data": {
    "id": 123,
    "title": "Task title",
    "completed": true,
    "rrule": "FREQ=DAILY;COUNT=5",
    "updated_at": "2026-02-07T10:40:00Z"
  },
  "timestamp": "2026-02-07T10:40:00Z",
  "correlation_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "version": "1.0"
}
```

#### deleted
Published when a task is deleted via `delete_task` MCP tool.

**Example:**
```json
{
  "event_type": "deleted",
  "task_id": 123,
  "user_id": "user-uuid-123",
  "task_data": {
    "id": 123,
    "title": "Deleted task",
    "description": "Task that was deleted",
    "completed": false,
    "created_at": "2026-02-07T10:30:00Z",
    "updated_at": "2026-02-07T10:45:00Z"
  },
  "timestamp": "2026-02-07T10:45:00Z",
  "correlation_id": "a1b2c3d4-e5f6-4789-a012-3456789abcde",
  "version": "1.0"
}
```

#### reminder
Published by cron handler when a task is due within 15 minutes.

**Example:**
```json
{
  "event_type": "reminder",
  "task_id": 123,
  "user_id": "user-uuid-123",
  "task_data": {
    "id": 123,
    "title": "Task due soon",
    "due_at": "2026-02-07T11:00:00Z",
    "priority": "high",
    "completed": false
  },
  "timestamp": "2026-02-07T10:50:00Z",
  "correlation_id": "b2c3d4e5-f6a7-4890-b123-456789abcdef",
  "version": "1.0"
}
```

## Validation Rules

### event_type Validation
```python
valid_types = {'created', 'updated', 'completed', 'deleted', 'reminder'}
if event_type not in valid_types:
    raise ValueError(f'Invalid event_type: {event_type}')
```

### task_id Validation
```python
if task_id <= 0:
    raise ValueError(f'task_id must be positive, got {task_id}')
```

### correlation_id Validation
```python
# UUID v4 format: 8-4-4-4-12 hexadecimal characters
uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$'
if not re.match(uuid_pattern, correlation_id, re.IGNORECASE):
    raise ValueError(f'Invalid correlation_id format: {correlation_id}')
```

### timestamp Validation
```python
try:
    datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
except (ValueError, AttributeError):
    raise ValueError(f'Invalid timestamp format: {timestamp}')
```

## Schema Evolution

### Version 1.0 (Current)
- Initial schema with all required fields
- Supports all event types
- UUID v4 correlation IDs

### Future Versions
When evolving the schema:
1. Increment version field (e.g., "1.1", "2.0")
2. Add new fields as optional (backward compatible)
3. Never remove or rename existing fields
4. Document changes in this file
5. Update validation logic to handle multiple versions

### Backward Compatibility
Consumers must handle:
- Missing optional fields (use defaults)
- Unknown fields (ignore gracefully)
- Multiple schema versions (check version field)

## Implementation

### Pydantic Model
```python
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Dict, Any, Literal

class TaskEvent(BaseModel):
    event_type: Literal["created", "updated", "completed", "deleted", "reminder"]
    task_id: int = Field(gt=0)
    user_id: str = Field(min_length=1)
    task_data: Dict[str, Any]
    timestamp: str
    correlation_id: str
    version: str = "1.0"

    @field_validator('correlation_id')
    @classmethod
    def validate_correlation_id(cls, v: str) -> str:
        uuid_pattern = re.compile(
            r'^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$',
            re.IGNORECASE
        )
        if not uuid_pattern.match(v):
            raise ValueError(f'Invalid correlation_id format: {v}')
        return v
```

## Testing

### Valid Event Examples
See `backend/tests/test_event_schema.py` for comprehensive test cases.

### Invalid Event Examples
```python
# Invalid event_type
{"event_type": "invalid", ...}  # ValidationError

# Invalid task_id
{"task_id": 0, ...}  # ValidationError
{"task_id": -5, ...}  # ValidationError

# Invalid correlation_id
{"correlation_id": "not-a-uuid", ...}  # ValidationError

# Invalid timestamp
{"timestamp": "2026-02-07", ...}  # ValidationError
```

## Best Practices

1. **Always validate events before publishing**
   - Use Pydantic model validation
   - Fail fast on invalid events

2. **Include complete task_data**
   - All task fields should be included
   - Enables consumers to process without additional queries

3. **Generate correlation_id at publish time**
   - Use UUID v4 for uniqueness
   - Include in all logs for tracing

4. **Use UTC timestamps**
   - Always use ISO 8601 format with 'Z' suffix
   - Store as UTC in database

5. **Handle schema evolution gracefully**
   - Check version field in consumers
   - Ignore unknown fields
   - Provide defaults for missing optional fields
