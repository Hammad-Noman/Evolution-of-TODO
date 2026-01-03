"""Unit tests for System Prompt.

Reference: spec.md Task T-012 (System Prompt V1).
Ensures prompt contains critical instructions for persona and constraints.
"""

from app.services.session_service import SYSTEM_PROMPT


class TestSystemPrompt:
    """Test system prompt content and constraints."""

    def test_prompt_has_persona(self):
        """Verify the prompt defines the assistant's persona."""
        assert "task management assistant" in SYSTEM_PROMPT.lower()
        assert "helpful" in SYSTEM_PROMPT.lower()

    def test_prompt_lists_all_tools(self):
        """Verify all 4 MCP tools are mentioned."""
        tools = ["create_task", "query_tasks", "update_task", "delete_task"]
        for tool in tools:
            assert tool in SYSTEM_PROMPT

    def test_prompt_has_clarification_limit(self):
        """Verify the 2-turn clarification limit is mentioned."""
        assert "Max 2 clarifications" in SYSTEM_PROMPT
        assert "task form" in SYSTEM_PROMPT.lower()

    def test_prompt_has_temporal_awareness(self):
        """Verify temporal awareness instruction."""
        assert "temporal awareness" in SYSTEM_PROMPT.lower()
        assert "relative dates" in SYSTEM_PROMPT.lower()

    def test_prompt_has_form_marker(self):
        """Verify the specific form fallback marker is included."""
        assert "[Use the task form to create this task]" in SYSTEM_PROMPT

    def test_prompt_is_concise(self):
        """Verify instructions for conciseness."""
        assert "concise" in SYSTEM_PROMPT.lower()
        assert "1-2 sentences" in SYSTEM_PROMPT.lower()

    def test_prompt_includes_error_handling(self):
        """Verify error handling instructions."""
        assert "error handling" in SYSTEM_PROMPT.lower()
        assert "out of scope" in SYSTEM_PROMPT.lower()
