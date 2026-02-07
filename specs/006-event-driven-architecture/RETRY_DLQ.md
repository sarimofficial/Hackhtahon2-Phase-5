# Retry and Dead Letter Queue (DLQ) Handling

## Overview

This document describes retry strategies and dead letter queue (DLQ) handling for failed events in the Todo application's event-driven architecture.

## Retry Strategy

### Exponential Backoff

**Configuration:**
- **Attempts**: 3 retries
- **Delays**: 1s, 2s, 4s (exponential backoff)
- **Total Time**: Maximum 7 seconds for all retries
- **Backoff Factor**: 2x

**Formula:**
```
delay = initial_delay * (backoff_factor ^ attempt)
delay_1 = 1s * (2 ^ 0) = 1s
delay_2 = 1s * (2 ^ 1) = 2s
delay_3 = 1s * (2 ^ 2) = 4s
```

### Dapr Configuration

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
    # Retry policy
    - name: maxRetries
      value: "3"
    - name: retryBackoff
      value: "exponential"
    - name: initialRetryInterval
      value: "1s"
    - name: maxRetryInterval
      value: "4s"
    - name: backoffMultiplier
      value: "2"
```

## Retry Flow

### Success Path

```
Event → Handler → Success (200 OK) → Commit Offset
```

### Retry Path

```
Event → Handler → Failure (500) → Wait 1s → Retry 1
                                → Wait 2s → Retry 2
                                → Wait 4s → Retry 3
                                → Send to DLQ
```

### Timeline Example

```
T+0s:   Initial attempt fails
T+1s:   Retry 1 fails
T+3s:   Retry 2 fails (1s + 2s)
T+7s:   Retry 3 fails (1s + 2s + 4s)
T+7s:   Send to DLQ
```

## Retryable vs Non-Retryable Errors

### Retryable Errors (Return 500)

**Transient failures that may succeed on retry:**

```python
# Database connection errors
try:
    await session.execute(query)
except ConnectionError:
    raise HTTPException(status_code=500, detail="Database unavailable")

# Network timeouts
try:
    await external_api_call()
except TimeoutError:
    raise HTTPException(status_code=500, detail="External service timeout")

# Temporary resource exhaustion
try:
    await process_event()
except ResourceExhausted:
    raise HTTPException(status_code=500, detail="Resource temporarily unavailable")
```

**Examples:**
- Database connection failures
- Network timeouts
- Service temporarily unavailable
- Rate limit exceeded (temporary)
- Lock contention
- Memory pressure

### Non-Retryable Errors (Return 200 or 400)

**Permanent failures that won't succeed on retry:**

```python
# Invalid event schema
try:
    TaskEvent(**event_data)
except ValidationError:
    logger.error("invalid_event_schema", error=str(e))
    return {"status": "SUCCESS"}  # Don't retry

# Business logic violation
if task_id <= 0:
    logger.error("invalid_task_id", task_id=task_id)
    return {"status": "SUCCESS"}  # Don't retry

# Duplicate event
if await is_duplicate(idempotency_key):
    return {"status": "SUCCESS", "reason": "duplicate"}
```

**Examples:**
- Invalid event schema
- Missing required fields
- Business rule violations
- Duplicate events
- Invalid data format
- Authorization failures

## Dead Letter Queue (DLQ)

### Purpose

The DLQ stores events that failed after all retry attempts, enabling:
- Manual investigation
- Event replay after fixing issues
- Audit trail of failures
- Preventing data loss

### DLQ Topic

```yaml
# Kafka topic for failed events
topic: task-events-dlq
partitions: 3
replication-factor: 3
retention: 7 days
```

### DLQ Configuration

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
    # Dead letter queue
    - name: deadLetterTopic
      value: "task-events-dlq"
    - name: maxRetries
      value: "3"
```

### DLQ Event Format

Events in DLQ include additional metadata:

```json
{
  "original_event": {
    "event_type": "created",
    "task_id": 123,
    "user_id": "user-123",
    "task_data": {...},
    "timestamp": "2026-02-07T10:30:00Z",
    "correlation_id": "550e8400-...",
    "version": "1.0"
  },
  "failure_metadata": {
    "failed_at": "2026-02-07T10:30:07Z",
    "retry_count": 3,
    "last_error": "Database connection failed",
    "service": "notification-service",
    "consumer_group": "notification-service-group"
  }
}
```

