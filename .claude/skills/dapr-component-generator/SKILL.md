---
name: Dapr Component Generator
description: This skill should be used when creating or updating Dapr v1.16 YAML component definitions for pubsub.kafka, state.postgresql, bindings.cron, and secretstores.kubernetes in the Phase V Todo project.
---

# Dapr Component Generator

## Purpose

Generate valid Dapr v1.16 component YAML files for the Todo application's Kubernetes deployment. This skill provides templates and guidance for creating pubsub.kafka (Redpanda), state.postgresql (Neon), bindings.cron (scheduled tasks), and secretstores.kubernetes components with proper namespace configuration and security practices.

## When to Use This Skill

Invoke this skill when:
- Creating new Dapr component definitions for the Todo application
- Updating existing Dapr components to match v1.16 specifications
- Setting up Kafka pubsub with Redpanda integration
- Configuring PostgreSQL state stores for Neon database
- Creating cron bindings for scheduled tasks (e.g., reminder notifications)
- Setting up Kubernetes secret stores for credential management
- User explicitly requests `/dapr-component` command

## Component Generation Workflow

### Step 1: Gather Requirements

Before generating any component, collect the following information from the user:

1. **Component Name**: Descriptive name (e.g., `todo-pubsub`, `task-state-store`, `reminder-cron`)
2. **Component Type**: One of:
   - `pubsub.kafka` - For Redpanda message broker
   - `state.postgresql` - For Neon PostgreSQL state persistence
   - `bindings.cron` - For scheduled task execution
   - `secretstores.kubernetes` - For Kubernetes secret management
3. **Target System**: Specific service details:
   - For Kafka: Redpanda bootstrap servers (e.g., `redpanda-0.redpanda.svc.cluster.local:9092`)
   - For PostgreSQL: Neon database connection details
   - For Cron: Schedule expression (default: `*/5 * * * *` for 5-minute intervals)
   - For Secrets: Usually no additional config needed

### Step 2: Select and Customize Template

Use the appropriate template from the `assets/` directory based on component type:

#### pubsub.kafka Template

Load `assets/pubsub-kafka-template.yaml` and replace placeholders:
- `{{COMPONENT_NAME}}`: User-provided component name
- `{{KAFKA_BROKERS}}`: Redpanda broker addresses (comma-separated for multiple)
- `{{AUTH_TYPE}}`: Set to `password` for SASL_SSL authentication
- `{{SECRET_NAME}}`: Kubernetes secret name containing SASL credentials (e.g., `redpanda-credentials`)
- `{{CONSUMER_GROUP}}`: Consumer group ID (typically `todo-app` or feature-specific)

**Important for Redpanda Cloud**: Always use SASL_SSL authentication with secretKeyRef for credentials. Never hardcode passwords.

#### state.postgresql Template

Load `assets/state-postgresql-template.yaml` and replace placeholders:
- `{{COMPONENT_NAME}}`: User-provided component name
- `{{SECRET_NAME}}`: Kubernetes secret containing Neon connection string (e.g., `neon-db-credentials`)
- `{{TABLE_NAME}}`: State table name (typically `dapr_state_store`)
- `{{METADATA_TABLE_NAME}}`: Metadata table name (typically `dapr_state_metadata`)

**Important for Neon**: Connection string must be stored in Kubernetes secret, not inline. Use asyncpg-compatible format.

#### bindings.cron Template

Load `assets/bindings-cron-template.yaml` and replace placeholders:
- `{{COMPONENT_NAME}}`: User-provided component name
- `{{CRON_SCHEDULE}}`: Cron expression (default: `*/5 * * * *` for reminder checks every 5 minutes)

**Cron Expression Format**: Standard 5-field format (minute hour day month weekday). Examples:
- `*/5 * * * *` - Every 5 minutes
- `0 9 * * *` - Daily at 9 AM
- `0 */2 * * *` - Every 2 hours

#### secretstores.kubernetes Template

Load `assets/secretstores-kubernetes-template.yaml` and replace placeholders:
- `{{COMPONENT_NAME}}`: User-provided component name (typically `kubernetes-secret-store`)

**Note**: This component requires no additional metadata as it uses in-cluster Kubernetes API access.

### Step 3: Output Component File

Write the customized YAML to the appropriate location:
- **Path**: `k8s/dapr-components/{COMPONENT_NAME}.yaml`
- **Namespace**: Always set to `todo` in metadata
- **API Version**: Always `dapr.io/v1alpha1`
- **Kind**: Always `Component`

Create the `k8s/dapr-components/` directory if it doesn't exist.

### Step 4: Provide Deployment Instructions

After generating the component file, provide the user with:

1. **File Location**: Full path to the generated YAML file
2. **kubectl Apply Command**:
   ```bash
   kubectl apply -f k8s/dapr-components/{COMPONENT_NAME}.yaml
   ```
3. **Verification Command**:
   ```bash
   kubectl get components -n todo
   ```
4. **Prerequisites** (if applicable):
   - For pubsub.kafka: Ensure Redpanda is deployed and Kubernetes secret exists
   - For state.postgresql: Ensure Neon database is accessible and secret exists
   - For secretstores.kubernetes: Ensure proper RBAC permissions are configured

### Step 5: Reference Specification (Optional)

If the file `specs/infrastructure/dapr-components.md` exists, reference it for additional context on:
- Component naming conventions
- Secret management strategies
- Network policies and security requirements
- Integration patterns with Todo application services

If the spec file doesn't exist, proceed with the standard templates and best practices outlined in this skill.

## Best Practices

### Security
- Always use `secretKeyRef` for sensitive data (passwords, connection strings, API keys)
- Never hardcode credentials in component YAML files
- Ensure Kubernetes secrets are created before applying components
- Use namespace isolation (`namespace: todo`) for all components

### Naming Conventions
- Use descriptive, lowercase names with hyphens (e.g., `todo-pubsub`, `task-state-store`)
- Prefix with feature or service name for clarity
- Avoid generic names like `kafka` or `postgres`

### Configuration
- Set reasonable timeouts (default: 30 seconds for state stores)
- Configure appropriate consumer groups for Kafka to avoid message conflicts
- Use standard table names for PostgreSQL state stores unless there's a specific reason to customize

### Testing
- After applying components, verify with `kubectl get components -n todo`
- Check component logs: `kubectl logs -n todo -l app.kubernetes.io/name=dapr`
- Test component connectivity from application pods before full deployment

## Example Usage

**User Request**: "Create a Kafka pubsub component for Redpanda"

**Agent Response**:
1. Ask for component name (suggest: `todo-pubsub`)
2. Ask for Redpanda broker addresses
3. Confirm secret name for SASL credentials (suggest: `redpanda-credentials`)
4. Load `assets/pubsub-kafka-template.yaml`
5. Replace all placeholders with gathered information
6. Write to `k8s/dapr-components/todo-pubsub.yaml`
7. Provide kubectl apply command and verification steps

**User Request**: "Set up a cron binding for reminder notifications every 5 minutes"

**Agent Response**:
1. Suggest component name: `reminder-cron`
2. Confirm schedule: `*/5 * * * *`
3. Load `assets/bindings-cron-template.yaml`
4. Replace placeholders
5. Write to `k8s/dapr-components/reminder-cron.yaml`
6. Provide deployment instructions

## Troubleshooting

Common issues and solutions:
- **Component not found**: Ensure namespace is set to `todo` and component is applied
- **Authentication failures**: Verify Kubernetes secrets exist and contain correct keys
- **Connection timeouts**: Check network policies and service mesh configuration
- **Invalid YAML**: Validate against Dapr v1.16 component schema
