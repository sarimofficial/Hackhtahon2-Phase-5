# Feature Specification: Advanced Task Features

**Feature Branch**: `008-advanced-features`
**Created**: 2026-02-06
**Status**: Draft
**Input**: User description: "Create comprehensive advanced features specification for Phase V Todo application: Recurring Tasks, Priorities, Tags, and Search"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create Recurring Tasks with rrule Patterns (Priority: P1)

As a user, I can create recurring tasks using RFC 5545 rrule patterns so that tasks automatically repeat on a schedule without manual recreation.

**Why this priority**: Core functionality for Phase V. Recurring tasks are a primary differentiator and user value proposition.

**Independent Test**: Can be fully tested by creating a task with rrule pattern, completing it, and verifying next instance is created automatically.

**Acceptance Scenarios**:

1. **Given** user creates task with rrule "FREQ=DAILY;COUNT=5", **When** task is saved, **Then** task is marked as recurring and rrule is stored
2. **Given** recurring task is completed, **When** completion event is published, **Then** recurring service calculates next occurrence and creates new task instance
3. **Given** recurring task has COUNT limit, **When** final instance is completed, **Then** no new instance is created
4. **Given** recurring task has UNTIL date, **When** UNTIL date is reached, **Then** no new instances are created after that date
5. **Given** user views recurring task, **When** task details are displayed, **Then** recurrence pattern is shown in human-readable format (e.g., "Daily for 5 days")
6. **Given** user edits recurring task, **When** rrule is modified, **Then** only future instances are affected (past instances unchanged)

---

### User Story 2 - Assign Task Priorities (Priority: P1)

As a user, I can assign priority levels (low, medium, high, urgent) to tasks so that I can focus on the most important work first.

**Why this priority**: Essential for task management. Users need to prioritize their workload effectively.

**Independent Test**: Can be fully tested by creating tasks with different priorities and verifying sorting and filtering work correctly.

**Acceptance Scenarios**:

1. **Given** user creates task, **When** priority is not specified, **Then** task defaults to "medium" priority
2. **Given** user sets task priority to "urgent", **When** task is saved, **Then** priority is stored and displayed with visual indicator (color/icon)
3. **Given** user lists tasks, **When** sorting by priority, **Then** tasks are ordered: urgent > high > medium > low
4. **Given** user filters by priority, **When** "high" is selected, **Then** only high-priority tasks are shown
5. **Given** task priority is changed, **When** update is saved, **Then** task position in sorted list updates immediately
6. **Given** user views task statistics, **When** dashboard is displayed, **Then** task count by priority is shown

---

### User Story 3 - Organize Tasks with Tags (Priority: P1)

As a user, I can add multiple tags to tasks so that I can categorize and filter tasks by project, context, or category.

**Why this priority**: Critical for organization. Users need flexible categorization beyond single-level folders.

**Independent Test**: Can be fully tested by creating tasks with tags and verifying filtering and search work correctly.

**Acceptance Scenarios**:

1. **Given** user creates task, **When** tags are added (e.g., "work", "urgent", "project-x"), **Then** tags are stored as array and displayed as chips
2. **Given** user types tag name, **When** existing tags match, **Then** autocomplete suggestions are shown
3. **Given** user filters by tag, **When** "work" tag is selected, **Then** only tasks with "work" tag are shown
4. **Given** user filters by multiple tags, **When** "work" AND "urgent" are selected, **Then** only tasks with both tags are shown
5. **Given** user views tag list, **When** tag cloud is displayed, **Then** tags are shown with usage count
6. **Given** user deletes tag from task, **When** tag is removed, **Then** task is removed from that tag's filter results

---

### User Story 4 - Search Tasks by Keywords (Priority: P2)

As a user, I can search tasks by keywords in title, description, and tags so that I can quickly find specific tasks.

**Why this priority**: Important for usability but not blocking for MVP. Users can manually browse tasks initially.

**Independent Test**: Can be fully tested by creating tasks with various content and verifying search returns correct results.

