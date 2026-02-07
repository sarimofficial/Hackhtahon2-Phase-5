---
id: 1
title: Create recurring task service specification
stage: spec
date: 2026-02-06
surface: agent
model: claude-sonnet-4-5-20250929
feature: recurring-task-service
branch: 010-recurring-task-service
user: Sarim
command: /sp.specify
labels: ["spec", "recurring-tasks", "microservice", "event-driven", "rrule", "dapr", "phase-v"]
links:
  spec: specs/010-recurring-task-service/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/010-recurring-task-service/spec.md
  - specs/010-recurring-task-service/checklists/requirements.md
tests:
  - None (specification phase, no tests)
---

## Prompt

User executed `/sp.specify` command with comprehensive recurring task service description for Phase V Todo application, including:
- Event-driven microservice consuming "completed" events from task-events topic
- Automatic next instance creation based on RFC 5545 rrule patterns
- COUNT limit enforcement (stop after N instances)
- UNTIL limit enforcement (stop after date)
- Invalid rrule pattern handling
- Idempotent event handlers with deduplication
- Retry logic with exponential backoff (3 attempts)
- Dead letter queue for failed events
- Dapr pub/sub integration
- Kubernetes deployment with Dapr sidecar

## Response snapshot

Created comprehensive Recurring Task Service specification with 5 user stories organized by priority:

**User Stories**:
1. **US1 (P1)**: Automatic Next Instance Creation on Completion - Core recurring task functionality
2. **US2 (P1)**: Respect COUNT Limit for Recurring Tasks - Finite recurrence patterns
3. **US3 (P1)**: Respect UNTIL Date for Recurring Tasks - Time-bounded recurrence patterns
4. **US4 (P1)**: Handle Invalid rrule Patterns Gracefully - Service reliability and error handling
5. **US5 (P2)**: Monitor Recurring Task Creation Status - Logging and monitoring for reliability

**Key Features**:
- 20 functional requirements covering event consumption, rrule parsing, task creation, and limits
- 10 measurable success criteria (< 5s creation, 99% success rate, 100 events/second)
- 7 edge cases for failure and edge scenarios
- Dapr subscription configuration for task-events topic
- Event handler flow with idempotency checking and rrule parsing
- Next occurrence calculation using RFC 5545 compliant library
- COUNT and UNTIL limit enforcement logic
- Retry strategy with exponential backoff (1s, 2s, 4s)
- Task creation with same properties as original (title, description, rrule, priority, tags)

**Event Consumption**:
- Subscribe to task-events topic for "completed" events only
- Process events within 5 seconds (p95)
- Idempotent handlers with correlation_id + task_id deduplication
- Acknowledge events only after successful processing or DLQ delivery

**rrule Processing**:
- Parse rrule patterns using RFC 5545 compliant library (python-dateutil)
- Calculate next occurrence based on rrule pattern
- Handle invalid rrule patterns gracefully (log error, no crash)
- Skip processing for non-recurring tasks (no rrule)

**Task Creation**:
- Create new task with same title, description, rrule, priority, tags
- Set due_at to calculated next occurrence
- Increment recurrence_count
- Set parent_task_id to original task_id
- Call add_task MCP tool via API

**Limit Enforcement**:
- COUNT limit: Stop creating instances when recurrence_count >= COUNT
- UNTIL limit: Stop creating instances when next occurrence > UNTIL
- COUNT takes precedence when both are specified
- Log series completion when limits are reached

**Deployment**:
- Kubernetes pod with Dapr sidecar
- Dapr annotations: enabled, app-id, app-port, log-level
- Resource requests: 100m CPU, 128Mi memory
- Resource limits: 500m CPU, 256Mi memory
- HPA: min 2, max 5 replicas
- Health checks: liveness, readiness, startup

**Validation Results**: All checklist items PASS
- Content quality: PASS (system-focused, appropriate for microservice specification)
- Requirement completeness: PASS (20 testable requirements, measurable criteria)
- Feature readiness: PASS (ready for /sp.plan)

## Outcome

- ✅ Impact: Core microservice specification for Phase V recurring task automation - enables automatic task instance creation based on rrule patterns
- 🧪 Tests: No tests (specification phase)
- 📁 Files: Created specs/010-recurring-task-service/spec.md and checklists/requirements.md
- 🔁 Next prompts: Run /sp.plan to create implementation plan for Dapr subscription endpoint, idempotent event handler, rrule parsing logic, next occurrence calculation, COUNT/UNTIL limit enforcement, and Kubernetes deployment
- 🧠 Reflection: Specification is comprehensive and ready for planning. All 5 user stories are independently testable. Critical for Phase V as it provides automatic recurring task functionality. Dependencies on event-driven architecture, Dapr pub/sub, and advanced features clearly documented. Service architecture and deployment configuration provided for clarity without being implementation details.

## Evaluation notes (flywheel)

- Failure modes observed: None - specification created successfully with all validation passing
- Graders run and results (PASS/FAIL): Content quality PASS, Requirement completeness PASS, Feature readiness PASS
- Prompt variant (if applicable): Standard /sp.specify execution with detailed recurring task service requirements
- Next experiment (smallest change to try): Proceed with /sp.plan to generate implementation tasks for Dapr subscription setup, idempotent event handler implementation, rrule parsing with python-dateutil, next occurrence calculation logic, COUNT/UNTIL limit enforcement, task creation via add_task API, and Kubernetes deployment with Dapr sidecar
