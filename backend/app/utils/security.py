"""Security utilities for authentication.

Password hashing with Argon2id and JWT token management.
Reference: plan.md RD-002 (Password Hashing), RD-003 (JWT), ADR-003.
Task: T014, T015 (Phase 2: Foundational Infrastructure)
"""

from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from jose import JWTError, jwt

from config import settings

# Initialize Argon2 password hasher with secure parameters
# Reference: OWASP recommendations, plan.md RD-002
ph = PasswordHasher(
    time_cost=3,  # Number of iterations
    memory_cost=65536,  # Memory usage in KiB (64 MB)
    parallelism=4,  # Number of parallel threads
    hash_len=32,  # Hash length in bytes
    salt_len=16,  # Salt length in bytes
)


def hash_password(password: str) -> str:
    """Hash a password using Argon2id.

    Args:
        password: Plain text password to hash.

    Returns:
        str: Argon2id hashed password.

    Example:
        >>> hashed = hash_password("mySecurePassword123")
        >>> hashed.startswith("$argon2id$")
        True
    """
    return ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash.

    Args:
        plain_password: Plain text password to verify.
        hashed_password: Argon2id hashed password.

    Returns:
        bool: True if password matches, False otherwise.

    Example:
        >>> hashed = hash_password("password123")
        >>> verify_password("password123", hashed)
        True
        >>> verify_password("wrongpassword", hashed)
        False
    """
    try:
        ph.verify(hashed_password, plain_password)
        return True
    except VerifyMismatchError:
        return False


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create JWT access token.

    Args:
        data: Data to encode in token (typically {"sub": user_id}).
        expires_delta: Token expiration time. Defaults to configured value.

    Returns:
        str: Encoded JWT token.

    Reference: ADR-003 (HTTP-Only cookies), plan.md RD-003.

    Example:
        >>> token = create_access_token({"sub": "user-uuid"})
        >>> len(token) > 100
        True
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    return encoded_jwt


def decode_access_token(token: str) -> dict | None:
    """Decode and validate JWT access token.

    Args:
        token: JWT token string to decode.

    Returns:
        dict | None: Decoded token payload if valid, None if invalid/expired.

    Example:
        >>> token = create_access_token({"sub": "user-123"})
        >>> payload = decode_access_token(token)
        >>> payload["sub"]
        'user-123'
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        return payload
    except JWTError:
        return None