**Acceptance Scenarios**:

1. **Given** user enters search query, **When** query matches task title, **Then** matching tasks are shown with title highlighted
2. **Given** user enters search query, **When** query matches task description, **Then** matching tasks are shown with description snippet
3. **Given** user enters search query, **When** query matches task tags, **Then** matching tasks are shown with matching tags highlighted
4. **Given** user searches with multiple words, **When** all words match (AND logic), **Then** only tasks matching all words are shown
5. **Given** search returns results, **When** results are displayed, **Then** results are ranked by relevance (title match > description match > tag match)
6. **Given** user clears search, **When** search input is empty, **Then** all tasks are shown again

---

### User Story 5 - Filter Tasks by Due Date Range (Priority: P2)

As a user, I can filter tasks by due date range (today, this week, this month, overdue) so that I can focus on time-sensitive work.

**Why this priority**: Useful for time management but not critical for MVP. Users can manually check due dates initially.

**Independent Test**: Can be fully tested by creating tasks with various due dates and verifying filters return correct results.

**Acceptance Scenarios**:

1. **Given** user selects "Today" filter, **When** filter is applied, **Then** only tasks due today are shown
2. **Given** user selects "This Week" filter, **When** filter is applied, **Then** only tasks due within 7 days are shown
3. **Given** user selects "Overdue" filter, **When** filter is applied, **Then** only tasks with due_at < now and completed=false are shown
4. **Given** user selects custom date range, **When** start and end dates are specified, **Then** only tasks due within that range are shown
5. **Given** tasks are filtered by due date, **When** results are displayed, **Then** tasks are sorted by due date (earliest first)
6. **Given** user combines due date filter with other filters, **When** multiple filters are active, **Then** tasks matching all filters are shown

---

### Edge Cases

- What happens when rrule pattern is invalid? → Validation fails before saving, user sees error message with format example
- What happens when recurring task is deleted? → Only current instance is deleted, future instances are not created
- What happens when user assigns invalid priority? → Validation fails, only allowed values: low, medium, high, urgent
- What happens when tag name contains special characters? → Tags are sanitized (alphanumeric + hyphens only)
- What happens when search query is empty? → All tasks are returned (no filtering)
- What happens when no tasks match search query? → Empty state is shown with "No tasks found" message
- What happens when recurring task has both COUNT and UNTIL? → COUNT takes precedence (stops after N instances)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST support RFC 5545 rrule patterns for recurring tasks (FREQ, INTERVAL, COUNT, UNTIL, BYDAY, BYMONTH)
- **FR-002**: System MUST validate rrule patterns before saving (reject invalid patterns)
- **FR-003**: System MUST automatically create next task instance when recurring task is completed
- **FR-004**: System MUST stop creating instances when COUNT limit is reached
- **FR-005**: System MUST stop creating instances when UNTIL date is passed
- **FR-006**: System MUST support four priority levels: low, medium, high, urgent
- **FR-007**: System MUST default new tasks to "medium" priority if not specified
- **FR-008**: System MUST allow sorting tasks by priority (urgent > high > medium > low)
- **FR-009**: System MUST allow filtering tasks by one or more priority levels
- **FR-010**: System MUST support multiple tags per task (stored as array)
- **FR-011**: System MUST provide tag autocomplete based on existing tags
- **FR-012**: System MUST allow filtering tasks by one or more tags (AND logic)
- **FR-013**: System MUST sanitize tag names (alphanumeric + hyphens, lowercase)
- **FR-014**: System MUST support full-text search across title, description, and tags
- **FR-015**: System MUST rank search results by relevance (title > description > tags)
- **FR-016**: System MUST highlight matching keywords in search results
- **FR-017**: System MUST support due date range filters (today, this week, this month, overdue, custom)
- **FR-018**: System MUST calculate "overdue" as due_at < now AND completed = false
- **FR-019**: System MUST allow combining multiple filters (priority + tags + due date + search)
- **FR-020**: System MUST display recurrence pattern in human-readable format (e.g., "Daily for 5 days")

