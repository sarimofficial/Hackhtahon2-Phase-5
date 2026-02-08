# Dapr Components - Quick Start Guide

**Last Updated**: 2026-02-07
**Estimated Time**: 30 minutes

## Overview

This guide walks you through deploying Dapr components for the Phase V Todo application from scratch.

## Prerequisites Checklist

Before starting, ensure you have:

- [ ] Kubernetes cluster running (Minikube or cloud)
- [ ] kubectl CLI installed and configured
- [ ] Dapr CLI installed (v1.16.8+)
- [ ] Access to Redpanda Cloud (or Kafka cluster)
- [ ] Access to Neon PostgreSQL database
- [ ] Cluster admin permissions

## Step 1: Install Dapr Control Plane (5 minutes)

### Install Dapr CLI

**macOS/Linux**:
```bash
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash
```

**Windows (PowerShell)**:
```powershell
powershell -Command "iwr -useb https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 | iex"
```

### Initialize Dapr on Kubernetes

```bash
# Initialize Dapr control plane
dapr init -k

# Wait for Dapr to be ready (takes ~2 minutes)
kubectl wait --for=condition=ready pod -l app=dapr-operator -n dapr-system --timeout=300s
kubectl wait --for=condition=ready pod -l app=dapr-sidecar-injector -n dapr-system --timeout=300s
kubectl wait --for=condition=ready pod -l app=dapr-sentry -n dapr-system --timeout=300s

# Verify Dapr installation
dapr status -k
```

**Expected output**:
```
NAME                   NAMESPACE    HEALTHY  STATUS   REPLICAS  VERSION  AGE  CREATED
dapr-operator          dapr-system  True     Running  1         1.16.8   30s  2026-02-07 10:00.00
dapr-sidecar-injector  dapr-system  True     Running  1         1.16.8   30s  2026-02-07 10:00.00
dapr-sentry            dapr-system  True     Running  1         1.16.8   30s  2026-02-07 10:00.00
dapr-placement         dapr-system  True     Running  1         1.16.8   30s  2026-02-07 10:00.00
```

## Step 2: Create Namespace (1 minute)

```bash
# Create todo namespace
kubectl create namespace todo

# Verify namespace
kubectl get namespace todo
```

## Step 3: Set Up Redpanda Cloud (10 minutes)

### Create Redpanda Cluster

