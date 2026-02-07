# Implementation Plan: Notification Service

**Feature**: Event-Driven Notification Microservice
**Spec**: [specs/009-notification-service/spec.md](./spec.md)
**Branch**: `009-notification-service`
**Created**: 2026-02-06

## Technical Context

### What We're Building
Event-driven microservice that consumes task events from Kafka and sends notifications to users:
- **Event Consumption**: Subscribe to task-events and task-reminders topics via Dapr
- **Notification Channels**: Email, push notifications, in-app notifications
- **User Preferences**: Respect user notification settings (enable/disable by event type)
- **Reliability**: Idempotent handlers, retry logic, dead letter queue
- **Scalability**: Stateless, horizontally scalable with consumer group load balancing

### Technology Stack
- **Framework**: Python FastAPI for HTTP endpoints
- **Event Consumption**: Dapr pub/sub subscriptions
- **Notification Providers**: SendGrid (email), FCM (push), database (in-app)
- **Idempotency**: Redis for production, in-memory for development
- **Database**: PostgreSQL for user preferences and notification history
- **Deployment**: Kubernetes with Dapr sidecar

### Key Technical Decisions

**Decision 1: Microservice Framework**
- **Choice**: Python FastAPI (same as backend)
- **Rationale**: Consistent tech stack, async support, easy Dapr integration, familiar to team
- **Alternatives**: Node.js, Go, Java
- **Tradeoffs**: Python performance vs development speed, ecosystem consistency

**Decision 2: Notification Channel Architecture**
- **Choice**: Pluggable channel providers with common interface
- **Rationale**: Easy to add new channels, testable, swappable providers
- **Alternatives**: Hardcoded providers, external notification service
- **Tradeoffs**: Abstraction complexity vs flexibility, in-house vs third-party

**Decision 3: Idempotency Storage**
- **Choice**: Redis with 24-hour TTL for production, in-memory for development
- **Rationale**: Fast lookups, automatic expiration, distributed cache
- **Alternatives**: Database table, no idempotency, Dapr state store
- **Tradeoffs**: Redis dependency vs reliability, memory vs persistence

**Decision 4: User Preferences Storage**
- **Choice**: PostgreSQL table (user_notification_preferences)
- **Rationale**: Relational data, ACID guarantees, existing database
- **Alternatives**: Separate database, NoSQL, configuration service
- **Tradeoffs**: Database load vs separate infrastructure, consistency vs scalability

**Decision 5: Notification History**
- **Choice**: Store notification attempts in database for audit trail
- **Rationale**: Debugging, compliance, user notification history
- **Alternatives**: Logs only, separate audit service, no history
- **Tradeoffs**: Storage cost vs auditability, database load vs observability

**Decision 6: Error Handling Strategy**
- **Choice**: Retry 3 times with exponential backoff, then DLQ
- **Rationale**: Balance between reliability and latency, standard pattern
- **Alternatives**: Infinite retries, no retries, circuit breaker
- **Tradeoffs**: Retry budget vs success rate, latency vs reliability

### Dependencies
- **External**: Dapr pub/sub component, Kafka topics, notification providers (SendGrid, FCM)
- **Internal**: Event-driven architecture (006), user database, Redis (production)
- **Blocking**: Dapr control plane installed, pubsub.kafka component deployed

### Unknowns & Research Needed
- ✅ Dapr subscription endpoint format (confirmed: /dapr/subscribe returns subscription config)
- ✅ SendGrid API integration (confirmed: REST API with API key authentication)
- ✅ FCM push notification format (confirmed: JSON payload with device token)
- ✅ Redis connection pooling (confirmed: redis-py supports connection pooling)

## Constitution Check

### Principle Compliance

**I. Spec-Driven Development**: ✅ PASS
- Comprehensive specification exists at specs/009-notification-service/spec.md
- All 5 user stories defined with acceptance criteria
- 20 functional requirements documented

**II. Prompt History Records**: ✅ PASS
- PHR created: history/prompts/notification-service/1-create-notification-service-specification.spec.prompt.md

**III. Architecture Decision Records**: ⚠️ PENDING
- Significant decisions identified (channel architecture, idempotency storage, error handling)
- Recommendation: Create ADR for "Notification Service Architecture and Reliability Patterns"

