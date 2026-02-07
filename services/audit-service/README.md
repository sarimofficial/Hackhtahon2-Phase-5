# Audit Service

Event-driven microservice for audit logging and compliance.

## Purpose

Consumes all task events from Kafka and logs them to a database for:
- Compliance and regulatory requirements
- Debugging and troubleshooting
- Analytics and reporting
- Audit trail for security

## Features

- **Event Consumption**: Subscribes to task-events topic via Dapr
- **Comprehensive Logging**: Logs all event types (created, updated, completed, deleted, reminder)
- **Idempotency**: Prevents duplicate log entries
- **Consumer Offset Management**: Resumes from last processed event after restart
- **Crash Recovery**: No events lost during service restarts
- **Structured Logging**: JSON logs with correlation IDs
- **Metrics**: Prometheus metrics for monitoring

## Architecture

```
Kafka (task-events) → Dapr Sidecar → Audit Service → PostgreSQL
```

## Event Processing

1. Dapr delivers event to POST /task-events endpoint
2. Check idempotency (correlation_id:task_id)
3. Create AuditLog entry in database
4. Return 200 OK to acknowledge event
5. Dapr commits consumer offset

## Database Schema

```sql
CREATE TABLE audit_logs (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    task_id INTEGER NOT NULL,
    user_id VARCHAR(255) NOT NULL,
    task_data JSONB NOT NULL,
    timestamp TIMESTAMP NOT NULL,
    correlation_id UUID NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    INDEX idx_task_id (task_id),
    INDEX idx_user_id (user_id),
    INDEX idx_event_type (event_type),
    INDEX idx_correlation_id (correlation_id),
    INDEX idx_timestamp (timestamp)
);
```

## API Endpoints

- `GET /health` - Health check
- `GET /ready` - Readiness check
- `GET /dapr/subscribe` - Dapr subscription configuration
- `POST /task-events` - Event handler endpoint
- `GET /metrics` - Prometheus metrics

## Configuration

Environment variables:
- `DATABASE_URL` - PostgreSQL connection string
- `SERVICE_PORT` - Service port (default: 8003)
- `LOG_LEVEL` - Logging level (default: INFO)

## Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql+asyncpg://user:pass@localhost/audit"
export SERVICE_PORT=8003

# Run service
python -m src.main
```

## Running with Dapr

```bash
dapr run --app-id audit-service \
         --app-port 8003 \
         --dapr-http-port 3503 \
         --components-path ./k8s/dapr-components \
         -- python -m src.main
```

## Deployment

Deploy to Kubernetes with Dapr sidecar:

```bash
kubectl apply -f k8s/audit-service/
```

## Monitoring

Metrics available at `/metrics`:
- `audit_events_processed_total` - Total events processed
- `audit_events_failed_total` - Total events failed
- `audit_duplicate_events_total` - Total duplicate events detected
- `audit_processing_duration_seconds` - Event processing duration

## Testing

```bash
# Run unit tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```
