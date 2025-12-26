"""Task data model for Todo CLI Application.

This module defines the Task dataclass representing a single todo item.
Following Clean Code principles (Single Responsibility).
"""

from dataclasses import dataclass, field


@dataclass
class Task:
    """Represents a single todo item.

    Attributes:
        id: Unique identifier (auto-incrementing integer starting from 1).
        title: Task description/name (string, 1-200 characters).
        priority: Importance level (integer: 1=high, 2=medium, 3=low).
        is_complete: Completion status (boolean, default False).
    """

    id: int
    title: str
    priority: int = field(default=2)
    is_complete: bool = field(default=False)

    def __post_init__(self) -> None:
        """Validate task attributes after initialization."""
        if not self.title or not self.title.strip():
            raise ValueError("Title cannot be empty")
        if len(self.title) > 200:
            raise ValueError("Title cannot exceed 200 characters")
