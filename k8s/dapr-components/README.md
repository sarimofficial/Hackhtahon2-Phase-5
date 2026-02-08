# Dapr Components for Phase V Todo Application

**Version**: 1.0.0
**Dapr Version**: v1.16.8+
**Kubernetes Version**: 1.29+
**Last Updated**: 2026-02-07

## Overview

This directory contains Dapr component definitions for the Phase V event-driven Todo application. These components enable microservices to interact with infrastructure (Kafka, PostgreSQL, Kubernetes secrets) via Dapr's unified API without direct client library dependencies.

### Components Included

1. **pubsub-kafka.yaml** - Kafka/Redpanda pub/sub for event streaming
2. **state-postgresql.yaml** - PostgreSQL state store for conversation persistence
3. **cron-reminder.yaml** - Cron binding for scheduled reminder checks
4. **secret-store.yaml** - Kubernetes secret store for credential management

## Prerequisites

### Required Infrastructure

- **Kubernetes Cluster**: Minikube (local) or cloud (DOKS/GKE/AKS)
- **Dapr Control Plane**: v1.16.8+ installed on Kubernetes
- **Namespace**: `todo` namespace created
- **Redpanda Cloud**: Serverless Kafka cluster with topics created
- **Neon PostgreSQL**: Serverless database provisioned
- **Kubernetes Secrets**: Credentials stored before component deployment

### Installation Steps

#### 1. Install Dapr Control Plane

```bash
# Install Dapr CLI
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

# Initialize Dapr on Kubernetes
dapr init -k

# Verify Dapr installation
dapr status -k
kubectl get pods -n dapr-system
```

#### 2. Create Namespace

```bash
kubectl create namespace todo
```

#### 3. Create Kubernetes Secrets

**Kafka Credentials** (Redpanda Cloud):

```bash
kubectl create secret generic kafka-credentials \
  --from-literal=username='<your-redpanda-username>' \
  --from-literal=password='<your-redpanda-password>' \
  --from-literal=brokers='<your-cluster>.cloud.redpanda.com:9092' \
  -n todo
```

**Neon PostgreSQL Credentials**:

```bash
kubectl create secret generic neon-credentials \
  --from-literal=connectionString='postgresql://user:password@host/database?sslmode=require' \
  -n todo
```

## Redpanda Cloud Serverless Setup

### Create Redpanda Cluster

