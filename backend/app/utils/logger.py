"""Structured logging utilities for the agent service.

Reference: spec.md Task T-020 (Structured Logging)
"""

import structlog
from datetime import datetime
from typing import Any


def setup_logging() -> None:
    """Configure structlog for JSON-structured output."""
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True
    )


logger = structlog.get_logger()


def log_tool_call(tool_name: str, arguments: dict, user_id: str, session_id: str) -> None:
    """Log a tool call attempt.

    Args:
        tool_name: Name of the tool being called
        arguments: Arguments passed to the tool
        user_id: ID of the authenticated user
        session_id: ID of the chat session
    """
    logger.info(
        event="tool_call_attempt",
        tool_name=tool_name,
        arguments=arguments,
        user_id=user_id,
        session_id=session_id,
        timestamp=datetime.now().isoformat()
    )


def log_tool_failure(tool_name: str, error: str, user_id: str, session_id: str) -> None:
    """Log a tool call failure.

    Args:
        tool_name: Name of the tool that failed
        error: Error message or description
        user_id: ID of the authenticated user
        session_id: ID of the chat session
    """
    logger.error(
        event="tool_call_failure",
        tool_name=tool_name,
        error=error,
        user_id=user_id,
        session_id=session_id,
        timestamp=datetime.now().isoformat()
    )


def log_llm_latency(latency_ms: int, model: str, user_id: str, session_id: str) -> None:
    """Log LLM API latency.

    Args:
        latency_ms: Latency in milliseconds
        model: Model name used
        user_id: ID of the authenticated user
        session_id: ID of the chat session
    """
    logger.info(
        event="llm_latency",
        latency_ms=latency_ms,
        model=model,
        user_id=user_id,
        session_id=session_id,
        timestamp=datetime.now().isoformat()
    )


def log_parse_error(user_input: str, error_type: str, user_id: str, session_id: str) -> None:
    """Log a parse error during agent execution.

    Args:
        user_input: The user input that caused the error
        error_type: Type of error encountered
        user_id: ID of the authenticated user
        session_id: ID of the chat session
    """
    logger.warning(
        event="parse_error",
        user_input=user_input[:500],  # Truncate for safety
        error_type=error_type,
        user_id=user_id,
        session_id=session_id,
        timestamp=datetime.now().isoformat()
    )


def log_chat_message(role: str, user_id: str, session_id: str, message_length: int) -> None:
    """Log a chat message being processed.

    Args:
        role: Message role ('user' or 'assistant')
        user_id: ID of the authenticated user
        session_id: ID of the chat session
        message_length: Length of the message content
    """
    logger.info(
        event="chat_message",
        role=role,
        user_id=user_id,
        session_id=session_id,
        message_length=message_length,
        timestamp=datetime.now().isoformat()
    )


def log_rate_limit_hit(user_id: str, endpoint: str) -> None:
    """Log a rate limit violation.

    Args:
        user_id: ID of the user who hit the limit
        endpoint: Endpoint that was rate limited
    """
    logger.warning(
        event="rate_limit_exceeded",
        user_id=user_id,
        endpoint=endpoint,
        timestamp=datetime.now().isoformat()
    )


def log_sanitization(stats: dict[str, Any], user_id: str, session_id: str) -> None:
    """Log sanitization statistics.

    Args:
        stats: Dictionary containing sanitization stats
        user_id: ID of the authenticated user
        session_id: ID of the chat session
    """
    logger.info(
        event="message_sanitized",
        user_id=user_id,
        session_id=session_id,
        sanitization_stats=stats,
        timestamp=datetime.now().isoformat()
    )