## DLQ Processing

### Monitoring

```python
from prometheus_client import Counter, Gauge

dlq_events_total = Counter(
    'dlq_events_total',
    'Total events sent to DLQ',
    ['service', 'event_type', 'error_type']
)

dlq_depth = Gauge(
    'dlq_depth',
    'Current number of events in DLQ',
    ['topic']
)
```

### Alerting

```yaml
# Alert when DLQ has > 10 messages
- alert: DLQDepthHigh
  expr: dlq_depth{topic="task-events-dlq"} > 10
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "DLQ depth is high"
    description: "{{ $value }} events in DLQ"

# Alert when DLQ rate is high
- alert: DLQRateHigh
  expr: rate(dlq_events_total[5m]) > 0.1
  for: 5m
  labels:
    severity: critical
  annotations:
    summary: "High rate of events going to DLQ"
    description: "{{ $value }} events/sec to DLQ"
```

### Manual Processing

```python
async def process_dlq_events():
    """
    Manually process events from DLQ.

    Steps:
    1. Investigate failure reason
    2. Fix underlying issue
    3. Replay event or discard if invalid
    """
    # Consume from DLQ topic
    consumer = KafkaConsumer('task-events-dlq')

    for message in consumer:
        event = json.loads(message.value)
        original_event = event['original_event']
        failure_metadata = event['failure_metadata']

        logger.info(
            "dlq_event_review",
            correlation_id=original_event['correlation_id'],
            error=failure_metadata['last_error'],
            retry_count=failure_metadata['retry_count']
        )

        # Investigate and decide:
        # - Replay: Publish to original topic
        # - Discard: Mark as reviewed and skip
        # - Fix: Update data and replay
```

### Replay Strategy

```python
async def replay_dlq_event(event: dict):
    """
    Replay event from DLQ to original topic.

    Use after fixing underlying issue.
    """
    original_event = event['original_event']

    # Publish to original topic
    await publish_event(
        topic='task-events',
        event=original_event
    )

    logger.info(
        "dlq_event_replayed",
        correlation_id=original_event['correlation_id']
    )
```

## Error Categories and Handling

### Category 1: Transient Network Errors

**Symptoms:**
- Connection timeouts
- Network unreachable
- DNS resolution failures

**Handling:**
- Retry with exponential backoff
- Usually resolves within 3 attempts
- If persists → DLQ

**Prevention:**
- Connection pooling
- Circuit breakers
- Health checks

### Category 2: Database Errors

**Symptoms:**
- Connection pool exhausted
- Query timeouts
- Deadlocks

**Handling:**
- Retry with backoff
- Check database health
- Scale database if needed

**Prevention:**
- Connection limits
- Query optimization
- Index tuning

### Category 3: Business Logic Errors

**Symptoms:**
- Invalid data
- Rule violations
- Missing dependencies

**Handling:**
- Don't retry (return 200)
- Log for investigation
- Fix data and replay if needed

**Prevention:**
- Input validation
- Schema enforcement
- Data quality checks

### Category 4: External Service Errors

**Symptoms:**
- Third-party API failures
- Rate limiting
- Service unavailable

**Handling:**
- Retry with backoff
- Implement circuit breaker
- Fallback to DLQ

**Prevention:**
- Rate limiting
- Caching
- Graceful degradation

## Retry Best Practices

### ✅ DO

1. **Use exponential backoff**
   - Prevents thundering herd
   - Gives services time to recover

2. **Limit retry attempts**
   - Prevents infinite loops
   - Moves to DLQ after reasonable attempts

3. **Return appropriate status codes**
   - 500 for retryable errors
   - 200/400 for non-retryable errors

4. **Log all retry attempts**
   - Track retry patterns
   - Debug persistent failures

5. **Monitor retry rates**
   - Alert on high retry rates
   - Indicates systemic issues

6. **Implement idempotency**
   - Retries may cause duplicates
   - Handle gracefully

### ❌ DON'T

1. **Don't retry non-retryable errors**
   - Wastes resources
   - Delays DLQ processing

2. **Don't use fixed delays**
   - Can cause thundering herd
   - Use exponential backoff

