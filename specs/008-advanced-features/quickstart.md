# Advanced Task Features Quick Start Guide

**Feature**: Recurring Tasks, Priorities, Tags, and Search
**Last Updated**: 2026-02-06

## Prerequisites

- Backend running with SQLModel and PostgreSQL
- Database migration applied (adds rrule, priority, tags, due_at columns)
- python-dateutil library installed: `pip install python-dateutil`
- MCP tools updated to support new fields

## Quick Setup (10 Minutes)

### Step 1: Install Dependencies

```bash
cd backend
pip install python-dateutil
```

### Step 2: Run Database Migration

```bash
# Create migration
alembic revision --autogenerate -m "Add advanced task features"

# Review migration file in backend/migrations/versions/

# Apply migration
alembic upgrade head
```

### Step 3: Verify Schema Changes

```sql
-- Connect to database
psql "<connection-string>"

-- Check new columns
\d task

-- Expected columns:
-- rrule (text)
-- priority (text, default 'medium')
-- tags (text[])
-- due_at (timestamp)
-- parent_task_id (integer)
-- recurrence_count (integer, default 0)
-- search_vector (tsvector)
```

### Step 4: Test MCP Tools

**Create Task with Priority**:
```python
# Via MCP tool
add_task(
    title="High priority task",
    description="Important work",
    priority="high"
)
```

**Create Task with Tags**:
```python
add_task(
    title="Tagged task",
    description="Work project",
    tags=["work", "urgent", "project-x"]
)
```

**Create Recurring Task**:
```python
add_task(
    title="Daily standup",
    description="Team meeting",
    rrule="FREQ=DAILY;COUNT=5",
    due_at="2026-02-07T09:00:00Z"
)
```

## Feature Examples

### Recurring Tasks (rrule Patterns)

**Daily Recurrence**:
```python
# Every day for 5 days
rrule="FREQ=DAILY;COUNT=5"

# Every day until specific date
rrule="FREQ=DAILY;UNTIL=20261231T235959Z"
```

**Weekly Recurrence**:
```python
# Every Monday for 4 weeks
rrule="FREQ=WEEKLY;BYDAY=MO;COUNT=4"

# Every Monday, Wednesday, Friday
rrule="FREQ=WEEKLY;BYDAY=MO,WE,FR;COUNT=12"
```

**Monthly Recurrence**:
```python
# First day of month for 6 months
rrule="FREQ=MONTHLY;BYMONTHDAY=1;COUNT=6"

# Last Friday of month
rrule="FREQ=MONTHLY;BYDAY=-1FR;COUNT=12"
```

**Yearly Recurrence**:
```python
# Every January 1st for 5 years
rrule="FREQ=YEARLY;BYMONTH=1;BYMONTHDAY=1;COUNT=5"
```

### Priority Levels

**Available Priorities**:
- `low`: Low priority tasks
- `medium`: Default priority (if not specified)
- `high`: High priority tasks
- `urgent`: Urgent tasks requiring immediate attention

**Usage**:
```python
# Create urgent task
add_task(title="Fix production bug", priority="urgent")

# Update priority
update_task(task_id=123, priority="high")

# Filter by priority
list_tasks(priority=["high", "urgent"])

# Sort by priority (urgent > high > medium > low)
list_tasks(sort_by="priority", sort_order="desc")
```

### Tags

**Tag Rules**:
- Lowercase only
- Alphanumeric + hyphens
- Maximum 20 tags per task
- Example: `work`, `urgent`, `project-x`

**Usage**:
```python
# Add tags to task
add_task(
    title="Project task",
    tags=["work", "project-x", "backend"]
)

# Update tags
update_task(task_id=123, tags=["work", "frontend", "urgent"])

# Filter by single tag
list_tasks(tags=["work"])

# Filter by multiple tags (AND logic)
list_tasks(tags=["work", "urgent"])
```

### Full-Text Search

**Search Syntax**:
```python
# Search in title, description, and tags
search_tasks(query="meeting")

# Search with multiple words (AND logic)
search_tasks(query="project backend")

# Search with filters
search_tasks(
    query="urgent",
    filters={
        "priority": ["high", "urgent"],
        "tags": ["work"]
    }
)
```

