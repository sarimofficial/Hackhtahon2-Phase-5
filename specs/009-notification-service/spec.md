# Feature Specification: Notification Service

**Feature Branch**: `009-notification-service`
**Created**: 2026-02-06
**Status**: Draft
**Input**: User description: "Create comprehensive notification service specification for Phase V Todo application: Event-driven microservice for task notifications and reminders"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Receive Task Creation Notifications (Priority: P1)

As a user, I receive notifications when tasks are created so that I stay informed about new work items.

**Why this priority**: Core functionality for user engagement. Users need immediate awareness of new tasks.

**Independent Test**: Can be fully tested by creating a task and verifying notification is delivered within 2 seconds.

**Acceptance Scenarios**:

1. **Given** task is created via MCP tool, **When** "created" event is published to task-events topic, **Then** notification service receives event within 500ms
2. **Given** notification service receives "created" event, **When** event is processed, **Then** notification is sent to user with task title and description
3. **Given** notification is sent successfully, **When** delivery completes, **Then** service acknowledges event and Kafka commits offset
4. **Given** notification delivery fails, **When** failure occurs, **Then** service retries 3 times with exponential backoff before sending to dead letter queue
5. **Given** duplicate "created" event is received, **When** service checks idempotency key, **Then** duplicate is detected and skipped (no duplicate notification sent)

---

### User Story 2 - Receive Task Completion Notifications (Priority: P1)

As a user, I receive notifications when tasks are completed so that I can track progress and celebrate achievements.

**Why this priority**: Essential for user engagement and motivation. Completion notifications provide positive feedback.

**Independent Test**: Can be fully tested by completing a task and verifying notification is delivered within 2 seconds.

**Acceptance Scenarios**:

1. **Given** task is marked complete, **When** "completed" event is published, **Then** notification service receives event within 500ms
2. **Given** notification service receives "completed" event, **When** event is processed, **Then** completion notification is sent with task title and completion time
3. **Given** completed task is recurring, **When** notification is sent, **Then** notification includes information about next instance
4. **Given** notification delivery succeeds, **When** delivery completes, **Then** service acknowledges event and commits offset
5. **Given** user has disabled completion notifications, **When** event is received, **Then** notification is skipped but event is still acknowledged

---

### User Story 3 - Receive Task Reminder Notifications (Priority: P1)

As a user, I receive reminder notifications for tasks due soon so that I don't miss important deadlines.

**Why this priority**: Critical for time-sensitive task management. Users need proactive reminders.

**Independent Test**: Can be fully tested by creating task with due date, waiting for reminder trigger, and verifying notification is delivered.

**Acceptance Scenarios**:

1. **Given** task is due within 15 minutes, **When** cron triggers reminder check, **Then** "reminder" event is published to task-reminders topic
2. **Given** notification service receives "reminder" event, **When** event is processed, **Then** reminder notification is sent with task title and due time
3. **Given** reminder notification is sent, **When** delivery completes, **Then** service marks task as reminded (prevents duplicate reminders)
4. **Given** task is already reminded, **When** another reminder event is received, **Then** duplicate reminder is skipped
5. **Given** task is completed before reminder, **When** reminder event is received, **Then** reminder is skipped (task no longer needs reminder)

---

### User Story 4 - Configure Notification Preferences (Priority: P2)

As a user, I can configure notification preferences (enable/disable by event type, choose channels) so that I control how I'm notified.

**Why this priority**: Important for user experience but not blocking for MVP. Default notifications work initially.

**Independent Test**: Can be fully tested by updating preferences and verifying notifications respect settings.

**Acceptance Scenarios**:

1. **Given** user disables "created" notifications, **When** task is created, **Then** no notification is sent but event is still acknowledged
2. **Given** user enables only email notifications, **When** event is received, **Then** notification is sent via email only (not push or in-app)
3. **Given** user sets quiet hours (10pm-8am), **When** event is received during quiet hours, **Then** notification is queued and sent after quiet hours end
4. **Given** user preferences are updated, **When** next event is received, **Then** new preferences are applied immediately
5. **Given** user has no preferences set, **When** event is received, **Then** default preferences are used (all notifications enabled, all channels)

---

### User Story 5 - Monitor Notification Delivery Status (Priority: P2)

As a system, notification delivery status is logged and monitored so that failures can be detected and resolved.

**Why this priority**: Important for reliability but not critical for MVP. Manual monitoring works initially.

**Independent Test**: Can be fully tested by triggering notifications and verifying delivery status is logged correctly.

**Acceptance Scenarios**:

1. **Given** notification is sent successfully, **When** delivery completes, **Then** success is logged with timestamp, user_id, event_type, and delivery_channel
2. **Given** notification delivery fails, **When** failure occurs, **Then** failure is logged with error message and retry count
3. **Given** notification is sent to dead letter queue, **When** max retries are exhausted, **Then** DLQ entry is logged with full event details
4. **Given** notification service is queried for metrics, **When** metrics endpoint is called, **Then** delivery success rate, latency, and failure count are returned
5. **Given** notification delivery rate drops below 95%, **When** threshold is breached, **Then** alert is triggered for on-call team