3. **Don't retry forever**
   - Blocks consumer
   - Use DLQ instead

4. **Don't ignore DLQ**
   - Events lost
   - Data inconsistency

5. **Don't retry without logging**
   - Can't debug issues
   - No visibility

## DLQ Best Practices

### ✅ DO

1. **Monitor DLQ depth**
   - Alert on high depth
   - Indicates systemic issues

2. **Review DLQ regularly**
   - Daily or weekly
   - Identify patterns

3. **Set retention policy**
   - 7 days typical
   - Balance storage vs. recovery time

4. **Document DLQ procedures**
   - Investigation steps
   - Replay process

5. **Track DLQ metrics**
   - Events per service
   - Error types
   - Resolution time

### ❌ DON'T

1. **Don't ignore DLQ alerts**
   - Data loss risk
   - Service degradation

2. **Don't auto-replay from DLQ**
   - May repeat failures
   - Manual review needed

3. **Don't delete DLQ events**
   - Investigate first
   - May need replay

4. **Don't use DLQ as primary storage**
   - Temporary holding
   - Not for long-term

## Troubleshooting

### High Retry Rate

**Symptoms:**
- Many retry attempts in logs
- Increased latency
- Consumer lag

**Investigation:**
1. Check error logs for patterns
2. Identify failing service
3. Review recent changes
4. Check resource utilization

**Solutions:**
- Fix underlying issue
- Scale affected service
- Optimize slow operations
- Increase timeouts if appropriate

### DLQ Filling Up

**Symptoms:**
- DLQ depth increasing
- Alerts firing
- Events not processing

**Investigation:**
1. Review DLQ events
2. Identify common error
3. Check service health
4. Review recent deployments

**Solutions:**
- Fix root cause
- Replay events after fix
- Update validation if needed
- Scale services if capacity issue

### Events Stuck in Retry Loop

**Symptoms:**
- Same events retrying repeatedly
- Consumer not progressing
- High CPU usage

**Investigation:**
1. Check retry configuration
2. Review error logs
3. Verify idempotency
4. Check for infinite loops

**Solutions:**
- Fix retry configuration
- Implement proper error handling
- Add circuit breaker
- Move to DLQ manually if needed

## Configuration Examples

### Conservative (High Reliability)

```yaml
maxRetries: 5
initialRetryInterval: 2s
maxRetryInterval: 10s
backoffMultiplier: 2
```

**Use Case:**
- Critical events
- High data value
- Acceptable latency

### Aggressive (Low Latency)

```yaml
maxRetries: 2
initialRetryInterval: 500ms
maxRetryInterval: 2s
backoffMultiplier: 2
```

**Use Case:**
- Non-critical events
- Low latency required
- Acceptable data loss

### Balanced (Recommended)

```yaml
maxRetries: 3
initialRetryInterval: 1s
maxRetryInterval: 4s
backoffMultiplier: 2
```

**Use Case:**
- General purpose
- Balance reliability and latency
- Most scenarios

## Metrics and Monitoring

### Key Metrics

```python
# Retry attempts
retry_attempts_total = Counter(
    'retry_attempts_total',
    'Total retry attempts',
    ['service', 'event_type', 'attempt']
)

# Retry success rate
retry_success_rate = Gauge(
    'retry_success_rate',
    'Percentage of retries that succeed',
    ['service', 'attempt']
)

# DLQ events
dlq_events_total = Counter(
    'dlq_events_total',
    'Total events sent to DLQ',
    ['service', 'event_type', 'error_type']
)

# DLQ processing
dlq_events_replayed_total = Counter(
    'dlq_events_replayed_total',
    'Total DLQ events replayed',
    ['service']
)
```

### Dashboards

**Retry Dashboard:**
- Retry rate by service
- Retry success rate by attempt
- Average retry duration
- Top error types

**DLQ Dashboard:**
- DLQ depth over time
- DLQ events by service
- DLQ events by error type
- DLQ processing rate

## References

- [Exponential Backoff](https://en.wikipedia.org/wiki/Exponential_backoff)
- [Dead Letter Queue Pattern](https://www.enterpriseintegrationpatterns.com/patterns/messaging/DeadLetterChannel.html)
- [Dapr Resiliency](https://docs.dapr.io/operations/resiliency/)
