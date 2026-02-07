# Implementation Plan: Advanced Task Features

**Feature**: Advanced Task Features (Recurring Tasks, Priorities, Tags, Search)
**Spec**: [specs/008-advanced-features/spec.md](./spec.md)
**Branch**: `008-advanced-features`
**Created**: 2026-02-06

## Technical Context

### What We're Building
Advanced task management features for Phase V, including:
- **Recurring Tasks**: RFC 5545 rrule patterns for automatic task repetition
- **Priorities**: 4-level priority system (low, medium, high, urgent)
- **Tags**: Multi-tag support for flexible task categorization
- **Search**: Full-text search across title, description, and tags
- **Due Date Filters**: Time-based filtering (today, this week, overdue, custom)

### Technology Stack
- **Backend**: Python FastAPI with SQLModel ORM
- **Database**: Neon Serverless PostgreSQL with full-text search (tsvector)
- **rrule Library**: python-dateutil for recurrence calculations
- **Event-Driven**: Kafka events for recurring task creation
- **Frontend**: Next.js with TypeScript for UI components

### Key Technical Decisions

**Decision 1: rrule Library Selection**
- **Choice**: python-dateutil (dateutil.rrule module)
- **Rationale**: Standard Python library, RFC 5545 compliant, well-tested
- **Alternatives**: rrule.js (frontend), custom implementation
- **Tradeoffs**: Python-only vs cross-platform, dependency vs custom code

**Decision 2: Priority Storage Format**
- **Choice**: String enum in database ("low", "medium", "high", "urgent")
- **Rationale**: Human-readable, easy to query, supports future expansion
- **Alternatives**: Integer (1-4), separate priority table
- **Tradeoffs**: Storage size vs readability, validation complexity

**Decision 3: Tag Storage Format**
- **Choice**: PostgreSQL array column (text[])
- **Rationale**: Native array support, efficient querying with ANY/ALL operators
- **Alternatives**: Separate tags table with junction table, JSON column
- **Tradeoffs**: Normalization vs query performance, flexibility vs complexity

**Decision 4: Full-Text Search Implementation**
- **Choice**: PostgreSQL tsvector with GIN index
- **Rationale**: Built-in full-text search, excellent performance, ranking support
- **Alternatives**: Elasticsearch, Algolia, custom LIKE queries
- **Tradeoffs**: Infrastructure complexity vs performance, cost vs features

**Decision 5: Recurring Task Creation Trigger**
- **Choice**: Event-driven via Kafka (recurring service consumes "completed" events)
- **Rationale**: Decoupled architecture, scalable, aligns with Phase V event-driven design
- **Alternatives**: Database triggers, cron job, synchronous creation
- **Tradeoffs**: Complexity vs scalability, eventual consistency vs immediate

### Dependencies
- **External**: python-dateutil library, PostgreSQL 12+ (for tsvector)
- **Internal**: Event-driven architecture (006), Recurring service (010)
- **Blocking**: Database migration for schema changes, MCP tool updates

### Unknowns & Research Needed
- ✅ rrule validation strategy (validate before save, reject invalid patterns)
- ✅ Tag sanitization rules (lowercase, alphanumeric + hyphens)
- ✅ Search ranking algorithm (ts_rank with title weight 1.0, description 0.5, tags 0.3)
- ✅ Recurring task limit (max 365 instances to prevent infinite loops)

## Constitution Check

### Principle Compliance

**I. Spec-Driven Development**: ✅ PASS
- Comprehensive specification exists at specs/008-advanced-features/spec.md
- All 5 user stories defined with acceptance criteria
- 20 functional requirements documented

**II. Prompt History Records**: ✅ PASS
- PHR created: history/prompts/advanced-features/1-create-advanced-features-specification.spec.prompt.md

**III. Architecture Decision Records**: ⚠️ PENDING
- Significant decisions identified (rrule library, tag storage, search implementation)
- Recommendation: Create ADR for "Advanced Features Data Model and Search Architecture"

