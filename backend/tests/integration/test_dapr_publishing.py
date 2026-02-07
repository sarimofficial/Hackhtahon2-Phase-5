"""
Integration tests for Dapr event publishing.

These tests verify end-to-end event publishing through Dapr HTTP API.
Requires Dapr runtime to be running on localhost:3500.

Run with: pytest backend/tests/integration/test_dapr_publishing.py -v

Skip if Dapr not available: pytest -m "not integration"
"""

import pytest
import httpx
import asyncio
from datetime import datetime

from backend.src.events.publisher import publish_task_event, DAPR_HTTP_PORT


# Mark all tests in this module as integration tests
pytestmark = pytest.mark.integration


async def check_dapr_available() -> bool:
    """Check if Dapr sidecar is available."""
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get(f"http://localhost:{DAPR_HTTP_PORT}/v1.0/healthz")
            return response.status_code == 204
    except Exception:
        return False


@pytest.fixture(scope="module")
async def dapr_available():
    """Fixture to check if Dapr is available before running tests."""
    available = await check_dapr_available()
    if not available:
        pytest.skip("Dapr sidecar not available on localhost:3500")
    return available


class TestDaprPublishing:
    """Integration tests for Dapr event publishing."""

    @pytest.mark.asyncio
    async def test_publish_created_event_to_dapr(self, dapr_available):
        """Test publishing 'created' event through Dapr."""
        result = await publish_task_event(
            event_type="created",
            task_id=1001,
            user_id="integration-test-user",
            task_data={
                "title": "Integration test task",
                "description": "Testing Dapr event publishing",
                "completed": False
            }
        )

        assert result is True, "Event publishing should succeed when Dapr is available"

    @pytest.mark.asyncio
    async def test_publish_updated_event_to_dapr(self, dapr_available):
        """Test publishing 'updated' event through Dapr."""
        result = await publish_task_event(
            event_type="updated",
            task_id=1002,
            user_id="integration-test-user",
            task_data={
                "title": "Updated task",
                "description": "Task has been updated",
                "completed": False
            }
        )

        assert result is True

    @pytest.mark.asyncio
    async def test_publish_completed_event_to_dapr(self, dapr_available):
        """Test publishing 'completed' event through Dapr."""
        result = await publish_task_event(
            event_type="completed",
            task_id=1003,
            user_id="integration-test-user",
            task_data={
                "title": "Completed task",
                "completed": True
            }
        )

        assert result is True

    @pytest.mark.asyncio
    async def test_publish_deleted_event_to_dapr(self, dapr_available):
        """Test publishing 'deleted' event through Dapr."""
        result = await publish_task_event(
            event_type="deleted",
            task_id=1004,
            user_id="integration-test-user",
            task_data={
                "title": "Deleted task",
                "completed": False
            }
        )

        assert result is True

    @pytest.mark.asyncio
    async def test_publish_reminder_event_to_dapr(self, dapr_available):
        """Test publishing 'reminder' event through Dapr."""
        result = await publish_task_event(
            event_type="reminder",
            task_id=1005,
            user_id="integration-test-user",
            task_data={
                "title": "Task with reminder",
                "due_at": "2026-02-10T15:00:00Z",
                "completed": False
            }
        )

        assert result is True

    @pytest.mark.asyncio
    async def test_publish_multiple_events_sequentially(self, dapr_available):
        """Test publishing multiple events in sequence."""
        results = []

        for i in range(5):
            result = await publish_task_event(
                event_type="created",
                task_id=2000 + i,
                user_id="integration-test-user",
                task_data={
                    "title": f"Sequential task {i}",
                    "completed": False
                }
            )
            results.append(result)

        assert all(results), "All events should publish successfully"

    @pytest.mark.asyncio
    async def test_publish_events_concurrently(self, dapr_available):
        """Test publishing multiple events concurrently."""
        tasks = []

        for i in range(10):
            task = publish_task_event(
                event_type="created",
                task_id=3000 + i,
                user_id="integration-test-user",
                task_data={
                    "title": f"Concurrent task {i}",
                    "completed": False
                }
            )
            tasks.append(task)

        results = await asyncio.gather(*tasks)

        assert all(results), "All concurrent events should publish successfully"

    @pytest.mark.asyncio
    async def test_publish_event_with_complex_task_data(self, dapr_available):
        """Test publishing event with complex nested task data."""
        complex_task_data = {
            "title": "Complex integration test task",
            "description": "Task with nested data structures",
            "completed": False,
            "priority": "high",
            "tags": ["integration", "test", "complex"],
            "metadata": {
                "created_by": "integration-test-user",
                "project": "Phase V",
                "environment": "test",
                "nested": {
                    "level": 2,
                    "data": ["item1", "item2"]
                }
            },
            "due_at": "2026-02-10T15:00:00Z",
            "rrule": "FREQ=DAILY;COUNT=5",
            "attachments": [
                {"name": "doc1.pdf", "size": 1024},
                {"name": "doc2.pdf", "size": 2048}
            ]
        }

        result = await publish_task_event(
            event_type="created",
            task_id=4001,
            user_id="integration-test-user",
            task_data=complex_task_data
        )

        assert result is True

    @pytest.mark.asyncio
    async def test_publish_event_latency(self, dapr_available):
        """Test that event publishing latency is acceptable (< 100ms)."""
        start_time = datetime.utcnow()

        result = await publish_task_event(
            event_type="created",
            task_id=5001,
            user_id="integration-test-user",
            task_data={"title": "Latency test task"}
        )

        end_time = datetime.utcnow()
        latency_ms = (end_time - start_time).total_seconds() * 1000

        assert result is True
        assert latency_ms < 100, f"Event publishing latency ({latency_ms}ms) exceeds 100ms threshold"

    @pytest.mark.asyncio
    async def test_dapr_health_endpoint(self, dapr_available):
        """Test that Dapr health endpoint is accessible."""
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"http://localhost:{DAPR_HTTP_PORT}/v1.0/healthz")
            assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_dapr_metadata_endpoint(self, dapr_available):
        """Test that Dapr metadata endpoint returns expected information."""
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"http://localhost:{DAPR_HTTP_PORT}/v1.0/metadata")
            assert response.status_code == 200

            metadata = response.json()
            assert "id" in metadata
            assert "components" in metadata

    @pytest.mark.asyncio
    async def test_invalid_event_not_published(self, dapr_available):
        """Test that invalid events are not published to Dapr."""
        # Invalid event_type should fail validation before reaching Dapr
        result = await publish_task_event(
            event_type="invalid_type",
            task_id=6001,
            user_id="integration-test-user",
            task_data={}
        )

        assert result is False, "Invalid event should not be published"

    @pytest.mark.asyncio
    async def test_publish_with_empty_task_data(self, dapr_available):
        """Test publishing event with empty task_data (valid but minimal)."""
        result = await publish_task_event(
            event_type="created",
            task_id=7001,
            user_id="integration-test-user",
            task_data={}
        )

        assert result is True, "Event with empty task_data should still publish"


@pytest.mark.asyncio
async def test_dapr_not_available_returns_false():
    """Test that publishing returns False when Dapr is not available."""
    # Use invalid port to simulate Dapr not available
    import backend.src.events.publisher as publisher_module

    original_port = publisher_module.DAPR_HTTP_PORT
    publisher_module.DAPR_HTTP_PORT = 9999  # Invalid port

    try:
        result = await publish_task_event(
            event_type="created",
            task_id=8001,
            user_id="test-user",
            task_data={}
        )

        assert result is False, "Should return False when Dapr is not available"
    finally:
        # Restore original port
        publisher_module.DAPR_HTTP_PORT = original_port
