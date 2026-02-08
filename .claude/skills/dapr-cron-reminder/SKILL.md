---
name: Dapr Cron Reminder Checker
description: This skill should be used when implementing scheduled task reminder notifications using Dapr cron bindings to periodically check for tasks due soon and publish reminder events to Kafka for notification delivery.
---

# Dapr Cron Reminder Checker

## Purpose

Implement scheduled task reminder functionality using Dapr's cron binding to periodically check for tasks approaching their due dates and publish reminder events. This enables proactive notifications to users about upcoming tasks, improving task completion rates and user engagement.

## When to Use This Skill

Invoke this skill when:
- Implementing task reminder notifications in the Todo application
- Setting up periodic checks for tasks due soon
- Creating Dapr cron bindings for scheduled operations
- Publishing reminder events to Kafka for notification services
- Integrating time-based triggers with the backend or notification service
- User requests reminder functionality, due date notifications, or scheduled checks
- Implementing Phase V event-driven notification architecture

## Architecture Overview

### Scheduled Reminder Flow

```
Dapr Cron Binding (every 5 min) → POST /reminder-cron endpoint
                                          ↓
                                   Query database for tasks due soon
                                          ↓
                                   For each task: Publish reminder event
                                          ↓
                                   Kafka (task-reminders topic)
                                          ↓
                                   Notification Service → Send notification
```

### Components

1. **Dapr Cron Binding**: Triggers the reminder check every 5 minutes
2. **FastAPI Endpoint**: `/reminder-cron` receives cron triggers
3. **Database Query**: Finds tasks due within threshold (default: 15 minutes)
4. **Event Publisher**: Publishes reminder events to Kafka
5. **Notification Service**: Consumes reminder events and sends notifications (separate component)

## Implementation Workflow

### Step 1: Create Dapr Cron Binding Component

Create the Dapr cron binding that triggers the reminder check periodically.

**Reference**: Use `assets/reminder-cron-binding.yaml` as the template.

**File Location**: `k8s/dapr-components/reminder-cron.yaml`

**Component Configuration**:

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: reminder-cron
  namespace: todo
spec:
  type: bindings.cron
  version: v1
  metadata:
  - name: schedule
    value: "*/5 * * * *"  # Every 5 minutes
  - name: direction
    value: "input"
```

**Schedule Options**:
- `"*/5 * * * *"` - Every 5 minutes (default, recommended)
- `"*/15 * * * *"` - Every 15 minutes (less frequent)
- `"*/1 * * * *"` - Every minute (high frequency, use with caution)
- `"*/5 9-17 * * 1-5"` - Every 5 minutes during business hours (9am-5pm, weekdays)

**Deployment**:
```bash
kubectl apply -f k8s/dapr-components/reminder-cron.yaml
```

**Verification**:
```bash
kubectl get components -n todo | grep reminder-cron
```

### Step 2: Implement Cron Handler Logic

Create the handler that checks for due tasks and publishes reminder events.

**Reference**: See `assets/cron_handler.py` for complete implementation.

**File Location**: Add to backend or create in notification-service

**Key Functions**:

1. **check_due_tasks()**: Query database for tasks due within threshold
   ```python
   async def check_due_tasks() -> List[Task]:
       now = datetime.now(timezone.utc)
       threshold = now + timedelta(minutes=15)

       # Query incomplete tasks with due_date within threshold
       statement = select(Task).where(
           Task.completed == False,
           Task.due_date.isnot(None),
           Task.due_date <= threshold,
           Task.due_date > now
       )
   ```

2. **publish_reminder()**: Publish reminder event to Kafka
   ```python
   async def publish_reminder(task: Task) -> bool:
       url = f"http://localhost:3500/v1.0/publish/kafka-pubsub/task-reminders"

       payload = {
           "event_type": "reminder",
           "task_id": str(task.id),
           "user_id": task.user_id,
           "task_data": {
               "title": task.title,
               "due_date": task.due_date.isoformat(),
               "minutes_until_due": ...
           }
       }
   ```

3. **handle_reminder_cron()**: Main handler called by Dapr
   ```python
   async def handle_reminder_cron(request: Request):
       due_tasks = await check_due_tasks()

       for task in due_tasks:
           await publish_reminder(task)

       return {"reminders_sent": len(due_tasks)}
   ```

**Configuration Options** (from `assets/config.py`):

- **REMINDER_THRESHOLD_MINUTES**: How far in advance to send reminders (default: 15)
- **DAPR_HTTP_PORT**: Dapr sidecar port (default: 3500)
- **PUBSUB_NAME**: Dapr pubsub component name (default: "kafka-pubsub")
- **REMINDER_TOPIC**: Kafka topic for reminders (default: "task-reminders")

### Step 3: Add FastAPI Endpoint

Add the `/reminder-cron` endpoint to receive Dapr cron triggers.

**Reference**: See `assets/fastapi_integration.py` for integration example.

**Integration Options**:

**Option A: Add to Existing Backend** (`backend/main.py`):
```python
from backend.cron_handler import handle_reminder_cron

