"""
Unit tests for TaskEvent schema validation.

Tests all validation rules for the TaskEvent Pydantic model including:
- Event type validation
- Task ID validation (positive integer)
- Correlation ID validation (UUID v4 format)
- Timestamp validation (ISO 8601 format)
"""

import pytest
from datetime import datetime
from pydantic import ValidationError

from backend.src.events.schema import TaskEvent


class TestTaskEventSchema:
    """Test suite for TaskEvent schema validation."""

    def test_valid_event_created(self):
        """Test creating a valid 'created' event."""
        event = TaskEvent(
            event_type="created",
            task_id=123,
            user_id="user-uuid-123",
            task_data={"title": "Test task", "completed": False},
            timestamp="2026-02-07T10:30:00Z",
            correlation_id="550e8400-e29b-41d4-a716-446655440000",
            version="1.0"
        )
        assert event.event_type == "created"
        assert event.task_id == 123
        assert event.user_id == "user-uuid-123"
        assert event.version == "1.0"

    def test_valid_event_all_types(self):
        """Test all valid event types."""
        valid_types = ["created", "updated", "completed", "deleted", "reminder"]
        for event_type in valid_types:
            event = TaskEvent(
                event_type=event_type,
                task_id=1,
                user_id="user-1",
                task_data={},
                timestamp="2026-02-07T10:30:00Z",
                correlation_id="550e8400-e29b-41d4-a716-446655440000"
            )
            assert event.event_type == event_type

    def test_invalid_event_type(self):
        """Test that invalid event_type raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            TaskEvent(
                event_type="invalid_type",
                task_id=1,
                user_id="user-1",
                task_data={},
                timestamp="2026-02-07T10:30:00Z",
                correlation_id="550e8400-e29b-41d4-a716-446655440000"
            )
        assert "event_type" in str(exc_info.value)

    def test_task_id_positive_integer(self):
        """Test that task_id must be a positive integer."""
        # Valid positive integer
        event = TaskEvent(
            event_type="created",
            task_id=999,
            user_id="user-1",
            task_data={},
            timestamp="2026-02-07T10:30:00Z",
            correlation_id="550e8400-e29b-41d4-a716-446655440000"
        )
        assert event.task_id == 999

    def test_task_id_zero_invalid(self):
        """Test that task_id=0 raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            TaskEvent(
                event_type="created",
                task_id=0,
                user_id="user-1",
                task_data={},
                timestamp="2026-02-07T10:30:00Z",
                correlation_id="550e8400-e29b-41d4-a716-446655440000"
            )
        assert "task_id" in str(exc_info.value)

    def test_task_id_negative_invalid(self):
        """Test that negative task_id raises ValidationError."""
        with pytest.raises(ValidationError) as exc_info:
            TaskEvent(
                event_type="created",
                task_id=-5,
                user_id="user-1",
                task_data={},
                timestamp="2026-02-07T10:30:00Z",
                correlation_id="550e8400-e29b-41d4-a716-446655440000"
            )
        assert "task_id" in str(exc_info.value)

    def test_correlation_id_valid_uuid_v4(self):
        """Test that valid UUID v4 correlation_id is accepted."""
        valid_uuids = [
            "550e8400-e29b-41d4-a716-446655440000",
            "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
            "f47ac10b-58cc-4372-a567-0e02b2c3d479"
        ]
        for uuid in valid_uuids:
            event = TaskEvent(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data={},
                timestamp="2026-02-07T10:30:00Z",
                correlation_id=uuid
            )
            assert event.correlation_id == uuid

    def test_correlation_id_invalid_format(self):
        """Test that invalid correlation_id format raises ValidationError."""
        invalid_uuids = [
            "not-a-uuid",
            "12345",
            "550e8400-e29b-41d4-a716",  # Too short
            "550e8400-e29b-41d4-a716-446655440000-extra",  # Too long
            ""
        ]
        for invalid_uuid in invalid_uuids:
            with pytest.raises(ValidationError) as exc_info:
                TaskEvent(
                    event_type="created",
                    task_id=1,
                    user_id="user-1",
                    task_data={},
                    timestamp="2026-02-07T10:30:00Z",
                    correlation_id=invalid_uuid
                )
            assert "correlation_id" in str(exc_info.value)

    def test_timestamp_valid_iso8601(self):
        """Test that valid ISO 8601 timestamps are accepted."""
        valid_timestamps = [
            "2026-02-07T10:30:00Z",
            "2026-02-07T10:30:00.123456Z",
            "2026-02-07T10:30:00+00:00",
            "2026-02-07T10:30:00.123456+00:00"
        ]
        for timestamp in valid_timestamps:
            event = TaskEvent(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data={},
                timestamp=timestamp,
                correlation_id="550e8400-e29b-41d4-a716-446655440000"
            )
            assert event.timestamp == timestamp

    def test_timestamp_invalid_format(self):
        """Test that invalid timestamp format raises ValidationError."""
        invalid_timestamps = [
            "not-a-timestamp",
            "2026-02-07",  # Date only
            "10:30:00",  # Time only
            "2026/02/07 10:30:00",  # Wrong format
            ""
        ]
        for invalid_timestamp in invalid_timestamps:
            with pytest.raises(ValidationError) as exc_info:
                TaskEvent(
                    event_type="created",
                    task_id=1,
                    user_id="user-1",
                    task_data={},
                    timestamp=invalid_timestamp,
                    correlation_id="550e8400-e29b-41d4-a716-446655440000"
                )
            assert "timestamp" in str(exc_info.value)

    def test_user_id_required(self):
        """Test that user_id is required."""
        with pytest.raises(ValidationError) as exc_info:
            TaskEvent(
                event_type="created",
                task_id=1,
                task_data={},
                timestamp="2026-02-07T10:30:00Z",
                correlation_id="550e8400-e29b-41d4-a716-446655440000"
            )
        assert "user_id" in str(exc_info.value)

    def test_user_id_non_empty(self):
        """Test that user_id cannot be empty string."""
        with pytest.raises(ValidationError) as exc_info:
            TaskEvent(
                event_type="created",
                task_id=1,
                user_id="",
                task_data={},
                timestamp="2026-02-07T10:30:00Z",
                correlation_id="550e8400-e29b-41d4-a716-446655440000"
            )
        assert "user_id" in str(exc_info.value)

    def test_task_data_required(self):
        """Test that task_data is required."""
        with pytest.raises(ValidationError) as exc_info:
            TaskEvent(
                event_type="created",
                task_id=1,
                user_id="user-1",
                timestamp="2026-02-07T10:30:00Z",
                correlation_id="550e8400-e29b-41d4-a716-446655440000"
            )
        assert "task_data" in str(exc_info.value)

    def test_task_data_complex_object(self):
        """Test that task_data can contain complex nested objects."""
        complex_task_data = {
            "title": "Complex task",
            "description": "Task with nested data",
            "completed": False,
            "priority": "high",
            "tags": ["work", "urgent"],
            "metadata": {
                "created_by": "user-1",
                "project": "Phase V"
            },
            "due_at": "2026-02-10T15:00:00Z",
            "rrule": "FREQ=DAILY;COUNT=5"
        }
        event = TaskEvent(
            event_type="created",
            task_id=1,
            user_id="user-1",
            task_data=complex_task_data,
            timestamp="2026-02-07T10:30:00Z",
            correlation_id="550e8400-e29b-41d4-a716-446655440000"
        )
        assert event.task_data == complex_task_data

    def test_version_defaults_to_1_0(self):
        """Test that version defaults to '1.0' if not provided."""
        event = TaskEvent(
            event_type="created",
            task_id=1,
            user_id="user-1",
            task_data={},
            timestamp="2026-02-07T10:30:00Z",
            correlation_id="550e8400-e29b-41d4-a716-446655440000"
        )
        assert event.version == "1.0"

    def test_version_can_be_overridden(self):
        """Test that version can be explicitly set."""
        event = TaskEvent(
            event_type="created",
            task_id=1,
            user_id="user-1",
            task_data={},
            timestamp="2026-02-07T10:30:00Z",
            correlation_id="550e8400-e29b-41d4-a716-446655440000",
            version="2.0"
        )
        assert event.version == "2.0"