---

### Edge Cases

- What happens when user doesn't exist? → Event is acknowledged but notification is skipped (logged as warning)
- What happens when notification channel is unavailable? → Service retries with exponential backoff, then sends to DLQ
- What happens when event schema is invalid? → Event is rejected and sent to DLQ immediately (no retries)
- What happens when duplicate event has different correlation_id? → Treated as new event (idempotency based on correlation_id + task_id)
- What happens when notification service is down? → Kafka retains events, service processes backlog when restarted
- What happens when user has no notification preferences? → Default preferences are used (all notifications enabled)
- What happens when quiet hours span midnight? → Quiet hours are calculated correctly across day boundaries

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Service MUST subscribe to task-events topic for task CRUD notifications
- **FR-002**: Service MUST subscribe to task-reminders topic for reminder notifications
- **FR-003**: Service MUST process events within 2 seconds of receipt (p95)
- **FR-004**: Service MUST implement idempotent event handlers (detect duplicates via correlation_id + task_id)
- **FR-005**: Service MUST retry failed notifications 3 times with exponential backoff (1s, 2s, 4s)
- **FR-006**: Service MUST send failed events to dead letter queue after 3 retries
- **FR-007**: Service MUST acknowledge events only after successful processing or DLQ delivery
- **FR-008**: Service MUST support multiple notification channels (email, push, in-app)
- **FR-009**: Service MUST respect user notification preferences (enable/disable by event type)
- **FR-010**: Service MUST respect user quiet hours (no notifications during specified time range)
- **FR-011**: Service MUST log all notification attempts with timestamp, user_id, event_type, channel, and status
- **FR-012**: Service MUST expose metrics endpoint for monitoring (success rate, latency, failure count)
- **FR-013**: Service MUST include task title, description, and due date in notifications
- **FR-014**: Service MUST include deep links to tasks in notifications (for mobile/web navigation)
- **FR-015**: Service MUST mark tasks as reminded after sending reminder notification (prevent duplicates)
- **FR-016**: Service MUST skip notifications for completed tasks when processing reminder events
- **FR-017**: Service MUST use Dapr pub/sub for event consumption (not direct Kafka clients)
- **FR-018**: Service MUST run as Kubernetes pod with Dapr sidecar
- **FR-019**: Service MUST scale horizontally (multiple instances with consumer group load balancing)
- **FR-020**: Service MUST handle graceful shutdown (finish processing current events before terminating)

### Key Entities

- **Notification**: Message sent to user via channel (email, push, in-app)
- **Event**: Kafka message from task-events or task-reminders topic
- **User Preferences**: Configuration for notification channels and event types
- **Quiet Hours**: Time range when notifications are queued instead of sent
- **Idempotency Key**: Unique identifier for deduplication (correlation_id + task_id)
- **Delivery Status**: Success, failure, or pending status for notification
- **Dead Letter Queue**: Kafka topic for failed events after max retries

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Notifications are delivered within 2 seconds of event receipt (p95)
- **SC-002**: Notification delivery success rate exceeds 99%
- **SC-003**: Duplicate events are detected and skipped 100% of the time
- **SC-004**: Failed notifications are retried 3 times before DLQ
- **SC-005**: Service processes 1000 events/second minimum
- **SC-006**: Service scales horizontally to handle increased load
- **SC-007**: User preferences are respected 100% of the time
- **SC-008**: Quiet hours are respected 100% of the time
- **SC-009**: All notification attempts are logged for audit trail
- **SC-010**: Service recovers from crashes without losing events (Kafka offset management)

## Scope *(mandatory)*

### In Scope

- Event consumption from task-events and task-reminders topics
- Idempotent event handling with deduplication
- Retry logic with exponential backoff (3 attempts)
- Dead letter queue for failed events
- Multiple notification channels (email, push, in-app)
- User notification preferences (enable/disable by event type)
- Quiet hours support (queue notifications during quiet hours)
- Notification logging and metrics
- Deep links to tasks in notifications
- Reminder deduplication (mark tasks as reminded)
- Dapr pub/sub integration
- Kubernetes deployment with Dapr sidecar
- Horizontal scaling with consumer group load balancing
- Graceful shutdown handling

### Out of Scope

- Notification channel implementation (email/push/in-app providers) - separate feature
- User preference management UI - handled by frontend
- Advanced notification rules (if-then conditions) - future enhancement
- Notification templates - future enhancement
- Notification scheduling (send at specific time) - future enhancement
- Notification batching (digest emails) - future enhancement
- Notification read/unread tracking - future enhancement
- Push notification device registration - handled by frontend

## Assumptions *(mandatory)*

