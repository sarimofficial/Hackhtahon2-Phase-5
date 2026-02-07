# Notification Service Quick Start Guide

**Feature**: Event-Driven Notification Microservice
**Last Updated**: 2026-02-06

## Prerequisites

- Backend running with event publishing enabled
- Dapr control plane installed on Kubernetes
- Dapr pub/sub component deployed (pubsub.kafka)
- Kafka topics created (task-events, task-reminders)
- PostgreSQL database for user preferences and notification history
- SendGrid API key (for email notifications)
- Firebase Cloud Messaging credentials (for push notifications)
- Redis instance (for production idempotency cache)

## Quick Setup (15 Minutes)

### Step 1: Create Service Directory

```bash
mkdir -p services/notification-service/src/{handlers,channels,storage,models}
cd services/notification-service
```

### Step 2: Install Dependencies

```bash
# Create requirements.txt
cat > requirements.txt << 'EOF'
fastapi==0.109.0
uvicorn[standard]==0.27.0
httpx==0.26.0
redis==5.0.1
sqlmodel==0.0.14
psycopg2-binary==2.9.9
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
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/todo

# Redis (for idempotency)
REDIS_URL=redis://localhost:6379/0

# SendGrid
SENDGRID_API_KEY=your-sendgrid-api-key

# Firebase Cloud Messaging
FCM_PROJECT_ID=your-fcm-project-id
FCM_CREDENTIALS_PATH=/path/to/fcm-credentials.json

# Dapr
DAPR_HTTP_PORT=3500
PUBSUB_NAME=kafka-pubsub

# Service
SERVICE_PORT=8001
LOG_LEVEL=info
EOF
```

### Step 4: Create Data Models

Create `src/models/notification.py`:
```python
from pydantic import BaseModel
from typing import Optional, Dict, Any

class Notification(BaseModel):
    user_id: str
    event_type: str
    task_id: int
    title: str
    message: str
    data: Optional[Dict[str, Any]] = None
    correlation_id: str
```

Create `src/models/preferences.py`:
```python
from sqlmodel import SQLModel, Field, Column
from sqlalchemy.dialects.postgresql import JSON
from datetime import datetime

class UserNotificationPreferences(SQLModel, table=True):
    __tablename__ = "user_notification_preferences"

    user_id: str = Field(primary_key=True)
    preferences: dict = Field(sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### Step 5: Implement Event Handler

Create `src/handlers/task_events.py`:
```python
from fastapi import HTTPException
import logging
from storage.idempotency import is_duplicate, mark_processed
from storage.preferences import get_user_preferences
from channels import get_channel
from models.notification import Notification

logger = logging.getLogger(__name__)

async def handle_task_event(event: dict):
    """Handle task events with idempotency"""
    correlation_id = event.get("correlation_id")
    task_id = event.get("task_id")
    user_id = event.get("user_id")
    event_type = event.get("event_type")

    # Check idempotency
    idempotency_key = f"{correlation_id}:{task_id}"
    if await is_duplicate(idempotency_key):
        logger.info(f"Duplicate event skipped: {idempotency_key}")
        return {"status": "SUCCESS"}

    try:
        # Get user preferences
        preferences = await get_user_preferences(user_id)

        # Check if notifications enabled for this event type
        if not preferences.is_enabled(event_type):
            logger.info(f"Notifications disabled for {event_type}: {user_id}")
            await mark_processed(idempotency_key)
            return {"status": "SUCCESS"}

        # Create notification
        notification = create_notification(event)

        # Send via enabled channels
        for channel_name in preferences.enabled_channels:
            channel = get_channel(channel_name)
            success = await channel.send(user_id, notification)

            if not success:
                logger.error(f"Notification failed: {channel_name}")

        # Mark as processed
        await mark_processed(idempotency_key)

        logger.info(
            f"Event processed: {event_type}",
            extra={"correlation_id": correlation_id, "user_id": user_id}
        )
        return {"status": "SUCCESS"}

    except Exception as e:
        logger.error(
            f"Event processing failed: {event_type}",
            extra={"event": event, "error": str(e)}
        )
        raise HTTPException(status_code=500, detail=str(e))

