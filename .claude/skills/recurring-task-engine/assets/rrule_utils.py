"""
Recurring Task Engine - rrule utilities

Handles parsing and calculating next occurrences for recurring tasks.
"""
from datetime import datetime, timezone
from typing import Optional
from dateutil.rrule import rrulestr, rrule


def parse_rrule(rrule_string: str, dtstart: Optional[datetime] = None) -> rrule:
    """
    Parse an rrule string into an rrule object.

    Args:
        rrule_string: RFC 5545 rrule string (e.g., "FREQ=DAILY;INTERVAL=1")
        dtstart: Start datetime for the recurrence (defaults to now)

    Returns:
        rrule object for calculating occurrences

    Example:
        >>> rule = parse_rrule("FREQ=DAILY;INTERVAL=1")
        >>> next_occurrence = rule.after(datetime.now())
    """
    if dtstart is None:
        dtstart = datetime.now(timezone.utc)

    # Parse the rrule string with dtstart
    return rrulestr(rrule_string, dtstart=dtstart)


def calculate_next_occurrence(
    rrule_string: str,
    completed_at: datetime,
    original_due_date: Optional[datetime] = None
) -> Optional[datetime]:
    """
    Calculate the next occurrence of a recurring task after completion.

    Args:
        rrule_string: RFC 5545 rrule string
        completed_at: When the task was completed
        original_due_date: Original due date of the completed task

    Returns:
        Next occurrence datetime, or None if no more occurrences

    Example:
        >>> next_due = calculate_next_occurrence(
        ...     "FREQ=WEEKLY;BYDAY=MO,WE,FR",
        ...     datetime(2024, 1, 15, 10, 0),
        ...     datetime(2024, 1, 15, 10, 0)
        ... )
    """
    # Use original due date as dtstart if available, otherwise use completed_at
    dtstart = original_due_date or completed_at

    try:
        rule = parse_rrule(rrule_string, dtstart=dtstart)

        # Get the next occurrence after the completion time
        next_occurrence = rule.after(completed_at, inc=False)

        return next_occurrence
    except Exception as e:
        # Log error and return None if rrule is invalid
        print(f"Error calculating next occurrence: {e}")
        return None


def validate_rrule(rrule_string: str) -> bool:
    """
    Validate an rrule string.

    Args:
        rrule_string: RFC 5545 rrule string to validate

    Returns:
        True if valid, False otherwise

    Example:
        >>> validate_rrule("FREQ=DAILY;INTERVAL=1")
        True
        >>> validate_rrule("INVALID")
        False
    """
    try:
        parse_rrule(rrule_string)
        return True
    except Exception:
        return False


# Common rrule patterns for reference
COMMON_PATTERNS = {
    "daily": "FREQ=DAILY;INTERVAL=1",
    "weekly": "FREQ=WEEKLY;INTERVAL=1",
    "biweekly": "FREQ=WEEKLY;INTERVAL=2",
    "monthly": "FREQ=MONTHLY;INTERVAL=1",
    "yearly": "FREQ=YEARLY;INTERVAL=1",
    "weekdays": "FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR",
    "weekends": "FREQ=WEEKLY;BYDAY=SA,SU",
}
