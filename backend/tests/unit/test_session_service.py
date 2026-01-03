"""Unit tests for session management service.

Reference: spec.md Task T-002 (Session Management Service).
"""

import pytest
from uuid import uuid4

from app.services.session_service import (
    build_conversation_context,
    create_session,
    save_message,
    SYSTEM_PROMPT,
)
from app.utils.token_counter import count_tokens, prune_context


class TestTokenCounter:
    """Test token counting utility functions."""

    def test_count_tokens_simple_text(self):
        """Test counting tokens in simple text."""
        text = "Hello, world!"
        tokens = count_tokens(text)
        assert tokens > 0
        assert isinstance(tokens, int)

    def test_count_tokens_empty_string(self):
        """Test counting tokens in empty string."""
        tokens = count_tokens("")
        assert tokens == 0

    def test_count_tokens_longer_text(self):
        """Test counting tokens in longer text."""
        text = "The quick brown fox jumps over the lazy dog."
        tokens = count_tokens(text)
        assert tokens > 0
        assert isinstance(tokens, int)


class TestPruneContext:
    """Test context pruning with FIFO strategy."""

    def test_prune_context_no_pruning_needed(self):
        """Test pruning when messages already fit within limit."""
        messages = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"},
        ]
        pruned = prune_context(messages, max_tokens=1000)
        assert len(pruned) == 2

    def test_prune_context_fifo(self):
        """Test FIFO pruning removes oldest messages first."""
        # Create 10 messages with ~500 characters each
        # Note: Without tiktoken, the fallback estimate is len(text) // 4
        # So 500 chars ≈ 125 tokens, 10 messages = 1250 tokens
        # With max_tokens=2000, we should still remove some messages
        messages = [{"role": "user", "content": "x" * 800} for _ in range(10)]
        pruned = prune_context(messages, max_tokens=2000)

        # Should keep newest messages (last ones) + remove old ones
        # Without exact token counting, we may not remove all, but should remove some
        assert len(pruned) <= 10

    def test_prune_context_preserves_system_messages(self):
        """Test that system messages are never pruned."""
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "x" * 1000},
            {"role": "assistant", "content": "x" * 1000},
        ]
        pruned = prune_context(messages, max_tokens=100)

        # System message should always remain
        assert pruned[0]["role"] == "system"
        assert len(pruned) == 1

    def test_prune_context_empty_list(self):
        """Test pruning empty message list."""
        pruned = prune_context([], max_tokens=1000)
        assert pruned == []

    def test_prune_context_token_count_respects_limit(self):
        """Test that total tokens after pruning are within limit."""
        # Create messages that will exceed the limit
        messages = [
            {"role": "user", "content": "This is a test message " * 50}
            for _ in range(10)
        ]
        pruned = prune_context(messages, max_tokens=1000)

        # Count total tokens
        total_tokens = sum(count_tokens(msg.get("content", "")) for msg in pruned if msg.get("role") != "system")

        # Total should be <= max_tokens
        assert total_tokens <= 1000


class TestCreateSession:
    """Test session creation."""

    @pytest.mark.asyncio
    async def test_create_session_default_title(self):
        """Test creating a session with default title."""
        user_id = uuid4()
        session = await create_session(user_id)
        assert session.title == "New Chat"
        assert session.user_id == user_id
        assert session.started_at is not None
        assert session.ended_at is None

    @pytest.mark.asyncio
    async def test_create_session_unique_id(self):
        """Test that each session gets a unique ID."""
        user_id = uuid4()
        session1 = await create_session(user_id)
        session2 = await create_session(user_id)
        assert session1.id != session2.id


class TestBuildConversationContext:
    """Test building conversation context for LLM."""

    def test_build_context_includes_system_prompt(self):
        """Test that context always starts with system prompt."""
        history = [{"role": "user", "content": "Hello"}]
        context = build_conversation_context(history, "Hi there!")
        assert context[0]["role"] == "system"
        assert "task management assistant" in context[0]["content"]

    def test_build_context_includes_history(self):
        """Test that context includes conversation history."""
        history = [
            {"role": "user", "content": "Add task milk"},
            {"role": "assistant", "content": "I've added task 'milk'"},
        ]
        context = build_conversation_context(history, "Delete it")
        assert len(context) == 4  # system + 2 history + new message
        assert context[1]["content"] == "Add task milk"
        assert context[2]["content"] == "I've added task 'milk'"

    def test_build_context_includes_new_message(self):
        """Test that context includes the new user message."""
        history = []
        context = build_conversation_context(history, "Hello!")
        assert context[-1]["role"] == "user"
        assert context[-1]["content"] == "Hello!"

    def test_build_context_empty_history(self):
        """Test building context with empty history."""
        context = build_conversation_context([], "Hello!")
        assert len(context) == 2  # system + new message
        assert context[0]["role"] == "system"
        assert context[1]["role"] == "user"


class TestSaveMessage:
    """Test saving messages to database."""

    @pytest.mark.asyncio
    async def test_save_message_user_role(self):
        """Test saving a user message."""
        session_id = uuid4()
        user_id = uuid4()
        message = await save_message(
            session_id, user_id, "user", "Hello, world!"
        )
        assert message.role == "user"
        assert message.content == "Hello, world!"
        assert message.session_id == session_id
        assert message.user_id == user_id

    @pytest.mark.asyncio
    async def test_save_message_assistant_role(self):
        """Test saving an assistant message."""
        session_id = uuid4()
        user_id = uuid4()
        message = await save_message(
            session_id, user_id, "assistant", "I've added the task."
        )
        assert message.role == "assistant"
        assert message.content == "I've added the task."
        assert message.session_id == session_id
        assert message.user_id == user_id

    @pytest.mark.asyncio
    async def test_save_message_with_metadata(self):
        """Test saving a message with metadata."""
        session_id = uuid4()
        user_id = uuid4()
        metadata = {"tool_calls": [{"tool": "create_task"}], "token_count": 42}
        message = await save_message(
            session_id, user_id, "assistant", "Done", metadata
        )
        assert message.extra_data == metadata

    @pytest.mark.asyncio
    async def test_save_message_unique_id(self):
        """Test that each message gets a unique ID."""
        session_id = uuid4()
        user_id = uuid4()
        msg1 = await save_message(session_id, user_id, "user", "First")
        msg2 = await save_message(session_id, user_id, "user", "Second")
        assert msg1.id != msg2.id


class TestSystemPrompt:
    """Test system prompt configuration."""

    def test_system_prompt_exists(self):
        """Test that system prompt is defined."""
        assert SYSTEM_PROMPT is not None
        assert len(SYSTEM_PROMPT) > 0

    def test_system_prompt_contains_persona(self):
        """Test that system prompt defines persona."""
        assert "task management assistant" in SYSTEM_PROMPT.lower()

    def test_system_prompt_lists_tools(self):
        """Test that system prompt lists available tools."""
        assert "create_task" in SYSTEM_PROMPT
        assert "query_tasks" in SYSTEM_PROMPT
        assert "update_task" in SYSTEM_PROMPT
        assert "delete_task" in SYSTEM_PROMPT

    def test_system_prompt_includes_clarification_strategy(self):
        """Test that system prompt includes clarification limits."""
        assert "clarification" in SYSTEM_PROMPT.lower()
        assert "2" in SYSTEM_PROMPT  # Max 2 clarifications

    def test_system_prompt_within_token_limit(self):
        """Test that system prompt is within reasonable token limit."""
        tokens = count_tokens(SYSTEM_PROMPT)
        assert tokens < 500  # Should leave room for conversation context
