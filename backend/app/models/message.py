"""Message model for conversation history.

Reference: spec.md Section 3 (Data Model), ADR-003 (UUID Strategy).
Task: T-001 (Phase III: Database Migration)
"""

from datetime import datetime, timezone
from typing import Any, Dict
from uuid import UUID, uuid4

from sqlalchemy import JSON, Index
from sqlmodel import Field, Relationship, SQLModel


class Message(SQLModel, table=True):
    """Single message in a conversation.

    Attributes:
        id: Unique message identifier (UUID).
        session_id: Session reference (foreign key to Session).
        user_id: User reference (foreign key to User).
        role: Message role ('user' or 'assistant').
        content: Message text content.
        created_at: Message creation timestamp.
        metadata: JSON metadata for tool_calls, tool_results, token_count.
        session: Related session (many-to-one relationship).
        user: Related user (many-to-one relationship).
    """

    __tablename__ = "message"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    session_id: UUID = Field(foreign_key="session.id", nullable=False)
    user_id: UUID = Field(foreign_key="user.id", nullable=False)
    role: str = Field(max_length=20, nullable=False)  # 'user' or 'assistant'
    content: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), index=True)
    extra_data: Dict[str, Any] = Field(default_factory=dict, sa_column_kwargs={"name": "metadata"}, sa_type=JSON)

    # Performance indexes (see spec.md Database Schema section)
    __table_args__ = (
        # Composite index for context retrieval: (session_id, created_at DESC)
        # Optimizes: Fetch last N messages for context window
        Index("idx_message_session_created", "session_id", "created_at"),
        # Index for user queries: user_id
        Index("idx_message_user", "user_id"),
    )

    # Relationships
    session: "Session" = Relationship(back_populates="messages")
    user: "User" = Relationship(back_populates="messages")