@app.post("/reminder-cron")
async def reminder_cron_endpoint(request: Request):
    """Dapr cron binding endpoint."""
    return await handle_reminder_cron(request)
```

**Option B: Add to Notification Service** (`notification-service/main.py`):
```python
from notification.cron_handler import handle_reminder_cron

@app.post("/reminder-cron")
async def reminder_cron_endpoint(request: Request):
    """Dapr cron binding endpoint."""
    return await handle_reminder_cron(request)
```

**Recommendation**: Add to backend service if it already has database access, or to notification-service if you want to keep reminder logic separate.

### Step 4: Configure Dapr Binding Route

Ensure Dapr knows which service and endpoint to call for the cron binding.

**Dapr Binding Configuration**:

Dapr automatically routes cron bindings to the application based on the binding name. The endpoint must match the binding name:

- Binding name: `reminder-cron`
- Endpoint: `/reminder-cron` (Dapr converts binding name to endpoint path)

**No additional configuration needed** - Dapr handles routing automatically when:
1. The cron binding component exists
2. The application has Dapr sidecar enabled
3. The endpoint `/reminder-cron` exists in the application

### Step 5: Set Up Reminder Event Consumer (Optional)

If using a separate notification service, set up a consumer for reminder events.

**Notification Service Consumer**:

```python
@app.get("/dapr/subscribe")
async def dapr_subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-reminders",
        "route": "/task-reminders"
    }]

@app.post("/task-reminders")
async def receive_reminder(request: Request):
    event_data = await request.json()

    # Send notification (email, push, SMS, etc.)
    await send_notification(
        user_id=event_data["user_id"],
        message=f"Reminder: {event_data['task_data']['title']} is due soon"
    )
```

**Note**: This step is only needed if reminders are handled by a separate notification service. If the backend handles notifications directly, this can be skipped.

### Step 6: Deploy and Test

Deploy the updated service with cron endpoint and verify functionality.

**Deployment Steps**:

1. **Apply Dapr Cron Binding**:
   ```bash
   kubectl apply -f k8s/dapr-components/reminder-cron.yaml
   ```

2. **Deploy Updated Service**:
   ```bash
   # If using Helm
   helm upgrade todo-backend k8s/charts/todo-backend -n todo

   # Or rebuild and redeploy
   docker build -t myregistry/todo-backend:latest .
   kubectl rollout restart deployment/todo-backend -n todo
   ```

3. **Verify Dapr Sidecar Annotations**:
   Ensure the service has Dapr enabled:
   ```yaml
   podAnnotations:
     dapr.io/enabled: "true"
     dapr.io/app-id: "backend"
     dapr.io/app-port: "8000"
   ```

**Testing**:

1. **Create a task due soon**:
   ```bash
   curl -X POST http://localhost:8000/api/tasks \
     -H "Authorization: Bearer <token>" \
     -d '{
       "title": "Test reminder",
       "due_date": "'$(date -u -d '+10 minutes' +%Y-%m-%dT%H:%M:%SZ)'"
     }'
   ```

2. **Wait for cron trigger** (up to 5 minutes)

3. **Check logs for reminder processing**:
   ```bash
   # Backend logs
   kubectl logs -n todo -l app.kubernetes.io/name=todo-backend -c todo-backend

   # Look for: "Reminder cron triggered - checking for due tasks"
   # Look for: "Published reminder for task {id}"
   ```

4. **Verify reminder event in Kafka** (if consumer available):
   ```bash
   kubectl exec -n todo <kafka-pod> -- kafka-console-consumer \
     --topic task-reminders --from-beginning
   ```

5. **Manual trigger test** (local development):
   ```bash
   curl -X POST http://localhost:8000/reminder-cron
   # Should return: {"status": "success", "reminders_sent": N}
   ```

## Configuration Reference

### Reminder Threshold Options

**Default**: 15 minutes before due date

**Configuration** (in `cron_handler.py` or environment variable):

```python
REMINDER_THRESHOLD_MINUTES = 15  # Default

