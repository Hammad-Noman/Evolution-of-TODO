"""Integration tests for authentication endpoints.

Reference: spec.md Section 4.1 (Auth Endpoints), tasks.md T039
Scenarios: User registration, login, logout, duplicate email handling
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestAuthRegistration:
    """Test cases for user registration endpoint.

    Reference: spec.md Section 2 (Scenario A), tasks.md T039
    """

    async def test_register_success(self, test_client: AsyncClient):
        """Test successful user registration.

        Scenario: Given valid email and password (8+ chars),
                 When user submits registration form,
                 Then account is created and user sees success message.

        Reference: spec.md Scenario A.1
        """
        response = await test_client.post(
            "/api/v1/auth/register",
            json={
                "email": "newuser@example.com",
                "password": "validpassword123",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "newuser@example.com"
        assert "id" in data
        assert "created_at" in data
        assert "password" not in data  # Password should not be in response

    async def test_register_duplicate_email(self, test_client: AsyncClient, test_user):
        """Test registration with existing email returns 409.

        Scenario: Given user tries to register with existing email,
                 When form is submitted,
                 Then error message 'Email already registered' appears.

        Reference: spec.md Scenario A.2
        """
        response = await test_client.post(
            "/api/v1/auth/register",
            json={
                "email": test_user.email,
                "password": "anotherpassword123",
            },
        )

        assert response.status_code == 409
        data = response.json()
        assert "already registered" in data["detail"].lower()

    async def test_register_invalid_email(self, test_client: AsyncClient):
        """Test registration with invalid email format."""
        response = await test_client.post(
            "/api/v1/auth/register",
            json={
                "email": "not-an-email",
                "password": "validpassword123",
            },
        )

        assert response.status_code == 422  # Validation error

    async def test_register_short_password(self, test_client: AsyncClient):
        """Test registration with password less than 8 characters."""
        response = await test_client.post(
            "/api/v1/auth/register",
            json={
                "email": "user@example.com",
                "password": "short",
            },
        )

        assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
class TestAuthLogin:
    """Test cases for user login endpoint.

    Reference: spec.md Section 2 (Scenario A), tasks.md T039
    """

    async def test_login_success(self, test_client: AsyncClient, test_user):
        """Test successful login with correct credentials.

        Scenario: Given registered user is on login page,
                 When user submits correct credentials,
                 Then JWT token is issued and user is redirected to dashboard.

        Reference: spec.md Scenario A.3
        """
        response = await test_client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "testpassword123",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] > 0

        # Verify HTTP-Only cookie is set
        cookies = response.cookies
        assert "access_token" in cookies
        # Note: httponly flag is set on server but not visible in test

    async def test_login_invalid_password(self, test_client: AsyncClient, test_user):
        """Test login with incorrect password returns 401.

        Scenario: Given user submits incorrect password,
                 When login is attempted,
                 Then error 'Invalid credentials' appears.

        Reference: spec.md Scenario A.4
        """
        response = await test_client.post(
            "/api/v1/auth/login",
            json={
                "email": test_user.email,
                "password": "wrongpassword",
            },
        )

        assert response.status_code == 401
        data = response.json()
        assert "invalid" in data["detail"].lower()

    async def test_login_nonexistent_user(self, test_client: AsyncClient):
        """Test login with non-existent email returns 401."""
        response = await test_client.post(
            "/api/v1/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "password123",
            },
        )

        assert response.status_code == 401
        data = response.json()
        assert "invalid" in data["detail"].lower()


@pytest.mark.asyncio
class TestAuthLogout:
    """Test cases for user logout endpoint.

    Reference: spec.md Section 2 (Scenario A), tasks.md T039
    """

    async def test_logout_success(self, authenticated_client: AsyncClient):
        """Test successful logout clears cookie.

        Scenario: Given user is authenticated,
                 When user clicks 'Logout',
                 Then token is invalidated and user is redirected to login.

        Reference: spec.md Scenario A.5
        """
        response = await authenticated_client.post("/api/v1/auth/logout")

        assert response.status_code == 200
        data = response.json()
        assert "logged out" in data["message"].lower()

        # Verify cookie is cleared (max_age=0)
        cookies = response.cookies
        # Cookie should be present but with empty value or expired
        if "access_token" in cookies:
            assert cookies["access_token"] == "" or cookies.get("max-age") == "0"


@pytest.mark.asyncio
class TestAuthMe:
    """Test cases for get current user endpoint."""

    async def test_get_me_success(self, authenticated_client: AsyncClient, test_user):
        """Test getting current authenticated user profile."""
        response = await authenticated_client.get("/api/v1/auth/me")

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email
        assert data["id"] == str(test_user.id)
        assert "password" not in data

    async def test_get_me_unauthenticated(self, test_client: AsyncClient):
        """Test getting current user without authentication returns 401."""
        response = await test_client.get("/api/v1/auth/me")

        assert response.status_code == 401
        data = response.json()
        assert "not authenticated" in data["detail"].lower()
