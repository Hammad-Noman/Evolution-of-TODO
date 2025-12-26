"""Business logic controller for Todo CLI Application.

This module implements the controller layer with validation and business rules.
Following Clean Code principles (Single Responsibility, Separation of Concerns).
"""

from app.models import Task
from app.store import store

# Valid priority values (per specification and clarification)
VALID_PRIORITIES = {1, 2, 3}


def _validate_priority(priority: int) -> None:
    """Validate priority is within allowed range.

    Args:
        priority: Priority value to validate.

    Raises:
        ValueError: If priority is not 1, 2, or 3.
    """
    if priority not in VALID_PRIORITIES:
        raise ValueError("Priority must be 1, 2, or 3")


def _validate_title(title: str) -> None:
    """Validate title is not empty.

    Args:
        title: Title to validate.

    Raises:
        ValueError: If title is empty or whitespace only.
    """
    if not title or not title.strip():
        raise ValueError("Title cannot be empty")


def add_task(title: str, priority: int = 2) -> Task:
    """Add a new task with validation.

    Args:
        title: Task description (1-200 chars).
        priority: 1=high, 2=medium (default), 3=low.

    Returns:
        Task object with assigned ID.

    Raises:
        ValueError: If title empty or priority not 1/2/3.
    """
    _validate_title(title)
    _validate_priority(priority)

    return store.add(title=title, priority=priority)


def get_all_tasks() -> list[Task]:
    """Return all tasks in store.

    Returns:
        List of all Task objects (empty list if none).
    """
    return store.get_all()


def complete_task(task_id: int) -> tuple[Task, bool]:
    """Mark task as complete.

    Args:
        task_id: Task ID to complete.

    Returns:
        Tuple of (updated Task object, was_already_complete flag).

    Raises:
        ValueError: If task_id not found.
    """
    task = store.get_by_id(task_id)
    was_already_complete = task.is_complete

    if not was_already_complete:
        store.update(task_id, is_complete=True)

    return store.get_by_id(task_id), was_already_complete


def delete_task(task_id: int) -> bool:
    """Delete task from store.

    Args:
        task_id: Task ID to delete.

    Returns:
        True if task was deleted.

    Raises:
        ValueError: If task_id not found.
    """
    return store.delete(task_id)


def update_task(
    task_id: int,
    title: str | None = None,
    priority: int | None = None,
) -> Task:
    """Update task fields.

    Args:
        task_id: Task ID to update.
        title: New title (optional).
        priority: New priority 1/2/3 (optional).

    Returns:
        Updated Task object.

    Raises:
        ValueError: If task_id not found, no updates provided,
                   or priority not 1/2/3.
    """
    # Validate at least one update provided
    if title is None and priority is None:
        raise ValueError("Nothing to update - provide --title or --priority")

    # Validate priority if provided
    if priority is not None:
        _validate_priority(priority)

    # Validate title if provided
    if title is not None:
        _validate_title(title)

    return store.update(task_id, title=title, priority=priority)
