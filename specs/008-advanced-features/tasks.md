# Tasks: Advanced Task Features

**Input**: Design documents from `/specs/008-advanced-features/`
**Prerequisites**: plan.md, spec.md, quickstart.md

**Tests**: Tests are optional per specification (not included in this task list)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Backend: `backend/src/`
- Database migrations: `backend/migrations/versions/`
- MCP tools: `backend/src/mcp_server/`
- Frontend: `frontend/components/`
- Documentation: `specs/008-advanced-features/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency installation

- [ ] T001 Install python-dateutil library in backend/requirements.txt
- [ ] T002 [P] Verify PostgreSQL version supports tsvector and array columns
- [ ] T003 [P] Create validation utilities directory in backend/src/utils/

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Create Alembic migration file for schema extensions in backend/migrations/versions/
- [ ] T005 Add rrule column (text, nullable) to Task model in migration
- [ ] T006 Add priority column (text, default 'medium') to Task model in migration
- [ ] T007 Add tags column (text[], default '{}') to Task model in migration
- [ ] T008 Add due_at column (timestamp, nullable) to Task model in migration
- [ ] T009 Add parent_task_id column (integer, nullable, foreign key) to Task model in migration
- [ ] T010 Add recurrence_count column (integer, default 0) to Task model in migration
- [ ] T011 Add search_vector column (tsvector, nullable) to Task model in migration
- [ ] T012 Create check constraint for priority values in migration
- [ ] T013 Create GIN index on tags column in migration
- [ ] T014 Create GIN index on search_vector column in migration
- [ ] T015 Create trigger for automatic search_vector updates in migration
- [ ] T016 Create index on due_at column in migration
- [ ] T017 Create index on priority column in migration
- [ ] T018 Test migration on development database (alembic upgrade head)
- [ ] T019 Verify all columns and indexes created successfully
- [ ] T020 Test migration rollback (alembic downgrade -1)
- [ ] T021 [P] Update Task SQLModel class with new fields in backend/src/models/task.py
- [ ] T022 [P] Create Priority enum in backend/src/models/task.py
- [ ] T023 [P] Add type hints for new fields in Task model

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Create Recurring Tasks with rrule Patterns (Priority: P1) 🎯 MVP

**Goal**: Enable users to create recurring tasks using RFC 5545 rrule patterns with automatic next-instance creation

**Independent Test**: Create task with rrule pattern, complete it, verify next instance is created automatically

### Implementation for User Story 1

- [ ] T024 [P] [US1] Create rrule validation function in backend/src/utils/validation.py
- [ ] T025 [US1] Implement rrulestr parsing with try/except in validation function
- [ ] T026 [US1] Add rrule format validation (FREQ, COUNT, UNTIL, BYDAY, BYMONTH)
- [ ] T027 [US1] Add maximum instance limit validation (max 365) in validation function
- [ ] T028 [US1] Create unit tests for rrule validation in backend/tests/test_validation.py
- [ ] T029 [US1] Test valid rrule patterns (DAILY, WEEKLY, MONTHLY, YEARLY)
- [ ] T030 [US1] Test invalid rrule patterns (malformed, unsupported)
- [ ] T031 [US1] Update add_task MCP tool schema to accept rrule parameter in backend/src/mcp_server/tools.py
- [ ] T032 [US1] Add rrule validation to add_task tool before saving
- [ ] T033 [US1] Update update_task MCP tool schema to accept rrule parameter
- [ ] T034 [US1] Add rrule validation to update_task tool before saving
- [ ] T035 [US1] Update complete_task tool to include rrule in event payload
- [ ] T036 [US1] Verify "completed" event includes rrule field when task is recurring
- [ ] T037 [P] [US1] Create next occurrence calculation function in backend/src/utils/recurrence.py
- [ ] T038 [US1] Implement rrule.after() logic for next occurrence calculation
- [ ] T039 [US1] Add COUNT limit checking in next occurrence function
- [ ] T040 [US1] Add UNTIL limit checking in next occurrence function
- [ ] T041 [US1] Handle COUNT precedence over UNTIL when both specified
- [ ] T042 [US1] Create unit tests for next occurrence calculation
- [ ] T043 [US1] Test COUNT limit enforcement (stop after N instances)
- [ ] T044 [US1] Test UNTIL limit enforcement (stop after date)
- [ ] T045 [US1] Test COUNT precedence over UNTIL
- [ ] T046 [US1] Document rrule pattern examples in specs/008-advanced-features/README.md
- [ ] T047 [US1] Create rrule pattern reference (DAILY, WEEKLY, MONTHLY, YEARLY)
- [ ] T048 [US1] Test recurring task creation via MCP tool
- [ ] T049 [US1] Test recurring task completion triggers event
- [ ] T050 [US1] Verify recurring service creates next instance (integration test)
- [ ] T051 [US1] Test COUNT limit stops instance creation
- [ ] T052 [US1] Test UNTIL limit stops instance creation

**Checkpoint**: At this point, recurring tasks should be fully functional with automatic next-instance creation

---

## Phase 4: User Story 2 - Assign Task Priorities (Priority: P1)

**Goal**: Enable users to assign priority levels (low, medium, high, urgent) to tasks for effective workload management

**Independent Test**: Create tasks with different priorities, verify sorting and filtering work correctly

### Implementation for User Story 2

- [ ] T053 [P] [US2] Create priority validation function in backend/src/utils/validation.py
- [ ] T054 [US2] Define VALID_PRIORITIES constant (low, medium, high, urgent)
- [ ] T055 [US2] Implement priority validation with enum check
- [ ] T056 [US2] Create unit tests for priority validation
- [ ] T057 [US2] Update add_task MCP tool schema to accept priority parameter
- [ ] T058 [US2] Add priority validation to add_task tool
- [ ] T059 [US2] Set default priority to "medium" if not specified
- [ ] T060 [US2] Update update_task MCP tool schema to accept priority parameter
- [ ] T061 [US2] Add priority validation to update_task tool
- [ ] T062 [US2] Update list_tasks MCP tool to accept priority filter parameter
- [ ] T063 [US2] Implement priority filtering in list_tasks query (IN clause)
- [ ] T064 [US2] Update list_tasks MCP tool to accept sort_by="priority" parameter
- [ ] T065 [US2] Implement custom priority sorting (urgent > high > medium > low)
- [ ] T066 [US2] Create CASE statement for priority sort order in query
- [ ] T067 [US2] Test priority assignment via add_task tool
- [ ] T068 [US2] Test priority update via update_task tool
- [ ] T069 [US2] Test priority filtering (single priority)
- [ ] T070 [US2] Test priority filtering (multiple priorities)
- [ ] T071 [US2] Test priority sorting (descending order)
- [ ] T072 [US2] Verify default priority is "medium" when not specified
- [ ] T073 [US2] Document priority levels and usage in README.md

**Checkpoint**: At this point, task priorities should be fully functional with sorting and filtering

---

## Phase 5: User Story 3 - Organize Tasks with Tags (Priority: P1)

**Goal**: Enable users to add multiple tags to tasks for flexible categorization and filtering

**Independent Test**: Create tasks with tags, verify filtering and autocomplete work correctly

### Implementation for User Story 3

- [ ] T074 [P] [US3] Create tag validation function in backend/src/utils/validation.py
- [ ] T075 [US3] Define TAG_PATTERN regex (^[a-z0-9-]+$)
- [ ] T076 [US3] Implement tag format validation (lowercase, alphanumeric + hyphens)
- [ ] T077 [US3] Add maximum tags limit validation (max 20 tags)
- [ ] T078 [US3] Create tag sanitization function (lowercase, strip whitespace)
- [ ] T079 [US3] Create unit tests for tag validation and sanitization
- [ ] T080 [US3] Test valid tag formats
- [ ] T081 [US3] Test invalid tag formats (uppercase, spaces, special characters)
- [ ] T082 [US3] Test tag limit enforcement
- [ ] T083 [US3] Update add_task MCP tool schema to accept tags parameter (array)
- [ ] T084 [US3] Add tag validation and sanitization to add_task tool
- [ ] T085 [US3] Update update_task MCP tool schema to accept tags parameter
- [ ] T086 [US3] Add tag validation and sanitization to update_task tool
- [ ] T087 [US3] Update list_tasks MCP tool to accept tags filter parameter
- [ ] T088 [US3] Implement tag filtering with AND logic (tags && ARRAY[...])
- [ ] T089 [P] [US3] Create get_tag_suggestions function for autocomplete
- [ ] T090 [US3] Query distinct tags for current user with usage count
- [ ] T091 [US3] Return top 10 most-used tags for autocomplete
- [ ] T092 [US3] Test tag assignment via add_task tool
- [ ] T093 [US3] Test tag update via update_task tool
- [ ] T094 [US3] Test tag filtering (single tag)
- [ ] T095 [US3] Test tag filtering (multiple tags with AND logic)
- [ ] T096 [US3] Test tag autocomplete suggestions
- [ ] T097 [US3] Test tag sanitization (uppercase converted to lowercase)
- [ ] T098 [US3] Document tag rules and usage in README.md

**Checkpoint**: At this point, task tags should be fully functional with filtering and autocomplete

---

## Phase 6: User Story 4 - Search Tasks by Keywords (Priority: P2)

**Goal**: Enable users to search tasks by keywords in title, description, and tags with relevance ranking

**Independent Test**: Create tasks with various content, verify search returns correct results ranked by relevance

### Implementation for User Story 4

- [ ] T099 [P] [US4] Create search_tasks MCP tool in backend/src/mcp_server/tools.py
- [ ] T100 [US4] Add query parameter (required string) to search_tasks schema
- [ ] T101 [US4] Add optional filters parameter (priority, tags, due_date_filter)
- [ ] T102 [US4] Implement full-text search query with plainto_tsquery
- [ ] T103 [US4] Add search_vector match condition (@@) to query
- [ ] T104 [US4] Implement search ranking with ts_rank function
- [ ] T105 [US4] Add weighted ranking (title 1.0, description 0.5, tags 0.3)
- [ ] T106 [US4] Order results by rank descending
- [ ] T107 [US4] Add combined filtering (search + priority + tags + due_date)
- [ ] T108 [US4] Implement search result highlighting (ts_headline)
- [ ] T109 [US4] Return description snippet (100 characters) with highlights
- [ ] T110 [US4] Test search by title match
- [ ] T111 [US4] Test search by description match
- [ ] T112 [US4] Test search by tag match
- [ ] T113 [US4] Test search with multiple words (AND logic)
- [ ] T114 [US4] Test search ranking (title > description > tags)
- [ ] T115 [US4] Test search with filters (priority + tags)
- [ ] T116 [US4] Test empty search query returns all tasks
- [ ] T117 [US4] Test search with no results returns empty array
- [ ] T118 [US4] Verify search_vector is automatically updated via trigger
- [ ] T119 [US4] Document search syntax and ranking in README.md

**Checkpoint**: At this point, full-text search should be fully functional with relevance ranking

---

## Phase 7: User Story 5 - Filter Tasks by Due Date Range (Priority: P2)

**Goal**: Enable users to filter tasks by due date range (today, this week, overdue, custom) for time management

**Independent Test**: Create tasks with various due dates, verify filters return correct results

### Implementation for User Story 5

- [ ] T120 [P] [US5] Update list_tasks MCP tool to accept due_date_filter parameter
- [ ] T121 [US5] Add due_date_start and due_date_end parameters for custom range
- [ ] T122 [US5] Implement "today" filter (due_at date equals today)
- [ ] T123 [US5] Implement "this_week" filter (due_at within next 7 days)
- [ ] T124 [US5] Implement "this_month" filter (due_at within next 30 days)
- [ ] T125 [US5] Implement "overdue" filter (due_at < now AND completed = false)
- [ ] T126 [US5] Implement "custom" filter (due_at between start and end dates)
- [ ] T127 [US5] Add due_at sorting when due_date_filter is active
- [ ] T128 [US5] Test "today" filter returns only tasks due today
- [ ] T129 [US5] Test "this_week" filter returns tasks due within 7 days
- [ ] T130 [US5] Test "this_month" filter returns tasks due within 30 days
- [ ] T131 [US5] Test "overdue" filter returns only overdue incomplete tasks
- [ ] T132 [US5] Test "custom" filter with specific date range
- [ ] T133 [US5] Test due date filter combined with other filters
- [ ] T134 [US5] Test due_at sorting (earliest first)
- [ ] T135 [US5] Document due date filters in README.md

**Checkpoint**: At this point, due date filtering should be fully functional

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and final documentation

- [ ] T136 [P] Create comprehensive feature documentation in specs/008-advanced-features/README.md
- [ ] T137 [P] Document all rrule pattern examples (DAILY, WEEKLY, MONTHLY, YEARLY)
- [ ] T138 [P] Document priority levels and color coding
- [ ] T139 [P] Document tag rules and best practices
- [ ] T140 [P] Document search syntax and ranking algorithm
- [ ] T141 [P] Document due date filter options
- [ ] T142 [P] Create combined filtering examples in README.md
- [ ] T143 [P] Document performance optimization tips (indexes, query planning)
- [ ] T144 [P] Create troubleshooting guide for common issues
- [ ] T145 [P] Document rrule validation errors and solutions
- [ ] T146 [P] Document tag validation errors and solutions
- [ ] T147 [P] Document search performance optimization
- [ ] T148 Test all features together in integrated environment
- [ ] T149 Test combined filtering (priority + tags + due_date + search)
- [ ] T150 Test recurring task with priority and tags
- [ ] T151 Test search with all filters active
- [ ] T152 Test performance with 1000+ tasks
- [ ] T153 Verify all database indexes are being used (EXPLAIN ANALYZE)
- [ ] T154 Test migration on staging database
- [ ] T155 Verify backward compatibility (existing tasks work without new fields)
- [ ] T156 Test edge cases (invalid rrule, max tags, empty search)
- [ ] T157 Create frontend priority selector component in frontend/components/PrioritySelector.tsx
- [ ] T158 Create frontend tag input component in frontend/components/TagInput.tsx
- [ ] T159 Create frontend rrule builder component in frontend/components/RruleBuilder.tsx
- [ ] T160 Create frontend due date picker component in frontend/components/DueDatePicker.tsx
- [ ] T161 Create frontend search bar component in frontend/components/SearchBar.tsx
- [ ] T162 Update task list component with filtering UI in frontend/components/TaskList.tsx
- [ ] T163 Add priority color coding to task display
- [ ] T164 Add tag chips to task display
- [ ] T165 Add recurrence pattern display to task details
- [ ] T166 Test all frontend components with backend integration
- [ ] T167 Run quickstart.md validation (follow guide step-by-step)
- [ ] T168 Create user guide with examples for all features
- [ ] T169 Document API changes in API documentation
- [ ] T170 Create migration guide for existing users

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 (Recurring Tasks) can start after Foundational - No dependencies on other stories
  - US2 (Priorities) can start after Foundational - No dependencies on other stories
  - US3 (Tags) can start after Foundational - No dependencies on other stories
  - US4 (Search) can start after Foundational - No dependencies on other stories
  - US5 (Due Date Filters) can start after Foundational - No dependencies on other stories
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 3 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 5 (P2)**: Can start after Foundational (Phase 2) - No dependencies on other stories

### Within Each User Story

- Validation functions before MCP tool updates
- MCP tool updates before testing
- Unit tests before integration tests
- Backend implementation before frontend components
- Documentation can run in parallel with implementation

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all 5 user stories can start in parallel
- Validation functions can be created in parallel (rrule, priority, tags)
- MCP tool updates can be done in parallel for different tools
- Frontend components can be created in parallel
- Documentation tasks marked [P] can run in parallel
- Polish tasks marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch validation and calculation functions together:
Task: "Create rrule validation function in backend/src/utils/validation.py"
Task: "Create next occurrence calculation function in backend/src/utils/recurrence.py"

# After functions are complete, update MCP tools in parallel:
Task: "Update add_task MCP tool schema to accept rrule parameter"
Task: "Update update_task MCP tool schema to accept rrule parameter"
Task: "Update complete_task tool to include rrule in event payload"
```

---

## Implementation Strategy

### MVP First (User Stories 1-3)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Recurring Tasks)
4. Complete Phase 4: User Story 2 (Priorities)
5. Complete Phase 5: User Story 3 (Tags)
6. **STOP and VALIDATE**: Test core features work together
7. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Recurring tasks work (MVP!)
3. Add User Story 2 → Test independently → Priorities work
4. Add User Story 3 → Test independently → Tags work
5. Add User Story 4 → Test independently → Search works
6. Add User Story 5 → Test independently → Due date filters work
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Recurring Tasks)
   - Developer B: User Story 2 (Priorities)
   - Developer C: User Story 3 (Tags)
   - Developer D: User Story 4 (Search)
   - Developer E: User Story 5 (Due Date Filters)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Database migration must complete before any user story work begins
- All validation happens before saving to database (fail fast)
- Search uses PostgreSQL native full-text search (no external service)
- Recurring task creation is event-driven (decoupled from completion)
- Frontend components depend on backend MCP tool updates
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- Tests are optional per specification (not included in this task list)