**IV. Technology Stack Compliance**: ✅ PASS
- Python FastAPI as mandated
- Dapr pub/sub for event consumption
- Event-driven architecture standards followed
- Kubernetes deployment with Dapr sidecar

**V. Test-First Development**: ✅ APPLICABLE
- Unit tests for event handlers
- Integration tests for notification channels
- End-to-end tests for event consumption
- Idempotency tests for duplicate handling

**VI. Clean Code and Simplicity**: ✅ PASS
- Simple event consumer pattern
- Pluggable notification channels
- Clear separation of concerns
- Minimal dependencies

**VII. Human as Tool Strategy**: ✅ PASS
- No ambiguous requirements remain
- All technical decisions documented with rationale

**VIII. Monorepo Organization**: ✅ PASS
- Service in services/notification-service/
- Dockerfile for containerization
- Helm chart for deployment

### Phase V Specific Compliance

**Event-Driven Architecture Standards**: ✅ PASS
- Consumes events from task-events and task-reminders topics
- Idempotent event handlers
- At-least-once delivery semantics
- Retry with exponential backoff
- Dead letter queue for failed events

**Dapr Integration Standards**: ✅ PASS
- Dapr subscription endpoint (/dapr/subscribe)
- Event consumption via Dapr HTTP POST
- Dapr sidecar annotations in Helm chart
- Component-based configuration

**Cloud Kubernetes Standards**: ✅ PASS
- Stateless microservice (horizontally scalable)
- Resource requests and limits defined
- Health checks configured
- Helm chart for deployment

### Gate Evaluation

**Gate 1: Specification Completeness**: ✅ PASS
- All mandatory sections complete
- User stories with acceptance scenarios
- Functional requirements testable

**Gate 2: Constitutional Compliance**: ✅ PASS
- All principles satisfied
- Phase V standards met
- ADR recommendation noted

**Gate 3: Technical Feasibility**: ✅ PASS
- FastAPI supports async event handling
- Dapr pub/sub well-documented
- Notification providers have APIs
- Redis supports distributed caching

**Gate 4: Dependency Clarity**: ✅ PASS
- Event-driven architecture must be implemented first
- Dapr pub/sub component must be deployed
- Notification provider accounts must be created

## Phase 0: Research & Decisions

### Research Completed

**R1: Dapr Subscription Pattern**
- **Finding**: Service defines subscriptions via /dapr/subscribe endpoint
- **Format**: Returns JSON array with pubsubname, topic, route
- **Delivery**: Dapr POSTs events to specified route
- **Acknowledgment**: Return 200 OK to acknowledge, raise exception to retry

**R2: SendGrid Email API**
- **Finding**: REST API with simple JSON payload
- **Authentication**: API key in Authorization header
- **Rate Limits**: 100 emails/second on free tier
- **Templates**: Support for dynamic email templates

**R3: Firebase Cloud Messaging (FCM)**
- **Finding**: HTTP v1 API for push notifications
- **Authentication**: OAuth 2.0 service account
- **Payload**: JSON with notification and data fields
- **Device Tokens**: Stored per user, managed by frontend

**R4: Redis for Idempotency**
- **Finding**: redis-py library supports async operations
- **Connection Pooling**: Built-in connection pool management
- **TTL**: SETEX command for automatic expiration
- **Cluster**: Supports Redis Cluster for high availability

### Decisions Finalized

**D1: Service Structure**
- **Decision**: Layered architecture (handlers, channels, storage)
- **Layers**:
  - Handlers: Event processing logic
  - Channels: Notification delivery (email, push, in-app)
  - Storage: User preferences, notification history, idempotency
- **Rationale**: Clear separation of concerns, testable, maintainable

**D2: Notification Channel Interface**
- **Decision**: Abstract base class with send() method
- **Interface**: `async def send(user_id: str, notification: Notification) -> bool`
- **Implementations**: EmailChannel, PushChannel, InAppChannel
- **Rationale**: Pluggable channels, easy to test, consistent interface

