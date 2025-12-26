"""Unit tests for controller business logic.

Tests cover all controller functions including validation and error handling.
"""

import pytest

from app import controller
from app.store import store


@pytest.fixture(autouse=True)
def clear_store() -> None:
    """Clear store before each test for isolation."""
    store.clear()


class TestAddTask:
    """Tests for controller.add_task() function."""

    def test_add_task_success(self) -> None:
        """add_task() creates task with valid inputs."""
        task = controller.add_task(title="Test Task", priority=1)

        assert task.id == 1
        assert task.title == "Test Task"
        assert task.priority == 1
        assert task.is_complete is False

    def test_add_task_default_priority(self) -> None:
        """add_task() uses priority 2 (medium) by default."""
        task = controller.add_task(title="Test Task")

        assert task.priority == 2

    def test_add_task_empty_title_raises_error(self) -> None:
        """add_task() raises ValueError for empty title."""
        with pytest.raises(ValueError, match="Title cannot be empty"):
            controller.add_task(title="")

    def test_add_task_whitespace_title_raises_error(self) -> None:
        """add_task() raises ValueError for whitespace-only title."""
        with pytest.raises(ValueError, match="Title cannot be empty"):
            controller.add_task(title="   ")

    def test_add_task_invalid_priority_zero_raises_error(self) -> None:
        """add_task() raises ValueError for priority 0."""
        with pytest.raises(ValueError, match="Priority must be 1, 2, or 3"):
            controller.add_task(title="Task", priority=0)

    def test_add_task_invalid_priority_four_raises_error(self) -> None:
        """add_task() raises ValueError for priority 4."""
        with pytest.raises(ValueError, match="Priority must be 1, 2, or 3"):
            controller.add_task(title="Task", priority=4)

    def test_add_task_invalid_priority_negative_raises_error(self) -> None:
        """add_task() raises ValueError for negative priority."""
        with pytest.raises(ValueError, match="Priority must be 1, 2, or 3"):
            controller.add_task(title="Task", priority=-1)

    def test_add_task_valid_priority_1(self) -> None:
        """add_task() accepts priority 1 (high)."""
        task = controller.add_task(title="Task", priority=1)
        assert task.priority == 1

    def test_add_task_valid_priority_2(self) -> None:
        """add_task() accepts priority 2 (medium)."""
        task = controller.add_task(title="Task", priority=2)
        assert task.priority == 2

    def test_add_task_valid_priority_3(self) -> None:
        """add_task() accepts priority 3 (low)."""
        task = controller.add_task(title="Task", priority=3)
        assert task.priority == 3


class TestGetAllTasks:
    """Tests for controller.get_all_tasks() function."""

    def test_get_all_tasks_empty(self) -> None:
        """get_all_tasks() returns empty list when no tasks exist."""
        tasks = controller.get_all_tasks()
        assert tasks == []

    def test_get_all_tasks_returns_all(self) -> None:
        """get_all_tasks() returns all tasks."""
        controller.add_task(title="Task 1")
        controller.add_task(title="Task 2")

        tasks = controller.get_all_tasks()

        assert len(tasks) == 2
        assert tasks[0].title == "Task 1"
        assert tasks[1].title == "Task 2"


class TestCompleteTask:
    """Tests for controller.complete_task() function."""

    def test_complete_task_success(self) -> None:
        """complete_task() marks task as complete."""
        task = controller.add_task(title="Task")

        updated_task, was_already_complete = controller.complete_task(task.id)

        assert updated_task.is_complete is True
        assert was_already_complete is False

    def test_complete_task_already_complete(self) -> None:
        """complete_task() returns was_already_complete=True for completed task."""
        task = controller.add_task(title="Task")
        controller.complete_task(task.id)

        updated_task, was_already_complete = controller.complete_task(task.id)

        assert updated_task.is_complete is True
        assert was_already_complete is True

    def test_complete_task_not_found_raises_error(self) -> None:
        """complete_task() raises ValueError for non-existent task."""
        with pytest.raises(ValueError, match="Task not found: 99"):
            controller.complete_task(99)


class TestDeleteTask:
    """Tests for controller.delete_task() function."""

    def test_delete_task_success(self) -> None:
        """delete_task() removes task from store."""
        task = controller.add_task(title="Task")

        result = controller.delete_task(task.id)

        assert result is True
        assert controller.get_all_tasks() == []

    def test_delete_task_not_found_raises_error(self) -> None:
        """delete_task() raises ValueError for non-existent task."""
        with pytest.raises(ValueError, match="Task not found: 99"):
            controller.delete_task(99)


class TestUpdateTask:
    """Tests for controller.update_task() function."""

    def test_update_task_title_only(self) -> None:
        """update_task() can update title only."""
        task = controller.add_task(title="Original", priority=2)

        updated = controller.update_task(task.id, title="Updated")

        assert updated.title == "Updated"
        assert updated.priority == 2  # Unchanged

    def test_update_task_priority_only(self) -> None:
        """update_task() can update priority only."""
        task = controller.add_task(title="Task", priority=2)

        updated = controller.update_task(task.id, priority=1)

        assert updated.title == "Task"  # Unchanged
        assert updated.priority == 1

    def test_update_task_both_fields(self) -> None:
        """update_task() can update both title and priority."""
        task = controller.add_task(title="Original", priority=3)

        updated = controller.update_task(task.id, title="Updated", priority=1)

        assert updated.title == "Updated"
        assert updated.priority == 1

    def test_update_task_no_args_raises_error(self) -> None:
        """update_task() raises ValueError when no updates provided."""
        task = controller.add_task(title="Task")

        with pytest.raises(
            ValueError, match="Nothing to update - provide --title or --priority"
        ):
            controller.update_task(task.id)

    def test_update_task_invalid_priority_raises_error(self) -> None:
        """update_task() raises ValueError for invalid priority."""
        task = controller.add_task(title="Task")

        with pytest.raises(ValueError, match="Priority must be 1, 2, or 3"):
            controller.update_task(task.id, priority=5)

    def test_update_task_empty_title_raises_error(self) -> None:
        """update_task() raises ValueError for empty title."""
        task = controller.add_task(title="Task")

        with pytest.raises(ValueError, match="Title cannot be empty"):
            controller.update_task(task.id, title="")

    def test_update_task_not_found_raises_error(self) -> None:
        """update_task() raises ValueError for non-existent task."""
        with pytest.raises(ValueError, match="Task not found: 99"):
            controller.update_task(99, title="Updated")
