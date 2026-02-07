"""
Event publishing infrastructure for Phase V event-driven architecture.

This module provides event publishing capabilities for task CRUD operations,
enabling asynchronous communication between microservices via Kafka/Redpanda.
"""

from .publisher import publish_task_event
from .schema import TaskEvent

__all__ = ["publish_task_event", "TaskEvent"]
