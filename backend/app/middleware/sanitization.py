"""Message sanitization middleware for PII redaction and length limiting.

Reference: spec.md Task T-003 (Sanitization Middleware).
Protects against PII exposure and excessive input size.
"""

import logging
import re
from dataclasses import dataclass
from typing import Tuple

logger = logging.getLogger(__name__)


# PII regex patterns
EMAIL_PATTERN = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
PHONE_PATTERN = r"\d{3}-\d{3}-\d{4}"
SSN_PATTERN = r"\d{3}-\d{2}-\d{4}"
CREDIT_CARD_PATTERN = r"\d{4}\s\d{4}\s\d{4}\s\d{4}"


# Redaction markers
EMAIL_REDACTION = "[REDACTED_EMAIL]"
PHONE_REDACTION = "[REDACTED_PHONE]"
SSN_REDACTION = "[REDACTED_SSN]"
CREDIT_CARD_REDACTION = "[REDACTED_CC]"


@dataclass
class SanitizationStats:
    """Statistics about sanitization operations."""

    chars_truncated: int = 0
    emails_redacted: int = 0
    phones_redacted: int = 0
    ssns_redacted: int = 0
    credit_cards_redacted: int = 0

    def total_redactions(self) -> int:
        """Get total number of PII redactions."""
        return (
            self.emails_redacted
            + self.phones_redacted
            + self.ssns_redacted
            + self.credit_cards_redacted
        )


def sanitize_message(message: str, max_length: int = 2000) -> Tuple[str, SanitizationStats]:
    """Sanitize a message by truncating and redacting PII.

    Args:
        message: Input message to sanitize.
        max_length: Maximum allowed message length. Default: 2000.

    Returns:
        Tuple of (sanitized_message, stats) where stats contains:
            - chars_truncated: Number of characters removed
            - emails_redacted: Number of email addresses redacted
            - phones_redacted: Number of phone numbers redacted
            - ssns_redacted: Number of SSNs redacted
            - credit_cards_redacted: Number of credit cards redacted

    Example:
        >>> msg = "Contact me at john@example.com or call 555-123-4567"
        >>> sanitized, stats = sanitize_message(msg)
        >>> EMAIL_REDACTION in sanitized
        True
        >>> PHONE_REDACTION in sanitized
        True
        >>> stats.emails_redacted
        1
        >>> stats.phones_redacted
        1
    """
    stats = SanitizationStats()
    sanitized = message

    # Step 1: Truncate if too long
    if len(sanitized) > max_length:
        stats.chars_truncated = len(sanitized) - max_length
        sanitized = sanitized[:max_length]

    # Step 2: Redact email addresses
    emails_found = re.findall(EMAIL_PATTERN, sanitized)
    if emails_found:
        stats.emails_redacted = len(emails_found)
        sanitized = re.sub(EMAIL_PATTERN, EMAIL_REDACTION, sanitized)
        logger.info(f"Redacted {stats.emails_redacted} email address(es)")

    # Step 3: Redact phone numbers (format: 555-123-4567)
    phones_found = re.findall(PHONE_PATTERN, sanitized)
    if phones_found:
        stats.phones_redacted = len(phones_found)
        sanitized = re.sub(PHONE_PATTERN, PHONE_REDACTION, sanitized)
        logger.info(f"Redacted {stats.phones_redacted} phone number(s)")

    # Step 4: Redact SSNs (format: 123-45-6789)
    ssns_found = re.findall(SSN_PATTERN, sanitized)
    if ssns_found:
        stats.ssns_redacted = len(ssns_found)
        sanitized = re.sub(SSN_PATTERN, SSN_REDACTION, sanitized)
        logger.info(f"Redacted {stats.ssns_redacted} SSN(s)")

    # Step 5: Redact credit cards (format: 1234 5678 9012 3456)
    credit_cards_found = re.findall(CREDIT_CARD_PATTERN, sanitized)
    if credit_cards_found:
        stats.credit_cards_redacted = len(credit_cards_found)
        sanitized = re.sub(CREDIT_CARD_PATTERN, CREDIT_CARD_REDACTION, sanitized)
        logger.info(f"Redacted {stats.credit_cards_redacted} credit card(s)")

    # Log summary
    if stats.total_redactions() > 0 or stats.chars_truncated > 0:
        logger.info(
            f"Sanitization complete: {stats.total_redactions()} PII redactions, "
            f"{stats.chars_truncated} chars truncated"
        )

    return sanitized, stats


def get_sanitized_message_dependency(max_length: int = 2000):
    """Create a FastAPI dependency for sanitizing messages.

    Args:
        max_length: Maximum allowed message length.

    Returns:
        A callable that can be used as a FastAPI dependency.

    Example:
        @app.post("/api/chat")
        async def chat_endpoint(
            message_data: ChatMessageRequest,
            _ = Depends(get_sanitized_message_dependency())
        ):
            # message_data.message is already sanitized
            pass
    """
    async def _sanitize_wrapper(message: str) -> str:
        """FastAPI dependency wrapper for sanitization."""
        sanitized, stats = sanitize_message(message, max_length)
        return sanitized

    return _sanitize_wrapper
