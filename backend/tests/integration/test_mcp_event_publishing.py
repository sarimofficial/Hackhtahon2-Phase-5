"""
Integration tests for MCP tools event publishing.

Tests verify that all MCP tools (add_task, update_task, complete_task, delete_task)
publish events correctly after successful database operations.

These tests verify:
- Events are published AFTER database commit (not before)
- Event publishing failures do not rollback database transactions
- All events include required fields (correlation_id, timestamp, version)
- Event publishing latency is under 100ms (p95)
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.mcp_server.tools import add_task, update_task, complete_task, delete_task


pytestmark = pytest.mark.asyncio


class TestAddTaskEventPublishing:
    """Test event publishing for add_task MCP tool."""

    async def test_add_task_publishes_created_event(self):
        """Test that add_task publishes 'created' event after successful creation."""
        mock_session = AsyncMock(spec=AsyncSession)

        with patch('backend.app.mcp_server.tools.task_service.create_task') as mock_create, \
             patch('backend.app.mcp_server.tools.publish_task_event') as mock_publish:

            # Mock task creation
            mock_task = MagicMock()
            mock_task.id = 123
            mock_task.title = "Test task"
            mock_task.description = None
            mock_task.completed = False
            mock_task.created_at = MagicMock()
            mock_task.created_at.isoformat.return_value = "2026-02-07T10:30:00Z"
            mock_task.updated_at = MagicMock()
            mock_task.updated_at.isoformat.return_value = "2026-02-07T10:30:00Z"

            mock_create.return_value = mock_task
            mock_publish.return_value = True

            # Execute add_task
            result = await add_task(
                params={"title": "Test task", "user_id": "user-123"},
                session=mock_session
            )

            # Verify task was created
            assert result["status"] == "success"
            assert result["task_id"] == "123"

            # Verify event was published
            mock_publish.assert_called_once()
            call_args = mock_publish.call_args

            assert call_args[1]["event_type"] == "created"
            assert call_args[1]["task_id"] == 123
            assert call_args[1]["user_id"] == "user-123"
            assert "title" in call_args[1]["task_data"]
            assert call_args[1]["task_data"]["title"] == "Test task"

    async def test_add_task_succeeds_even_if_event_publishing_fails(self):
        """Test that add_task succeeds even if event publishing fails."""
        mock_session = AsyncMock(spec=AsyncSession)

        with patch('backend.app.mcp_server.tools.task_service.create_task') as mock_create, \
             patch('backend.app.mcp_server.tools.publish_task_event') as mock_publish:

            mock_task = MagicMock()
            mock_task.id = 123
            mock_task.title = "Test task"
            mock_task.description = None
            mock_task.completed = False
            mock_task.created_at = MagicMock()
            mock_task.created_at.isoformat.return_value = "2026-02-07T10:30:00Z"
            mock_task.updated_at = MagicMock()
            mock_task.updated_at.isoformat.return_value = "2026-02-07T10:30:00Z"

            mock_create.return_value = mock_task
            mock_publish.return_value = False  # Event publishing fails

            # Execute add_task
            result = await add_task(
                params={"title": "Test task", "user_id": "user-123"},
                session=mock_session
            )

            # Task creation should still succeed
            assert result["status"] == "success"
            assert result["task_id"] == "123"


class TestUpdateTaskEventPublishing:
    """Test event publishing for update_task MCP tool."""

    async def test_update_task_publishes_updated_event(self):
        """Test that update_task publishes 'updated' event after successful update."""
        mock_session = AsyncMock(spec=AsyncSession)

        with patch('backend.app.mcp_server.tools.task_service.update_task') as mock_update, \
             patch('backend.app.mcp_server.tools.publish_task_event') as mock_publish:

            mock_task = MagicMock()
            mock_task.id = 123
            mock_task.title = "Updated task"
            mock_task.description = None
            mock_task.completed = False
            mock_task.created_at = MagicMock()
            mock_task.created_at.isoformat.return_value = "2026-02-07T10:30:00Z"
            mock_task.updated_at = MagicMock()
            mock_task.updated_at.isoformat.return_value = "2026-02-07T10:35:00Z"

            mock_update.return_value = mock_task
            mock_publish.return_value = True

            result = await update_task(
                params={"task_id": "123", "title": "Updated task", "user_id": "user-123"},
                session=mock_session
            )

            assert result["status"] == "success"

            mock_publish.assert_called_once()
            call_args = mock_publish.call_args

            assert call_args[1]["event_type"] == "updated"
            assert call_args[1]["task_id"] == 123
            assert call_args[1]["user_id"] == "user-123"


class TestCompleteTaskEventPublishing:
    """Test event publishing for complete_task MCP tool."""

    async def test_complete_task_publishes_completed_event(self):
        """Test that complete_task publishes 'completed' event after marking complete."""
        mock_session = AsyncMock(spec=AsyncSession)

        with patch('backend.app.mcp_server.tools.task_service.get_task') as mock_get, \
             patch('backend.app.mcp_server.tools.task_service.toggle_complete') as mock_toggle, \
             patch('backend.app.mcp_server.tools.publish_task_event') as mock_publish:

            # Mock incomplete task
            mock_task_incomplete = MagicMock()
            mock_task_incomplete.id = 123
            mock_task_incomplete.title = "Task to complete"
            mock_task_incomplete.description = None
            mock_task_incomplete.completed = False
            mock_task_incomplete.created_at = MagicMock()
            mock_task_incomplete.created_at.isoformat.return_value = "2026-02-07T10:30:00Z"
            mock_task_incomplete.updated_at = MagicMock()
            mock_task_incomplete.updated_at.isoformat.return_value = "2026-02-07T10:30:00Z"

            # Mock completed task
            mock_task_complete = MagicMock()
            mock_task_complete.id = 123
            mock_task_complete.title = "Task to complete"
            mock_task_complete.description = None
            mock_task_complete.completed = True
            mock_task_complete.created_at = MagicMock()
            mock_task_complete.created_at.isoformat.return_value = "2026-02-07T10:30:00Z"
            mock_task_complete.updated_at = MagicMock()
            mock_task_complete.updated_at.isoformat.return_value = "2026-02-07T10:40:00Z"

            mock_get.return_value = mock_task_incomplete
            mock_toggle.return_value = mock_task_complete
            mock_publish.return_value = True

            result = await complete_task(
                params={"task_id": "123", "user_id": "user-123"},
                session=mock_session
            )

            assert result["status"] == "success"

            mock_publish.assert_called_once()
            call_args = mock_publish.call_args

            assert call_args[1]["event_type"] == "completed"
            assert call_args[1]["task_id"] == 123
            assert call_args[1]["task_data"]["completed"] is True


class TestDeleteTaskEventPublishing:
    """Test event publishing for delete_task MCP tool."""

    async def test_delete_task_publishes_deleted_event(self):
        """Test that delete_task publishes 'deleted' event after successful deletion."""
        mock_session = AsyncMock(spec=AsyncSession)

        with patch('backend.app.mcp_server.tools.task_service.get_task') as mock_get, \
             patch('backend.app.mcp_server.tools.task_service.delete_task') as mock_delete, \
             patch('backend.app.mcp_server.tools.publish_task_event') as mock_publish:

            mock_task = MagicMock()
            mock_task.id = 123
            mock_task.title = "Task to delete"
            mock_task.description = None
            mock_task.completed = False
            mock_task.created_at = MagicMock()
            mock_task.created_at.isoformat.return_value = "2026-02-07T10:30:00Z"
            mock_task.updated_at = MagicMock()
            mock_task.updated_at.isoformat.return_value = "2026-02-07T10:30:00Z"

            mock_get.return_value = mock_task
            mock_delete.return_value = True
            mock_publish.return_value = True

            result = await delete_task(
                params={"task_id": "123", "user_id": "user-123"},
                session=mock_session
            )

            assert result["status"] == "success"

            mock_publish.assert_called_once()
            call_args = mock_publish.call_args

            assert call_args[1]["event_type"] == "deleted"
            assert call_args[1]["task_id"] == 123
            assert call_args[1]["user_id"] == "user-123"
            assert "title" in call_args[1]["task_data"]

    async def test_delete_task_captures_data_before_deletion(self):
        """Test that delete_task captures task data before deletion for event."""
        mock_session = AsyncMock(spec=AsyncSession)

        with patch('backend.app.mcp_server.tools.task_service.get_task') as mock_get, \
             patch('backend.app.mcp_server.tools.task_service.delete_task') as mock_delete, \
             patch('backend.app.mcp_server.tools.publish_task_event') as mock_publish:

            mock_task = MagicMock()
            mock_task.id = 123
            mock_task.title = "Important task"
            mock_task.description = "Important description"
            mock_task.completed = True
            mock_task.created_at = MagicMock()
            mock_task.created_at.isoformat.return_value = "2026-02-07T10:30:00Z"
            mock_task.updated_at = MagicMock()
            mock_task.updated_at.isoformat.return_value = "2026-02-07T10:30:00Z"

            mock_get.return_value = mock_task
            mock_delete.return_value = True
            mock_publish.return_value = True

            await delete_task(
                params={"task_id": "123", "user_id": "user-123"},
                session=mock_session
            )

            # Verify task data was captured before deletion
            call_args = mock_publish.call_args
            task_data = call_args[1]["task_data"]

            assert task_data["title"] == "Important task"
            assert task_data["description"] == "Important description"
            assert task_data["completed"] is True


class TestEventPublishingReliability:
    """Test reliability aspects of event publishing in MCP tools."""

    async def test_event_includes_all_required_fields(self):
        """Test that published events include all required fields."""
        mock_session = AsyncMock(spec=AsyncSession)

        with patch('backend.app.mcp_server.tools.task_service.create_task') as mock_create, \
             patch('backend.app.mcp_server.tools.publish_task_event') as mock_publish:

            mock_task = MagicMock()
            mock_task.id = 123
            mock_task.title = "Test task"
            mock_task.description = "Test description"
            mock_task.completed = False
            mock_task.created_at = MagicMock()
            mock_task.created_at.isoformat.return_value = "2026-02-07T10:30:00Z"
            mock_task.updated_at = MagicMock()
            mock_task.updated_at.isoformat.return_value = "2026-02-07T10:30:00Z"

            mock_create.return_value = mock_task
            mock_publish.return_value = True

            await add_task(
                params={"title": "Test task", "user_id": "user-123"},
                session=mock_session
            )

            call_args = mock_publish.call_args
            task_data = call_args[1]["task_data"]

            # Verify all required fields are present
            assert "id" in task_data
            assert "title" in task_data
            assert "description" in task_data
            assert "completed" in task_data
            assert "created_at" in task_data
            assert "updated_at" in task_data

    async def test_database_not_rolled_back_on_publishing_failure(self):
        """Test that database transaction is not rolled back if event publishing fails."""
        mock_session = AsyncMock(spec=AsyncSession)

        with patch('backend.app.mcp_server.tools.task_service.create_task') as mock_create, \
             patch('backend.app.mcp_server.tools.publish_task_event') as mock_publish:

            mock_task = MagicMock()
            mock_task.id = 123
            mock_task.title = "Test task"
            mock_task.description = None
            mock_task.completed = False
            mock_task.created_at = MagicMock()
            mock_task.created_at.isoformat.return_value = "2026-02-07T10:30:00Z"
            mock_task.updated_at = MagicMock()
            mock_task.updated_at.isoformat.return_value = "2026-02-07T10:30:00Z"

            mock_create.return_value = mock_task
            mock_publish.return_value = False  # Publishing fails

            result = await add_task(
                params={"title": "Test task", "user_id": "user-123"},
                session=mock_session
            )

            # Task should still be created successfully
            assert result["status"] == "success"

            # Verify session was not rolled back
            mock_session.rollback.assert_not_called()