**D3: User Preferences Schema**
- **Decision**: JSON column for flexible preferences
- **Schema**:
  ```json
  {
    "enabled": true,
    "channels": ["email", "push", "in-app"],
    "event_types": ["created", "completed", "reminder"],
    "quiet_hours": {"start": "22:00", "end": "08:00"}
  }
  ```
- **Rationale**: Flexible, extensible, easy to query

**D4: Notification History Schema**
- **Decision**: Simple table with event details and delivery status
- **Columns**: id, user_id, event_type, channel, status, created_at, delivered_at
- **Retention**: 30 days (configurable)
- **Rationale**: Audit trail, debugging, user notification history

**D5: Error Handling Flow**
- **Decision**: Catch exceptions, log errors, raise for Dapr retry
- **Flow**:
  1. Receive event from Dapr
  2. Check idempotency
  3. Process event (send notification)
  4. If success: Return 200 OK
  5. If failure: Log error, raise exception (Dapr retries)
  6. After 3 retries: Dapr sends to DLQ
- **Rationale**: Leverage Dapr retry mechanism, simple error handling

## Phase 1: Design & Contracts

### Service Architecture

**Directory Structure**:
```
services/notification-service/
├── src/
│   ├── main.py                 # FastAPI app, Dapr subscription
│   ├── handlers/
│   │   ├── __init__.py
│   │   ├── task_events.py      # Task event handler
│   │   └── reminders.py        # Reminder event handler
│   ├── channels/
│   │   ├── __init__.py
│   │   ├── base.py             # Abstract channel interface
│   │   ├── email.py            # SendGrid email channel
│   │   ├── push.py             # FCM push channel
│   │   └── in_app.py           # Database in-app channel
│   ├── storage/
│   │   ├── __init__.py
│   │   ├── preferences.py      # User preferences storage
│   │   ├── history.py          # Notification history storage
│   │   └── idempotency.py      # Idempotency cache
│   ├── models/
│   │   ├── __init__.py
│   │   ├── notification.py     # Notification data model
│   │   └── preferences.py      # User preferences model
│   └── config.py               # Configuration management
├── tests/
│   ├── test_handlers.py
│   ├── test_channels.py
│   └── test_idempotency.py
├── Dockerfile
├── requirements.txt
└── README.md
```

### Data Models

**Notification Model**:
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

**User Preferences Model**:
```python
from sqlmodel import SQLModel, Field, Column
from sqlalchemy.dialects.postgresql import JSON
from typing import Optional

class UserNotificationPreferences(SQLModel, table=True):
    __tablename__ = "user_notification_preferences"

    user_id: str = Field(primary_key=True)
    preferences: dict = Field(sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

**Notification History Model**:
```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class NotificationHistory(SQLModel, table=True):
    __tablename__ = "notification_history"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: str
    event_type: str
    task_id: int
    channel: str
    status: str  # sent, failed, skipped
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    delivered_at: Optional[datetime] = None
```

### Dapr Subscription Configuration

**Subscription Endpoint** (`main.py`):
```python
from fastapi import FastAPI

app = FastAPI()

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
```

### Event Handler Implementation

**Task Events Handler** (`handlers/task_events.py`):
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
```

### Notification Channel Interface

**Base Channel** (`channels/base.py`):
```python
from abc import ABC, abstractmethod
from models.notification import Notification

class NotificationChannel(ABC):
    """Abstract base class for notification channels"""

    @abstractmethod
    async def send(self, user_id: str, notification: Notification) -> bool:
        """
        Send notification to user.

        Returns True if sent successfully, False otherwise.
        """
        pass
```

**Email Channel** (`channels/email.py`):
```python
import httpx
from channels.base import NotificationChannel
from models.notification import Notification
import logging

logger = logging.getLogger(__name__)

class EmailChannel(NotificationChannel):
    def __init__(self, api_key: str):
        self.api_key = api_key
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

### Idempotency Implementation

**Idempotency Cache** (`storage/idempotency.py`):
```python
import redis.asyncio as redis
from typing import Optional

# Redis client (initialized in main.py)
redis_client: Optional[redis.Redis] = None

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

## Phase 2: Implementation Tasks

### Task Breakdown

**Service Setup Tasks**:
1. Create service directory structure
2. Create FastAPI application with Dapr subscription
3. Set up configuration management (environment variables)
4. Create Dockerfile for containerization
5. Create requirements.txt with dependencies
6. Set up logging configuration

