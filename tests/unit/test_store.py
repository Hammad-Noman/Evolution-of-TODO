"""Unit tests for InMemoryStore.

Tests cover CRUD operations, ID generation, and error handling.
"""

import pytest

from app.store import InMemoryStore


@pytest.fixture
def store() -> InMemoryStore:
    """Create fresh InMemoryStore instance for each test."""
    return InMemoryStore()


class TestInMemoryStoreAdd:
    """Tests for InMemoryStore.add() method."""

    def test_add_task_returns_task_with_id(self, store: InMemoryStore) -> None:
        """Adding task returns Task object with assigned ID."""
        task = store.add(title="Test Task")

        assert task.id == 1
        assert task.title == "Test Task"

    def test_add_task_with_priority(self, store: InMemoryStore) -> None:
        """Adding task with priority sets correct priority."""
        task = store.add(title="Test Task", priority=1)

        assert task.priority == 1

    def test_add_task_default_priority_is_medium(self, store: InMemoryStore) -> None:
        """Adding task without priority uses default (2=medium)."""
        task = store.add(title="Test Task")

        assert task.priority == 2

    def test_add_multiple_tasks_increments_id(self, store: InMemoryStore) -> None:
        """Adding multiple tasks generates incrementing IDs."""
        task1 = store.add(title="Task 1")
        task2 = store.add(title="Task 2")
        task3 = store.add(title="Task 3")

        assert task1.id == 1
        assert task2.id == 2
        assert task3.id == 3


class TestInMemoryStoreGetAll:
    """Tests for InMemoryStore.get_all() method."""

    def test_get_all_empty_store_returns_empty_list(self, store: InMemoryStore) -> None:
        """Empty store returns empty list."""
        tasks = store.get_all()

        assert tasks == []

    def test_get_all_returns_all_tasks(self, store: InMemoryStore) -> None:
        """get_all() returns all added tasks."""
        store.add(title="Task 1")
        store.add(title="Task 2")

        tasks = store.get_all()

        assert len(tasks) == 2
        assert tasks[0].title == "Task 1"
        assert tasks[1].title == "Task 2"


class TestInMemoryStoreGetById:
    """Tests for InMemoryStore.get_by_id() method."""

    def test_get_by_id_returns_correct_task(self, store: InMemoryStore) -> None:
        """get_by_id() returns task with matching ID."""
        store.add(title="Task 1")
        task2 = store.add(title="Task 2")

        result = store.get_by_id(2)

        assert result == task2

    def test_get_by_id_not_found_raises_value_error(self, store: InMemoryStore) -> None:
        """get_by_id() raises ValueError for non-existent ID."""
        with pytest.raises(ValueError, match="Task not found: 99"):
            store.get_by_id(99)

    def test_get_by_id_after_delete_raises_value_error(
        self, store: InMemoryStore
    ) -> None:
        """get_by_id() raises ValueError for deleted task ID."""
        task = store.add(title="Task 1")
        store.delete(task.id)

        with pytest.raises(ValueError, match=f"Task not found: {task.id}"):
            store.get_by_id(task.id)


class TestInMemoryStoreDelete:
    """Tests for InMemoryStore.delete() method."""

    def test_delete_removes_task(self, store: InMemoryStore) -> None:
        """delete() removes task from store."""
        task = store.add(title="Task 1")

        result = store.delete(task.id)

        assert result is True
        assert store.get_all() == []

    def test_delete_not_found_raises_value_error(self, store: InMemoryStore) -> None:
        """delete() raises ValueError for non-existent ID."""
        with pytest.raises(ValueError, match="Task not found: 99"):
            store.delete(99)

    def test_delete_only_removes_specified_task(self, store: InMemoryStore) -> None:
        """delete() only removes the specified task."""
        task1 = store.add(title="Task 1")
        task2 = store.add(title="Task 2")

        store.delete(task1.id)

        tasks = store.get_all()
        assert len(tasks) == 1
        assert tasks[0] == task2


class TestInMemoryStoreUpdate:
    """Tests for InMemoryStore.update() method."""

    def test_update_title(self, store: InMemoryStore) -> None:
        """update() can change task title."""
        task = store.add(title="Original")

        updated = store.update(task.id, title="Updated")

        assert updated.title == "Updated"
        assert updated.priority == 2  # Unchanged

    def test_update_priority(self, store: InMemoryStore) -> None:
        """update() can change task priority."""
        task = store.add(title="Task", priority=2)

        updated = store.update(task.id, priority=1)

        assert updated.priority == 1
        assert updated.title == "Task"  # Unchanged

    def test_update_is_complete(self, store: InMemoryStore) -> None:
        """update() can change task completion status."""
        task = store.add(title="Task")

        updated = store.update(task.id, is_complete=True)

        assert updated.is_complete is True

    def test_update_multiple_fields(self, store: InMemoryStore) -> None:
        """update() can change multiple fields at once."""
        task = store.add(title="Original", priority=3)

        updated = store.update(task.id, title="Updated", priority=1)

        assert updated.title == "Updated"
        assert updated.priority == 1

    def test_update_not_found_raises_value_error(self, store: InMemoryStore) -> None:
        """update() raises ValueError for non-existent ID."""
        with pytest.raises(ValueError, match="Task not found: 99"):
            store.update(99, title="Updated")


class TestInMemoryStoreClear:
    """Tests for InMemoryStore.clear() method."""

    def test_clear_removes_all_tasks(self, store: InMemoryStore) -> None:
        """clear() removes all tasks from store."""
        store.add(title="Task 1")
        store.add(title="Task 2")

        store.clear()

        assert store.get_all() == []

    def test_clear_resets_id_counter(self, store: InMemoryStore) -> None:
        """clear() resets ID counter to 1."""
        store.add(title="Task 1")
        store.add(title="Task 2")

        store.clear()
        new_task = store.add(title="New Task")

        assert new_task.id == 1


class TestInMemoryStoreIdGeneration:
    """Tests for ID generation behavior."""

    def test_first_id_is_1(self, store: InMemoryStore) -> None:
        """First generated ID is 1."""
        task = store.add(title="First")
        assert task.id == 1

    def test_ids_are_sequential(self, store: InMemoryStore) -> None:
        """IDs are generated sequentially."""
        ids = [store.add(title=f"Task {i}").id for i in range(5)]
        assert ids == [1, 2, 3, 4, 5]

    def test_deleted_ids_are_not_reused(self, store: InMemoryStore) -> None:
        """Deleted task IDs are not reused."""
        task1 = store.add(title="Task 1")
        store.delete(task1.id)
        task2 = store.add(title="Task 2")

        assert task2.id == 2  # Not 1
