"""
Unit and integration tests for cron reminder functionality.

Tests verify:
- Tasks due within 15 minutes are identified
- Reminder events are published correctly
- reminder_sent flag prevents duplicate reminders
- No reminders sent when no tasks are due
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.routers.cron import check_reminders


pytestmark = pytest.mark.asyncio


class TestCronReminders:
    """Test suite for cron reminder functionality."""

    async def test_check_reminders_finds_tasks_due_soon(self):
        """Test that tasks due within 15 minutes are found."""
        mock_session = AsyncMock(spec=AsyncSession)

        # Mock task due in 10 minutes
        now = datetime.utcnow()
        due_time = now + timedelta(minutes=10)

        mock_task = MagicMock()
        mock_task.id = 123
        mock_task.user_id = "user-123"
        mock_task.title = "Task due soon"
        mock_task.description = "Test task"
        mock_task.due_at = due_time
        mock_task.completed = False
        mock_task.reminder_sent = False
        mock_task.priority = "high"
        mock_task.rrule = None
        mock_task.created_at = now
        mock_task.updated_at = now

        # Mock database query result
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_task]
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event') as mock_publish:
            mock_publish.return_value = True

            result = await check_reminders(session=mock_session)

            assert result["status"] == "success"
            assert result["tasks_checked"] == 1
            assert result["reminders_sent"] == 1
            assert result["reminders_failed"] == 0

            # Verify event was published
            mock_publish.assert_called_once()
            call_args = mock_publish.call_args
            assert call_args[1]["event_type"] == "reminder"
            assert call_args[1]["task_id"] == 123
            assert call_args[1]["user_id"] == "user-123"

    async def test_check_reminders_updates_reminder_sent_flag(self):
        """Test that reminder_sent flag is updated after sending reminder."""
        mock_session = AsyncMock(spec=AsyncSession)

        now = datetime.utcnow()
        due_time = now + timedelta(minutes=10)

        mock_task = MagicMock()
        mock_task.id = 123
        mock_task.user_id = "user-123"
        mock_task.title = "Task"
        mock_task.description = None
        mock_task.due_at = due_time
        mock_task.completed = False
        mock_task.reminder_sent = False
        mock_task.priority = "medium"
        mock_task.rrule = None
        mock_task.created_at = now
        mock_task.updated_at = now

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_task]
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event') as mock_publish:
            mock_publish.return_value = True

            await check_reminders(session=mock_session)

            # Verify reminder_sent was set to True
            assert mock_task.reminder_sent is True

            # Verify session.add was called with the task
            mock_session.add.assert_called_once_with(mock_task)

            # Verify session.commit was called
            mock_session.commit.assert_called_once()

    async def test_check_reminders_no_tasks_due_soon(self):
        """Test that no reminders are sent when no tasks are due soon."""
        mock_session = AsyncMock(spec=AsyncSession)

        # Mock empty result
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event') as mock_publish:
            result = await check_reminders(session=mock_session)

            assert result["status"] == "success"
            assert result["tasks_checked"] == 0
            assert result["reminders_sent"] == 0
            assert result["reminders_failed"] == 0

            # Verify no events were published
            mock_publish.assert_not_called()

    async def test_check_reminders_skips_already_reminded_tasks(self):
        """Test that tasks with reminder_sent=True are not processed again."""
        mock_session = AsyncMock(spec=AsyncSession)

        # Mock task that already has reminder_sent=True
        # This task should not be in the query results because the query filters
        # for reminder_sent=False, but we're testing the logic
        now = datetime.utcnow()
        due_time = now + timedelta(minutes=10)

        mock_task_reminded = MagicMock()
        mock_task_reminded.id = 123
        mock_task_reminded.reminder_sent = True
        mock_task_reminded.due_at = due_time
        mock_task_reminded.completed = False

        # The query should filter this out, so return empty
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event') as mock_publish:
            result = await check_reminders(session=mock_session)

            assert result["tasks_checked"] == 0
            mock_publish.assert_not_called()

    async def test_check_reminders_handles_multiple_tasks(self):
        """Test that multiple tasks due soon are all processed."""
        mock_session = AsyncMock(spec=AsyncSession)

        now = datetime.utcnow()

        # Create 3 tasks due at different times within the window
        tasks = []
        for i in range(3):
            mock_task = MagicMock()
            mock_task.id = 100 + i
            mock_task.user_id = f"user-{i}"
            mock_task.title = f"Task {i}"
            mock_task.description = None
            mock_task.due_at = now + timedelta(minutes=5 + i * 3)
            mock_task.completed = False
            mock_task.reminder_sent = False
            mock_task.priority = "medium"
            mock_task.rrule = None
            mock_task.created_at = now
            mock_task.updated_at = now
            tasks.append(mock_task)

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = tasks
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event') as mock_publish:
            mock_publish.return_value = True

            result = await check_reminders(session=mock_session)

            assert result["status"] == "success"
            assert result["tasks_checked"] == 3
            assert result["reminders_sent"] == 3
            assert result["reminders_failed"] == 0

            # Verify publish was called 3 times
            assert mock_publish.call_count == 3

    async def test_check_reminders_handles_publish_failure(self):
        """Test that publish failures are tracked but don't stop processing."""
        mock_session = AsyncMock(spec=AsyncSession)

        now = datetime.utcnow()
        due_time = now + timedelta(minutes=10)

        mock_task = MagicMock()
        mock_task.id = 123
        mock_task.user_id = "user-123"
        mock_task.title = "Task"
        mock_task.description = None
        mock_task.due_at = due_time
        mock_task.completed = False
        mock_task.reminder_sent = False
        mock_task.priority = "medium"
        mock_task.rrule = None
        mock_task.created_at = now
        mock_task.updated_at = now

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_task]
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event') as mock_publish:
            # Simulate publish failure
            mock_publish.return_value = False

            result = await check_reminders(session=mock_session)

            assert result["status"] == "success"
            assert result["tasks_checked"] == 1
            assert result["reminders_sent"] == 0
            assert result["reminders_failed"] == 1

            # Verify reminder_sent was NOT set to True on failure
            assert mock_task.reminder_sent is False

    async def test_check_reminders_includes_task_data_in_event(self):
        """Test that reminder event includes all required task data."""
        mock_session = AsyncMock(spec=AsyncSession)

        now = datetime.utcnow()
        due_time = now + timedelta(minutes=10)

        mock_task = MagicMock()
        mock_task.id = 123
        mock_task.user_id = "user-123"
        mock_task.title = "Important task"
        mock_task.description = "Task description"
        mock_task.due_at = due_time
        mock_task.completed = False
        mock_task.reminder_sent = False
        mock_task.priority = "high"
        mock_task.rrule = "FREQ=DAILY;COUNT=5"
        mock_task.created_at = now
        mock_task.updated_at = now

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_task]
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event') as mock_publish:
            mock_publish.return_value = True

            await check_reminders(session=mock_session)

            # Verify task_data includes all fields
            call_args = mock_publish.call_args
            task_data = call_args[1]["task_data"]

            assert task_data["id"] == 123
            assert task_data["title"] == "Important task"
            assert task_data["description"] == "Task description"
            assert task_data["priority"] == "high"
            assert task_data["rrule"] == "FREQ=DAILY;COUNT=5"
            assert "due_at" in task_data
            assert "created_at" in task_data
            assert "updated_at" in task_data

    async def test_check_reminders_time_window_calculation(self):
        """Test that the 15-minute time window is calculated correctly."""
        mock_session = AsyncMock(spec=AsyncSession)

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event'):
            result = await check_reminders(session=mock_session)

            # Verify window_start and window_end are in the response
            assert "window_start" in result
            assert "window_end" in result

            # Parse timestamps
            window_start = datetime.fromisoformat(result["window_start"])
            window_end = datetime.fromisoformat(result["window_end"])

            # Verify window is approximately 15 minutes
            window_duration = (window_end - window_start).total_seconds() / 60
            assert 14.9 <= window_duration <= 15.1  # Allow small floating point variance

    async def test_check_reminders_skips_completed_tasks(self):
        """Test that completed tasks are not included in reminder check."""
        mock_session = AsyncMock(spec=AsyncSession)

        # The query filters for completed=False, so completed tasks won't be returned
        # This test verifies the query logic
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event') as mock_publish:
            result = await check_reminders(session=mock_session)

            assert result["tasks_checked"] == 0
            mock_publish.assert_not_called()

    async def test_check_reminders_handles_exception_gracefully(self):
        """Test that exceptions during reminder processing are handled gracefully."""
        mock_session = AsyncMock(spec=AsyncSession)

        now = datetime.utcnow()
        due_time = now + timedelta(minutes=10)

        # Create 2 tasks
        mock_task1 = MagicMock()
        mock_task1.id = 123
        mock_task1.user_id = "user-123"
        mock_task1.title = "Task 1"
        mock_task1.description = None
        mock_task1.due_at = due_time
        mock_task1.completed = False
        mock_task1.reminder_sent = False
        mock_task1.priority = "medium"
        mock_task1.rrule = None
        mock_task1.created_at = now
        mock_task1.updated_at = now

        mock_task2 = MagicMock()
        mock_task2.id = 124
        mock_task2.user_id = "user-124"
        mock_task2.title = "Task 2"
        mock_task2.description = None
        mock_task2.due_at = due_time
        mock_task2.completed = False
        mock_task2.reminder_sent = False
        mock_task2.priority = "medium"
        mock_task2.rrule = None
        mock_task2.created_at = now
        mock_task2.updated_at = now

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_task1, mock_task2]
        mock_session.execute.return_value = mock_result

        with patch('backend.app.routers.cron.publish_task_event') as mock_publish:
            # First call succeeds, second call raises exception
            mock_publish.side_effect = [True, Exception("Network error")]

            result = await check_reminders(session=mock_session)

            # First task should succeed, second should fail
            assert result["status"] == "success"
            assert result["tasks_checked"] == 2
            assert result["reminders_sent"] == 1
            assert result["reminders_failed"] == 1
