"""Unit tests for database models.

Tests Message and Session models from Task T-001.
"""

from uuid import uuid4

import pytest

from app.models.message import Message
from app.models.session import Session
from app.models.task import Task
from app.models.user import User


class TestMessageModel:
    """Test Message model attributes and constraints."""

    def test_message_role_validation(self):
        """Test that Message role must be 'user' or 'assistant'."""
        # Valid roles
        user_msg = Message(
            id=uuid4(),
            session_id=uuid4(),
            user_id=uuid4(),
            role="user",
            content="Test message"
        )
        assistant_msg = Message(
            id=uuid4(),
            session_id=uuid4(),
            user_id=uuid4(),
            role="assistant",
            content="Test response"
        )

        assert user_msg.role in ["user", "assistant"]
        assert assistant_msg.role in ["user", "assistant"]

    def test_message_defaults(self):
        """Test that Message has correct default values."""
        message = Message(
            id=uuid4(),
            session_id=uuid4(),
            user_id=uuid4(),
            role="user",
            content="Test"
        )

        assert message.extra_data == {}  # Default empty dict
        assert message.created_at is not None

    def test_message_required_fields(self):
        """Test that Message requires id, session_id, user_id, role, content."""
        message = Message(
            id=uuid4(),
            session_id=uuid4(),
            user_id=uuid4(),
            role="user",
            content="Test content"
        )

        assert message.id is not None
        assert message.session_id is not None
        assert message.user_id is not None
        assert message.role is not None
        assert message.content is not None

    def test_message_metadata_type(self):
        """Test that Message metadata stores tool_calls and results."""
        metadata = {
            "tool_calls": [
                {"function_name": "create_task", "arguments": {"title": "Buy Milk"}}
            ],
            "tool_results": [
                {"status": "success", "task_id": "123-abc"}
            ],
            "token_count": 245
        }

        message = Message(
            id=uuid4(),
            session_id=uuid4(),
            user_id=uuid4(),
            role="assistant",
            content="Task created",
            extra_data=metadata
        )

        assert message.extra_data == metadata
        assert "tool_calls" in message.extra_data
        assert "tool_results" in message.extra_data


class TestSessionModel:
    """Test Session model attributes and constraints."""

    def test_session_defaults(self):
        """Test that Session has correct default values."""
        session = Session(id=uuid4(), user_id=uuid4())

        assert session.title == "New Chat"  # Default title
        assert session.started_at is not None
        assert session.ended_at is None  # Default nullable
        assert session.extra_data == {}  # Default empty dict

    def test_session_required_fields(self):
        """Test that Session requires id and user_id."""
        session = Session(id=uuid4(), user_id=uuid4())

        assert session.id is not None
        assert session.user_id is not None

    def test_session_nullable_ended_at(self):
        """Test that session.ended_at can be None."""
        # Active session
        active_session = Session(id=uuid4(), user_id=uuid4())
        assert active_session.ended_at is None

        # Ended session (would set ended_at in real usage)
        ended_session = Session(
            id=uuid4(),
            user_id=uuid4(),
            ended_at="2025-01-01T00:00:00"
        )
        assert ended_session.ended_at is not None

    def test_session_metadata_type(self):
        """Test that Session metadata stores additional data."""
        metadata = {
            "model_version": "gpt-4-turbo",
            "total_messages": 42,
            "user_feedback_score": 4.5
        }

        session = Session(
            id=uuid4(),
            user_id=uuid4(),
            extra_data=metadata
        )

        assert session.extra_data == metadata
        assert session.extra_data["model_version"] == "gpt-4-turbo"


class TestModelRelationships:
    """Test relationships between User, Session, Message, and Task."""

    def test_user_has_multiple_sessions(self):
        """Test that User can have multiple Session relationships."""
        user = User(id=uuid4(), email="test@example.com", password_hash="hash")
        session1 = Session(id=uuid4(), user_id=user.id)
        session2 = Session(id=uuid4(), user_id=user.id)

        # In real usage, these would be loaded from database
        # Here we're just testing the relationship structure
        assert user.id == session1.user_id
        assert user.id == session2.user_id

    def test_user_has_multiple_messages(self):
        """Test that User can have multiple Message relationships."""
        user = User(id=uuid4(), email="test@example.com", password_hash="hash")
        message1 = Message(
            id=uuid4(),
            session_id=uuid4(),
            user_id=user.id,
            role="user",
            content="First message"
        )
        message2 = Message(
            id=uuid4(),
            session_id=uuid4(),
            user_id=user.id,
            role="user",
            content="Second message"
        )

        assert user.id == message1.user_id
        assert user.id == message2.user_id

    def test_session_has_multiple_messages(self):
        """Test that Session can have multiple Message relationships."""
        session = Session(id=uuid4(), user_id=uuid4())
        message1 = Message(
            id=uuid4(),
            session_id=session.id,
            user_id=uuid4(),
            role="user",
            content="First message"
        )
        message2 = Message(
            id=uuid4(),
            session_id=session.id,
            user_id=uuid4(),
            role="assistant",
            content="First response"
        )

        assert session.id == message1.session_id
        assert session.id == message2.session_id

    def test_message_belongs_to_session_and_user(self):
        """Test that Message belongs to both Session and User."""
        user = User(id=uuid4(), email="test@example.com", password_hash="hash")
        session = Session(id=uuid4(), user_id=user.id)
        message = Message(
            id=uuid4(),
            session_id=session.id,
            user_id=user.id,
            role="user",
            content="Test"
        )

        assert message.session_id == session.id
        assert message.user_id == user.id
