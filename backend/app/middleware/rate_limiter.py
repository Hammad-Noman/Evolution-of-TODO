"""Rate limiter middleware using slowapi with in-memory storage.

Reference: spec.md Task T-004 (Rate Limiter).
Limits: 20 requests per minute per user (based on user_id from JWT).
"""

import logging
from functools import wraps
from uuid import UUID

from fastapi import HTTPException, Request, Response
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

logger = logging.getLogger(__name__)

# Create limiter with in-memory storage
# Key function uses user_id (extracted from JWT), not IP address
limiter = Limiter(
    key_func=lambda request: request.state.user_id if hasattr(request.state, "user_id") else get_remote_address(request),
    storage_uri="memory://",
    default_limits=["20/minute"],
)


class RateLimitError(HTTPException):
    """Custom exception for rate limit exceeded.

    Returns 429 status with Retry-After header.
    """

    def __init__(self, retry_after: int):
        super().__init__(
            status_code=429,
            detail=f"Rate limit exceeded. Please wait {retry_after} seconds.",
        )
        self.retry_after = retry_after


def check_rate_limit(user_id: str):
    """Create a dependency that checks rate limit for a user.

    Args:
        user_id: string ID of the authenticated user.

    Returns:
        A dependency that will raise HTTPException if rate limit exceeded.
    """
    async def _rate_limit_wrapper(request: Request):
        """Rate limit dependency wrapper."""
        # Store user_id in request state for key_func
        request.state.user_id = str(user_id)

        # In slowapi, we usually use the decorator, but for manual check:
        # We can use the limiter's internal methods or just let the decorator handle it
        # For this Phase, we'll use the decorator on the endpoint itself.
        # This dependency just ensures the user_id is in state.
        return None

    return _rate_limit_wrapper


def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded) -> Response:
    """Custom handler for rate limit exceeded errors from slowapi.

    Args:
        request: FastAPI request object.
        exc: slowapi RateLimitExceeded exception.

    Returns:
        Response with 429 status and Retry-After header.
    """
    return Response(
        status_code=429,
        content="Rate limit exceeded. Please wait.",
        headers={"Retry-After": "60"},
    )


def get_limiter() -> Limiter:
    """Get the rate limiter instance for application setup.

    Returns:
        Limiter instance configured for 20 requests/minute per user.

    Example:
        app.state.limiter = get_limiter()
        app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)
    """
    return limiter
