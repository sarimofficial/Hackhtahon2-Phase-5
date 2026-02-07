# ADR-001: Event-Driven Architecture Patterns and Reliability

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Accepted
- **Date:** 2026-02-07
- **Feature:** 006-event-driven-architecture
- **Context:** Phase V Todo application requires event-driven architecture to enable asynchronous communication between microservices (backend, notification-service, recurring-task-service, audit-service). Events must be published for all task CRUD operations and consumed by multiple services for notifications, recurring task creation, and audit logging. The system must handle failures gracefully without impacting user operations.

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security? YES - defines inter-service communication pattern
     2) Alternatives: Multiple viable options considered with tradeoffs? YES - direct Kafka vs Dapr, blocking vs non-blocking, various retry strategies
     3) Scope: Cross-cutting concern (not an isolated detail)? YES - affects all microservices and event flows
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

We will implement event-driven architecture using the following integrated approach:

**Event Publishing:**
- **Method**: Dapr HTTP API (POST /v1.0/publish/{pubsub-name}/{topic})
- **Pattern**: Non-blocking fire-and-forget with error logging
- **Schema**: Standardized JSON with required fields (event_type, task_id, user_id, task_data, timestamp, correlation_id, version)
- **Validation**: Pydantic models validate events before publishing
- **Timeout**: 5 seconds for publishing operations
- **Tracing**: UUID v4 correlation IDs for distributed tracing

**Event Reliability:**
- **Idempotency**: Correlation ID + Task ID as idempotency key, in-memory cache (Redis for production)
- **Delivery**: At-least-once delivery semantics
- **Retry**: 3 attempts with exponential backoff (1s, 2s, 4s)
- **Dead Letter Queue**: Separate Kafka topic (task-events-dlq) for failed events after retries
- **Consumer Groups**: Each microservice uses its own consumer group

**Event Consumption:**
- **Subscription**: Dapr subscription endpoint (/dapr/subscribe)
- **Handler**: Idempotent event handlers with duplicate detection
- **Acknowledgment**: Return 200 OK on success, error triggers Dapr retry

## Consequences

### Positive

- **Decoupling**: Services communicate via events, not direct API calls - enables independent scaling and deployment
- **Abstraction**: Dapr abstracts Kafka complexity - can swap to RabbitMQ/Azure Service Bus without code changes
- **Reliability**: Built-in retry, circuit breaking, and DLQ handling via Dapr
- **Non-blocking**: User operations complete quickly regardless of event delivery status
- **Observability**: Correlation IDs enable distributed tracing across all services
- **Idempotency**: Duplicate events handled gracefully, no side effects from retries
- **Flexibility**: Event schema versioning supports future evolution
- **Debugging**: Standardized JSON events are human-readable in Kafka topics
- **Fault Tolerance**: Failed events preserved in DLQ for manual review, no data loss

### Negative

- **Eventual Consistency**: Events delivered asynchronously, consumers may lag behind producers
- **Complexity**: Distributed tracing and debugging more complex than synchronous calls
- **Dapr Dependency**: Requires Dapr runtime and sidecar for all services
- **Monitoring Overhead**: Need to monitor event lag, DLQ depth, publishing success rates
- **Memory Usage**: In-memory idempotency cache requires memory (mitigated by TTL and Redis for production)
- **Latency**: Event publishing adds 50-100ms latency (acceptable for non-blocking pattern)
- **Operational Burden**: DLQ requires manual intervention for failed events
- **Testing Complexity**: Integration tests require Kafka/Dapr infrastructure

## Alternatives Considered

**Alternative 1: Direct Kafka Client (kafka-python or confluent-kafka)**
- **Pros**: Direct control, lower latency, no Dapr dependency
- **Cons**: Tight coupling to Kafka, manual retry/circuit breaking, harder to swap message brokers
- **Why Rejected**: Violates Phase V requirement for Dapr-based architecture, increases operational complexity

**Alternative 2: Blocking Event Publishing (wait for acknowledgment)**
- **Pros**: Guaranteed delivery before user operation completes, simpler consistency model
- **Cons**: Increases user-facing latency (100-500ms), user operations fail if Kafka unavailable
- **Why Rejected**: Unacceptable user experience impact, violates non-functional requirement for low latency

**Alternative 3: Transactional Outbox Pattern (database table + polling)**
- **Pros**: Guaranteed delivery, no event loss, works without Kafka
- **Cons**: Requires polling service, database overhead, increased complexity, higher latency
- **Why Rejected**: Over-engineered for current scale, Dapr retry + DLQ sufficient for reliability

**Alternative 4: Synchronous REST API Calls Between Services**
- **Pros**: Simple, immediate consistency, familiar pattern
- **Cons**: Tight coupling, cascading failures, no event history, harder to scale
- **Why Rejected**: Doesn't support event-driven architecture requirement, poor scalability

**Alternative 5: Exactly-Once Delivery Semantics**
- **Pros**: No duplicate processing, simpler consumer logic
- **Cons**: Significant performance overhead, complex implementation, Kafka transactions required
- **Why Rejected**: At-least-once + idempotency is simpler and sufficient for our use case

**Alternative 6: Event Schema Registry (Confluent Schema Registry, Avro)**
- **Pros**: Enforced schema evolution, binary format efficiency, backward compatibility
- **Cons**: Additional infrastructure, learning curve, operational overhead
- **Why Rejected**: JSON schema versioning sufficient for MVP, can add later if needed

## References

- Feature Spec: [specs/006-event-driven-architecture/spec.md](../../specs/006-event-driven-architecture/spec.md)
- Implementation Plan: [specs/006-event-driven-architecture/plan.md](../../specs/006-event-driven-architecture/plan.md)
- Related ADRs: None (first ADR for Phase V)
- Dapr Pub/Sub Documentation: https://docs.dapr.io/developing-applications/building-blocks/pubsub/
- Event-Driven Architecture Patterns: https://martinfowler.com/articles/201701-event-driven.html