1. Sign up at [Redpanda Cloud](https://cloud.redpanda.com/)
2. Create a new Serverless cluster (free tier available)
3. Note your cluster URL (e.g., `abc123.cloud.redpanda.com:9092`)

### Create Topics

```bash
# Install rpk CLI (Redpanda CLI)
# macOS
brew install redpanda-data/tap/redpanda

# Linux
curl -LO https://github.com/redpanda-data/redpanda/releases/latest/download/rpk-linux-amd64.zip
unzip rpk-linux-amd64.zip -d ~/.local/bin/

# Configure rpk with your cluster
rpk cloud login

# Create required topics
rpk topic create task-events --partitions 3 --replicas 3
rpk topic create task-reminders --partitions 3 --replicas 3
rpk topic create task-updates --partitions 3 --replicas 3

# Verify topics
rpk topic list
```

### Create SASL Credentials

1. Navigate to **Security → SASL** in Redpanda Console
2. Click **Create User**
3. Set username (e.g., `todo-app`)
4. Generate password
5. Grant **read/write** permissions on all topics
6. Save credentials securely

## Step 4: Set Up Neon PostgreSQL (5 minutes)

### Create Neon Database

1. Sign up at [Neon](https://neon.tech/)
2. Create a new project
3. Create a database (e.g., `todo_db`)
4. Copy the connection string from **Connection Details**

**Connection string format**:
```
postgresql://user:password@ep-cool-darkness-123456.us-east-2.aws.neon.tech/todo_db?sslmode=require
```

**IMPORTANT**: Always use `sslmode=require` for secure connections.

### Test Connection

```bash
# Test connection with psql
kubectl run psql-test --image=postgres:15 -n todo --rm -it -- \
  psql "postgresql://user:pass@host.neon.tech/db?sslmode=require" -c "SELECT version();"
```

## Step 5: Create Kubernetes Secrets (3 minutes)

### Create Kafka Credentials Secret

```bash
kubectl create secret generic kafka-credentials \
  --from-literal=brokers='<YOUR_CLUSTER>.cloud.redpanda.com:9092' \
  --from-literal=username='<YOUR_USERNAME>' \
  --from-literal=password='<YOUR_PASSWORD>' \
  -n todo
```

**Example**:
```bash
kubectl create secret generic kafka-credentials \
  --from-literal=brokers='abc123.cloud.redpanda.com:9092' \
  --from-literal=username='todo-app' \
  --from-literal=password='super-secret-password' \
  -n todo
```

### Create Neon Credentials Secret

```bash
kubectl create secret generic neon-credentials \
  --from-literal=connectionString='<YOUR_NEON_CONNECTION_STRING>' \
  -n todo
```

**Example**:
```bash
kubectl create secret generic neon-credentials \
  --from-literal=connectionString='postgresql://user:pass@ep-cool-darkness-123456.us-east-2.aws.neon.tech/todo_db?sslmode=require' \
  -n todo
```

### Verify Secrets

```bash
# List secrets
kubectl get secrets -n todo

# Verify kafka-credentials
kubectl get secret kafka-credentials -n todo -o jsonpath='{.data.brokers}' | base64 -d
echo

# Verify neon-credentials (first 50 chars only for security)
kubectl get secret neon-credentials -n todo -o jsonpath='{.data.connectionString}' | base64 -d | cut -c1-50
echo
```

## Step 6: Deploy Dapr Components (2 minutes)

### Deploy All Components

```bash
# Navigate to repository root
cd /path/to/phaselll

# Apply all Dapr components
kubectl apply -f k8s/dapr-components/

# Expected output:
# component.dapr.io/kafka-pubsub created
# component.dapr.io/task-state-store created
# component.dapr.io/reminder-cron created
# component.dapr.io/kubernetes-secrets created
```

### Verify Components

```bash
# List all components
kubectl get components -n todo

# Expected output:
# NAME                  AGE
# kafka-pubsub          10s
# kubernetes-secrets    10s
# reminder-cron         10s
# task-state-store      10s

# Check component details
kubectl describe component kafka-pubsub -n todo
kubectl describe component task-state-store -n todo
kubectl describe component reminder-cron -n todo
kubectl describe component kubernetes-secrets -n todo
```

### Check Dapr Operator Logs

```bash
# Check for any component loading errors
kubectl logs -n dapr-system -l app=dapr-operator --tail=50

# Should see logs like:
# component loaded: kafka-pubsub
# component loaded: task-state-store
# component loaded: reminder-cron
# component loaded: kubernetes-secrets
```

## Step 7: Test Components (5 minutes)

### Create Test Pod with Dapr Sidecar

```bash
# Create test pod
kubectl run test-pod --image=curlimages/curl:latest -n todo --command -- sleep 3600

# Add Dapr annotations
kubectl annotate pod test-pod dapr.io/enabled=true dapr.io/app-id=test-app dapr.io/app-port=8080 -n todo

# Wait for Dapr sidecar injection
kubectl wait --for=condition=Ready pod/test-pod -n todo --timeout=60s

# Verify 2 containers running (app + daprd)
kubectl get pod test-pod -n todo
```

### Test 1: Kafka Pub/Sub

```bash
# Publish test event
kubectl exec -n todo test-pod -- \
  curl -X POST http://localhost:3500/v1.0/publish/kafka-pubsub/task-events \
  -H "Content-Type: application/json" \
  -d '{"event_type":"test","task_id":999,"timestamp":"2026-02-07T10:00:00Z"}'

# Expected: 204 No Content (success)

# Verify event in Redpanda Console or with rpk
rpk topic consume task-events --num 1
```

### Test 2: State Store

```bash
# Save state
kubectl exec -n todo test-pod -- \
  curl -X POST http://localhost:3500/v1.0/state/task-state-store \
  -H "Content-Type: application/json" \
  -d '[{"key":"test-key","value":"test-value-123"}]'

# Expected: 204 No Content (success)

# Retrieve state
kubectl exec -n todo test-pod -- \
  curl http://localhost:3500/v1.0/state/task-state-store/test-key

# Expected: "test-value-123"

# Verify in PostgreSQL
kubectl run psql-verify --image=postgres:15 -n todo --rm -it -- \
  psql "$NEON_CONNECTION_STRING" -c "SELECT * FROM dapr_state WHERE key='test-key';"
```

### Test 3: Secret Access

```bash
# Retrieve Kafka credentials
kubectl exec -n todo test-pod -- \
  curl http://localhost:3500/v1.0/secrets/kubernetes-secrets/kafka-credentials

# Expected: JSON with brokers, username, password

# Retrieve Neon credentials
kubectl exec -n todo test-pod -- \
  curl http://localhost:3500/v1.0/secrets/kubernetes-secrets/neon-credentials

# Expected: JSON with connectionString
```

### Test 4: Cron Binding

Cron binding requires an application with a handler endpoint. We'll test this after deploying the backend service.

### Cleanup Test Pod

```bash
kubectl delete pod test-pod -n todo
```

## Step 8: Verify End-to-End (2 minutes)

### Check Component Health

```bash
# Get all components
kubectl get components -n todo -o wide

# Check Dapr system health
kubectl get pods -n dapr-system

# Check for any errors
kubectl get events -n todo --sort-by='.lastTimestamp' | tail -20
```

### Verify Metrics

```bash
# Port-forward Dapr metrics (from any pod with Dapr sidecar)
kubectl port-forward -n todo test-pod 9090:9090 &

# Query Dapr metrics
curl http://localhost:9090/metrics | grep dapr_component

# Stop port-forward
kill %1
```

## Troubleshooting

### Component Not Loading

**Symptoms**: Component not visible in `kubectl get components -n todo`

**Solutions**:
```bash
# Check Dapr operator logs
kubectl logs -n dapr-system -l app=dapr-operator --tail=100

# Validate YAML syntax
kubectl apply -f k8s/dapr-components/pubsub-kafka.yaml --dry-run=client

# Check component status
kubectl describe component kafka-pubsub -n todo
```

### Secret Not Found

**Symptoms**: Component fails to load with "secret not found" error

**Solutions**:
```bash
# Verify secret exists
kubectl get secret kafka-credentials -n todo

# Check secret keys
kubectl get secret kafka-credentials -n todo -o yaml

# Recreate secret if needed
kubectl delete secret kafka-credentials -n todo
kubectl create secret generic kafka-credentials \
  --from-literal=brokers='...' \
  --from-literal=username='...' \
  --from-literal=password='...' \
  -n todo
```

### Kafka Connection Failed

**Symptoms**: Event publishing returns 500 error

**Solutions**:
```bash
# Test Kafka connectivity from pod
kubectl run kafka-test --image=busybox -n todo --rm -it -- \
  nc -zv <kafka-broker> 9092

# Check Dapr sidecar logs
kubectl logs <pod-name> -c daprd -n todo --tail=50

# Verify credentials
kubectl get secret kafka-credentials -n todo -o jsonpath='{.data.username}' | base64 -d
```

### PostgreSQL Connection Failed

**Symptoms**: State operations return 500 error

**Solutions**:
```bash
# Test PostgreSQL connectivity
kubectl run psql-test --image=postgres:15 -n todo --rm -it -- \
  psql "$NEON_CONNECTION_STRING" -c "SELECT 1;"

# Check connection string format
kubectl get secret neon-credentials -n todo -o jsonpath='{.data.connectionString}' | base64 -d

# Verify sslmode=require is present
```

## Next Steps

After successfully deploying Dapr components:

1. **Deploy Backend Service**: Deploy FastAPI backend with Dapr sidecar
2. **Deploy Notification Service**: Deploy notification microservice
3. **Deploy Recurring Task Service**: Deploy recurring task microservice
4. **Test Event Flow**: Publish events and verify consumption
5. **Set Up Monitoring**: Configure Prometheus and Grafana dashboards

## Security Checklist

Before going to production:

- [ ] Rotate default credentials
- [ ] Enable Dapr mTLS for service-to-service communication
- [ ] Set up RBAC for secret access
- [ ] Enable network policies to restrict traffic
- [ ] Configure secret rotation schedule
- [ ] Set up audit logging for secret access
- [ ] Use external secrets operator for production secrets

## Performance Tuning

For production workloads:

- [ ] Increase Kafka partitions for higher throughput
- [ ] Configure PostgreSQL connection pooling
- [ ] Set appropriate resource limits for Dapr sidecars
- [ ] Enable Dapr metrics and tracing
- [ ] Configure consumer group settings per microservice

## Support

For issues or questions:
- Check [k8s/dapr-components/README.md](./README.md) for detailed documentation
- Review Dapr documentation: https://docs.dapr.io/
- Check Redpanda documentation: https://docs.redpanda.com/
- Check Neon documentation: https://neon.tech/docs/

## Success Criteria

You've successfully completed this quickstart when:

- ✅ All 4 Dapr components are loaded (`kubectl get components -n todo`)
- ✅ Test event publishes successfully to Kafka
- ✅ Test state saves and retrieves successfully from PostgreSQL
- ✅ Secrets are accessible via Dapr API
- ✅ No errors in Dapr operator logs
- ✅ All tests pass

**Congratulations!** Your Dapr components are ready for Phase V microservices.
