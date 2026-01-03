"""Database connection and session management.

Async SQLAlchemy engine with asyncpg driver for Neon PostgreSQL.
Reference: plan.md RD-001 (Database Driver Selection), ADR-003.
Task: T010 (Phase 2: Foundational Infrastructure)
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from config import settings

# Create async engine with asyncpg driver
# Reference: ADR-003 (UUID strategy), plan.md RD-001
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True if settings.ENVIRONMENT == "development" else False,
    future=True,
    pool_pre_ping=True,  # Verify connections before using
    pool_size=10,  # Connection pool size
    max_overflow=20,  # Max connections beyond pool_size
)

# Async session factory
async_session = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for FastAPI to get database session.

    Yields:
        AsyncSession: Database session for the request.

    Usage:
        @app.get("/users")
        async def get_users(session: AsyncSession = Depends(get_session)):
            ...
    """
    async with async_session() as session:
        yield session


async def create_tables() -> None:
    """Create all database tables.

    This function is called on application startup.
    In production, use Alembic migrations instead.
    """
    async with engine.begin() as conn:
        # Import all models to ensure they're registered
        from app.models.user import User  # noqa: F401
        from app.models.task import Task  # noqa: F401
        from app.models.message import Message  # noqa: F401
        from app.models.session import Session  # noqa: F401

        # Create all tables
        await conn.run_sync(SQLModel.metadata.create_all)


async def drop_tables() -> None:
    """Drop all database tables.

    WARNING: This deletes all data. Use only for testing.
    """
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
