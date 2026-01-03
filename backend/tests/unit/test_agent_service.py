"""Unit tests for LLM Proxy Service.

Reference: spec.md Task T-006 (LLM Proxy Service).
"""

import pytest
from unittest.mock import AsyncMock, patch
from openai import OpenAIError
from app.services.agent_service import call_agent, LLMProxyError


@pytest.fixture
def mock_openai_client():
    """Mock AsyncOpenAI client."""
    with patch("app.services.agent_service.client") as mock:
        yield mock


@pytest.mark.asyncio
async def test_call_agent_success_primary(mock_openai_client):
    """Test successful call with primary model."""
    # Setup mock
    mock_response = AsyncMock()
    # Explicitly make the create call return an awaitable that returns mock_response
    mock_openai_client.chat.completions.create = AsyncMock(return_value=mock_response)

    messages = [{"role": "user", "content": "Hello"}]

    # Execute
    response = await call_agent(messages)

    # Verify
    assert response == mock_response
    assert mock_openai_client.chat.completions.create.call_count == 1
    call_kwargs = mock_openai_client.chat.completions.create.call_args.kwargs
    assert call_kwargs["model"] == "gpt-4o"


@pytest.mark.asyncio
async def test_call_agent_fallback_success(mock_openai_client):
    """Test fallback to secondary model when primary fails."""
    # Setup mock to fail first 3 times (retries) then succeed on fallback
    # OpenAI_RETRY_ATTEMPTS is 3 (configured in T-006)
    mock_success_response = AsyncMock()
    mock_openai_client.chat.completions.create = AsyncMock(side_effect=[
        OpenAIError("API Error"),  # Primary try 1
        OpenAIError("API Error"),  # Primary try 2
        OpenAIError("API Error"),  # Primary try 3
        mock_success_response,     # Fallback try 1 (Success)
    ])

    messages = [{"role": "user", "content": "Hello"}]

    # Execute
    response = await call_agent(messages)

    # Verify
    assert response == mock_success_response
    # 3 attempts for primary + 1 attempt for fallback
    assert mock_openai_client.chat.completions.create.call_count == 4

    # Verify models used
    calls = mock_openai_client.chat.completions.create.call_args_list
    assert calls[0].kwargs["model"] == "gpt-4o"
    assert calls[-1].kwargs["model"] == "gpt-4o-mini"


@pytest.mark.asyncio
async def test_call_agent_total_failure(mock_openai_client):
    """Test total failure when both models fail."""
    # Setup mock to always fail
    mock_openai_client.chat.completions.create = AsyncMock(side_effect=OpenAIError("Critical Failure"))

    messages = [{"role": "user", "content": "Hello"}]

    # Execute and verify
    with pytest.raises(LLMProxyError) as excinfo:
        await call_agent(messages)

    assert "service is temporarily unavailable" in str(excinfo.value)
    # 3 attempts for primary + 3 attempts for fallback
    assert mock_openai_client.chat.completions.create.call_count == 6


@pytest.mark.asyncio
async def test_call_agent_with_tools(mock_openai_client):
    """Test calling agent with tools."""
    mock_openai_client.chat.completions.create = AsyncMock(return_value=AsyncMock())

    messages = [{"role": "user", "content": "Add task"}]
    tools = [{"type": "function", "function": {"name": "create_task"}}]

    await call_agent(messages, tools=tools)

    # Verify
    call_kwargs = mock_openai_client.chat.completions.create.call_args.kwargs
    assert "tools" in call_kwargs
    assert call_kwargs["tools"] == tools
    assert call_kwargs["tool_choice"] == "auto"