**Search Ranking**:
- Title matches: Highest relevance (weight 1.0)
- Description matches: Medium relevance (weight 0.5)
- Tag matches: Lower relevance (weight 0.3)

### Due Date Filters

**Predefined Filters**:
```python
# Tasks due today
list_tasks(due_date_filter="today")

# Tasks due this week (next 7 days)
list_tasks(due_date_filter="this_week")

# Tasks due this month (next 30 days)
list_tasks(due_date_filter="this_month")

# Overdue tasks (due_at < now AND completed = false)
list_tasks(due_date_filter="overdue")
```

**Custom Date Range**:
```python
# Tasks due between specific dates
list_tasks(
    due_date_filter="custom",
    due_date_start="2026-02-01T00:00:00Z",
    due_date_end="2026-02-28T23:59:59Z"
)
```

### Combined Filtering

**Complex Queries**:
```python
# High priority work tasks due this week
list_tasks(
    priority=["high", "urgent"],
    tags=["work"],
    due_date_filter="this_week",
    sort_by="due_at",
    sort_order="asc"
)

# Search urgent tasks with specific tags
search_tasks(
    query="meeting",
    filters={
        "priority": ["urgent"],
        "tags": ["work", "team"],
        "due_date_filter": "today"
    }
)
```

## Testing Features

### Test Recurring Task Creation

**Step 1: Create Recurring Task**:
```python
task = add_task(
    title="Daily task",
    rrule="FREQ=DAILY;COUNT=3",
    due_at="2026-02-07T09:00:00Z"
)
# Returns: task_id = 1, recurrence_count = 0
```

**Step 2: Complete Task**:
```python
complete_task(task_id=1)
# Publishes "completed" event with rrule
```

**Step 3: Verify Next Instance Created**:
```python
# Recurring service consumes event and creates next instance
tasks = list_tasks()
# Should show 2 tasks:
# - task_id=1 (completed, recurrence_count=0)
# - task_id=2 (pending, recurrence_count=1, parent_task_id=1, due_at=2026-02-08T09:00:00Z)
```

**Step 4: Complete Remaining Instances**:
```python
complete_task(task_id=2)  # Creates task_id=3
complete_task(task_id=3)  # No more instances (COUNT=3 reached)
```

### Test Priority Sorting

```python
# Create tasks with different priorities
add_task(title="Task 1", priority="low")
add_task(title="Task 2", priority="urgent")
add_task(title="Task 3", priority="medium")
add_task(title="Task 4", priority="high")

# List sorted by priority (descending)
tasks = list_tasks(sort_by="priority", sort_order="desc")
# Expected order: urgent, high, medium, low
```

### Test Tag Filtering

```python
# Create tasks with tags
add_task(title="Task 1", tags=["work", "urgent"])
add_task(title="Task 2", tags=["work", "backend"])
add_task(title="Task 3", tags=["personal"])

# Filter by single tag
tasks = list_tasks(tags=["work"])
# Returns: Task 1, Task 2

# Filter by multiple tags (AND logic)
tasks = list_tasks(tags=["work", "urgent"])
# Returns: Task 1 only
```

### Test Full-Text Search

```python
# Create tasks with searchable content
add_task(title="Backend meeting", description="Discuss API design")
add_task(title="Frontend work", description="Update UI components")
add_task(title="Database optimization", tags=["backend", "performance"])

# Search by title
tasks = search_tasks(query="meeting")
# Returns: Backend meeting (highest rank)

# Search by description
tasks = search_tasks(query="API")
# Returns: Backend meeting

# Search by tag
tasks = search_tasks(query="backend")
# Returns: Backend meeting, Database optimization
```

## Troubleshooting

### rrule Validation Errors

**Error**: "Invalid rrule pattern"
```python
# Bad: Invalid frequency
rrule="FREQ=INVALID;COUNT=5"

# Good: Valid frequency
rrule="FREQ=DAILY;COUNT=5"
```

**Supported Frequencies**: DAILY, WEEKLY, MONTHLY, YEARLY

**Supported Parameters**: FREQ, INTERVAL, COUNT, UNTIL, BYDAY, BYMONTH, BYMONTHDAY

### Tag Validation Errors