**Data Model Tasks**:
7. Create Notification data model
8. Create UserNotificationPreferences model
9. Create NotificationHistory model
10. Create database migration for preferences table
11. Create database migration for history table

**Event Handler Tasks**:
12. Implement task events handler
13. Implement reminders handler
14. Add idempotency checking logic
15. Add user preferences checking logic
16. Add error handling and logging
17. Write unit tests for handlers

**Notification Channel Tasks**:
18. Create base NotificationChannel interface
19. Implement EmailChannel (SendGrid)
20. Implement PushChannel (FCM)
21. Implement InAppChannel (database)
22. Create channel factory/registry
23. Write unit tests for channels

**Storage Tasks**:
24. Implement user preferences storage
25. Implement notification history storage
26. Implement idempotency cache (Redis)
27. Add database connection pooling
28. Write unit tests for storage

**Integration Tasks**:
29. Integrate handlers with channels
30. Integrate idempotency with handlers
31. Integrate preferences with handlers
32. Test end-to-end event flow
33. Test idempotency with duplicate events
34. Test retry logic with failures

**Deployment Tasks**:
35. Create Helm chart for notification-service
36. Configure Dapr sidecar annotations
37. Configure resource limits and health checks
38. Create Kubernetes secrets for API keys
39. Deploy to Minikube for testing
40. Deploy to cloud Kubernetes

**Documentation Tasks**:
41. Document service architecture
42. Document notification channel setup
43. Document user preferences schema
44. Create troubleshooting guide
45. Document monitoring and metrics

### Dependencies Between Tasks
- Tasks 1-6 (Setup) must complete before other tasks
- Tasks 7-11 (Data Models) can run in parallel with setup
- Tasks 12-17 (Handlers) depend on data models
- Tasks 18-23 (Channels) can run in parallel with handlers
- Tasks 24-28 (Storage) can run in parallel with channels
- Tasks 29-34 (Integration) depend on handlers, channels, and storage
- Tasks 35-40 (Deployment) depend on integration tests passing
- Tasks 41-45 (Documentation) can run in parallel with deployment

### Estimated Complexity
- **Service Setup**: Low (standard FastAPI setup)
- **Data Models**: Low (simple SQLModel models)
- **Event Handlers**: Medium (idempotency, error handling)
- **Notification Channels**: High (external API integration, error handling)
- **Storage**: Medium (database operations, Redis integration)
- **Integration**: High (end-to-end testing, debugging)
- **Deployment**: Medium (Helm chart, Kubernetes configuration)
- **Documentation**: Medium (comprehensive examples needed)

## Next Steps

1. **Create ADR**: Document notification service architecture decisions
2. **Run `/sp.tasks`**: Generate detailed task list with test cases
3. **Setup Service**: Create directory structure and FastAPI app
4. **Implement Handlers**: Build event handlers with idempotency
5. **Implement Channels**: Integrate SendGrid, FCM, database
6. **Test Integration**: Verify end-to-end event flow
7. **Deploy Service**: Deploy to Kubernetes with Dapr sidecar
8. **Monitor Service**: Set up logging and metrics

## Success Criteria

- ✅ Service consumes events from task-events and task-reminders topics
- ✅ Idempotent event handlers working (duplicates detected and skipped)
- ✅ Email notifications sent via SendGrid
- ✅ Push notifications sent via FCM
- ✅ In-app notifications stored in database
- ✅ User preferences respected (enable/disable by event type)
- ✅ Retry logic working (3 attempts with exponential backoff)
- ✅ Failed events sent to dead letter queue
- ✅ Service deployed to Kubernetes with Dapr sidecar
- ✅ All integration tests passing
- ✅ Documentation complete and accurate
- ✅ Ready for production deployment

## Notes

- Service is stateless (horizontally scalable)
- Idempotency prevents duplicate notifications
- User preferences stored in database (not in service)
- Notification history provides audit trail
- Retry logic leverages Dapr built-in retry mechanism
- Channels are pluggable (easy to add new channels)
- Error handling logs failures but doesn't crash service
- Monitoring via structured logging and metrics