1. **Kafka Topics Exist**: task-events and task-reminders topics are created before deployment
2. **Dapr Pub/Sub Configured**: pubsub.kafka Dapr component is deployed and working
3. **User Preferences Stored**: User notification preferences are stored in database
4. **Notification Channels Available**: Email/push/in-app providers are configured and accessible
5. **User Timezone Stored**: User timezone is stored in user profile for quiet hours calculation
6. **Task Data Complete**: Events include all necessary task data (title, description, due_at)
7. **Correlation IDs Unique**: Events include unique correlation_id for idempotency
8. **Consumer Group Configured**: Service uses dedicated consumer group for load balancing
9. **Dead Letter Queue Exists**: DLQ topic is created for failed events
10. **Metrics Endpoint Accessible**: Prometheus or similar monitoring tool can scrape metrics

## Dependencies *(mandatory)*

### Internal Dependencies

- **Event-Driven Architecture**: Service depends on events from task-events and task-reminders topics (006-event-driven-architecture)
- **Dapr Pub/Sub Component**: Service requires pubsub.kafka component (005-dapr-components)
- **User Database**: Service queries user preferences from database
- **Task Database**: Service queries task status for reminder deduplication

### External Dependencies

- **Kafka/Redpanda**: Event streaming platform for pub/sub messaging
- **Dapr Runtime**: Dapr sidecar for event consumption
- **Kubernetes**: Container orchestration for service deployment
- **Notification Providers**: Email service (SendGrid, SES), push service (FCM, APNs), in-app service

## Non-Functional Requirements *(optional)*

### Performance

- Event processing latency: < 2 seconds (p95)
- Notification delivery latency: < 5 seconds end-to-end (p95)
- Event throughput: 1000 events/second minimum
- Horizontal scaling: Support up to 10 service instances
- Memory usage: < 512Mi per instance

### Reliability

- Notification delivery success rate: > 99%
- Event processing success rate: > 99.9%
- Automatic retry with exponential backoff (3 attempts)
- Dead letter queue for failed events
- Graceful shutdown (finish processing before terminating)
- Crash recovery (resume from last committed offset)

### Observability

- Structured logging for all events and notifications
- Metrics endpoint for monitoring (success rate, latency, failure count)
- Correlation IDs for distributed tracing
- Alert on delivery success rate < 95%
- Alert on DLQ message count > 10

### Scalability

- Horizontal scaling with consumer group load balancing
- Independent scaling from other services
- Support up to 100,000 users
- Support up to 10,000 notifications/minute

## Service Architecture

### Dapr Subscription Configuration

```json
[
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

### Event Handler Flow

1. Dapr receives event from Kafka
2. Dapr delivers event to service via HTTP POST
3. Service checks idempotency (correlation_id + task_id)
4. If duplicate: Return 200 OK and skip processing
5. If new: Query user preferences
6. If notifications disabled: Return 200 OK and skip
7. If quiet hours active: Queue notification for later
8. If notifications enabled: Send notification via channel
9. If delivery succeeds: Log success and return 200 OK
10. If delivery fails: Raise exception (Dapr retries)
11. After 3 retries: Dapr sends to DLQ

### Idempotency Strategy

- **Idempotency Key**: `{correlation_id}:{task_id}`
- **Storage**: In-memory cache (Redis in production) with 24-hour TTL
- **Check**: Before processing, check if key exists in cache
- **Store**: After successful processing, store key in cache

### Retry Strategy

- **Attempt 1**: Immediate (0s delay)
- **Attempt 2**: 1 second delay
- **Attempt 3**: 2 seconds delay
- **Attempt 4**: 4 seconds delay
- **After 3 retries**: Send to DLQ

### Notification Channels

- **Email**: Send via email provider (SendGrid, SES)
- **Push**: Send via push provider (FCM for Android, APNs for iOS)
- **In-App**: Store in database for frontend to display

### Metrics Exposed

- `notifications_sent_total{channel, event_type, status}` - Counter
- `notification_delivery_duration_seconds{channel}` - Histogram
- `events_processed_total{topic, status}` - Counter
- `dlq_messages_total{topic}` - Counter
- `idempotency_cache_hits_total` - Counter

## Deployment Configuration

### Kubernetes Resources

- **Deployment**: notification-service with Dapr sidecar
- **Service**: ClusterIP for internal communication
- **ConfigMap**: Service configuration (Kafka topics, retry settings)
- **Secret**: Notification provider credentials
- **HPA**: Horizontal Pod Autoscaler (min 2, max 10 replicas)

### Dapr Annotations

```yaml
dapr.io/enabled: "true"
dapr.io/app-id: "notification-service"
dapr.io/app-port: "8000"
dapr.io/log-level: "info"
```

### Resource Limits

- **Requests**: 100m CPU, 128Mi memory
- **Limits**: 500m CPU, 512Mi memory

### Health Checks

- **Liveness**: `/health` endpoint (checks service is running)
- **Readiness**: `/ready` endpoint (checks Dapr sidecar is ready)
- **Startup**: `/startup` endpoint (checks service initialization complete)