1. Sign up at [Redpanda Cloud](https://cloud.redpanda.com/)
2. Create a Serverless cluster (free tier available)
3. Note the bootstrap server URL (e.g., `your-cluster.cloud.redpanda.com:9092`)

### Create Topics

```bash
# Install rpk CLI
brew install redpanda-data/tap/redpanda

# Configure rpk with your cluster
rpk cloud login

# Create topics
rpk topic create task-events --partitions 3 --replicas 3
rpk topic create task-reminders --partitions 3 --replicas 3
rpk topic create task-updates --partitions 3 --replicas 3
```

### Create SASL Credentials

1. Navigate to Security → SASL in Redpanda Console
2. Create a new SASL user with read/write permissions
3. Save username and password for Kubernetes secret

## Neon PostgreSQL Connection String Format

Neon connection strings follow this format:

```
postgresql://[user]:[password]@[host]/[database]?sslmode=require
```

Example:
```
postgresql://myuser:mypassword@ep-cool-darkness-123456.us-east-2.aws.neon.tech/mydb?sslmode=require
```

**Important**: Always use `sslmode=require` for secure connections.

## Component Deployment

### Deploy All Components

```bash
# Apply all Dapr components
kubectl apply -f k8s/dapr-components/

# Verify components are loaded
kubectl get components -n todo

# Expected output:
# NAME                AGE
# kafka-pubsub        10s
# task-state-store    10s
# reminder-cron       10s
# kubernetes-secrets  10s
```

### Deploy Individual Components

```bash
# Deploy pub/sub component
kubectl apply -f k8s/dapr-components/pubsub-kafka.yaml

# Deploy state store component
kubectl apply -f k8s/dapr-components/state-postgresql.yaml

# Deploy cron binding
kubectl apply -f k8s/dapr-components/cron-reminder.yaml

# Deploy secret store
kubectl apply -f k8s/dapr-components/secret-store.yaml
```

### Verify Component Status

```bash
# Check component details
kubectl describe component kafka-pubsub -n todo

# Check Dapr operator logs
kubectl logs -n dapr-system -l app=dapr-operator --tail=50

# Check for component errors
kubectl get events -n todo --sort-by='.lastTimestamp'
```

## Component Usage Examples

### 1. Publishing Events to Kafka via Dapr

**No Kafka client library needed!** Use Dapr HTTP API:

```python
import httpx

# Publish event to Kafka via Dapr
async def publish_task_event(event_data: dict):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:3500/v1.0/publish/kafka-pubsub/task-events",
            json=event_data
        )
        return response.status_code  # 204 = success
```

**Example event**:
```json
{
  "event_type": "task.created",
  "task_id": 123,
  "user_id": "user-456",
  "timestamp": "2026-02-07T10:00:00Z"
}
```

**Test with curl**:
```bash
kubectl exec -n todo deployment/backend -- \
  curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{"event_type":"test","task_id":1}'
```

### 2. Consuming Events from Kafka via Dapr

**Define subscription endpoint**:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/dapr/subscribe")
def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "task-events",
        "route": "/task-events"
    }]

@app.post("/task-events")
async def handle_task_event(event: dict):
    # Process event
    print(f"Received event: {event}")
    return {"status": "SUCCESS"}  # 200 OK = acknowledge
```

**Consumer Group Configuration**:
- Each microservice should use a unique consumer group
- Configured in pubsub-kafka.yaml metadata
- Enables parallel processing across service instances

### 3. Accessing Secrets via Dapr

**No Kubernetes API calls needed!** Use Dapr secrets API:

```python
import httpx

# Get secret via Dapr
async def get_database_url():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://localhost:3500/v1.0/secrets/kubernetes-secrets/DATABASE_URL"
        )
        secrets = response.json()
        return secrets["DATABASE_URL"]
```

**Test with curl**:
```bash
kubectl exec -n todo deployment/backend -- \
  curl http://localhost:3500/v1.0/secrets/kubernetes-secrets/neon-credentials
```

### 4. Saving State via Dapr

**No database queries needed!** Use Dapr state API:

```python
import httpx

# Save conversation state
async def save_conversation(conversation_id: str, messages: list):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:3500/v1.0/state/task-state-store",
            json=[{
                "key": f"conversation-{conversation_id}",
                "value": {"messages": messages}
            }]
        )
        return response.status_code  # 204 = success

# Retrieve conversation state
async def get_conversation(conversation_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"http://localhost:3500/v1.0/state/task-state-store/conversation-{conversation_id}"
        )
        return response.json()
```

### 5. Handling Cron Triggers

**Define cron binding subscription**:

```python
from fastapi import FastAPI

app = FastAPI()

@app.post("/reminder-cron")
async def handle_reminder_check():
    # Check for tasks due soon
    # Publish reminder events
    print("Reminder check triggered")
    return {"status": "SUCCESS"}
```

**Cron Schedule**: `*/5 * * * *` (every 5 minutes)

## Testing Procedures

### Test Kafka Pub/Sub

```bash
# 1. Deploy a test pod with Dapr sidecar
kubectl run test-pod --image=curlimages/curl:latest -n todo --command -- sleep 3600
kubectl annotate pod test-pod dapr.io/enabled=true dapr.io/app-id=test-app -n todo

# 2. Wait for Dapr sidecar to inject
kubectl wait --for=condition=Ready pod/test-pod -n todo --timeout=60s

