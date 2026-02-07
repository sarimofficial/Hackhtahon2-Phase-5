"""
Unit and integration tests for audit-service.

Tests verify:
- Event consumption and audit log creation
- Idempotency (duplicate event handling)
- Database persistence
- Error handling and retry
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime
from fastapi.testclient import TestClient

from src.main import app
from src.models import AuditLog
from src.idempotency import create_idempotency_key, is_duplicate, mark_processed, clear_cache


pytestmark = pytest.mark.asyncio


class TestAuditService:
    """Test suite for audit service."""

    async def test_handle_task_event_creates_audit_log(self):
        """Test that task event creates audit log entry."""
        event_data = {
            "data": {
                "event_type": "created",
                "task_id": 123,
                "user_id": "user-123",
                "task_data": {
                    "title": "Test task",
                    "completed": False
                },
                "timestamp": "2026-02-07T10:30:00Z",
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }

        with TestClient(app) as client:
            with patch('src.main.get_session') as mock_get_session:
                mock_session = AsyncMock()
                mock_get_session.return_value.__aiter__.return_value = [mock_session]

                response = client.post("/task-events", json=event_data)

                assert response.status_code == 200
                assert response.json()["status"] == "SUCCESS"

                # Verify audit log was added to session
                mock_session.add.assert_called_once()
                mock_session.commit.assert_called_once()

    async def test_handle_task_event_duplicate_detection(self):
        """Test that duplicate events are detected and skipped."""
        event_data = {
            "data": {
                "event_type": "created",
                "task_id": 123,
                "user_id": "user-123",
                "task_data": {},
                "timestamp": "2026-02-07T10:30:00Z",
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }

        # Clear cache first
        await clear_cache()

        with TestClient(app) as client:
            with patch('src.main.get_session') as mock_get_session:
                mock_session = AsyncMock()
                mock_get_session.return_value.__aiter__.return_value = [mock_session]

                # First request - should process
                response1 = client.post("/task-events", json=event_data)
                assert response1.status_code == 200

                # Second request - should detect duplicate
                response2 = client.post("/task-events", json=event_data)
                assert response2.status_code == 200
                assert response2.json()["reason"] == "duplicate"

                # Verify session.add was only called once (first request)
                assert mock_session.add.call_count == 1

    async def test_handle_task_event_missing_fields(self):
        """Test that events with missing required fields are rejected."""
        event_data = {
            "data": {
                "event_type": "created",
                # Missing task_id, user_id, etc.
            }
        }

        with TestClient(app) as client:
            response = client.post("/task-events", json=event_data)
            assert response.status_code == 400
            assert "Missing required event fields" in response.json()["detail"]

    async def test_handle_task_event_invalid_timestamp(self):
        """Test that events with invalid timestamp format are rejected."""
        event_data = {
            "data": {
                "event_type": "created",
                "task_id": 123,
                "user_id": "user-123",
                "task_data": {},
                "timestamp": "invalid-timestamp",
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }

        with TestClient(app) as client:
            response = client.post("/task-events", json=event_data)
            assert response.status_code == 400
            assert "Invalid timestamp format" in response.json()["detail"]

    async def test_handle_task_event_all_event_types(self):
        """Test that all event types are logged correctly."""
        event_types = ["created", "updated", "completed", "deleted", "reminder"]

        await clear_cache()

        with TestClient(app) as client:
            with patch('src.main.get_session') as mock_get_session:
                mock_session = AsyncMock()
                mock_get_session.return_value.__aiter__.return_value = [mock_session]

                for i, event_type in enumerate(event_types):
                    event_data = {
                        "data": {
                            "event_type": event_type,
                            "task_id": 100 + i,
                            "user_id": f"user-{i}",
                            "task_data": {},
                            "timestamp": "2026-02-07T10:30:00Z",
                            "correlation_id": f"550e8400-e29b-41d4-a716-44665544000{i}"
                        }
                    }

                    response = client.post("/task-events", json=event_data)
                    assert response.status_code == 200

                # Verify all event types were processed
                assert mock_session.add.call_count == len(event_types)

    async def test_handle_task_event_database_failure_triggers_retry(self):
        """Test that database failures return 500 to trigger Dapr retry."""
        event_data = {
            "data": {
                "event_type": "created",
                "task_id": 123,
                "user_id": "user-123",
                "task_data": {},
                "timestamp": "2026-02-07T10:30:00Z",
                "correlation_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }

        await clear_cache()

        with TestClient(app) as client:
            with patch('src.main.get_session') as mock_get_session:
                mock_session = AsyncMock()
                mock_session.commit.side_effect = Exception("Database error")
                mock_get_session.return_value.__aiter__.return_value = [mock_session]

                response = client.post("/task-events", json=event_data)
                assert response.status_code == 500
                assert "Failed to save audit log" in response.json()["detail"]

                # Verify rollback was called
                mock_session.rollback.assert_called_once()

    async def test_dapr_subscribe_endpoint(self):
        """Test that Dapr subscription endpoint returns correct configuration."""
        with TestClient(app) as client:
            response = client.get("/dapr/subscribe")
            assert response.status_code == 200

            subscriptions = response.json()
            assert len(subscriptions) == 1
            assert subscriptions[0]["pubsubname"] == "kafka-pubsub"
            assert subscriptions[0]["topic"] == "task-events"
            assert subscriptions[0]["route"] == "/task-events"

    async def test_health_endpoint(self):
        """Test health check endpoint."""
        with TestClient(app) as client:
            response = client.get("/health")
            assert response.status_code == 200
            assert response.json()["status"] == "healthy"

    async def test_ready_endpoint(self):
        """Test readiness check endpoint."""
        with TestClient(app) as client:
            response = client.get("/ready")
            assert response.status_code == 200
            assert response.json()["status"] == "ready"

    async def test_metrics_endpoint(self):
        """Test metrics endpoint."""
        with TestClient(app) as client:
            response = client.get("/metrics")
            assert response.status_code == 200
            assert "service" in response.json()


class TestIdempotency:
    """Test suite for idempotency management."""

    async def test_create_idempotency_key(self):
        """Test idempotency key creation."""
        key = create_idempotency_key("correlation-123", 456)
        assert key == "correlation-123:456"

    async def test_is_duplicate_returns_false_for_new_event(self):
        """Test that new events are not marked as duplicates."""
        await clear_cache()
        key = "test-key-1"
        is_dup = await is_duplicate(key)
        assert is_dup is False

    async def test_is_duplicate_returns_true_after_marking_processed(self):
        """Test that processed events are marked as duplicates."""
        await clear_cache()
        key = "test-key-2"

        # First check - not duplicate
        is_dup1 = await is_duplicate(key)
        assert is_dup1 is False

        # Mark as processed
        await mark_processed(key)

        # Second check - is duplicate
        is_dup2 = await is_duplicate(key)
        assert is_dup2 is True

    async def test_clear_cache(self):
        """Test that cache can be cleared."""
        await clear_cache()
        key = "test-key-3"

        await mark_processed(key)
        assert await is_duplicate(key) is True

        await clear_cache()
        assert await is_duplicate(key) is False


class TestAuditLogModel:
    """Test suite for AuditLog model."""

    def test_audit_log_model_creation(self):
        """Test that AuditLog model can be created with valid data."""
        audit_log = AuditLog(
            event_type="created",
            task_id=123,
            user_id="user-123",
            task_data={"title": "Test task"},
            timestamp=datetime.utcnow(),
            correlation_id="550e8400-e29b-41d4-a716-446655440000"
        )

        assert audit_log.event_type == "created"
        assert audit_log.task_id == 123
        assert audit_log.user_id == "user-123"
        assert audit_log.task_data["title"] == "Test task"
        assert audit_log.correlation_id == "550e8400-e29b-41d4-a716-446655440000"

    def test_audit_log_model_with_complex_task_data(self):
        """Test that AuditLog can store complex nested task data."""
        complex_data = {
            "title": "Complex task",
            "description": "Task with nested data",
            "metadata": {
                "tags": ["work", "urgent"],
                "priority": "high",
                "nested": {
                    "level": 2,
                    "data": ["item1", "item2"]
                }
            }
        }

        audit_log = AuditLog(
            event_type="created",
            task_id=123,
            user_id="user-123",
            task_data=complex_data,
            timestamp=datetime.utcnow(),
            correlation_id="550e8400-e29b-41d4-a716-446655440000"
        )

        assert audit_log.task_data == complex_data
        assert audit_log.task_data["metadata"]["nested"]["level"] == 2