**IV. Technology Stack Compliance**: ✅ PASS
- Python FastAPI backend as mandated
- SQLModel ORM for database operations
- PostgreSQL (Neon) for data storage
- Event-driven architecture for recurring tasks

**V. Test-First Development**: ✅ APPLICABLE
- Unit tests for rrule validation and parsing
- Integration tests for search and filtering
- End-to-end tests for recurring task creation
- MCP tool tests for new fields

**VI. Clean Code and Simplicity**: ✅ PASS
- Minimal schema extensions (4 new columns)
- Reuse existing database and ORM
- Standard PostgreSQL features (no external services)

**VII. Human as Tool Strategy**: ✅ PASS
- No ambiguous requirements remain
- All technical decisions documented with rationale

**VIII. Monorepo Organization**: ✅ PASS
- Database migrations in backend/migrations/
- MCP tool updates in backend/src/mcp_server/
- Frontend components in frontend/components/

### Phase V Specific Compliance

**Event-Driven Architecture Standards**: ✅ PASS
- Recurring task creation triggered by "completed" events
- Event schema includes rrule field for recurring tasks
- Non-blocking event publishing maintained

**Advanced Business Features**: ✅ PASS
- Recurring tasks with RFC 5545 rrule patterns
- Priorities (4 levels as specified)
- Tags for categorization
- Full-text search capability
- Filter and sort functionality

### Gate Evaluation

**Gate 1: Specification Completeness**: ✅ PASS
- All mandatory sections complete
- User stories with acceptance scenarios
- Functional requirements testable

**Gate 2: Constitutional Compliance**: ✅ PASS
- All principles satisfied
- Phase V standards met
- ADR recommendation noted

**Gate 3: Technical Feasibility**: ✅ PASS
- python-dateutil supports RFC 5545 rrule
- PostgreSQL supports array columns and tsvector
- Event-driven architecture already designed
- No new external dependencies required

**Gate 4: Dependency Clarity**: ✅ PASS
- Database migration required before deployment
- Event-driven architecture must be implemented first
- Recurring service must be deployed for recurring tasks

## Phase 0: Research & Decisions

### Research Completed

**R1: RFC 5545 rrule Patterns**
- **Finding**: python-dateutil.rrule supports FREQ, INTERVAL, COUNT, UNTIL, BYDAY, BYMONTH
- **Validation**: Use rrulestr() to parse and validate patterns
- **Calculation**: Use rrule.after(dt) to calculate next occurrence
- **Limitations**: Does not support BYSETPOS, WKST (acceptable for MVP)

**R2: PostgreSQL Array Columns**
- **Finding**: PostgreSQL supports native array columns with efficient querying
- **Syntax**: `tags text[]` for column definition
- **Querying**: Use `ANY(tags)` for single tag, `tags && ARRAY['tag1','tag2']` for multiple
- **Indexing**: GIN index on array column for fast lookups

**R3: PostgreSQL Full-Text Search**
- **Finding**: tsvector and tsquery provide built-in full-text search
- **Ranking**: ts_rank() provides relevance scoring
- **Indexing**: GIN index on tsvector for fast searches
- **Configuration**: 'english' configuration for stemming and stop words

**R4: Priority Enum Validation**
- **Finding**: SQLModel supports Enum types with validation
- **Implementation**: Python Enum class with database constraint
- **Default**: "medium" priority if not specified
- **Sorting**: Custom sort order (urgent > high > medium > low)

### Decisions Finalized

**D1: Database Schema Extensions**
- **Decision**: Add 4 columns to existing Task model
- **Columns**: rrule (text), priority (text), tags (text[]), due_at (timestamp)
- **Migration**: Alembic migration with default values
- **Rationale**: Minimal schema changes, backward compatible

**D2: rrule Validation Strategy**
- **Decision**: Validate rrule before saving to database
- **Implementation**: Try parsing with rrulestr(), reject if invalid
- **Error Handling**: Return 400 Bad Request with format example
- **Rationale**: Fail fast, prevent invalid data in database

