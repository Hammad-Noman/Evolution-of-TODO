"""User model for authentication and task ownership.

Reference: spec.md Section 3 (Data Model), ADR-003 (UUID Strategy).
Task: T011 (Phase 2: Foundational Infrastructure)
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlmodel import Field, Relationship, SQLModel


class User(SQLModel, table=True):
    """User account for authentication.

    Attributes:
        id: Unique user identifier (UUID).
        email: User's login email address (unique, indexed).
        password_hash: Argon2id hashed password.
        created_at: Account creation timestamp.
        tasks: Related tasks (one-to-many relationship).
    """

    __tablename__ = "user"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    password_hash: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    tasks: list["Task"] = Relationship(back_populates="user")
    sessions: list["Session"] = Relationship(back_populates="user")
    messages: list["Message"] = Relationship(back_populates="user")