# 3. Publish test event
kubectl exec -n todo test-pod -- \
  curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{"event_type":"test","task_id":999}'

# 4. Verify event in Redpanda Console or with rpk
rpk topic consume task-events --num 1
```

### Test State Store

```bash
# 1. Save state
kubectl exec -n todo test-pod -- \
  curl -X POST http://localhost:3500/v1.0/state/task-state-store \
  -H "Content-Type: application/json" \
  -d '[{"key":"test-key","value":"test-value"}]'

# 2. Retrieve state
kubectl exec -n todo test-pod -- \
  curl http://localhost:3500/v1.0/state/task-state-store/test-key

# 3. Verify in PostgreSQL
kubectl exec -n todo deployment/backend -- \
  psql $DATABASE_URL -c "SELECT * FROM dapr_state WHERE key='test-key';"
```

### Test Secret Access

```bash
# 1. Retrieve secret via Dapr
kubectl exec -n todo test-pod -- \
  curl http://localhost:3500/v1.0/secrets/kubernetes-secrets/kafka-credentials

# 2. Verify secret exists in Kubernetes
kubectl get secret kafka-credentials -n todo -o yaml
```

### Test Cron Binding

```bash
# 1. Check Dapr sidecar logs for cron triggers
kubectl logs -n todo deployment/backend -c daprd --tail=50 | grep cron