### Key Entities

- **rrule**: RFC 5545 recurrence rule string (e.g., "FREQ=DAILY;COUNT=5")
- **priority**: Enum with values: low, medium, high, urgent
- **tags**: Array of strings (alphanumeric + hyphens, lowercase)
- **search_query**: User-entered search string
- **due_date_filter**: Enum with values: today, this_week, this_month, overdue, custom
- **recurrence_pattern**: Human-readable description of rrule (e.g., "Every Monday for 4 weeks")

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can create recurring tasks with valid rrule patterns
- **SC-002**: Next task instance is created within 5 seconds of completing recurring task
- **SC-003**: 100% of recurring tasks respect COUNT and UNTIL limits
- **SC-004**: Users can assign priorities to 100% of tasks
- **SC-005**: Task lists can be sorted by priority in under 100ms
- **SC-006**: Users can add unlimited tags to tasks
- **SC-007**: Tag autocomplete suggestions appear within 200ms of typing
- **SC-008**: Search returns results within 500ms for queries up to 100 characters
- **SC-009**: Search results are ranked by relevance with 90%+ accuracy
- **SC-010**: Users can combine up to 5 filters simultaneously without performance degradation

## Scope *(mandatory)*

### In Scope

- RFC 5545 rrule pattern support (FREQ, INTERVAL, COUNT, UNTIL, BYDAY, BYMONTH)
- rrule validation before saving
- Automatic next-instance creation for recurring tasks
- Four priority levels (low, medium, high, urgent)
- Priority sorting and filtering
- Multiple tags per task
- Tag autocomplete
- Tag filtering (AND logic)
- Full-text search (title, description, tags)
- Search result ranking and highlighting
- Due date range filters (today, this week, this month, overdue, custom)
- Combined filtering (priority + tags + due date + search)
- Human-readable recurrence pattern display

### Out of Scope

- Complex rrule patterns (BYSETPOS, WKST, BYHOUR, BYMINUTE)
- Recurring task templates (future enhancement)
- Tag hierarchies or categories (future enhancement)
- Advanced search operators (AND, OR, NOT) (future enhancement)
- Saved search filters (future enhancement)
- Task dependencies (future enhancement)
- Bulk tag operations (future enhancement)
- Search history (future enhancement)

## Assumptions *(mandatory)*

1. **rrule Library Available**: Python library (python-dateutil) or JavaScript library (rrule.js) is available for parsing and calculating recurrences
2. **Event-Driven Architecture**: Recurring task creation depends on event-driven architecture (006-event-driven-architecture)
3. **Database Supports Arrays**: PostgreSQL supports array columns for storing tags
4. **Full-Text Search**: PostgreSQL supports full-text search with ranking (tsvector, tsquery)
5. **User Timezone**: User timezone is stored in user profile for calculating due date ranges
6. **Tag Limit**: Maximum 20 tags per task (reasonable limit for usability)
7. **Search Query Limit**: Maximum 100 characters per search query
8. **Recurrence Limit**: Maximum 365 instances per recurring task (prevent infinite loops)
9. **Priority Default**: New tasks default to "medium" priority if not specified
10. **Tag Case**: Tags are stored in lowercase for consistency

## Dependencies *(mandatory)*

### Internal Dependencies

- **Event-Driven Architecture**: Recurring task creation depends on "completed" events (006-event-driven-architecture)
- **Recurring Service**: Microservice that consumes "completed" events and creates next instances
- **Database Schema**: Task model must include rrule, priority, tags, due_at columns
- **MCP Tools**: add_task and update_task tools must support new fields

### External Dependencies

- **rrule Library**: Python-dateutil (backend) or rrule.js (frontend) for recurrence calculations
- **PostgreSQL**: Full-text search capabilities (tsvector, tsquery)
- **Kafka**: Event streaming for recurring task creation

## Non-Functional Requirements *(optional)*

### Performance

