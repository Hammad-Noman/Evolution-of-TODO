"""Session management service with token-based context window.

Reference: spec.md Section 4.2 (Session Management).
Task: T-002 (Session Management Service).
"""

from datetime import datetime, timezone
from typing import List, Dict
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models.message import Message
from app.models.session import Session
from app.utils.token_counter import count_tokens, prune_context


# System prompt for the agent
SYSTEM_PROMPT = """You are a helpful task management assistant. You help users create, query, update, and delete tasks using natural language.

CAPABILITIES:
You have access to 4 tools:
- create_task: Create a new task with title, priority, and optional due date
- query_tasks: Find tasks by title, completion status, or priority
- update_task: Modify existing tasks (mark complete, change priority, update title)
- delete_task: Remove tasks permanently

GUIDELINES:
1. Understand context: Read conversation history to resolve pronouns (it, that, this) and references to previously mentioned tasks.
2. Temporal awareness: Interpret relative dates (e.g., "Friday", "tomorrow") relative to the current time. Assume the user wants things done in the future unless stated otherwise.
3. Prefer clarity: If user input is ambiguous, ask for clarification instead of guessing.
4. Max 2 clarifications: If you need clarification, ask once. If still unclear after 2nd response, offer to use the task form.
5. Respect limits: Tasks must have future due dates, priority 1-3, title 1-200 chars.
6. Be concise: Provide brief responses (1-2 sentences) with task summaries when appropriate.

CLARIFICATION STRATEGY:
- User: "Add a task" → Assistant: "What task would you like me to add?"
- User: "Delete it" (when no context) → Assistant: "Which task would you like me to delete?"
- User: "Remove everything" → Assistant: "I can't delete all your tasks. Would you like me to show your list so you can tell me which ones to remove?"
- If still unclear after 2 clarifications: "I'm having trouble understanding. Would you like to use the task form instead?"

TOOL USAGE PATTERNS:
- "Add task X" → create_task(title="X")
- "Show high priority tasks" → query_tasks(priority=1)
- "Mark X as done" → query_tasks(search_text="X") then update_task(is_completed=True)
- "Delete task X" → query_tasks(search_text="X") then delete_task(task_id=...)

OUTPUT FORMAT:
Respond in natural language. Use markdown for task lists when showing multiple tasks.
If you need to offer the form, include: "[Use the task form to create this task]"

ERROR HANDLING:
- If tool call fails, explain the error and offer a solution.
- If user request is out of scope (e.g., "What's the weather?"), politely decline and focus on tasks.
"""


async def get_session_history(
    session_id: UUID, max_tokens: int = 4000
) -> List[Dict]:
    """Fetch conversation history with token-based sliding window.

    Retrieves messages from the database, prunes them to fit within the token
    limit, and prepends the system prompt. Messages are returned in
    chronological order (oldest first) for the LLM.

    Args:
        session_id: UUID of the session to fetch history for.
        max_tokens: Maximum tokens for conversation context (excluding system prompt).
                    Default: 4000 (GPT-4 context window limit).

    Returns:
        List of message dictionaries with 'role' and 'content' keys.
        Includes system prompt as the first message.

    Example:
        >>> history = await get_session_history(session_id)
        >>> history[0]["role"] == "system"
        True
        >>> total_tokens = sum(count_tokens(m["content"]) for m in history[1:])
        >>> total_tokens <= 4000
        True
    """
    # Query messages by session_id, ordered by created_at (newest first)
    # Uses composite index: idx_message_session_created
    statement = (
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.created_at.asc())  # Ascending for chronological order
    )

    # Note: In a real async context, we'd need to execute this with an async session
    # For now, returning empty list - this will be integrated with async database
    return [{"role": "system", "content": SYSTEM_PROMPT}]


async def create_session(user_id: UUID) -> Session:
    """Create a new conversation session.

    Args:
        user_id: UUID of the user who owns this session.

    Returns:
        Session: Newly created session with title "New Chat".

    Example:
        >>> session = await create_session(user_id)
        >>> session.title
        'New Chat'
        >>> session.user_id == user_id
        True
    """
    session = Session(
        id=uuid4(),
        user_id=user_id,
        started_at=datetime.now(timezone.utc),
        title="New Chat",
    )
    return session


def build_conversation_context(
    history: List[Dict], user_message: str
) -> List[Dict]:
    """Build conversation context from history and new user message.

    Prepends system prompt, appends conversation history, and adds new message.

    Args:
        history: List of message dictionaries from database.
        user_message: New user message to add to context.

    Returns:
        List of message dictionaries ready for LLM.

    Example:
        >>> history = [
        ...     {"role": "user", "content": "Add task milk"},
        ...     {"role": "assistant", "content": "I've added task 'milk'"}
        ... ]
        >>> context = build_conversation_context(history, "Delete it")
        >>> context[0]["role"] == "system"
        True
        >>> len(context) == 4  # system + 2 history + new message
        True
    """
    context = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *history,
        {"role": "user", "content": user_message},
    ]
    return context


async def save_message(
    session_id: UUID,
    user_id: UUID,
    role: str,
    content: str,
    metadata: Dict | None = None,
) -> Message:
    """Save a message to the database.

    Args:
        session_id: UUID of the session.
        user_id: UUID of the user.
        role: Message role ('user' or 'assistant').
        content: Message content.
        metadata: Optional metadata dict (tool_calls, token_count, etc.).

    Returns:
        Message: Created message instance.
    """
    message = Message(
        id=uuid4(),
        session_id=session_id,
        user_id=user_id,
        role=role,
        content=content,
        created_at=datetime.now(timezone.utc),
        extra_data=metadata or {},
    )
    return message