# 2. Check application logs for cron handler calls
kubectl logs -n todo deployment/backend -c backend --tail=50 | grep reminder
```

## Troubleshooting

### Component Not Loading

**Symptoms**: Component not visible in `kubectl get components -n todo`

**Solutions**:
1. Check Dapr operator logs:
   ```bash
   kubectl logs -n dapr-system -l app=dapr-operator --tail=100
   ```
2. Verify YAML syntax:
   ```bash
   kubectl apply -f pubsub-kafka.yaml --dry-run=client
   ```
3. Check namespace matches:
   ```bash
   kubectl get components --all-namespaces
   ```
4. Verify Dapr control plane is running:
   ```bash
   dapr status -k
   ```

### Event Publishing Fails

**Symptoms**: 500 error when publishing to Dapr pub/sub endpoint

**Solutions**:
1. Verify Kafka credentials are correct:
   ```bash
   kubectl get secret kafka-credentials -n todo -o yaml
   ```
2. Check Dapr sidecar logs:
   ```bash
   kubectl logs <pod-name> -c daprd -n todo --tail=50
   ```
3. Test Kafka connectivity from pod:
   ```bash
   kubectl exec -n todo <pod-name> -- nc -zv <kafka-broker> 9092
   ```
4. Verify component is loaded:
   ```bash
   kubectl describe component kafka-pubsub -n todo
   ```

### Events Not Being Consumed

**Symptoms**: Events published but microservice not receiving them

**Solutions**:
1. Verify subscription endpoint is registered:
   ```bash
   kubectl exec -n todo <pod-name> -- curl http://localhost:3500/v1.0/metadata
   ```
2. Check Dapr sidecar logs for subscription errors:
   ```bash
   kubectl logs <pod-name> -c daprd -n todo | grep subscription
   ```
3. Verify consumer group configuration in pubsub-kafka.yaml
4. Check application logs for handler errors:
   ```bash
   kubectl logs <pod-name> -c <container-name> -n todo
   ```

### Secret Access Denied

**Symptoms**: 403 error when accessing secrets via Dapr

**Solutions**:
1. Verify secret exists:
   ```bash
   kubectl get secret <secret-name> -n todo
   ```
2. Check Dapr service account RBAC permissions:
   ```bash
   kubectl get rolebinding -n todo
   ```
3. Verify secret store component is loaded:
   ```bash
   kubectl get component kubernetes-secrets -n todo
   ```
4. Check Dapr operator logs for permission errors

### State Operations Fail

**Symptoms**: 500 error when saving/retrieving state

**Solutions**:
1. Verify PostgreSQL connection string is correct:
   ```bash
   kubectl get secret neon-credentials -n todo -o jsonpath='{.data.connectionString}' | base64 -d
   ```
2. Test database connectivity:
   ```bash
   kubectl exec -n todo deployment/backend -- \
     psql $DATABASE_URL -c "SELECT 1;"
   ```
3. Verify Dapr created state tables:
   ```bash
   kubectl exec -n todo deployment/backend -- \
     psql $DATABASE_URL -c "\dt dapr*"
   ```
4. Check Dapr sidecar logs for state store errors

### Cron Binding Not Triggering

**Symptoms**: Cron handler endpoint not being called

**Solutions**:
1. Verify cron component is loaded:
   ```bash
   kubectl get component reminder-cron -n todo
   ```
2. Check Dapr sidecar logs for cron triggers:
   ```bash
   kubectl logs <pod-name> -c daprd -n todo | grep cron
   ```
3. Verify cron schedule format is correct (standard cron expression)
4. Check application logs for handler errors

## Security Best Practices

### Secret Management

- ✅ **Always use secretKeyRef** - Never hardcode credentials in component YAML
- ✅ **Rotate secrets regularly** - Update Kubernetes secrets and restart pods
- ✅ **Use namespace isolation** - Deploy components to `todo` namespace
- ✅ **Enable RBAC** - Restrict secret access to Dapr service account only
- ✅ **Use TLS/SSL** - Enable encryption for Kafka (SASL_SSL) and PostgreSQL (sslmode=require)

### Network Security

- ✅ **Use Dapr mTLS** - Enable mutual TLS for service-to-service communication
- ✅ **Restrict ingress** - Use network policies to limit external access
- ✅ **Use private endpoints** - Connect to Redpanda/Neon via private networking when possible

### Component Configuration

- ✅ **Validate YAML** - Use `kubectl --dry-run=client` before applying
- ✅ **Version control** - Track component changes in Git
- ✅ **Test in staging** - Validate components in non-production environment first
- ✅ **Monitor component health** - Set up alerts for component failures

## Performance Considerations

### Kafka Pub/Sub

- **Latency**: < 100ms (p95) for event publishing via Dapr
- **Throughput**: 1000+ events/second per service instance
- **Partitioning**: Use 3+ partitions for parallel processing
- **Consumer Groups**: One per microservice for load balancing

### State Store

- **Latency**: < 50ms (p95) for state operations via Dapr
- **Connection Pooling**: Dapr manages PostgreSQL connections
- **Concurrency**: Use ETags for optimistic concurrency control
- **Caching**: Dapr caches state locally for read performance

### Resource Limits

Recommended Dapr sidecar resource configuration:

```yaml
resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    cpu: 500m
    memory: 512Mi
```

## Component Configuration Reference

### pubsub.kafka Metadata

| Field | Required | Description | Example |
|-------|----------|-------------|---------|
| brokers | Yes | Kafka broker addresses | `broker.cloud.redpanda.com:9092` |
| authType | Yes | Authentication type | `password` |
| saslUsername | Yes | SASL username (secretKeyRef) | `kafka-credentials.username` |
| saslPassword | Yes | SASL password (secretKeyRef) | `kafka-credentials.password` |
| saslMechanism | Yes | SASL mechanism | `SCRAM-SHA-256` |
| securityProtocol | Yes | Security protocol | `SASL_SSL` |
| consumerGroup | Yes | Consumer group ID | `backend-service` |

### state.postgresql Metadata

| Field | Required | Description | Example |
|-------|----------|-------------|---------|
| connectionString | Yes | PostgreSQL connection string (secretKeyRef) | `neon-credentials.connectionString` |
| tableName | No | State table name | `dapr_state` (default) |
| metadataTableName | No | Metadata table name | `dapr_metadata` (default) |
| timeout | No | Query timeout (seconds) | `20` |

### bindings.cron Metadata

| Field | Required | Description | Example |
|-------|----------|-------------|---------|
| schedule | Yes | Cron schedule expression | `*/5 * * * *` |
| direction | Yes | Binding direction | `input` |

### secretstores.kubernetes Metadata

| Field | Required | Description | Example |
|-------|----------|-------------|---------|
| vaultName | No | Namespace for secrets | `todo` |

## Monitoring and Observability

### Dapr Metrics

Dapr exposes Prometheus metrics on port 9090:

```bash
# Port-forward Dapr metrics
kubectl port-forward -n todo <pod-name> 9090:9090

