---
name: Helm Chart for Microservice
description: This skill should be used when generating or updating Helm charts for Todo microservices (backend, notification-service, recurring-service) with Dapr sidecar integration, secret management, and Kubernetes deployment configuration.
---

# Helm Chart for Microservice

## Purpose

Generate production-ready Helm charts for Todo application microservices with Dapr sidecar integration. This skill provides standardized templates and workflows for creating Kubernetes deployment configurations that include proper resource management, secret handling, service discovery, and Dapr pub/sub capabilities.

## When to Use This Skill

Invoke this skill when:
- Creating a new Helm chart for a Todo microservice (backend, notification-service, recurring-service)
- Updating existing Helm charts with Dapr annotations or configuration changes
- Packaging microservices for Kubernetes deployment
- Setting up service-to-service communication via Dapr
- Configuring environment variables, secrets, or volume mounts for microservices
- Preparing charts for Minikube or production Kubernetes clusters
- User requests Helm chart generation or Kubernetes deployment configuration

## Supported Microservices

### 1. Backend Service (`todo-backend`)
- **Purpose**: FastAPI REST API with MCP server for task management
- **Dapr App ID**: `backend`
- **App Port**: `8000`
- **Key Features**: Database access, JWT authentication, MCP tools, event publishing

### 2. Notification Service (`todo-notification`)
- **Purpose**: Consumes task events and sends notifications
- **Dapr App ID**: `notification-service`
- **App Port**: `8001`
- **Key Features**: Kafka consumer, email/push notifications, event processing

### 3. Recurring Service (`todo-recurring`)
- **Purpose**: Handles recurring task creation based on schedules
- **Dapr App ID**: `recurring-service`
- **App Port**: `8002`
- **Key Features**: Cron binding, task duplication logic, schedule management

## Helm Chart Generation Workflow

### Step 1: Gather Service Information

Before generating a Helm chart, collect the following information from the user:

1. **Service Name**: Which microservice? (backend, notification-service, recurring-service)
2. **Docker Image Repository**: Full image path (e.g., `myregistry.azurecr.io/todo-backend`)
3. **Image Tag**: Version tag (default: `latest`)
4. **App Port**: Service listening port (8000, 8001, 8002)
5. **Secret Name**: Kubernetes secret containing environment variables (e.g., `todo-backend-secrets`)
6. **Additional Config**: Volume mounts, custom environment variables, resource limits

### Step 2: Create Chart Directory Structure

Create the Helm chart directory structure in `k8s/charts/todo-{SERVICE}/`:

```
k8s/charts/todo-{SERVICE}/
├── Chart.yaml
├── values.yaml
└── templates/
    ├── deployment.yaml
    ├── service.yaml
    ├── serviceaccount.yaml
    └── _helpers.tpl
```

### Step 3: Generate Chart.yaml

Use the template from `assets/Chart.yaml.template` and replace placeholders:

**Placeholders**:
- `{{SERVICE_NAME}}`: Chart name (e.g., `todo-backend`)
- `{{SERVICE_DESCRIPTION}}`: Human-readable description (e.g., "Todo Backend API with FastAPI and MCP")

**Output Location**: `k8s/charts/todo-{SERVICE}/Chart.yaml`

**Example**:
```yaml
apiVersion: v2
name: todo-backend
description: A Helm chart for Todo Backend API with FastAPI and MCP
type: application
version: 0.1.0
appVersion: "1.0"
```

### Step 4: Generate values.yaml

Use the template from `assets/values.yaml.template` and replace placeholders:

**Placeholders**:
- `{{SERVICE_NAME}}`: Service name for comments
- `{{IMAGE_REPOSITORY}}`: Docker image repository path
- `{{DAPR_APP_ID}}`: Dapr application ID (backend, notification-service, recurring-service)
- `{{APP_PORT}}`: Application listening port
- `{{SECRET_NAME}}`: Kubernetes secret name for environment variables

**Key Sections to Configure**:

1. **Image Configuration**:
   ```yaml
   image:
     repository: myregistry.azurecr.io/todo-backend
     pullPolicy: IfNotPresent
     tag: "latest"
   ```

2. **Dapr Annotations** (Critical):
   ```yaml
   podAnnotations:
     dapr.io/enabled: "true"
     dapr.io/app-id: "backend"
     dapr.io/app-port: "8000"
     dapr.io/log-level: "info"
   ```

3. **Environment Variables from Secrets**:
   ```yaml
   envFrom:
     - secretRef:
         name: todo-backend-secrets
   ```

4. **Resource Limits**:
   ```yaml
   resources:
     limits:
       cpu: 500m
       memory: 512Mi
     requests:
       cpu: 250m
       memory: 256Mi
   ```

**Output Location**: `k8s/charts/todo-{SERVICE}/values.yaml`

### Step 5: Generate Kubernetes Templates

Copy all template files from `assets/templates/` to `k8s/charts/todo-{SERVICE}/templates/` and replace the `{{SERVICE_NAME}}` placeholder throughout:

