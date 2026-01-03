"""Unit tests for Tool Dispatcher Service.

Reference: spec.md Task T-011 (Security Injection).
Verifies context injection and secure routing.
"""

import json
import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from app.services.dispatcher import dispatch_tool_calls, extract_tool_calls


@pytest.fixture
def mock_db():
    return AsyncMock()


@pytest.fixture
def user_id():
    return uuid4()


class MockToolCall:
    """Mock object for OpenAI tool call."""
    def __init__(self, call_id, name, args):
        self.id = call_id
        self.function = MagicMock()
        self.function.name = name
        self.function.arguments = json.dumps(args)


@pytest.mark.asyncio
async def test_dispatch_tool_calls_success(mock_db, user_id):
    """Test successful tool dispatch with context injection."""
    # Setup mock tool call
    call_id = "call_abc123"
    name = "query_tasks"
    args = {"search_text": "milk"}
    tool_calls = [MockToolCall(call_id, name, args)]

    # Setup mock database return for query_tasks
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    mock_db.execute.return_value = mock_result

    # Execute
    results = await dispatch_tool_calls(tool_calls, mock_db, user_id)

    # Verify
    assert len(results) == 1
    assert results[0]["role"] == "tool"
    assert results[0]["tool_call_id"] == call_id
    assert results[0]["name"] == name
    # query_tasks returns {"tasks": []} when no tasks found
    assert "tasks" in results[0]["content"]


@pytest.mark.asyncio
async def test_dispatch_tool_calls_unknown_tool(mock_db, user_id):
    """Test dispatching to a non-existent tool."""
    call_id = "call_unknown"
    name = "hacker_tool"
    tool_calls = [MockToolCall(call_id, name, {})]

    # Execute
    results = await dispatch_tool_calls(tool_calls, mock_db, user_id)

    # Verify
    assert len(results) == 1
    assert "error" in results[0]["content"]
    assert "not found" in results[0]["content"]


@pytest.mark.asyncio
async def test_dispatch_tool_calls_invalid_json(mock_db, user_id):
    """Test dispatching with invalid JSON arguments."""
    call_id = "call_invalid"
    name = "create_task"

    # Manually create tool call with invalid JSON
    tool_call = MockToolCall(call_id, name, {})
    tool_call.function.arguments = "{invalid json"

    # Execute
    results = await dispatch_tool_calls([tool_call], mock_db, user_id)

    # Verify
    assert "error" in results[0]["content"]
    assert "Invalid arguments" in results[0]["content"]


def test_extract_tool_calls_empty():
    """Test extraction from response with no tools."""
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.tool_calls = None

    assert extract_tool_calls(mock_response) == []


def test_extract_tool_calls_valid():
    """Test extraction from valid response."""
    mock_tool_call = MagicMock()
    mock_response = MagicMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.tool_calls = [mock_tool_call]

    calls = extract_tool_calls(mock_response)
    assert len(calls) == 1
    assert calls[0] == mock_tool_call