# Query metrics
curl http://localhost:9090/metrics | grep dapr
```

**Key Metrics**:
- `dapr_component_loaded` - Component load status
- `dapr_pubsub_ingress_count` - Events published
- `dapr_pubsub_egress_count` - Events consumed
- `dapr_state_operation_count` - State operations
- `dapr_binding_operation_count` - Binding operations

### Logging

Enable debug logging for troubleshooting:

```yaml
annotations:
  dapr.io/log-level: "debug"
```

View Dapr sidecar logs:

```bash
kubectl logs <pod-name> -c daprd -n todo --tail=100 -f
```

## Component Updates and Rollback

### Update Component Configuration

```bash
# Edit component YAML
vim k8s/dapr-components/pubsub-kafka.yaml

# Apply changes (no service restart needed!)
kubectl apply -f k8s/dapr-components/pubsub-kafka.yaml

# Verify update
kubectl describe component kafka-pubsub -n todo
```

### Rollback Component

```bash
# Revert to previous version in Git
git checkout HEAD~1 k8s/dapr-components/pubsub-kafka.yaml

# Apply previous version
kubectl apply -f k8s/dapr-components/pubsub-kafka.yaml
```

## Secret Rotation

### Rotate Kafka Credentials

```bash
# 1. Create new SASL user in Redpanda Console
# 2. Update Kubernetes secret
kubectl create secret generic kafka-credentials \
  --from-literal=username='new-username' \
  --from-literal=password='new-password' \
  --from-literal=brokers='broker.cloud.redpanda.com:9092' \
  -n todo \
  --dry-run=client -o yaml | kubectl apply -f -

# 3. Restart pods to pick up new secret
kubectl rollout restart deployment/backend -n todo
kubectl rollout restart deployment/notification-service -n todo
kubectl rollout restart deployment/recurring-service -n todo
```

### Rotate Database Credentials

```bash
# 1. Update password in Neon Console
# 2. Update Kubernetes secret
kubectl create secret generic neon-credentials \
  --from-literal=connectionString='postgresql://user:newpass@host/db?sslmode=require' \
  -n todo \
  --dry-run=client -o yaml | kubectl apply -f -

# 3. Restart pods
kubectl rollout restart deployment/backend -n todo
```

## Multi-Environment Support

### Minikube (Local Development)

Components work without modification on Minikube. Use port-forwarding for external services:

```bash
# Port-forward Redpanda (if running locally)
kubectl port-forward -n kafka svc/redpanda 9092:9092

# Update secret with localhost broker
kubectl create secret generic kafka-credentials \
  --from-literal=brokers='localhost:9092' \
  -n todo
```

### Cloud Kubernetes (DOKS/GKE/AKS)

Components work without modification on cloud Kubernetes. Only environment-specific values (broker URLs, connection strings) differ - stored in secrets.

## Support and Resources

- **Dapr Documentation**: https://docs.dapr.io/
- **Redpanda Documentation**: https://docs.redpanda.com/
- **Neon Documentation**: https://neon.tech/docs/
- **Kubernetes Documentation**: https://kubernetes.io/docs/

## Version History

- **1.0.0** (2026-02-07): Initial release with 4 components (pub/sub, state, cron, secrets)