**Error**: "Invalid tag format"
```python
# Bad: Uppercase, spaces, special characters
tags=["Work", "urgent task", "project@x"]

# Good: Lowercase, hyphens only
tags=["work", "urgent-task", "project-x"]
```

### Search Not Returning Results

**Check search_vector column**:
```sql
-- Verify search_vector is populated
SELECT id, title, search_vector FROM task LIMIT 5;

-- If NULL, trigger may not be working
-- Manually update:
UPDATE task SET search_vector =
  to_tsvector('english', title || ' ' || COALESCE(description, '') || ' ' || array_to_string(tags, ' '));
```

**Check GIN index**:
```sql
-- Verify index exists
\d task

-- If missing, create:
CREATE INDEX ix_task_search_vector ON task USING gin(search_vector);
```

### Recurring Tasks Not Creating

**Check event publishing**:
```python
# Verify "completed" event includes rrule
# Event should have: {"event_type": "completed", "task_data": {"rrule": "..."}}
```

**Check recurring service**:
```bash
# Verify recurring service is running
kubectl get pods -n todo -l app=recurring-service

# Check logs
kubectl logs <recurring-service-pod> -n todo
```

**Check next occurrence calculation**:
```python
from dateutil.rrule import rrulestr
from datetime import datetime

# Test calculation
rrule = rrulestr("FREQ=DAILY;COUNT=5", dtstart=datetime.utcnow())
next_occurrence = rrule.after(datetime.utcnow())
print(next_occurrence)  # Should show next day
```

## Performance Optimization

### Index Optimization

```sql
-- Ensure indexes exist
CREATE INDEX IF NOT EXISTS ix_task_priority ON task(priority);
CREATE INDEX IF NOT EXISTS ix_task_tags ON task USING gin(tags);
CREATE INDEX IF NOT EXISTS ix_task_due_at ON task(due_at);
CREATE INDEX IF NOT EXISTS ix_task_search_vector ON task USING gin(search_vector);

-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM task WHERE tags && ARRAY['work'];
```

### Search Performance

```sql
-- Update statistics for better query planning
ANALYZE task;

-- Vacuum to reclaim space
VACUUM ANALYZE task;
```

### Tag Autocomplete

```sql
-- Get most used tags
SELECT unnest(tags) as tag, COUNT(*) as count
FROM task
WHERE user_id = '<user-id>'
GROUP BY tag
ORDER BY count DESC
LIMIT 10;
```

## Best Practices

### Recurring Tasks
- ✅ Use COUNT for finite recurrence (e.g., "5 times")
- ✅ Use UNTIL for date-bounded recurrence (e.g., "until end of year")
- ✅ Set reasonable COUNT limits (max 365 instances)
- ✅ Test rrule patterns before deploying
- ❌ Don't create infinite recurrence (no COUNT or UNTIL)

### Priorities
- ✅ Use "urgent" sparingly (only for critical tasks)
- ✅ Default to "medium" for most tasks
- ✅ Review and adjust priorities regularly
- ✅ Sort by priority for daily task lists

### Tags
- ✅ Use consistent tag naming (lowercase, hyphens)
- ✅ Limit to 5-10 tags per task for usability
- ✅ Create tag taxonomy (work, personal, project names)
- ✅ Use tag autocomplete to maintain consistency
- ❌ Don't create too many unique tags (hard to manage)

### Search
- ✅ Use specific keywords for better results
- ✅ Combine search with filters for precision
- ✅ Check search ranking to understand relevance
- ✅ Update search_vector regularly (automatic via trigger)

## Next Steps

1. **Frontend Integration**: Build UI components for advanced features
2. **Event-Driven Integration**: Deploy recurring service for automatic task creation
3. **User Testing**: Gather feedback on rrule patterns and search
4. **Performance Monitoring**: Track search query performance
5. **Documentation**: Create user guide with rrule examples

## Resources

- [RFC 5545 (iCalendar)](https://tools.ietf.org/html/rfc5545)
- [python-dateutil Documentation](https://dateutil.readthedocs.io/)
- [PostgreSQL Full-Text Search](https://www.postgresql.org/docs/current/textsearch.html)
- [PostgreSQL Array Types](https://www.postgresql.org/docs/current/arrays.html)