- rrule validation: < 50ms per pattern
- Next instance calculation: < 100ms per recurring task
- Priority sorting: < 100ms for up to 10,000 tasks
- Tag autocomplete: < 200ms response time
- Search query execution: < 500ms for up to 10,000 tasks
- Combined filter execution: < 1 second for up to 10,000 tasks

### Reliability

- rrule validation catches 100% of invalid patterns
- Recurring task creation success rate > 99.9%
- Search returns accurate results 100% of the time
- Tag filtering returns accurate results 100% of the time

### Usability

- Recurrence pattern displayed in human-readable format
- Priority indicated with color coding (red=urgent, orange=high, yellow=medium, gray=low)
- Tags displayed as removable chips
- Search highlights matching keywords
- Autocomplete shows top 10 most-used tags

### Scalability

- Support up to 10,000 tasks per user
- Support up to 1,000 unique tags per user
- Support up to 100 concurrent recurring task creations
- Search scales linearly with task count

## Data Model Extensions

### Task Model Additions

```
Task:
  - rrule: Optional[str] = None  # RFC 5545 recurrence rule
  - priority: str = "medium"  # Enum: low, medium, high, urgent
  - tags: List[str] = []  # Array of tag names
  - due_at: Optional[datetime] = None  # Due date/time
  - parent_task_id: Optional[int] = None  # For recurring task instances
  - recurrence_count: int = 0  # Number of instances created
```

### Validation Rules

- **rrule**: Must be valid RFC 5545 pattern or null
- **priority**: Must be one of: low, medium, high, urgent
- **tags**: Each tag must match pattern: ^[a-z0-9-]+$ (lowercase alphanumeric + hyphens)
- **tags**: Maximum 20 tags per task
- **due_at**: Must be ISO 8601 datetime or null
- **recurrence_count**: Must be non-negative integer

## Recurrence Pattern Examples

### Daily Recurrence
- **rrule**: `FREQ=DAILY;COUNT=5`
- **Human-readable**: "Daily for 5 days"

### Weekly Recurrence
- **rrule**: `FREQ=WEEKLY;BYDAY=MO,WE,FR;COUNT=12`
- **Human-readable**: "Every Monday, Wednesday, Friday for 12 occurrences"

### Monthly Recurrence
- **rrule**: `FREQ=MONTHLY;BYMONTHDAY=1;UNTIL=20261231T235959Z`
- **Human-readable**: "Monthly on the 1st until December 31, 2026"

### Yearly Recurrence
- **rrule**: `FREQ=YEARLY;BYMONTH=1;BYMONTHDAY=1;COUNT=5`
- **Human-readable**: "Yearly on January 1st for 5 years"

## Search Implementation Strategy

### Full-Text Search Query

```sql
SELECT * FROM tasks
WHERE to_tsvector('english', title || ' ' || description || ' ' || array_to_string(tags, ' '))
      @@ plainto_tsquery('english', 'search query')
ORDER BY ts_rank(to_tsvector('english', title || ' ' || description), plainto_tsquery('english', 'search query')) DESC
```

### Search Ranking

1. **Title match**: Weight = 1.0 (highest priority)
2. **Description match**: Weight = 0.5
3. **Tag match**: Weight = 0.3

### Search Highlighting

- Wrap matching keywords in `<mark>` tags for frontend highlighting
- Show description snippet (100 characters) with matching keywords

## Filter Combination Logic

### Combined Filter Query

```
WHERE
  (priority IN selected_priorities OR no_priority_filter)
  AND (tags && selected_tags OR no_tag_filter)
  AND (due_at BETWEEN start_date AND end_date OR no_date_filter)
  AND (search_vector @@ search_query OR no_search_query)
  AND user_id = current_user_id
ORDER BY priority DESC, due_at ASC
```

### Filter Precedence

1. User isolation (user_id) - always applied
2. Search query - narrows result set
3. Due date range - further narrows
4. Priority filter - further narrows
5. Tag filter - final narrowing
6. Sorting - applied to final result set
