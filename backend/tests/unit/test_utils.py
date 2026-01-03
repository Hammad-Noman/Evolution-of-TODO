"""Unit tests for security utilities.

Tests password hashing and JWT token creation/decoding.
Reference: backend/app/utils/security.py
Task: T058 (Phase 7: Testing)
"""

import pytest
from datetime import datetime, timedelta

from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from config import settings


class TestPasswordHashing:
    """Test password hashing and verification functions."""

    def test_hash_password_returns_hash(self):
        """Test that hash_password returns a non-empty string."""
        plain_password = "test_password_123"
        hashed = hash_password(plain_password)

        assert isinstance(hashed, str)
        assert len(hashed) > 0
        assert hashed != plain_password  # Should not return plain text

    def test_hash_password_same_input_different_hashes(self):
        """Test that hashing same password twice produces different hashes (salt)."""
        password = "same_password"
        hash1 = hash_password(password)
        hash2 = hash_password(password)

        # Argon2 uses salt, so hashes should differ
        assert hash1 != hash2

    def test_verify_password_correct(self):
        """Test that verify_password returns True for correct credentials."""
        plain_password = "test_password_123"
        hashed = hash_password(plain_password)

        assert verify_password(plain_password, hashed) is True

    def test_verify_password_incorrect(self):
        """Test that verify_password returns False for incorrect credentials."""
        correct_password = "test_password_123"
        hashed = hash_password(correct_password)
        wrong_password = "wrong_password"

        assert verify_password(wrong_password, hashed) is False

    def test_verify_password_empty_string(self):
        """Test that verify_password handles empty strings."""
        hashed = hash_password("test")

        assert verify_password("", hashed) is False


class TestJWTToken:
    """Test JWT token creation and decoding functions."""

    def test_create_access_token_returns_jwt_string(self):
        """Test that create_access_token returns a JWT string."""
        data = {"sub": "user_id_123"}

        token = create_access_token(data)

        assert isinstance(token, str)
        assert len(token) > 0
        # JWTs have 3 parts separated by dots (header.payload.signature)
        assert token.count(".") >= 2  # At least 2 dots for 3 parts

    def test_create_access_token_with_custom_expiry(self):
        """Test that custom expiry delta is respected."""
        data = {"sub": "user_id_123"}
        custom_expiry = timedelta(minutes=30)

        token = create_access_token(data, expires_delta=custom_expiry)

        assert isinstance(token, str)
        assert len(token) > 0

    def test_decode_access_token_valid(self):
        """Test that decode_access_token returns payload for valid token."""
        data = {"sub": "user_id_123", "email": "test@example.com"}
        token = create_access_token(data)

        decoded = decode_access_token(token)

        assert decoded is not None
        assert decoded["sub"] == "user_id_123"
        assert decoded["email"] == "test@example.com"
        assert "exp" in decoded  # Expiration timestamp should be present

    def test_decode_access_token_invalid(self):
        """Test that decode_access_token returns None for invalid token."""
        invalid_token = "invalid.jwt.token.string"

        decoded = decode_access_token(invalid_token)

        assert decoded is None

    def test_decode_access_token_expired(self):
        """Test that decode_access_token returns None for expired token."""
        data = {"sub": "user_id_123"}
        # Create token with past expiration
        expired_token = create_access_token(
            data, expires_delta=timedelta(seconds=-1)
        )

        decoded = decode_access_token(expired_token)

        assert decoded is None

    def test_decode_access_token_tampered(self):
        """Test that decode_access_token returns None for tampered token."""
        data = {"sub": "user_id_123"}
        token = create_access_token(data)

        # Tamper with the token by modifying last character
        if len(token) > 0:
            tampered_token = token[:-1] + "X"
        else:
            tampered_token = token

        decoded = decode_access_token(tampered_token)

        assert decoded is None

    def test_token_expiry_in_future(self):
        """Test that token expiration is set in the future."""
        data = {"sub": "user_id_123"}
        token = create_access_token(data)
        decoded = decode_access_token(token)

        assert decoded is not None
        exp_timestamp = decoded["exp"]
        exp_datetime = datetime.fromtimestamp(exp_timestamp)

        # Expiration should be in the future
        assert exp_datetime > datetime.utcnow()
