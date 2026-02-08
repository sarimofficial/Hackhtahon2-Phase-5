"""
Configuration for Reminder Cron

Centralized configuration for reminder thresholds and schedules.
"""
from datetime import timedelta
from typing import Dict, Any

# Reminder threshold - how far in advance to send reminders
REMINDER_THRESHOLD_MINUTES = 15  # Default: 15 minutes before due

# Alternative thresholds for different reminder types
REMINDER_THRESHOLDS = {
    "urgent": timedelta(minutes=5),      # 5 minutes before
    "normal": timedelta(minutes=15),     # 15 minutes before
    "advance": timedelta(hours=1),       # 1 hour before
    "daily": timedelta(hours=24),        # 1 day before
}

# Cron schedule configurations
CRON_SCHEDULES = {
    "frequent": "*/5 * * * *",    # Every 5 minutes (default)
    "moderate": "*/15 * * * *",   # Every 15 minutes
    "hourly": "0 * * * *",        # Every hour
    "business_hours": "*/5 9-17 * * 1-5",  # Every 5 min, 9am-5pm, weekdays
}

# Dapr configuration
DAPR_CONFIG = {
    "http_port": 3500,
    "pubsub_name": "kafka-pubsub",
    "reminder_topic": "task-reminders",
    "binding_name": "reminder-cron",
}

# Database query configuration
QUERY_CONFIG = {
    "batch_size": 100,  # Max tasks to process per cron trigger
    "exclude_completed": True,
    "require_due_date": True,
}


def get_reminder_threshold(threshold_type: str = "normal") -> timedelta:
    """
    Get reminder threshold by type.

    Args:
        threshold_type: Type of threshold (urgent, normal, advance, daily)

    Returns:
        timedelta representing the threshold
    """
    return REMINDER_THRESHOLDS.get(threshold_type, REMINDER_THRESHOLDS["normal"])


def get_cron_schedule(schedule_type: str = "frequent") -> str:
    """
    Get cron schedule by type.

    Args:
        schedule_type: Type of schedule (frequent, moderate, hourly, business_hours)

    Returns:
        Cron expression string
    """
    return CRON_SCHEDULES.get(schedule_type, CRON_SCHEDULES["frequent"])