# Alternative configurations:
REMINDER_THRESHOLD_MINUTES = 5   # Urgent reminders (5 min before)
REMINDER_THRESHOLD_MINUTES = 60  # Advance reminders (1 hour before)
REMINDER_THRESHOLD_MINUTES = 1440  # Daily reminders (24 hours before)
```

**Multiple Thresholds** (advanced):

For different reminder types, use the configuration from `assets/config.py`:

```python
REMINDER_THRESHOLDS = {
    "urgent": timedelta(minutes=5),
    "normal": timedelta(minutes=15),
    "advance": timedelta(hours=1),
    "daily": timedelta(hours=24),
}
```

### Cron Schedule Options

**Default**: `"*/5 * * * *"` (every 5 minutes)

**Alternative Schedules**:

```
"*/1 * * * *"           # Every minute (high frequency)
"*/15 * * * *"          # Every 15 minutes (moderate)
"0 * * * *"             # Every hour (low frequency)
"*/5 9-17 * * 1-5"      # Every 5 min, 9am-5pm, weekdays only
"0 9,12,15,18 * * *"    # At 9am, 12pm, 3pm, 6pm
```

**Recommendation**: Start with 5-minute intervals and adjust based on load and user expectations.

### Database Query Optimization

**Indexing**: Add index on `due_date` for faster queries:

```sql
CREATE INDEX idx_tasks_due_date ON tasks(due_date)
WHERE completed = false AND due_date IS NOT NULL;
```

**Batch Size**: Limit query results to prevent overload:

```python
statement = select(Task).where(...).limit(100)
```

**Exclude Already Reminded**: Track reminder status to avoid duplicates:

```python
# Add reminder_sent_at field to Task model
Task.reminder_sent_at.is_(None)  # Only tasks not yet reminded
```

## Best Practices

### Performance

- **Index due_date field**: Essential for fast queries on large task tables
- **Limit query results**: Use `.limit(100)` to prevent processing too many tasks at once
- **Async operations**: Use async database queries and HTTP requests
- **Connection pooling**: Reuse database connections across cron triggers

### Reliability

- **Idempotency**: Track which tasks have been reminded to avoid duplicate notifications
- **Error handling**: Log failures but don't crash the service
- **Graceful degradation**: If Kafka is down, log error and continue (don't block cron)
- **Health checks**: Monitor cron trigger frequency and reminder success rate

### User Experience

- **Configurable thresholds**: Allow users to set their preferred reminder time
- **Snooze functionality**: Let users postpone reminders
- **Reminder preferences**: Respect user notification settings (email, push, none)
- **Time zone awareness**: Convert due dates to user's local time zone

### Security

- **User isolation**: Only send reminders for tasks owned by the user
- **Rate limiting**: Prevent spam if many tasks are due simultaneously
- **Authentication**: Ensure reminder events include user_id for authorization
- **Data minimization**: Only include necessary task data in reminder events

### Monitoring

- **Metrics to track**:
  - Cron trigger frequency (should be every 5 minutes)
  - Number of tasks checked per trigger
  - Number of reminders sent per trigger
  - Reminder publishing success rate
  - Database query latency

- **Alerts**:
  - Cron hasn't triggered in 10+ minutes
  - Reminder publishing failure rate > 10%
  - Database query timeout
  - No reminders sent in 24 hours (if tasks exist)

## Troubleshooting

### Cron Not Triggering

**Symptoms**: `/reminder-cron` endpoint never called

**Checks**:
1. Verify cron binding exists: `kubectl get components -n todo | grep reminder-cron`
2. Check Dapr sidecar is running: `kubectl get pods -n todo` (should see daprd container)
3. Verify endpoint exists: `curl http://localhost:8000/reminder-cron` (should not 404)
4. Check Dapr logs: `kubectl logs -n todo <pod> -c daprd | grep cron`