**Templates to Generate**:

1. **deployment.yaml** - Main application deployment with Dapr sidecar
   - Source: `assets/templates/deployment.yaml.template`
   - Includes: Container spec, Dapr annotations, envFrom, volumeMounts
   - Output: `k8s/charts/todo-{SERVICE}/templates/deployment.yaml`

2. **service.yaml** - Kubernetes service for internal communication
   - Source: `assets/templates/service.yaml.template`
   - Exposes application port for service discovery
   - Output: `k8s/charts/todo-{SERVICE}/templates/service.yaml`

3. **serviceaccount.yaml** - Service account for RBAC
   - Source: `assets/templates/serviceaccount.yaml.template`
   - Required for Dapr sidecar and Kubernetes API access
   - Output: `k8s/charts/todo-{SERVICE}/templates/serviceaccount.yaml`

4. **_helpers.tpl** - Helm template helpers
   - Source: `assets/templates/_helpers.tpl.template`
   - Provides reusable template functions for labels and names
   - Output: `k8s/charts/todo-{SERVICE}/templates/_helpers.tpl`

**Important**: Replace all instances of `{{SERVICE_NAME}}` with the actual service name (e.g., `todo-backend`) in the template files.

### Step 6: Add Service-Specific Customizations

Customize the generated chart based on the specific microservice:

#### Backend Service Customizations
- **Port**: 8000
- **Secrets**: Database connection string, JWT secret, Better Auth secret
- **Volume Mounts**: None typically required
- **Additional Env**: `DATABASE_URL`, `JWT_SECRET`, `BETTER_AUTH_SECRET`

#### Notification Service Customizations
- **Port**: 8001
- **Secrets**: Email SMTP credentials, push notification API keys
- **Volume Mounts**: None typically required
- **Additional Env**: `SMTP_HOST`, `SMTP_PORT`, `NOTIFICATION_API_KEY`
- **Dapr Subscription**: Add subscription configuration for `task-events` topic

#### Recurring Service Customizations
- **Port**: 8002
- **Secrets**: Database connection string (read-only recommended)
- **Volume Mounts**: None typically required
- **Additional Env**: `DATABASE_URL`
- **Dapr Binding**: Ensure cron binding component is referenced

### Step 7: Validate and Test Chart

After generating the chart, validate it before deployment:

**Validation Commands**:
```bash
# Lint the chart for syntax errors
helm lint k8s/charts/todo-{SERVICE}

# Dry-run to see generated manifests
helm install todo-{SERVICE} k8s/charts/todo-{SERVICE} --dry-run --debug

# Template rendering test
helm template todo-{SERVICE} k8s/charts/todo-{SERVICE}
```

**Common Validation Checks**:
- [ ] Chart.yaml has valid apiVersion and type
- [ ] values.yaml has no syntax errors
- [ ] All template placeholders are replaced
- [ ] Dapr annotations are present in deployment
- [ ] Service account is created
- [ ] Secret references match actual Kubernetes secrets
- [ ] Resource limits are reasonable
- [ ] Image repository and tag are correct

## Dapr Integration Details

### Required Dapr Annotations

All microservices must include these annotations in `podAnnotations`:

```yaml
dapr.io/enabled: "true"           # Enable Dapr sidecar injection
dapr.io/app-id: "{SERVICE_ID}"    # Unique Dapr app identifier
dapr.io/app-port: "{PORT}"        # Port where app listens
dapr.io/log-level: "info"         # Dapr logging level
```

### Optional Dapr Annotations

Add these based on service requirements:

```yaml
dapr.io/config: "appconfig"                    # Custom Dapr configuration
dapr.io/app-protocol: "http"                   # Protocol (http/grpc)
dapr.io/enable-metrics: "true"                 # Enable Dapr metrics
dapr.io/metrics-port: "9090"                   # Metrics port
dapr.io/sidecar-cpu-limit: "300m"             # Dapr sidecar CPU limit
dapr.io/sidecar-memory-limit: "512Mi"         # Dapr sidecar memory limit
```

### Dapr Component Dependencies

Ensure these Dapr components exist before deploying:

1. **kafka-pubsub** - For event publishing (backend) and consumption (notification, recurring)
2. **task-state-store** - For state management (if needed)
3. **kubernetes-secret-store** - For secret access
4. **reminder-cron** - For recurring service cron binding

Use the `dapr-component-generator` skill to create missing components.

## Secret Management

### Creating Kubernetes Secrets

Before deploying the Helm chart, create the required Kubernetes secret:

```bash
kubectl create secret generic todo-backend-secrets \
  --from-literal=DATABASE_URL="postgresql+asyncpg://..." \
  --from-literal=JWT_SECRET="your-jwt-secret" \
  --from-literal=BETTER_AUTH_SECRET="your-auth-secret" \
  -n todo
```

### Secret Structure in values.yaml

Reference secrets using `envFrom`:

```yaml
envFrom:
  - secretRef:
      name: todo-backend-secrets
```

