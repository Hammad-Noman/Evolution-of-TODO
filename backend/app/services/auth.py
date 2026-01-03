"""Authentication service with business logic.

Reference: spec.md Scenario A (Authentication), ADR-003.
Task: T017 (Phase 3: Scenario A - Authentication)
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models.user import User
from app.utils.security import hash_password, verify_password


class AuthService:
    """Authentication service for user registration and login."""

    @staticmethod
    async def register_user(
        session: AsyncSession,
        email: str,
        password: str,
    ) -> User:
        """Register a new user account.

        Args:
            session: Database session.
            email: User's email address.
            password: Plain text password (will be hashed).

        Returns:
            User: Created user object.

        Raises:
            ValueError: If email already exists.
        """
        # Check if email already exists
        statement = select(User).where(User.email == email)
        result = await session.execute(statement)
        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise ValueError("Email already registered")

        # Hash password using Argon2id
        hashed_password = hash_password(password)

        # Create User object
        user = User(
            email=email,
            password_hash=hashed_password,
        )

        # Add to session and commit
        session.add(user)
        await session.commit()
        await session.refresh(user)

        return user

    @staticmethod
    async def authenticate_user(
        session: AsyncSession,
        email: str,
        password: str,
    ) -> User | None:
        """Authenticate user with email and password.

        Args:
            session: Database session.
            email: User's email address.
            password: Plain text password to verify.

        Returns:
            User | None: User object if valid, None if invalid.
        """
        # Query user by email
        statement = select(User).where(User.email == email)
        result = await session.execute(statement)
        user = result.scalar_one_or_none()

        if not user:
            return None

        # Verify password using Argon2id
        if not verify_password(password, user.password_hash):
            return None

        return user
