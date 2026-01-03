"""Authentication request and response schemas.

Reference: spec.md Section 4.1 (Auth Endpoints).
Task: T016 (Phase 3: Scenario A - Authentication)
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    """User registration request schema.

    Attributes:
        email: Valid email address.
        password: Password (min 8 chars, max 128 chars).
    """

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    """User login request schema.

    Attributes:
        email: User's email address.
        password: User's password.
    """

    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response schema (excludes password_hash).

    Attributes:
        id: User UUID.
        email: User's email address.
        created_at: Account creation timestamp.
    """

    id: UUID
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    """JWT token response schema.

    Attributes:
        access_token: JWT token string.
        token_type: Token type (always "bearer").
        expires_in: Token expiration in seconds.
    """

    access_token: str
    token_type: str = "bearer"
    expires_in: int = 3600
