"""Tool Dispatcher Service for secure MCP tool execution.

Reference: spec.md Section 4.3 (MCP Tool Architecture - Context Injection).
Task: T-011 (Security Injection).
Responsible for extracting tool calls from LLM, injecting security context,
and returning formatted results.
"""

import json
import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.mcp_tools import TOOL_REGISTRY, ToolContext
from app.services.agent_service import format_tool_call_result

logger = logging.getLogger(__name__)


async def dispatch_tool_calls(
    tool_calls: List[Any],
    db: AsyncSession,
    user_id: UUID,
) -> List[Dict[str, str]]:
    """Dispatch multiple tool calls with secure context injection.

    This is the 'Security Gate' that ensures the LLM cannot bypass data isolation.
    It injects the authenticated user_id and database session into every tool call.

    Args:
        tool_calls: List of tool call objects from OpenAI API.
        db: Database session.
        user_id: Authenticated user ID.

    Returns:
        List of message dictionaries with role="tool" for the conversation context.
    """
    results = []
    context = ToolContext(db=db, user_id=user_id)

    for tool_call in tool_calls:
        tool_id = tool_call.id
        function_name = tool_call.function.name
        function_args_str = tool_call.function.arguments

        logger.info(f"Dispatching tool '{function_name}' for user {user_id} (ID: {tool_id})")

        try:
            # Parse arguments provided by LLM
            try:
                args = json.loads(function_args_str)
            except json.JSONDecodeError:
                logger.error(f"Invalid JSON in tool arguments: {function_args_str}")
                results.append(
                    format_tool_call_result(
                        tool_id, function_name, json.dumps({"error": "Invalid arguments format."})
                    )
                )
                continue

            # Check if tool exists in registry
            if function_name not in TOOL_REGISTRY:
                logger.warning(f"LLM attempted to call unknown tool: {function_name}")
                results.append(
                    format_tool_call_result(
                        tool_id, function_name, json.dumps({"error": f"Tool '{function_name}' not found."})
                    )
                )
                continue

            # Execute tool with security context injected
            # CRITICAL: Arguments from LLM are passed via kwargs, context is injected manually
            tool_func = TOOL_REGISTRY[function_name]
            result_str = await tool_func(context, **args)

            # Format result for LLM context
            results.append(format_tool_call_result(tool_id, function_name, result_str))

        except Exception as e:
            logger.error(f"Execution error in dispatcher for tool '{function_name}': {str(e)}")
            results.append(
                format_tool_call_result(
                    tool_id, function_name, json.dumps({"error": "Internal execution error."})
                )
            )

    return results


def extract_tool_calls(response: Any) -> List[Any]:
    """Helper to extract tool calls from an OpenAI response object.

    Args:
        response: ChatCompletion response from agent_service.

    Returns:
        List of tool calls or empty list if none.
    """
    if (
        hasattr(response, "choices") and
        len(response.choices) > 0 and
        hasattr(response.choices[0], "message") and
        hasattr(response.choices[0].message, "tool_calls") and
        response.choices[0].message.tool_calls
    ):
        return response.choices[0].message.tool_calls
    return []
