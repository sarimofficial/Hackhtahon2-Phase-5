---
id: 2
title: Create advanced features implementation plan
stage: plan
date: 2026-02-06
surface: agent
model: claude-sonnet-4-5-20250929
feature: advanced-features
branch: 008-advanced-features
user: Sarim
command: /sp.plan
labels: ["plan", "recurring-tasks", "rrule", "priorities", "tags", "search", "phase-v"]
links:
  spec: specs/008-advanced-features/spec.md
  plan: specs/008-advanced-features/plan.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/008-advanced-features/plan.md
  - specs/008-advanced-features/quickstart.md
tests:
  - None (planning phase, no tests)
---

## Prompt

User executed `/sp.plan` command for 008-advanced-features specification to create implementation plan for recurring tasks, priorities, tags, and full-text search.

## Response snapshot

Created comprehensive implementation plan for Advanced Task Features with complete technical context, research, and design:

**Technical Context**:
- Building advanced task management features: recurring tasks (RFC 5545 rrule), priorities (4 levels), tags (multi-tag), search (full-text), due date filters
- Python FastAPI backend with SQLModel ORM
- Neon Serverless PostgreSQL with tsvector for full-text search
- python-dateutil library for rrule parsing and calculation
- Event-driven recurring task creation via Kafka

**Key Technical Decisions**:
1. **rrule Library**: python-dateutil for RFC 5545 compliance and standard Python library
2. **Priority Storage**: String enum in database (low, medium, high, urgent) for readability
3. **Tag Storage**: PostgreSQL array column (text[]) for native array support and efficient querying
4. **Full-Text Search**: PostgreSQL tsvector with GIN index for built-in search with ranking
5. **Recurring Task Trigger**: Event-driven via Kafka (recurring service consumes "completed" events)

**Phase 0: Research Completed**:
- R1: python-dateutil.rrule supports FREQ, INTERVAL, COUNT, UNTIL, BYDAY, BYMONTH
- R2: PostgreSQL array columns with GIN index for fast tag lookups
- R3: PostgreSQL tsvector and ts_rank() for full-text search with relevance scoring
- R4: SQLModel Enum types with database constraints for priority validation

**Phase 1: Design & Contracts**:
- Database schema extensions: 6 new columns (rrule, priority, tags, due_at, parent_task_id, recurrence_count)
- Alembic migration with indexes and constraints
- MCP tool updates: add_task, update_task, list_tasks, search_tasks
- Validation functions: rrule, priority, tags
- Search implementation: tsvector with weighted ranking (title 1.0, description 0.5, tags 0.3)
- Recurring task logic: next occurrence calculation, COUNT/UNTIL limits

**Phase 2: Implementation Tasks** (40 tasks):
- Database: Migration, model updates, indexes, triggers (7 tasks)
- Validation: rrule, priority, tag validation with tests (5 tasks)
- MCP Tools: Update 4 tools with new fields and tests (6 tasks)
- Search: Full-text search with ranking and optimization (5 tasks)
- Recurring: Next occurrence calculation with limits (5 tasks)
- Frontend: 7 new components (priority, tags, rrule, due date, search, filters) (7 tasks)
- Documentation: Examples, API docs, user guide (5 tasks)

**Quickstart Guide Created**:
- 10-minute setup with migration and testing
- Feature examples: rrule patterns, priorities, tags, search, filters
- Testing procedures for each feature
- Troubleshooting common issues
- Performance optimization tips
- Best practices for recurring tasks, priorities, tags, search

**Constitution Compliance**:
- ✅ Spec-Driven Development: Comprehensive spec exists
- ✅ Technology Stack: FastAPI, SQLModel, PostgreSQL, python-dateutil
- ✅ Phase V Standards: Event-driven recurring task creation
- ⚠️ ADR Pending: Recommend creating ADR for data model and search architecture

**Success Criteria**:
- Database migration applied successfully
- All validation functions working with tests
- MCP tools support all new fields
- Full-text search returning relevant results
- Recurring tasks creating next instances automatically
- Priority sorting, tag filtering, due date filters working
- Frontend components functional and tested
- All integration tests passing

## Outcome

- ✅ Impact: Complete implementation plan for advanced features - enables recurring tasks, priorities, tags, and search for Phase V
- 🧪 Tests: No tests (planning phase)
- 📁 Files: Created plan.md and quickstart.md
- 🔁 Next prompts: Run /sp.tasks to generate detailed task list, then implement database migration, validation, MCP tools, search, and frontend
- 🧠 Reflection: Plan is comprehensive with clear technical decisions for complex features. Database schema extensions are minimal (6 columns) but enable powerful functionality. Full-text search uses PostgreSQL native features (no external service). Recurring task creation is event-driven (decoupled). Ready for task generation and implementation.

## Evaluation notes (flywheel)

- Failure modes observed: None - plan created successfully with all research completed
- Graders run and results (PASS/FAIL): Constitution check PASS, Technical feasibility PASS, Dependency clarity PASS
- Prompt variant (if applicable): Standard /sp.plan execution with manual plan creation
- Next experiment (smallest change to try): Proceed with /sp.tasks to generate detailed task list with test cases for database migration, rrule validation, search implementation, and recurring task logic
