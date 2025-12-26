"""In-memory store for Todo CLI Application.

This module implements the InMemoryStore class with auto-incrementing ID generation.
Following Clean Code principles (Single Responsibility, Encapsulation).
ID generation logic resides within the store to manage its own state (per ADR-002).
"""

from app.models import Task


class InMemoryStore:
    """In-memory store for tasks with auto-incrementing ID generation.

    This store manages task persistence during application runtime.
    Data is lost on application restart (Phase I constraint).

    Attributes:
        _tasks: Dictionary mapping task IDs to Task objects.
        _next_id: Counter for generating unique task IDs.
    """

    def __init__(self) -> None:
        """Initialize empty store with ID counter starting at 1."""
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    def _generate_id(self) -> int:
        """Generate unique auto-incrementing ID.

        Returns:
            Next available task ID.
        """
        current_id = self._next_id
        self._next_id += 1
        return current_id

    def add(self, title: str, priority: int = 2, is_complete: bool = False) -> Task:
        """Add a new task to the store.

        Args:
            title: Task description/name.
            priority: Importance level (1=high, 2=medium, 3=low).
            is_complete: Initial completion status.

        Returns:
            Created Task object with assigned ID.
        """
        task_id = self._generate_id()
        task = Task(
            id=task_id,
            title=title,
            priority=priority,
            is_complete=is_complete,
        )
        self._tasks[task_id] = task
        return task

    def get_all(self) -> list[Task]:
        """Return all tasks in the store.

        Returns:
            List of all Task objects (empty list if none).
        """
        return list(self._tasks.values())

    def get_by_id(self, task_id: int) -> Task:
        """Get task by ID.

        Args:
            task_id: Task ID to retrieve.

        Returns:
            Task object with matching ID.

        Raises:
            ValueError: If task_id not found in store.
        """
        if task_id not in self._tasks:
            raise ValueError(f"Task not found: {task_id}")
        return self._tasks[task_id]

    def delete(self, task_id: int) -> bool:
        """Delete task from store.

        Args:
            task_id: Task ID to delete.

        Returns:
            True if task was deleted.

        Raises:
            ValueError: If task_id not found in store.
        """
        if task_id not in self._tasks:
            raise ValueError(f"Task not found: {task_id}")
        del self._tasks[task_id]
        return True

    def update(
        self,
        task_id: int,
        title: str | None = None,
        priority: int | None = None,
        is_complete: bool | None = None,
    ) -> Task:
        """Update task fields.

        Args:
            task_id: Task ID to update.
            title: New title (optional).
            priority: New priority (optional).
            is_complete: New completion status (optional).

        Returns:
            Updated Task object.

        Raises:
            ValueError: If task_id not found in store.
        """
        if task_id not in self._tasks:
            raise ValueError(f"Task not found: {task_id}")

        task = self._tasks[task_id]

        if title is not None:
            task.title = title
        if priority is not None:
            task.priority = priority
        if is_complete is not None:
            task.is_complete = is_complete

        return task

    def clear(self) -> None:
        """Clear all tasks from store (useful for testing)."""
        self._tasks.clear()
        self._next_id = 1


# Module-level store instance (singleton pattern for CLI use)
store = InMemoryStore()