Or individual environment variables:

```yaml
env:
  - name: DATABASE_URL
    valueFrom:
      secretKeyRef:
        name: todo-backend-secrets
        key: DATABASE_URL
```

## Deployment Instructions

After generating the Helm chart, provide deployment instructions to the user:

### Install Chart
```bash
helm install todo-{SERVICE} k8s/charts/todo-{SERVICE} -n todo --create-namespace
```

### Upgrade Chart
```bash
helm upgrade todo-{SERVICE} k8s/charts/todo-{SERVICE} -n todo
```

### Uninstall Chart
```bash
helm uninstall todo-{SERVICE} -n todo
```

### Verify Deployment
```bash
# Check pod status (should see both app and daprd containers)
kubectl get pods -n todo

# Check Dapr sidecar injection
kubectl describe pod -n todo -l app.kubernetes.io/name=todo-{SERVICE}

# View logs
kubectl logs -n todo -l app.kubernetes.io/name=todo-{SERVICE} -c todo-{SERVICE}
kubectl logs -n todo -l app.kubernetes.io/name=todo-{SERVICE} -c daprd
```

## Best Practices

### Resource Management
- Set appropriate CPU and memory limits based on service load
- Backend: 500m CPU, 512Mi memory (handles API traffic)
- Notification: 250m CPU, 256Mi memory (event processing)
- Recurring: 200m CPU, 256Mi memory (periodic tasks)

### Image Management
- Use specific image tags instead of `latest` in production
- Implement image pull secrets for private registries
- Configure `imagePullPolicy: IfNotPresent` to reduce registry load

### Security
- Always use secrets for sensitive data (never hardcode in values.yaml)
- Enable pod security contexts to run as non-root user
- Use service accounts with minimal RBAC permissions
- Implement network policies to restrict pod-to-pod communication

### High Availability
- Set `replicaCount: 2` or higher for production
- Enable horizontal pod autoscaling for backend service
- Configure pod disruption budgets for critical services
- Use anti-affinity rules to spread pods across nodes

## Troubleshooting

### Chart Installation Fails
**Symptoms**: `helm install` returns error
**Common Causes**:
- Invalid YAML syntax in templates
- Missing required values
- Namespace doesn't exist
- Image pull failures

**Solution**:
```bash
# Validate chart syntax
helm lint k8s/charts/todo-{SERVICE}

# Check rendered templates
helm template todo-{SERVICE} k8s/charts/todo-{SERVICE}

# Create namespace first
kubectl create namespace todo
```

### Dapr Sidecar Not Injected
**Symptoms**: Pod has only one container instead of two
**Cause**: Dapr annotations missing or incorrect
**Solution**:
- Verify `dapr.io/enabled: "true"` in podAnnotations
- Check Dapr control plane is running: `kubectl get pods -n dapr-system`
- Ensure namespace has Dapr enabled

### Application Can't Access Secrets
**Symptoms**: Environment variables are empty or undefined
**Cause**: Secret doesn't exist or wrong name
**Solution**:
```bash
# Verify secret exists
kubectl get secret todo-backend-secrets -n todo

# Check secret is referenced correctly in values.yaml
kubectl describe pod -n todo <pod-name> | grep -A 10 "Environment"
```

### Service Not Accessible
**Symptoms**: Can't reach service from other pods
**Cause**: Service not created or wrong port configuration
**Solution**:
```bash
# Check service exists
kubectl get svc -n todo

# Verify service endpoints
kubectl get endpoints -n todo

# Test connectivity from another pod
kubectl run -it --rm debug --image=curlimages/curl --restart=Never -n todo -- curl http://todo-backend:8000/health
```

## Example: Complete Backend Chart Generation

**User Request**: "Create a Helm chart for the backend service"

**Agent Actions**:
1. Gather information:
   - Service: backend
   - Image: `myregistry.azurecr.io/todo-backend:v1.0`
   - Port: 8000
   - Secret: `todo-backend-secrets`

2. Create directory: `k8s/charts/todo-backend/`

3. Generate Chart.yaml:
   ```yaml
   apiVersion: v2
   name: todo-backend
   description: A Helm chart for Todo Backend API with FastAPI and MCP
   type: application
   version: 0.1.0
   appVersion: "1.0"
   ```

4. Generate values.yaml with:
   - Image: `myregistry.azurecr.io/todo-backend:v1.0`
   - Dapr app-id: `backend`
   - App port: `8000`
   - Secret ref: `todo-backend-secrets`

5. Copy and customize all templates from assets/

6. Provide deployment commands:
   ```bash
   helm install todo-backend k8s/charts/todo-backend -n todo
   ```

## Integration with Other Skills

This skill works in conjunction with:
- **dapr-component-generator**: Create Dapr components before deploying charts
- **docker-engineer**: Build Docker images referenced in Helm charts
- **minikube-deployer**: Deploy generated charts to local Minikube cluster

Always ensure Dapr components and Docker images exist before deploying Helm charts.
