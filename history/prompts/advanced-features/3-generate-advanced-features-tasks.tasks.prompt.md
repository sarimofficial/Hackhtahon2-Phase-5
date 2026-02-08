---
id: 3
title: Generate Advanced Features Tasks
stage: tasks
date: 2026-02-06
surface: agent
model: claude-sonnet-4-5
feature: advanced-features
branch: 008-advanced-features
user: user
command: /sp.tasks
labels: ["tasks", "recurring", "priorities", "tags", "search", "rrule", "postgresql", "full-text-search"]
links:
  spec: specs/008-advanced-features/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/008-advanced-features/tasks.md
tests:
  - None (tests are optional per specification)
---

## Prompt

User executed `/sp.tasks` command to generate detailed task list for the advanced-features feature (008-advanced-features).

Context:
- Current branch: 008-advanced-features
- Available documents: spec.md, plan.md, quickstart.md
- Feature: Advanced Task Features (Recurring Tasks, Priorities, Tags, Search)
- User stories: 5 stories (3 P1, 2 P2) covering recurring tasks, priorities, tags, search, and due date filters

## Response snapshot

Generated comprehensive tasks.md with 170 tasks organized by user story:

**Phase Structure:**
- Phase 1: Setup (3 tasks) - Dependencies and directory structure
- Phase 2: Foundational (20 tasks) - Database migration with new columns, indexes, triggers
- Phase 3: US1 - Create Recurring Tasks with rrule Patterns (29 tasks) - RFC 5545 rrule validation and next-instance creation
- Phase 4: US2 - Assign Task Priorities (21 tasks) - 4-level priority system with sorting
- Phase 5: US3 - Organize Tasks with Tags (25 tasks) - Multi-tag support with autocomplete
- Phase 6: US4 - Search Tasks by Keywords (21 tasks) - Full-text search with relevance ranking
- Phase 7: US5 - Filter Tasks by Due Date Range (16 tasks) - Time-based filtering
- Phase 8: Polish (35 tasks) - Frontend components, documentation, integration testing

**Key Implementation Details:**
- Technology stack: Python FastAPI, SQLModel, python-dateutil, PostgreSQL tsvector, Next.js
- Database extensions: 7 new columns (rrule, priority, tags, due_at, parent_task_id, recurrence_count, search_vector)
- rrule validation: python-dateutil.rrulestr() for RFC 5545 compliance
- Priority enum: low, medium, high, urgent with custom sort order
- Tags storage: PostgreSQL array column (text[]) with GIN index
- Full-text search: tsvector with weighted ranking (title 1.0, description 0.5, tags 0.3)
- Recurring logic: Event-driven via Kafka, COUNT/UNTIL limit enforcement
- Search implementation: plainto_tsquery with ts_rank for relevance
- Due date filters: today, this_week, this_month, overdue, custom range

**Dependencies:**
- All user stories depend on Foundational phase (database migration)
- US1-5 are independent and can proceed in parallel after Foundational
- Frontend components depend on backend MCP tool updates
- Phase 2 (Foundational) blocks all user stories

**Parallel Opportunities:**
- 23 tasks marked [P] can run in parallel within their phase
- All 5 user stories can start in parallel after Foundational phase
- Validation functions can be created in parallel
- Frontend components can be created in parallel
- Documentation tasks can parallelize

## Outcome

- ✅ Impact: Created actionable task list with 170 tasks enabling advanced task management features for Phase V
- 🧪 Tests: Tests marked as optional per specification (not TDD approach)
- 📁 Files: Created specs/008-advanced-features/tasks.md
- 🔁 Next prompts: Ready for implementation via `/sp.implement` or manual task execution
- 🧠 Reflection: Task organization by user story enables MVP-first approach (US1-3) with clear checkpoints. Database migration is critical path blocking all downstream work. All user stories are independent after migration, enabling parallel team development.

## Evaluation notes (flywheel)

- Failure modes observed: None - task generation completed successfully
- Graders run and results (PASS/FAIL): Format validation PASS (all tasks follow checklist format with IDs, labels, file paths)
- Prompt variant (if applicable): Standard /sp.tasks workflow
- Next experiment (smallest change to try): Consider adding rrule pattern builder UI tasks for frontend to simplify recurring task creation