**D3: Tag Sanitization Rules**
- **Decision**: Lowercase, alphanumeric + hyphens only
- **Implementation**: Regex validation `^[a-z0-9-]+$`
- **Limit**: Maximum 20 tags per task
- **Rationale**: Consistent format, prevent injection, reasonable limit

**D4: Search Implementation**
- **Decision**: Combine title, description, tags into single tsvector
- **Weighting**: Title (1.0), Description (0.5), Tags (0.3)
- **Ranking**: Use ts_rank() for relevance scoring
- **Rationale**: Single index, weighted relevance, standard PostgreSQL

**D5: Recurring Task Creation Flow**
- **Decision**: Recurring service consumes "completed" events
- **Logic**: Check rrule, calculate next occurrence, create new task
- **Limits**: Respect COUNT and UNTIL, max 365 instances
- **Rationale**: Event-driven, decoupled, scalable

## Phase 1: Design & Contracts

### Data Model Extensions

**Task Model Updates** (SQLModel):

```python
from sqlmodel import Field, SQLModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class Task(SQLModel, table=True):
    # Existing fields
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    description: Optional[str] = None
    completed: bool = False
    user_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # New fields for Phase V
    rrule: Optional[str] = None  # RFC 5545 recurrence rule
    priority: str = Field(default="medium")  # Enum: low, medium, high, urgent
    tags: List[str] = Field(default=[], sa_column=Column(ARRAY(String)))  # Array of tags
    due_at: Optional[datetime] = None  # Due date/time
    parent_task_id: Optional[int] = None  # For recurring task instances
    recurrence_count: int = 0  # Number of instances created
```

**Database Migration** (Alembic):

```python
def upgrade():
    # Add new columns
    op.add_column('task', sa.Column('rrule', sa.String(), nullable=True))
    op.add_column('task', sa.Column('priority', sa.String(), nullable=False, server_default='medium'))
    op.add_column('task', sa.Column('tags', sa.ARRAY(sa.String()), nullable=False, server_default='{}'))
    op.add_column('task', sa.Column('due_at', sa.DateTime(), nullable=True))
    op.add_column('task', sa.Column('parent_task_id', sa.Integer(), nullable=True))
    op.add_column('task', sa.Column('recurrence_count', sa.Integer(), nullable=False, server_default='0'))

    # Add foreign key for parent_task_id
    op.create_foreign_key('fk_task_parent', 'task', 'task', ['parent_task_id'], ['id'])

    # Add check constraint for priority
    op.create_check_constraint('ck_task_priority', 'task', "priority IN ('low', 'medium', 'high', 'urgent')")

    # Add GIN index for tags
    op.create_index('ix_task_tags', 'task', ['tags'], postgresql_using='gin')

    # Add tsvector column for full-text search
    op.add_column('task', sa.Column('search_vector', sa.dialects.postgresql.TSVECTOR(), nullable=True))

    # Create GIN index for search
    op.create_index('ix_task_search_vector', 'task', ['search_vector'], postgresql_using='gin')

    # Create trigger to update search_vector
    op.execute("""
        CREATE TRIGGER task_search_vector_update BEFORE INSERT OR UPDATE
        ON task FOR EACH ROW EXECUTE FUNCTION
        tsvector_update_trigger(search_vector, 'pg_catalog.english', title, description, tags);
    """)

def downgrade():
    op.drop_index('ix_task_search_vector')
    op.drop_column('task', 'search_vector')
    op.drop_index('ix_task_tags')
    op.drop_constraint('ck_task_priority', 'task')
    op.drop_constraint('fk_task_parent', 'task')
    op.drop_column('task', 'recurrence_count')
    op.drop_column('task', 'parent_task_id')
    op.drop_column('task', 'due_at')
    op.drop_column('task', 'tags')
    op.drop_column('task', 'priority')
    op.drop_column('task', 'rrule')
```

### API Contract Extensions

**MCP Tool Updates**:

