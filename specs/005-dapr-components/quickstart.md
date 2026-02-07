# Dapr Components Quick Start Guide

**Feature**: Dapr Components for Phase V Event-Driven Architecture
**Last Updated**: 2026-02-06

## Prerequisites

- Kubernetes cluster running (Minikube or cloud)
- Dapr control plane installed: `dapr init -k`
- kubectl configured and connected to cluster
- Redpanda Cloud account (or self-hosted Kafka)
- Neon PostgreSQL connection string

## Quick Setup (5 Minutes)

### Step 1: Create Namespace

```bash
kubectl create namespace todo
```

### Step 2: Create Kubernetes Secrets

**Kafka Credentials**:
```bash
kubectl create secret generic kafka-credentials \
  --from-literal=username='<your-redpanda-username>' \
  --from-literal=password='<your-redpanda-password>' \
  --from-literal=brokers='<your-redpanda-bootstrap-servers>' \
  -n todo
```

**Neon Credentials**:
```bash
kubectl create secret generic neon-credentials \
  --from-literal=connectionString='postgresql://user:password@host:5432/database?sslmode=require' \
  -n todo
```

### Step 3: Deploy Dapr Components

```bash
kubectl apply -f k8s/dapr-components/
```

### Step 4: Verify Components

```bash
# Check components are loaded
kubectl get components -n todo

# Expected output:
# NAME                  AGE
# kafka-pubsub          10s
# task-state-store      10s
# reminder-cron         10s
# kubernetes-secrets    10s
```

## Testing Components

### Test Pub/Sub (Kafka)

**Publish Event**:
```bash
# Port-forward to a pod with Dapr sidecar
kubectl port-forward <pod-name> 3500:3500 -n todo

# Publish test event
curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{
    "event_type": "created",
    "task_id": 123,
    "user_id": "test-user",
    "timestamp": "2026-02-06T10:00:00Z"
  }'
```

**Subscribe to Events**:
```bash
# Check Kafka topic for published event
# (Use Redpanda Console or kafka-console-consumer)
```

### Test State Store (PostgreSQL)

**Save State**:
```bash
curl -X POST http://localhost:3500/v1.0/state/task-state-store \
  -H "Content-Type: application/json" \
  -d '[
    {
      "key": "test-key",
      "value": "test-value"
    }
  ]'
```

**Get State**:
```bash
curl http://localhost:3500/v1.0/state/task-state-store/test-key
```

**Expected Response**:
```json
"test-value"
```

### Test Cron Binding

**Check Cron Triggers**:
```bash
# View application logs to see cron triggers
kubectl logs <pod-name> -c <app-container> -n todo

# Expected: POST requests to cron endpoint every 5 minutes
```

### Test Secret Store

**Get Secret**:
```bash
curl http://localhost:3500/v1.0/secrets/kubernetes-secrets/kafka-credentials/username
```

**Expected Response**:
```json
{
  "username": "<your-redpanda-username>"
}
```

## Troubleshooting

### Component Not Loading

**Check component status**:
```bash
kubectl describe component <component-name> -n todo
```

**Common issues**:
- Secret not found: Verify secret exists in same namespace
- Invalid YAML: Validate YAML syntax
- Dapr not installed: Run `dapr init -k`

### Pub/Sub Not Working

**Check Kafka connectivity**:
```bash
# Test from pod
kubectl run -it --rm debug --image=busybox --restart=Never -n todo -- sh
# Inside pod:
nc -zv <kafka-broker> 9092
```

**Check Dapr logs**:
```bash
kubectl logs <pod-name> -c daprd -n todo
```

### State Store Not Working

**Check PostgreSQL connectivity**:
```bash
# Test connection string
psql "<connection-string>"
```

**Check Dapr state table**:
```sql
SELECT * FROM dapr_state;
```

### Cron Not Triggering

**Check cron schedule**:
```bash
# Verify schedule is valid cron expression
# */5 * * * * = every 5 minutes
```

**Check application subscription**:
```bash
# Application must define /dapr/subscribe endpoint
curl http://localhost:<app-port>/dapr/subscribe
```

## Component Configuration Reference

### Pub/Sub Component

**File**: `k8s/dapr-components/pubsub-kafka.yaml`

**Required Metadata**:
- `brokers`: Kafka bootstrap servers
- `authType`: Authentication type (password, certificate)
- `saslUsername`: SASL username (via secretKeyRef)
- `saslPassword`: SASL password (via secretKeyRef)
- `saslMechanism`: SASL mechanism (SCRAM-SHA-256, PLAIN)
- `securityProtocol`: Security protocol (SASL_SSL, PLAINTEXT)

**Optional Metadata**:
- `consumerGroup`: Consumer group ID (default: app-id)
- `clientID`: Client ID for Kafka
- `maxMessageBytes`: Max message size (default: 1MB)

### State Store Component

**File**: `k8s/dapr-components/state-postgresql.yaml`

**Required Metadata**:
- `connectionString`: PostgreSQL connection string (via secretKeyRef)

**Optional Metadata**:
- `tableName`: State table name (default: dapr_state)
- `metadataTableName`: Metadata table name (default: dapr_metadata)
- `timeout`: Query timeout in seconds (default: 20)

### Cron Binding Component

**File**: `k8s/dapr-components/cron-reminder.yaml`

**Required Metadata**:
- `schedule`: Cron expression (e.g., */5 * * * *)
- `direction`: Binding direction (input for triggers)

**Optional Metadata**:
- `timeZone`: Timezone for schedule (default: UTC)

### Secret Store Component

**File**: `k8s/dapr-components/secret-store.yaml`

**Required Metadata**:
- `vaultName`: Namespace for secrets (default: default)

**Optional Metadata**:
- None (uses Kubernetes RBAC for access control)

## Best Practices

### Security
- ✅ Use secretKeyRef for all credentials
- ✅ Rotate secrets regularly (monthly recommended)
- ✅ Use separate secrets per component
- ✅ Enable RBAC for secret access
- ❌ Never commit secrets to version control

### Performance
- ✅ Use connection pooling for state store
- ✅ Configure appropriate Kafka consumer groups
- ✅ Set reasonable timeout values
- ✅ Monitor component health and latency

### Reliability
- ✅ Test components independently before integration
- ✅ Implement retry logic in applications
- ✅ Monitor dead letter queues
- ✅ Set up alerting for component failures

### Maintenance
- ✅ Document component configurations
- ✅ Version control component YAML files
- ✅ Test component updates in staging first
- ✅ Keep Dapr runtime up to date

## Next Steps

1. **Integrate with Application**: Update MCP tools to publish events via Dapr
2. **Create Microservices**: Build notification and recurring task services
3. **Monitor Components**: Set up logging and metrics collection
4. **Production Deployment**: Deploy to cloud Kubernetes (DOKS/GKE/AKS)

## Resources

- [Dapr Documentation](https://docs.dapr.io/)
- [Dapr Pub/Sub Component](https://docs.dapr.io/reference/components-reference/supported-pubsub/)
- [Dapr State Store Component](https://docs.dapr.io/reference/components-reference/supported-state-stores/)
- [Dapr Bindings Component](https://docs.dapr.io/reference/components-reference/supported-bindings/)
- [Redpanda Cloud Documentation](https://docs.redpanda.com/cloud/)
- [Neon PostgreSQL Documentation](https://neon.tech/docs/)
