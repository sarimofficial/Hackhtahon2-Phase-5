"""
Unit tests for publish_task_event function.

Tests event publishing logic including:
- Successful event publishing
- Schema validation before publishing
- Error handling (timeout, HTTP errors, network errors)
- Non-blocking behavior (no exceptions raised)
- Correlation ID generation
- Structured logging
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import httpx
from datetime import datetime

from backend.src.events.publisher import publish_task_event, DAPR_HTTP_PORT, PUBSUB_NAME, TOPIC_NAME


class TestPublishTaskEvent:
    """Test suite for publish_task_event function."""

    @pytest.mark.asyncio
    async def test_successful_event_publishing(self):
        """Test that valid event is published successfully."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            # Mock successful HTTP response
            mock_response = MagicMock()
            mock_response.status_code = 204
            mock_response.raise_for_status = MagicMock()

            mock_post = AsyncMock(return_value=mock_response)
            mock_client.return_value.__aenter__.return_value.post = mock_post

            result = await publish_task_event(
                event_type="created",
                task_id=123,
                user_id="user-uuid-123",
                task_data={"title": "Test task", "completed": False}
            )

            assert result is True
            mock_post.assert_called_once()

            # Verify the call arguments
            call_args = mock_post.call_args
            assert f"http://localhost:{DAPR_HTTP_PORT}/v1.0/publish/{PUBSUB_NAME}/{TOPIC_NAME}" in call_args[0]

            # Verify event payload structure
            event_payload = call_args[1]['json']
            assert event_payload['event_type'] == "created"
            assert event_payload['task_id'] == 123
            assert event_payload['user_id'] == "user-uuid-123"
            assert 'correlation_id' in event_payload
            assert 'timestamp' in event_payload
            assert event_payload['version'] == "1.0"

    @pytest.mark.asyncio
    async def test_correlation_id_generated(self):
        """Test that correlation_id is automatically generated."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 204
            mock_response.raise_for_status = MagicMock()

            mock_post = AsyncMock(return_value=mock_response)
            mock_client.return_value.__aenter__.return_value.post = mock_post

            await publish_task_event(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data={}
            )

            # Verify correlation_id is UUID v4 format
            event_payload = mock_post.call_args[1]['json']
            correlation_id = event_payload['correlation_id']

            # UUID v4 format: 8-4-4-4-12
            parts = correlation_id.split('-')
            assert len(parts) == 5
            assert len(parts[0]) == 8
            assert len(parts[1]) == 4
            assert len(parts[2]) == 4
            assert len(parts[3]) == 4
            assert len(parts[4]) == 12

    @pytest.mark.asyncio
    async def test_timestamp_iso8601_format(self):
        """Test that timestamp is in ISO 8601 UTC format."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 204
            mock_response.raise_for_status = MagicMock()

            mock_post = AsyncMock(return_value=mock_response)
            mock_client.return_value.__aenter__.return_value.post = mock_post

            await publish_task_event(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data={}
            )

            event_payload = mock_post.call_args[1]['json']
            timestamp = event_payload['timestamp']

            # Verify timestamp ends with 'Z' (UTC)
            assert timestamp.endswith('Z')

            # Verify timestamp can be parsed as ISO 8601
            datetime.fromisoformat(timestamp.replace('Z', '+00:00'))

    @pytest.mark.asyncio
    async def test_invalid_event_type_validation_fails(self):
        """Test that invalid event_type fails schema validation."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_post = AsyncMock()
            mock_client.return_value.__aenter__.return_value.post = mock_post

            result = await publish_task_event(
                event_type="invalid_type",
                task_id=1,
                user_id="user-1",
                task_data={}
            )

            # Should return False due to validation failure
            assert result is False

            # HTTP request should not be made
            mock_post.assert_not_called()

    @pytest.mark.asyncio
    async def test_invalid_task_id_validation_fails(self):
        """Test that invalid task_id fails schema validation."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_post = AsyncMock()
            mock_client.return_value.__aenter__.return_value.post = mock_post

            result = await publish_task_event(
                event_type="created",
                task_id=0,  # Invalid: must be positive
                user_id="user-1",
                task_data={}
            )

            assert result is False
            mock_post.assert_not_called()

    @pytest.mark.asyncio
    async def test_timeout_returns_false(self):
        """Test that timeout exception returns False (non-blocking)."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_post = AsyncMock(side_effect=httpx.TimeoutException("Timeout"))
            mock_client.return_value.__aenter__.return_value.post = mock_post

            result = await publish_task_event(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data={}
            )

            # Should return False, not raise exception
            assert result is False

    @pytest.mark.asyncio
    async def test_http_error_returns_false(self):
        """Test that HTTP error returns False (non-blocking)."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 500
            mock_response.text = "Internal Server Error"
            mock_response.raise_for_status = MagicMock(
                side_effect=httpx.HTTPStatusError("Error", request=MagicMock(), response=mock_response)
            )

            mock_post = AsyncMock(return_value=mock_response)
            mock_client.return_value.__aenter__.return_value.post = mock_post

            result = await publish_task_event(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data={}
            )

            assert result is False

    @pytest.mark.asyncio
    async def test_request_error_returns_false(self):
        """Test that request error returns False (non-blocking)."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_post = AsyncMock(side_effect=httpx.RequestError("Connection failed"))
            mock_client.return_value.__aenter__.return_value.post = mock_post

            result = await publish_task_event(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data={}
            )

            assert result is False

    @pytest.mark.asyncio
    async def test_unexpected_error_returns_false(self):
        """Test that unexpected error returns False (non-blocking)."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_post = AsyncMock(side_effect=Exception("Unexpected error"))
            mock_client.return_value.__aenter__.return_value.post = mock_post

            result = await publish_task_event(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data={}
            )

            assert result is False

    @pytest.mark.asyncio
    async def test_all_event_types(self):
        """Test publishing all valid event types."""
        event_types = ["created", "updated", "completed", "deleted", "reminder"]

        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 204
            mock_response.raise_for_status = MagicMock()

            mock_post = AsyncMock(return_value=mock_response)
            mock_client.return_value.__aenter__.return_value.post = mock_post

            for event_type in event_types:
                result = await publish_task_event(
                    event_type=event_type,
                    task_id=1,
                    user_id="user-1",
                    task_data={}
                )
                assert result is True

    @pytest.mark.asyncio
    async def test_complex_task_data(self):
        """Test publishing event with complex task_data."""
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

        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 204
            mock_response.raise_for_status = MagicMock()

            mock_post = AsyncMock(return_value=mock_response)
            mock_client.return_value.__aenter__.return_value.post = mock_post

            result = await publish_task_event(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data=complex_task_data
            )

            assert result is True

            # Verify task_data is preserved
            event_payload = mock_post.call_args[1]['json']
            assert event_payload['task_data'] == complex_task_data

    @pytest.mark.asyncio
    async def test_timeout_configuration(self):
        """Test that timeout is configured correctly."""
        with patch('backend.src.events.publisher.httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.status_code = 204
            mock_response.raise_for_status = MagicMock()

            mock_post = AsyncMock(return_value=mock_response)
            mock_client.return_value.__aenter__.return_value.post = mock_post

            await publish_task_event(
                event_type="created",
                task_id=1,
                user_id="user-1",
                task_data={}
            )

            # Verify AsyncClient was created with timeout
            mock_client.assert_called_once()
            call_kwargs = mock_client.call_args[1]
            assert 'timeout' in call_kwargs
            assert call_kwargs['timeout'] == 5.0
