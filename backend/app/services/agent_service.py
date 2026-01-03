"""LLM Proxy Service for agent interactions.

Reference: spec.md Section 4.5 (Error Handling & Graceful Degradation).
Task: T-006 (LLM Proxy Service).
Implements automated retry with exponential backoff and model fallback.
"""

import time
from typing import Any, Dict, List, Optional

from openai import AsyncOpenAI, OpenAIError
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from config import settings
from app.utils.logger import logger, log_llm_latency

# Initialize Async client
# Note: In production, the API Key should be set in environment variables
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


class LLMProxyError(Exception):
    """Custom exception for LLM Proxy failures."""
    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__(message)
        self.original_error = original_error


@retry(
    stop=stop_after_attempt(settings.OPENAI_RETRY_ATTEMPTS),
    wait=wait_exponential(multiplier=1, min=1, max=4),
    retry=retry_if_exception_type((OpenAIError,)),
    reraise=True,
)
async def _call_llm_with_retry(
    messages: List[Dict[str, str]],
    model: str,
    tools: Optional[List[Dict[str, Any]]] = None,
    tool_choice: str = "auto",
) -> Any:
    """Internal helper to call OpenAI with retry logic.

    Args:
        messages: List of message dictionaries.
        model: Model name to use.
        tools: Optional list of tool definitions.
        tool_choice: Tool choice strategy.

    Returns:
        The chat completion response.
    """
    start_time = time.time()

    try:
        kwargs = {
            "model": model,
            "messages": messages,
            "max_tokens": settings.OPENAI_MAX_TOKENS,
        }

        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = tool_choice

        response = await client.chat.completions.create(**kwargs)

        # Log latency
        latency_ms = int((time.time() - start_time) * 1000)
        log_llm_latency(latency_ms, model, "system", "agent_service")

        return response

    except OpenAIError as e:
        latency_ms = int((time.time() - start_time) * 1000)
        logger.error(
            f"OpenAI API error after {latency_ms}ms: {str(e)}",
            model=model,
            latency_ms=latency_ms
        )
        raise


async def call_agent(
    messages: List[Dict[str, str]],
    tools: Optional[List[Dict[str, Any]]] = None,
    tool_choice: str = "auto",
) -> Any:
    """Call the AI agent with automated fallback and retry logic.

    Layer 1: Retry with exponential backoff for primary model.
    Layer 2: Fallback to secondary model if primary fails.
    Layer 3: Graceful failure with user-friendly error.

    Args:
        messages: List of conversation messages.
        tools: Optional list of MCP tool definitions.
        tool_choice: How the model should use tools.

    Returns:
        ChatCompletion response object.

    Raises:
        LLMProxyError: If all retry and fallback attempts fail.
    """
    # Layer 1: Try primary model with retries
    try:
        return await _call_llm_with_retry(
            messages=messages,
            model=settings.OPENAI_MODEL,
            tools=tools,
            tool_choice=tool_choice,
        )
    except Exception as e:
        logger.warning(
            f"Primary model ({settings.OPENAI_MODEL}) failed after retries. "
            f"Falling back to {settings.OPENAI_FALLBACK_MODEL}. Error: {str(e)}"
        )

    # Layer 2: Try fallback model with retries
    try:
        return await _call_llm_with_retry(
            messages=messages,
            model=settings.OPENAI_FALLBACK_MODEL,
            tools=tools,
            tool_choice=tool_choice,
        )
    except Exception as e:
        logger.error(f"Fallback model failed as well: {str(e)}")
        # Layer 3: Graceful failure
        raise LLMProxyError(
            "AI service is temporarily unavailable. Please try again later.",
            original_error=e
        ) from e


def format_tool_call_result(tool_call_id: str, function_name: str, content: str) -> Dict[str, str]:
    """Format a tool execution result for the LLM context.

    Args:
        tool_call_id: The ID of the tool call from the LLM.
        function_name: The name of the function that was called.
        content: The JSON-encoded result of the tool execution.

    Returns:
        A message dictionary with role="tool".
    """
    return {
        "role": "tool",
        "tool_call_id": tool_call_id,
        "name": function_name,
        "content": content,
    }