**add_task** - Add new optional parameters:
```python
{
  "title": "string (required)",
  "description": "string (optional)",
  "rrule": "string (optional, RFC 5545 pattern)",
  "priority": "string (optional, default: medium)",
  "tags": "array of strings (optional)",
  "due_at": "ISO 8601 datetime (optional)"
}
```

**update_task** - Support updating new fields:
```python
{
  "task_id": "integer (required)",
  "title": "string (optional)",
  "description": "string (optional)",
  "rrule": "string (optional)",
  "priority": "string (optional)",
  "tags": "array of strings (optional)",
  "due_at": "ISO 8601 datetime (optional)"
}
```

**list_tasks** - Add filtering and sorting:
```python
{
  "status": "string (optional: pending, completed)",
  "priority": "array of strings (optional: low, medium, high, urgent)",
  "tags": "array of strings (optional, AND logic)",
  "due_date_filter": "string (optional: today, this_week, overdue, custom)",
  "due_date_start": "ISO 8601 datetime (optional, for custom range)",
  "due_date_end": "ISO 8601 datetime (optional, for custom range)",
  "search_query": "string (optional, full-text search)",
  "sort_by": "string (optional: priority, due_at, created_at)",
  "sort_order": "string (optional: asc, desc)"
}
```

**New Tool: search_tasks**:
```python
{
  "query": "string (required, search keywords)",
  "filters": {
    "priority": "array of strings (optional)",
    "tags": "array of strings (optional)",
    "due_date_filter": "string (optional)"
  }
}
```

### Validation Rules

**rrule Validation**:
```python
from dateutil.rrule import rrulestr

def validate_rrule(rrule_str: str) -> bool:
    try:
        rrulestr(rrule_str)
        return True
    except ValueError:
        return False
```

**Priority Validation**:
```python
VALID_PRIORITIES = ["low", "medium", "high", "urgent"]

def validate_priority(priority: str) -> bool:
    return priority in VALID_PRIORITIES
```

**Tag Validation**:
```python
import re

TAG_PATTERN = re.compile(r'^[a-z0-9-]+$')
MAX_TAGS = 20

def validate_tags(tags: List[str]) -> bool:
    if len(tags) > MAX_TAGS:
        return False
    return all(TAG_PATTERN.match(tag) for tag in tags)

def sanitize_tag(tag: str) -> str:
    return tag.lower().strip()
```

### Search Query Implementation

**Full-Text Search**:
```python
from sqlalchemy import func

def search_tasks(query: str, user_id: str):
    search_query = func.plainto_tsquery('english', query)

    results = session.query(Task).filter(
        Task.user_id == user_id,
        Task.search_vector.op('@@')(search_query)
    ).order_by(
        func.ts_rank(Task.search_vector, search_query).desc()
    ).all()

    return results
```

**Combined Filtering**:
```python
def filter_tasks(
    user_id: str,
    priority: Optional[List[str]] = None,
    tags: Optional[List[str]] = None,
    due_date_filter: Optional[str] = None,
    search_query: Optional[str] = None
):
    query = session.query(Task).filter(Task.user_id == user_id)

    if priority:
        query = query.filter(Task.priority.in_(priority))

    if tags:
        query = query.filter(Task.tags.op('&&')(tags))

    if due_date_filter == "today":
        today = datetime.utcnow().date()
        query = query.filter(func.date(Task.due_at) == today)
    elif due_date_filter == "this_week":
        week_start = datetime.utcnow().date()
        week_end = week_start + timedelta(days=7)
        query = query.filter(Task.due_at.between(week_start, week_end))
    elif due_date_filter == "overdue":
        now = datetime.utcnow()
        query = query.filter(Task.due_at < now, Task.completed == False)

    if search_query:
        search_tsquery = func.plainto_tsquery('english', search_query)
        query = query.filter(Task.search_vector.op('@@')(search_tsquery))
        query = query.order_by(func.ts_rank(Task.search_vector, search_tsquery).desc())

    return query.all()
```

## Phase 2: Implementation Tasks

### Task Breakdown

