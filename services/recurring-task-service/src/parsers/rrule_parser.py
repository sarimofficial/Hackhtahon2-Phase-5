"""
rrule Parser Module for Recurring Task Service.

Parses RFC 5545 rrule patterns and calculates next occurrences using python-dateutil.
"""
import structlog
from datetime import datetime
from typing import Optional
from dateutil.rrule import rrulestr, rrule

logger = structlog.get_logger()


def parse_rrule(rrule_str: str, dtstart: datetime) -> rrule:
    """
    Parse RFC 5545 rrule string into rrule object.

    Args:
        rrule_str: RFC 5545 rrule pattern (e.g., "FREQ=DAILY;COUNT=5")
        dtstart: Start datetime for recurrence calculation

    Returns:
        Parsed rrule object

    Raises:
        ValueError: If rrule string is invalid or cannot be parsed
    """
    try:
        # Parse rrule string with start datetime
        parsed_rrule = rrulestr(rrule_str, dtstart=dtstart)
        logger.debug("rrule_parsed", rrule=rrule_str, dtstart=dtstart.isoformat())
        return parsed_rrule
    except Exception as e:
        logger.error("rrule_parse_failed", rrule=rrule_str, error=str(e))
        raise ValueError(f"Invalid rrule pattern: {rrule_str}") from e


def calculate_next_occurrence(parsed_rrule: rrule, after: datetime) -> datetime:
    """
    Calculate next occurrence after given datetime.

    Args:
        parsed_rrule: Parsed rrule object
        after: Calculate next occurrence after this datetime

    Returns:
        Next occurrence datetime

    Raises:
        ValueError: If no next occurrence exists (series ended)
    """
    try:
        # Calculate next occurrence after given datetime
        next_occurrence = parsed_rrule.after(after)

        if next_occurrence is None:
            raise ValueError("No next occurrence (series ended)")

        logger.debug(
            "next_occurrence_calculated",
            after=after.isoformat(),
            next_occurrence=next_occurrence.isoformat()
        )
        return next_occurrence
    except Exception as e:
        logger.error("next_occurrence_calculation_failed", error=str(e))
        raise ValueError("Failed to calculate next occurrence") from e


def should_create_next(
    parsed_rrule: rrule,
    recurrence_count: int,
    completed_at: datetime
) -> bool:
    """
    Determine if next instance should be created based on COUNT and UNTIL limits.

    COUNT takes precedence over UNTIL when both are specified.

    Args:
        parsed_rrule: Parsed rrule object
        recurrence_count: Current recurrence count (0-indexed)
        completed_at: Completion datetime of current instance

    Returns:
        True if next instance should be created, False if series ended
    """
    # Check COUNT limit first (takes precedence)
    if hasattr(parsed_rrule, '_count') and parsed_rrule._count is not None:
        if recurrence_count >= parsed_rrule._count:
            logger.info(
                "count_limit_reached",
                recurrence_count=recurrence_count,
                count_limit=parsed_rrule._count
            )
            return False

    # Check UNTIL limit
    if hasattr(parsed_rrule, '_until') and parsed_rrule._until is not None:
        try:
            # Calculate what the next occurrence would be
            next_occurrence = parsed_rrule.after(completed_at)

            if next_occurrence is None or next_occurrence > parsed_rrule._until:
                logger.info(
                    "until_limit_reached",
                    next_occurrence=next_occurrence.isoformat() if next_occurrence else None,
                    until_limit=parsed_rrule._until.isoformat()
                )
                return False
        except Exception as e:
            logger.error("until_check_failed", error=str(e))
            # If we can't calculate next occurrence, assume series ended
            return False

    # No limits reached, continue creating instances
    return True