**Common Causes**:
- Cron binding not applied or wrong namespace
- Dapr sidecar not injected (missing annotations)
- Endpoint path doesn't match binding name
- Service not running or crashed

### No Reminders Sent

**Symptoms**: Cron triggers but no reminder events published

**Checks**:
1. Verify tasks exist with due dates: `SELECT * FROM tasks WHERE due_date IS NOT NULL AND completed = false`
2. Check reminder threshold: Ensure tasks are due within 15 minutes
3. Verify Kafka pubsub component exists: `kubectl get components -n todo | grep kafka-pubsub`
4. Check application logs for errors

**Common Causes**:
- No tasks due within threshold
- Database query error (connection, permissions)
- Kafka publishing failure (component misconfigured)
- Incorrect time zone handling (UTC vs local)

### Duplicate Reminders

**Symptoms**: Users receive multiple reminders for the same task

**Cause**: Task remains in "due soon" window across multiple cron triggers

**Solution**:
- Add `reminder_sent_at` field to Task model
- Update query to exclude already-reminded tasks:
  ```python
  Task.reminder_sent_at.is_(None)
  ```
- Set `reminder_sent_at` after publishing reminder:
  ```python
  task.reminder_sent_at = datetime.now(timezone.utc)
  await session.commit()
  ```

### High Database Load

**Symptoms**: Database slow or timing out during cron triggers

**Cause**: Querying large task table without proper indexing

**Solution**:
- Add index on `due_date` field (see Configuration Reference)
- Limit query results: `.limit(100)`
- Use database connection pooling
- Consider caching recently checked tasks

### Time Zone Issues

**Symptoms**: Reminders sent at wrong time or not at all

**Cause**: Mismatch between UTC storage and user's local time

**Solution**:
- Always store `due_date` in UTC
- Convert to user's time zone only for display
- Use `datetime.now(timezone.utc)` for comparisons
- Include time zone info in reminder events for notification service

## Integration Checklist

Before marking reminder functionality as complete, verify:

- [ ] Dapr cron binding created and applied (`reminder-cron.yaml`)
- [ ] `/reminder-cron` endpoint added to backend or notification service
- [ ] Cron handler queries database for tasks due within threshold
- [ ] Reminder events published to `task-reminders` Kafka topic
- [ ] Event payload includes task_id, user_id, and task details
- [ ] Dapr sidecar annotations present on service deployment
- [ ] Database index on `due_date` field created
- [ ] Error handling prevents cron failures from crashing service
- [ ] Logging tracks cron triggers and reminders sent
- [ ] End-to-end test passes (create task → wait for cron → verify reminder)
- [ ] Notification service consumes reminder events (if separate)
- [ ] User receives notification (email, push, etc.)
- [ ] Monitoring and alerts configured
- [ ] Documentation updated with reminder configuration

## Example: Complete Implementation

**User Request**: "Set up task reminders that notify users 15 minutes before tasks are due"

**Agent Actions**:

1. Create Dapr cron binding:
   - Copy `assets/reminder-cron-binding.yaml` to `k8s/dapr-components/reminder-cron.yaml`
   - Apply: `kubectl apply -f k8s/dapr-components/reminder-cron.yaml`

2. Add cron handler to backend:
   - Copy `assets/cron_handler.py` to `backend/cron_handler.py`
   - Configure threshold: `REMINDER_THRESHOLD_MINUTES = 15`

3. Add FastAPI endpoint:
   - Update `backend/main.py`:
     ```python
     from backend.cron_handler import handle_reminder_cron

     @app.post("/reminder-cron")
     async def reminder_cron(request: Request):
         return await handle_reminder_cron(request)
     ```

4. Deploy backend:
   - Rebuild Docker image
   - Deploy to Kubernetes with Dapr annotations

5. Test:
   - Create task due in 10 minutes
   - Wait for cron trigger (up to 5 minutes)
   - Verify reminder event published in logs

## Integration with Other Skills

This skill works in conjunction with:
- **kafka-event-publisher**: Publishes reminder events to Kafka
- **dapr-component-generator**: Creates cron binding and pubsub components
- **helm-chart-microservice**: Deploys services with Dapr sidecar
- **recurring-task-engine**: Reminders work with recurring tasks

Ensure Dapr components (cron binding, kafka-pubsub) exist before deploying the reminder functionality.