**Database Tasks**:
1. Create Alembic migration for schema extensions
2. Add Priority enum to Task model
3. Add rrule, tags, due_at columns to Task model
4. Add parent_task_id and recurrence_count columns
5. Create tsvector column and GIN index for search
6. Create trigger for automatic search_vector updates
7. Test migration on development database

**Validation Tasks**:
8. Implement rrule validation function
9. Implement priority validation function
10. Implement tag validation and sanitization
11. Add validation to MCP tool input schemas
12. Write unit tests for all validation functions

**MCP Tool Updates**:
13. Update add_task tool to accept new fields
14. Update update_task tool to support new fields
15. Update list_tasks tool with filtering and sorting
16. Create search_tasks tool for full-text search
17. Update complete_task to publish rrule in event
18. Write integration tests for updated tools

**Search Implementation**:
19. Implement full-text search query function
20. Implement combined filter query function
21. Add search ranking and highlighting
22. Optimize search performance with indexes
23. Write search integration tests

**Recurring Task Logic**:
24. Implement next occurrence calculation function
25. Implement COUNT limit checking
26. Implement UNTIL limit checking
27. Add recurrence logic to recurring service
28. Write unit tests for recurrence calculations

**Frontend Updates**:
29. Create priority selector component
30. Create tag input component with autocomplete
31. Create rrule pattern builder component
32. Create due date picker component
33. Create search bar component
34. Update task list with filtering UI
35. Write frontend component tests

**Documentation Tasks**:
36. Document rrule pattern examples
37. Document search query syntax
38. Document filtering and sorting options
39. Update API documentation
40. Create user guide for advanced features

### Dependencies Between Tasks
- Tasks 1-7 (Database) must complete before MCP tool updates
- Tasks 8-12 (Validation) can run in parallel with database
- Tasks 13-18 (MCP Tools) depend on database and validation
- Tasks 19-23 (Search) depend on database migration
- Tasks 24-28 (Recurring) depend on database and validation
- Tasks 29-35 (Frontend) depend on MCP tool updates
- Tasks 36-40 (Documentation) can run in parallel with implementation

### Estimated Complexity
- **Database**: Medium (schema changes, migration testing)
- **Validation**: Low (straightforward validation logic)
- **MCP Tools**: Medium (multiple tool updates, testing)
- **Search**: High (full-text search, ranking, optimization)
- **Recurring**: High (complex recurrence logic, edge cases)
- **Frontend**: High (multiple new components, UX design)
- **Documentation**: Medium (comprehensive examples needed)

## Next Steps

1. **Create ADR**: Document advanced features architecture decisions
2. **Run `/sp.tasks`**: Generate detailed task list with test cases
3. **Database Migration**: Create and test Alembic migration
4. **Validation Implementation**: Build validation functions with tests
5. **MCP Tool Updates**: Update tools to support new fields
6. **Search Implementation**: Build full-text search with PostgreSQL
7. **Recurring Logic**: Implement next occurrence calculation
8. **Frontend Components**: Build UI for advanced features
9. **Integration Testing**: Test complete feature end-to-end

## Success Criteria

- ✅ Database migration applied successfully
- ✅ All validation functions working with tests passing
- ✅ MCP tools support all new fields
- ✅ Full-text search returning relevant results
- ✅ Recurring tasks creating next instances automatically
- ✅ Priority sorting and filtering working
- ✅ Tag filtering with AND logic working
- ✅ Due date filters working correctly
- ✅ Frontend components functional and tested
- ✅ Documentation complete and accurate
- ✅ All integration tests passing
- ✅ Ready for production deployment

## Notes

- rrule validation prevents invalid patterns from entering database
- Tag sanitization ensures consistent format and prevents injection
- Full-text search uses PostgreSQL native features (no external service)
- Recurring task creation is event-driven (decoupled from completion)
- Priority enum ensures data integrity with database constraint
- Search ranking weights title higher than description and tags
- Maximum 365 recurring instances prevents infinite loops
- Frontend components should provide user-friendly rrule builder