def create_notification(event: dict) -> Notification:
    """Create notification from event"""
    task_data = event.get("task_data", {})
    event_type = event.get("event_type")

    # Generate title and message based on event type
    if event_type == "created":
        title = "New Task Created"
        message = f"Task '{task_data.get('title')}' has been created"
    elif event_type == "completed":
        title = "Task Completed"
        message = f"Task '{task_data.get('title')}' has been completed"
    elif event_type == "reminder":
        title = "Task Reminder"
        message = f"Task '{task_data.get('title')}' is due soon"
    else:
        title = "Task Update"
        message = f"Task '{task_data.get('title')}' has been updated"

    return Notification(
        user_id=event.get("user_id"),
        event_type=event_type,
        task_id=event.get("task_id"),
        title=title,
        message=message,
        data=task_data,
        correlation_id=event.get("correlation_id")
    )
```

### Step 6: Implement Notification Channels

Create `src/channels/email.py`:
```python
import httpx
from channels.base import NotificationChannel
from models.notification import Notification
import logging
import os

logger = logging.getLogger(__name__)

class EmailChannel(NotificationChannel):
    def __init__(self):
        self.api_key = os.getenv("SENDGRID_API_KEY")
        self.base_url = "https://api.sendgrid.com/v3"

    async def send(self, user_id: str, notification: Notification) -> bool:
        """Send email via SendGrid"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/mail/send",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "personalizations": [{
                            "to": [{"email": f"{user_id}@example.com"}]
                        }],
                        "from": {"email": "notifications@todo.com"},
                        "subject": notification.title,
                        "content": [{
                            "type": "text/plain",
                            "value": notification.message
                        }]
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                logger.info(f"Email sent: {user_id}")
                return True

        except Exception as e:
            logger.error(f"Email failed: {user_id} - {str(e)}")
            return False
```

### Step 7: Implement Idempotency Cache

Create `src/storage/idempotency.py`:
```python
import redis.asyncio as redis
import os
from typing import Optional

# Redis client (initialized in main.py)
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
        # In-memory fallback for development
        return idempotency_key in _memory_cache

async def mark_processed(idempotency_key: str):
    """Mark event as processed with 24-hour TTL"""
    if redis_client:
        await redis_client.setex(idempotency_key, 86400, "1")
    else:
        # In-memory fallback
        _memory_cache.add(idempotency_key)

# In-memory cache for development
_memory_cache = set()
```

### Step 8: Create FastAPI Application

Create `src/main.py`:
```python
from fastapi import FastAPI
from handlers.task_events import handle_task_event
from storage.idempotency import init_redis
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Notification Service")

@app.on_event("startup")
async def startup():
    """Initialize connections on startup"""
    await init_redis()
    logger.info("Notification service started")

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.get("/dapr/subscribe")
def subscribe():
    """Define Dapr subscriptions"""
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

@app.post("/task-events")
async def task_events_endpoint(event: dict):
    """Handle task events"""
    return await handle_task_event(event)

@app.post("/task-reminders")
async def task_reminders_endpoint(event: dict):
    """Handle task reminders"""
    return await handle_task_event(event)
```

### Step 9: Run Service with Dapr

```bash
# Start service with Dapr sidecar
dapr run \
  --app-id notification-service \
  --app-port 8001 \
  --dapr-http-port 3501 \
  -- uvicorn src.main:app --port 8001
```

### Step 10: Test Notification Flow

```bash
# Publish test event via backend
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test notification",
    "description": "Testing notification service"
  }'

# Check notification service logs
dapr logs --app-id notification-service | grep "Event processed"
```

## Notification Channel Examples

### Email Notification (SendGrid)

```python
# Configure SendGrid API key
export SENDGRID_API_KEY="your-api-key"

# Email will be sent automatically when task events occur
# Check SendGrid dashboard for delivery status
```

### Push Notification (FCM)

Create `src/channels/push.py`:
```python
import httpx
from channels.base import NotificationChannel
from models.notification import Notification
import logging
import os
import json

logger = logging.getLogger(__name__)

class PushChannel(NotificationChannel):
    def __init__(self):
        self.project_id = os.getenv("FCM_PROJECT_ID")
        self.credentials_path = os.getenv("FCM_CREDENTIALS_PATH")
        self.base_url = f"https://fcm.googleapis.com/v1/projects/{self.project_id}/messages:send"

    async def send(self, user_id: str, notification: Notification) -> bool:
        """Send push notification via FCM"""
        try:
            # Get device token for user (from database)
            device_token = await self._get_device_token(user_id)

            if not device_token:
                logger.warning(f"No device token for user: {user_id}")
                return False

            # Get OAuth2 access token
            access_token = await self._get_access_token()

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.base_url,
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "message": {
                            "token": device_token,
                            "notification": {
                                "title": notification.title,
                                "body": notification.message
                            },
                            "data": notification.data or {}
                        }
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                logger.info(f"Push notification sent: {user_id}")
                return True

        except Exception as e:
            logger.error(f"Push notification failed: {user_id} - {str(e)}")
            return False

    async def _get_device_token(self, user_id: str) -> str:
        """Get device token from database"""
        # TODO: Implement database lookup
        return None

    async def _get_access_token(self) -> str:
        """Get OAuth2 access token from service account"""
        # TODO: Implement OAuth2 token generation
        return ""
```

### In-App Notification (Database)

Create `src/channels/in_app.py`:
```python
from channels.base import NotificationChannel
from models.notification import Notification
from sqlmodel import Session, create_engine
import logging
import os

logger = logging.getLogger(__name__)

class InAppChannel(NotificationChannel):
    def __init__(self):
        self.engine = create_engine(os.getenv("DATABASE_URL"))

    async def send(self, user_id: str, notification: Notification) -> bool:
        """Store notification in database"""
        try:
            with Session(self.engine) as session:
                # Create notification history record
                history = NotificationHistory(
                    user_id=user_id,
                    event_type=notification.event_type,
                    task_id=notification.task_id,
                    channel="in-app",
                    status="sent",
                    created_at=datetime.utcnow()
                )
                session.add(history)
                session.commit()

                logger.info(f"In-app notification stored: {user_id}")
                return True

        except Exception as e:
            logger.error(f"In-app notification failed: {user_id} - {str(e)}")
            return False
```

## User Preferences Management

### Create User Preferences

```python
# Default preferences for new users
default_preferences = {
    "enabled": True,
    "channels": ["email", "push", "in-app"],
    "event_types": ["created", "completed", "reminder"],
    "quiet_hours": {
        "start": "22:00",
        "end": "08:00"
    }
}

# Store in database
preferences = UserNotificationPreferences(
    user_id="user-uuid",
    preferences=default_preferences
)
session.add(preferences)
session.commit()
```

### Update User Preferences

```python
# Disable email notifications
preferences = session.get(UserNotificationPreferences, "user-uuid")
preferences.preferences["channels"].remove("email")
preferences.updated_at = datetime.utcnow()
session.commit()
```

### Check Preferences

```python
async def get_user_preferences(user_id: str):
    """Get user notification preferences"""
    with Session(engine) as session:
        preferences = session.get(UserNotificationPreferences, user_id)

        if not preferences:
            # Return default preferences
            return UserPreferences(
                enabled=True,
                channels=["email", "in-app"],
                event_types=["created", "completed", "reminder"]
            )

        return UserPreferences(**preferences.preferences)
```

## Testing Notification Service

### Test Idempotency

```bash
# Publish same event twice
for i in {1..2}; do
  curl -X POST http://localhost:3501/v1.0/publish/kafka-pubsub/task-events \
    -H "Content-Type: application/json" \
    -d '{
      "event_type": "created",
      "task_id": 123,
      "user_id": "test-user",
      "task_data": {"title": "Test task"},
      "timestamp": "2026-02-06T10:00:00Z",
      "correlation_id": "test-correlation-id",
      "version": "1.0"
    }'
done

# Check logs - second event should be skipped
dapr logs --app-id notification-service | grep "Duplicate event skipped"
```

### Test Email Channel

```bash
# Verify SendGrid API key
curl -X GET https://api.sendgrid.com/v3/user/profile \
  -H "Authorization: Bearer $SENDGRID_API_KEY"

# Publish event and check SendGrid dashboard
curl -X POST http://localhost:3501/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "created",
    "task_id": 456,
    "user_id": "test@example.com",
    "task_data": {"title": "Email test"},
    "timestamp": "2026-02-06T10:00:00Z",
    "correlation_id": "email-test-id",
    "version": "1.0"
  }'
```

### Test User Preferences

```python
# Test with notifications disabled
preferences = {
    "enabled": False,
    "channels": [],
    "event_types": []
}

# Event should be skipped
# Check logs: "Notifications disabled for created: test-user"
```

## Troubleshooting

### Events Not Being Consumed

**Check Dapr subscription**:
```bash
# Verify subscription endpoint
curl http://localhost:8001/dapr/subscribe

# Expected response:
# [{"pubsubname": "kafka-pubsub", "topic": "task-events", "route": "/task-events"}]
```

**Check Dapr sidecar logs**:
```bash
# View Dapr logs
dapr logs --app-id notification-service

# Look for subscription registration
# "app is subscribed to the following topics: [task-events]"
```

### Email Notifications Not Sending

**Verify SendGrid API key**:
```bash
# Test API key
curl -X GET https://api.sendgrid.com/v3/user/profile \
  -H "Authorization: Bearer $SENDGRID_API_KEY"
```

**Check SendGrid rate limits**:
```bash
# Free tier: 100 emails/day
# Check SendGrid dashboard for quota usage
```

**Check email logs**:
```bash
# View notification service logs
kubectl logs <notification-pod> -c notification-service -n todo | grep "Email"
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
```python
# If Redis unavailable, service uses in-memory cache
# Check logs: "Using in-memory idempotency cache"
```

### Duplicate Notifications

**Check idempotency cache**:
```python
# Log cache size
logger.info(f"Idempotency cache size: {len(_memory_cache)}")

# Check Redis keys
redis-cli -u $REDIS_URL keys "*"
```

**Verify correlation IDs**:
```bash
# Check event correlation IDs
dapr logs --app-id notification-service | grep "correlation_id"

# Each event should have unique correlation_id
```

## Performance Optimization

### Connection Pooling

```python
# Reuse HTTP client for SendGrid
class EmailChannel(NotificationChannel):
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)
        self.api_key = os.getenv("SENDGRID_API_KEY")

    async def send(self, user_id: str, notification: Notification) -> bool:
        # Use self.client instead of creating new client
        response = await self.client.post(...)
        return True

    async def close(self):
        await self.client.aclose()
```

### Batch Processing

```python
# Process multiple notifications in parallel
async def send_notifications(notifications: List[Notification]):
    tasks = [
        channel.send(notif.user_id, notif)
        for notif in notifications
    ]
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

## Monitoring and Observability

### Metrics

```python
from prometheus_client import Counter, Histogram

notifications_sent = Counter(
    'notifications_sent_total',
    'Total notifications sent',
    ['channel', 'event_type', 'status']
)

notification_duration = Histogram(
    'notification_duration_seconds',
    'Notification sending duration',
    ['channel']
)

# Track metrics
with notification_duration.labels(channel='email').time():
    success = await email_channel.send(user_id, notification)
    notifications_sent.labels(
        channel='email',
        event_type=notification.event_type,
        status='success' if success else 'failure'
    ).inc()
```

### Structured Logging

```python
import structlog

logger = structlog.get_logger()

logger.info(
    "notification_sent",
    channel="email",
    user_id=user_id,
    event_type=notification.event_type,
    correlation_id=notification.correlation_id,
    duration_ms=duration * 1000
)
```

## Best Practices

### Event Handling
- ✅ Implement idempotent event handlers
- ✅ Use correlation IDs for deduplication
- ✅ Log all received events with structured logging
- ✅ Return 200 OK to acknowledge successful processing
- ✅ Raise exceptions for retry-able failures
- ❌ Don't process duplicate events

### Notification Channels
- ✅ Implement pluggable channel interface
- ✅ Handle channel failures gracefully
- ✅ Use connection pooling for HTTP clients
- ✅ Set reasonable timeouts (10 seconds)
- ✅ Log all notification attempts
- ❌ Don't block on slow channels

### User Preferences
- ✅ Respect user notification settings
- ✅ Provide default preferences for new users
- ✅ Support quiet hours
- ✅ Allow per-event-type configuration
- ✅ Store preferences in database
- ❌ Don't send notifications when disabled

### Error Handling
- ✅ Log all failures with correlation IDs
- ✅ Use retry logic with exponential backoff
- ✅ Send failed events to dead letter queue
- ✅ Monitor DLQ for manual review
- ✅ Set up alerts for high failure rates

## Next Steps

1. **Deploy to Kubernetes**: Create Helm chart and deploy with Dapr sidecar
2. **Add More Channels**: Implement SMS, Slack, webhook notifications
3. **Implement Quiet Hours**: Respect user quiet hours settings
4. **Add Notification Templates**: Use dynamic email templates
5. **Set Up Monitoring**: Configure metrics and alerting

## Resources

- [Dapr Pub/Sub Documentation](https://docs.dapr.io/developing-applications/building-blocks/pubsub/)
- [SendGrid API Documentation](https://docs.sendgrid.com/api-reference)
- [Firebase Cloud Messaging Documentation](https://firebase.google.com/docs/cloud-messaging)
- [Redis Documentation](https://redis.io/docs/)
