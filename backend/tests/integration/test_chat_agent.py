"""Integration tests for Chat Agent Loop.

Reference: spec.md Task T-013 (Agent Loop Logic).
Verifies end-to-end flow from endpoint to LLM proxy and MCP tools.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from uuid import uuid4

from fastapi.testclient import TestClient
from app.main import app
from app.dependencies.auth import get_current_user
from app.database import get_session

# Create TestClient
test_client = TestClient(app)


@pytest.fixture
def mock_db():
    return AsyncMock()


@pytest.fixture
def mock_user():
    user = MagicMock()
    user.id = uuid4()
    return user


@pytest.fixture
def override_deps(mock_user, mock_db):
    # Override the dependencies in the app
    app.dependency_overrides[get_current_user] = lambda: mock_user
    app.dependency_overrides[get_session] = lambda: mock_db
    yield mock_user
    # Reset after test
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_chat_endpoint_success_no_tools(override_deps):
    """Test chat endpoint when no tool calls are needed."""
    # Setup mock LLM response
    mock_choice = MagicMock()
    mock_choice.message.content = "Hello! How can I help you?"
    mock_choice.message.tool_calls = None
    mock_choice.message.to_dict.return_value = {"role": "assistant", "content": "Hello! How can I help you?"}

    mock_response = MagicMock()
    mock_response.choices = [mock_choice]

    with patch("app.routers.chat.call_agent", return_value=mock_response):
        with patch("app.routers.chat.get_session_history", return_value=[]):
            response = test_client.post("/api/chat", json={"message": "Hi"})

    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Hello! How can I help you?"
    assert "session_id" in data


@pytest.mark.asyncio
async def test_chat_endpoint_with_tool_call(override_deps):
    """Test chat endpoint when LLM makes a tool call."""
    # Turn 1: LLM calls create_task
    mock_tool_call = MagicMock()
    mock_tool_call.id = "call_123"
    mock_tool_call.function.name = "create_task"
    mock_tool_call.function.arguments = '{"title": "Buy Milk"}'

    mock_choice_1 = MagicMock()
    mock_choice_1.message.content = None
    mock_choice_1.message.tool_calls = [mock_tool_call]
    mock_choice_1.message.to_dict.return_value = {"role": "assistant", "tool_calls": [{"id": "call_123", "type": "function", "function": {"name": "create_task", "arguments": '{"title": "Buy Milk"}'}}]}

    mock_response_1 = MagicMock()
    mock_response_1.choices = [mock_choice_1]

    # Turn 2: LLM responds with confirmation
    mock_choice_2 = MagicMock()
    mock_choice_2.message.content = "I've added 'Buy Milk' to your list."
    mock_choice_2.message.tool_calls = None
    mock_choice_2.message.to_dict.return_value = {"role": "assistant", "content": "I've added 'Buy Milk' to your list."}

    mock_response_2 = MagicMock()
    mock_response_2.choices = [mock_choice_2]

    # Patch call_agent to return both turns
    with patch("app.routers.chat.call_agent", side_effect=[mock_response_1, mock_response_2]):
        with patch("app.routers.chat.get_session_history", return_value=[]):
            # Patch tools dispatch to return success
            with patch("app.routers.chat.dispatch_tool_calls", return_value=[{"role": "tool", "content": '{"status": "success"}'}]):
                response = test_client.post("/api/chat", json={"message": "Add a task to buy milk"})

    assert response.status_code == 200
    data = response.json()
    assert "added 'Buy Milk'" in data["message"]


@pytest.mark.asyncio
async def test_chat_endpoint_sanitization(override_deps):
    """Test that chat endpoint sanitizes input PII."""
    mock_choice = MagicMock()
    mock_choice.message.content = "Done."
    mock_choice.message.to_dict.return_value = {"role": "assistant", "content": "Done."}
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]

    with patch("app.routers.chat.call_agent", return_value=mock_response):
        with patch("app.routers.chat.get_session_history", return_value=[]):
            response = test_client.post("/api/chat", json={"message": "Call me at 555-123-4567"})

    assert response.status_code == 200
    data = response.json()
    # Check metadata for redaction stats
    assert data["metadata"]["stats"]["phones_redacted"] == 1
