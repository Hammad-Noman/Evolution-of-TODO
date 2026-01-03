"""Task model with user ownership.

Reference: spec.md Section 3 (Data Model), ADR-003 (UUID Strategy).
Task: T012 (Phase 2: Foundational Infrastructure)
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Index
from sqlmodel import Field, Relationship, SQLModel


class Task(SQLModel, table=True):
    """Todo task with user ownership.

    Attributes:
        id: Unique task identifier (UUID).
        title: Task title (1-200 characters).
        description: Task description (optional, up to 1000 characters).
        priority: Task priority (1=High, 2=Medium, 3=Low).
        is_complete: Completion status.
        created_at: Task creation timestamp.
        updated_at: Last modification timestamp.
        user_id: Owner reference (foreign key to User).
        user: Related user (many-to-one relationship).
    """

    __tablename__ = "task"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    title: str = Field(max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    priority: int = Field(default=2, ge=1, le=3)
    is_complete: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = Field(default=None)

    # Foreign Key (UUID reference to User)
    user_id: UUID = Field(foreign_key="user.id", index=True)

    # Performance indexes (see spec.md Database Schema section)
    __table_args__ = (
        # Composite index for MCP tool optimization: (user_id, is_complete, priority)
        # Optimizes: query_tasks tool calls with filters
        Index("idx_task_user_completed_priority", "user_id", "is_complete", "priority"),
    )

    # Relationships
    user: "User" = Relationship(back_populates="tasks")
