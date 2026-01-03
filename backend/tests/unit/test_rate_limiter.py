"""Unit tests for rate limiter middleware.

Reference: spec.md Task T-004 (Rate Limiter).
"""

import pytest
from uuid import uuid4

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.middleware.rate_limiter import (
    check_rate_limit,
    get_limiter,
    RateLimitError,
    rate_limit_exceeded_handler,
)

@pytest.fixture
def mock_request():
    """Create a mock FastAPI Request for testing."""
    class MockState:
        pass

    class MockClient:
        def __init__(self, host):
            self.host = host

    class MockRequest:
        def __init__(self):
            self.state = MockState()
            self.scope = {"type": "http"}
            self.client = MockClient("127.0.0.1")
            self.headers = {}

    return MockRequest()

def test_get_limiter_returns_limiter_instance():
    """Test that get_limiter returns a Limiter instance."""
    limiter = get_limiter()
    assert isinstance(limiter, Limiter)

def test_rate_limit_error_initialization():
    """Test that RateLimitError initializes with correct status."""
    retry_after = 30
    exc = RateLimitError(retry_after)
    assert exc.status_code == 429
    assert "30 seconds" in str(exc.detail)
    assert exc.retry_after == 30

@pytest.mark.asyncio
async def test_check_rate_limit_sets_user_id(mock_request):
    """Test that check_rate_limit sets user_id in request state."""
    user_id = str(uuid4())
    wrapper = check_rate_limit(user_id)

    await wrapper(mock_request)
    assert hasattr(mock_request.state, "user_id")
    assert mock_request.state.user_id == user_id

def test_rate_limit_exceeded_handler(mock_request):
    """Test the exception handler for rate limits."""
    from slowapi.errors import RateLimitExceeded

    # Mocking the limit object for the exception
    class MockLimit:
        def __init__(self):
            self.error_message = "Rate limit exceeded"

    exc = RateLimitExceeded(MockLimit())

    response = rate_limit_exceeded_handler(mock_request, exc)
    assert response.status_code == 429

def test_limiter_key_function(mock_request):
    """Test that the key function uses user_id when available."""
    limiter = get_limiter()
    user_id = "test-user-123"
    mock_request.state.user_id = user_id

    key = limiter._key_func(mock_request)
    assert user_id in key

def test_limiter_key_function_fallback(mock_request):
    """Test that the key function falls back to IP."""
    limiter = get_limiter()
    # No user_id in state

    key = limiter._key_func(mock_request)
    assert "127.0.0.1" in key
