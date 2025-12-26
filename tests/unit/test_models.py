"""Unit tests for Task data model.

Tests cover Task dataclass creation, defaults, and validation.
"""

import pytest

from app.models import Task


class TestTaskCreation:
    """Tests for Task dataclass creation and defaults."""

    def test_task_creation_with_all_fields(self) -> None:
        """Task can be created with all fields specified."""
        task = Task(id=1, title="Test Task", priority=1, is_complete=True)

        assert task.id == 1
        assert task.title == "Test Task"
        assert task.priority == 1
        assert task.is_complete is True

    def test_task_creation_with_defaults(self) -> None:
        """Task uses default values for priority and is_complete."""
        task = Task(id=1, title="Test Task")

        assert task.id == 1
        assert task.title == "Test Task"
        assert task.priority == 2  # Default: medium
        assert task.is_complete is False  # Default: not complete

    def test_task_priority_default_is_medium(self) -> None:
        """Default priority is 2 (medium)."""
        task = Task(id=1, title="Test")
        assert task.priority == 2

    def test_task_is_complete_default_is_false(self) -> None:
        """Default is_complete is False."""
        task = Task(id=1, title="Test")
        assert task.is_complete is False


class TestTaskValidation:
    """Tests for Task dataclass validation."""

    def test_empty_title_raises_value_error(self) -> None:
        """Empty title raises ValueError."""
        with pytest.raises(ValueError, match="Title cannot be empty"):
            Task(id=1, title="")

    def test_whitespace_only_title_raises_value_error(self) -> None:
        """Whitespace-only title raises ValueError."""
        with pytest.raises(ValueError, match="Title cannot be empty"):
            Task(id=1, title="   ")

    def test_title_exceeding_200_chars_raises_value_error(self) -> None:
        """Title exceeding 200 characters raises ValueError."""
        long_title = "x" * 201
        with pytest.raises(ValueError, match="Title cannot exceed 200 characters"):
            Task(id=1, title=long_title)

    def test_title_exactly_200_chars_is_valid(self) -> None:
        """Title with exactly 200 characters is valid."""
        title = "x" * 200
        task = Task(id=1, title=title)
        assert len(task.title) == 200


class TestTaskEquality:
    """Tests for Task dataclass equality."""

    def test_tasks_with_same_fields_are_equal(self) -> None:
        """Tasks with identical fields are equal."""
        task1 = Task(id=1, title="Test", priority=1, is_complete=False)
        task2 = Task(id=1, title="Test", priority=1, is_complete=False)
        assert task1 == task2

    def test_tasks_with_different_ids_are_not_equal(self) -> None:
        """Tasks with different IDs are not equal."""
        task1 = Task(id=1, title="Test")
        task2 = Task(id=2, title="Test")
        assert task1 != task2
