"""Session model for conversation threads.

Reference: spec.md Section 3 (Data Model), ADR-003 (UUID Strategy).
Task: T-001 (Phase III: Database Migration)
"""

from datetime import datetime, timezone
from typing import Any, Dict
from uuid import UUID, uuid4

from sqlalchemy import JSON, Index
from sqlmodel import Field, Relationship, SQLModel


class Session(SQLModel, table=True):
    """Conversation thread grouping related messages.

    Attributes:
        id: Unique session identifier (UUID).
        user_id: User reference (foreign key to User).
        started_at: Session start timestamp.
        ended_at: Session end timestamp (nullable).
        title: Session title (default: 'New Chat').
        metadata: JSON metadata for model_version, etc.
        messages: Related messages (one-to-many relationship).
        user: Related user (many-to-one relationship).
    """

    __tablename__ = "session"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", nullable=False)
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)
    ended_at: datetime | None = Field(default=None, nullable=True)
    title: str = Field(default="New Chat", max_length=200)
    extra_data: Dict[str, Any] = Field(default_factory=dict, sa_column_kwargs={"name": "metadata"}, sa_type=JSON)

    # Performance indexes (see spec.md Database Schema section)
    __table_args__ = (
        # Composite index for session history: (user_id, started_at DESC)
        # Optimizes: Fetch recent sessions for history sidebar
        Index("idx_session_user_started", "user_id", "started_at"),
    )

    # Relationships
    messages: list["Message"] = Relationship(back_populates="session")
    user: "User" = Relationship(back_populates="sessions")
