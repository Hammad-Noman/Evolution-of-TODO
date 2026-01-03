"""Pytest configuration and fixtures for testing.

Reference: spec.md Section 8.1 (Backend Testing), tasks.md T038
"""

import asyncio
from typing import AsyncGenerator, Generator
from uuid import uuid4

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlmodel import SQLModel

from app.database import get_session
from app.main import app
from app.models.user import User
from app.utils.security import hash_password

# Test database URL (in-memory SQLite)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create event loop for async tests.

    Yields:
        Event loop for the test session.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def async_session() -> AsyncGenerator[AsyncSession, None]:
    """Create async database session for testing.

    Yields:
        Async database session.

    Reference: tasks.md T038 (Phase 4: Testing Infrastructure)
    """
    # Create async engine with in-memory SQLite
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    # Create session factory
    async_session_maker = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    # Yield session
    async with async_session_maker() as session:
        yield session

    # Cleanup: Drop all tables
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)

    await engine.dispose()


@pytest.fixture(scope="function")
async def test_client(async_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create test client with dependency override.

    Args:
        async_session: Test database session.

    Yields:
        Async test client.

    Reference: tasks.md T038 (Phase 4: Testing Infrastructure)
    """
    # Override database dependency
    async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
        yield async_session

    app.dependency_overrides[get_session] = override_get_session

    # Create test client
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        yield client

    # Clear overrides
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
async def test_user(async_session: AsyncSession) -> User:
    """Create test user in database.

    Args:
        async_session: Test database session.

    Returns:
        Created test user.

    Reference: tasks.md T038 (Phase 4: Testing Infrastructure)
    """
    user = User(
        id=uuid4(),
        email="testuser@example.com",
        password_hash=hash_password("testpassword123"),
    )
    async_session.add(user)
    await async_session.commit()
    await async_session.refresh(user)
    return user


@pytest.fixture(scope="function")
async def authenticated_client(
    test_client: AsyncClient,
    test_user: User,
) -> AsyncClient:
    """Create authenticated test client with HTTP-Only cookie.

    Args:
        test_client: Base test client.
        test_user: Test user for authentication.

    Returns:
        Authenticated test client with cookie.

    Reference: ADR-003 (HTTP-Only cookies), tasks.md T038
    """
    # Login to get cookie
    response = await test_client.post(
        "/api/v1/auth/login",
        json={
            "email": test_user.email,
            "password": "testpassword123",
        },
    )
    assert response.status_code == 200

    # Cookie is automatically stored in client
    return test_client
