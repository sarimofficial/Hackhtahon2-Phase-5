---
id: 2
title: Generate Recurring Task Service Tasks
stage: tasks
date: 2026-02-06
surface: agent
model: claude-sonnet-4-5
feature: recurring-task-service
branch: 010-recurring-task-service
user: user
command: /sp.tasks
labels: ["tasks", "recurring", "microservice", "event-driven", "rrule", "dapr", "python-dateutil"]
links:
  spec: specs/010-recurring-task-service/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/010-recurring-task-service/tasks.md
tests:
  - None (tests are optional per specification)
---

## Prompt

User executed `/sp.tasks` command to generate detailed task list for the recurring-task-service feature (010-recurring-task-service).

Context:
- Current branch: 010-recurring-task-service
- Available documents: spec.md, plan.md, quickstart.md
- Feature: Event-driven microservice for automatic recurring task instance creation
- User stories: 5 stories (4 P1, 1 P2) covering automatic creation, COUNT limit, UNTIL limit, invalid rrule handling, and monitoring

## Response snapshot

Generated comprehensive tasks.md with 191 tasks organized by user story:

**Phase Structure:**
- Phase 1: Setup (14 tasks) - Service directory structure and dependencies
- Phase 2: Foundational (17 tasks) - FastAPI app, data models, idempotency
- Phase 3: US1 - Automatic Next Instance Creation (59 tasks) - rrule parser, task creator, event handler
- Phase 4: US2 - COUNT Limit (17 tasks) - should_create_next function with COUNT enforcement
- Phase 5: US3 - UNTIL Limit (16 tasks) - UNTIL date enforcement in should_create_next
- Phase 6: US4 - Invalid rrule Handling (17 tasks) - Graceful error handling for parse failures
- Phase 7: US5 - Monitoring (22 tasks) - Structured logging, metrics endpoint, alerting
- Phase 8: Deployment & Polish (29 tasks) - Docker, Kubernetes, documentation

**Key Implementation Details:**
- Technology stack: Python FastAPI, Dapr pub/sub, python-dateutil (RFC 5545), httpx, Redis
- Event consumption: Subscribe to task-events topic for "completed" events via /dapr/subscribe
- rrule parsing: dateutil.rrule.rrulestr() for RFC 5545 compliant parsing
- Next occurrence: rrule.after(completed_at) calculates from completion time (not original due_at)
- Task creation: Call backend API POST /api/tasks (reuses validation and business logic)
- COUNT limit: Check recurrence_count >= rrule._count before creating next instance
- UNTIL limit: Check next_occurrence > rrule._until before creating next instance
- COUNT precedence: COUNT takes precedence over UNTIL when both specified
- Invalid rrule: Catch ValueError, log error, acknowledge event (no retry, no crash)
- Idempotency: Redis with 24-hour TTL, in-memory fallback for development

**Dependencies:**
- US2, US3, US4, US5 all depend on US1 (recurring task infrastructure)
- Phase 2 (Foundational) blocks all user stories
- Parser and creator must be complete before handler

**Parallel Opportunities:**
- 18 tasks marked [P] can run in parallel within their phase
- Parser and creator implementation can parallelize
- Documentation tasks can parallelize

## Outcome

- ✅ Impact: Created actionable task list with 191 tasks enabling independent implementation and testing of each user story
- 🧪 Tests: Tests marked as optional per specification (not TDD approach)
- 📁 Files: Created specs/010-recurring-task-service/tasks.md
- 🔁 Next prompts: Ready for implementation via `/sp.implement` or manual task execution
- 🧠 Reflection: Task organization by user story enables MVP-first approach (US1-4) with clear checkpoints. rrule parsing complexity is highest in US1. COUNT/UNTIL limits build incrementally on should_create_next function.

## Evaluation notes (flywheel)

- Failure modes observed: None - task generation completed successfully
- Graders run and results (PASS/FAIL): Format validation PASS (all tasks follow checklist format with IDs, labels, file paths)
- Prompt variant (if applicable): Standard /sp.tasks workflow
- Next experiment (smallest change to try): Consider adding rrule pattern validation tasks for frontend to prevent invalid patterns from reaching service
