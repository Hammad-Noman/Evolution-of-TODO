"""Unit tests for message sanitization middleware.

Reference: spec.md Task T-003 (Sanitization Middleware).
"""

import pytest

from app.middleware.sanitization import (
    EMAIL_REDACTION,
    PHONE_REDACTION,
    SSN_REDACTION,
    CREDIT_CARD_REDACTION,
    sanitize_message,
    SanitizationStats,
)


class TestTruncateLongMessage:
    """Test message truncation."""

    def test_truncate_long_message(self):
        """Test that messages longer than limit are truncated."""
        long_msg = "x" * 3000
        sanitized, stats = sanitize_message(long_msg, max_length=2000)
        assert len(sanitized) == 2000
        assert stats.chars_truncated == 1000

    def test_no_truncate_short_message(self):
        """Test that short messages are not truncated."""
        short_msg = "Hello, world!"
        sanitized, stats = sanitize_message(short_msg, max_length=2000)
        assert len(sanitized) == len(short_msg)
        assert stats.chars_truncated == 0

    def test_truncate_at_exact_limit(self):
        """Test that message at exact limit is not truncated."""
        msg = "x" * 2000
        sanitized, stats = sanitize_message(msg, max_length=2000)
        assert len(sanitized) == 2000
        assert stats.chars_truncated == 0


class TestRedactEmail:
    """Test email address redaction."""

    def test_redact_email(self):
        """Test that email addresses are redacted."""
        msg = "Contact me at john@example.com"
        sanitized, stats = sanitize_message(msg)
        assert EMAIL_REDACTION in sanitized
        assert "@example.com" not in sanitized
        assert stats.emails_redacted == 1

    def test_redact_multiple_emails(self):
        """Test that multiple email addresses are redacted."""
        msg = "Contact me at john@example.com or jane@example.com"
        sanitized, stats = sanitize_message(msg)
        assert EMAIL_REDACTION in sanitized
        assert stats.emails_redacted == 2

    def test_preserve_text_around_email(self):
        """Test that text around email is preserved."""
        msg = "Please email john@example.com for more info"
        sanitized, _ = sanitize_message(msg)
        assert "Please email" in sanitized
        assert "for more info" in sanitized

    def test_no_redact_without_email(self):
        """Test that messages without emails are unchanged."""
        msg = "Hello, how are you?"
        sanitized, stats = sanitize_message(msg)
        assert sanitized == msg
        assert stats.emails_redacted == 0


class TestRedactPhone:
    """Test phone number redaction."""

    def test_redact_phone(self):
        """Test that phone numbers are redacted."""
        msg = "Call me at 555-123-4567"
        sanitized, stats = sanitize_message(msg)
        assert PHONE_REDACTION in sanitized
        assert "555-123-4567" not in sanitized
        assert stats.phones_redacted == 1

    def test_redact_multiple_phones(self):
        """Test that multiple phone numbers are redacted."""
        msg = "Call 555-123-4567 or 555-987-6543"
        sanitized, stats = sanitize_message(msg)
        assert PHONE_REDACTION in sanitized
        assert stats.phones_redacted == 2

    def test_no_redact_different_phone_format(self):
        """Test that other phone formats are not redacted."""
        msg = "Call me at (555) 123-4567"
        sanitized, stats = sanitize_message(msg)
        # Different format should not match our pattern
        assert stats.phones_redacted == 0


class TestRedactSSN:
    """Test Social Security Number redaction."""

    def test_redact_ssn(self):
        """Test that SSNs are redacted."""
        msg = "My SSN is 123-45-6789"
        sanitized, stats = sanitize_message(msg)
        assert SSN_REDACTION in sanitized
        assert "123-45-6789" not in sanitized
        assert stats.ssns_redacted == 1

    def test_redact_multiple_ssns(self):
        """Test that multiple SSNs are redacted."""
        msg = "SSNs: 123-45-6789 and 987-65-4321"
        sanitized, stats = sanitize_message(msg)
        assert SSN_REDACTION in sanitized
        assert stats.ssns_redacted == 2

    def test_no_redact_invalid_ssn_format(self):
        """Test that invalid SSN formats are not redacted."""
        msg = "My number is 123456789"
        sanitized, stats = sanitize_message(msg)
        assert stats.ssns_redacted == 0


class TestRedactCreditCard:
    """Test credit card number redaction."""

    def test_redact_credit_card(self):
        """Test that credit cards are redacted."""
        msg = "Card: 1234 5678 9012 3456"
        sanitized, stats = sanitize_message(msg)
        assert CREDIT_CARD_REDACTION in sanitized
        assert "1234 5678 9012 3456" not in sanitized
        assert stats.credit_cards_redacted == 1

    def test_redact_multiple_credit_cards(self):
        """Test that multiple credit cards are redacted."""
        msg = "Cards: 1234 5678 9012 3456 and 9876 5432 1098 7654"
        sanitized, stats = sanitize_message(msg)
        assert CREDIT_CARD_REDACTION in sanitized
        assert stats.credit_cards_redacted == 2

    def test_no_redact_invalid_card_format(self):
        """Test that invalid card formats are not redacted."""
        msg = "Card: 1234567890123456"
        sanitized, stats = sanitize_message(msg)
        assert stats.credit_cards_redacted == 0


class TestMultiplePII:
    """Test multiple types of PII in one message."""

    def test_multiple_pii(self):
        """Test redacting multiple types of PII."""
        msg = "Email: john@example.com, Phone: 555-123-4567, SSN: 123-45-6789"
        sanitized, stats = sanitize_message(msg)
        assert sanitized.count("[REDACTED_") == 3
        assert stats.emails_redacted == 1
        assert stats.phones_redacted == 1
        assert stats.ssns_redacted == 1

    def test_all_pii_types(self):
        """Test redacting all PII types in one message."""
        msg = (
            "Email: test@example.com, Phone: 555-111-2222, "
            "SSN: 111-22-3333, Card: 4444 5555 6666 7777"
        )
        sanitized, stats = sanitize_message(msg)
        assert stats.emails_redacted == 1
        assert stats.phones_redacted == 1
        assert stats.ssns_redacted == 1
        assert stats.credit_cards_redacted == 1
        assert stats.total_redactions() == 4


class TestSanitizationStats:
    """Test SanitizationStats dataclass."""

    def test_stats_initialization(self):
        """Test that stats initialize with zeros."""
        stats = SanitizationStats()
        assert stats.chars_truncated == 0
        assert stats.emails_redacted == 0
        assert stats.phones_redacted == 0
        assert stats.ssns_redacted == 0
        assert stats.credit_cards_redacted == 0
        assert stats.total_redactions() == 0

    def test_stats_total_redactions(self):
        """Test total_redactions calculation."""
        stats = SanitizationStats(
            emails_redacted=2,
            phones_redacted=1,
            ssns_redacted=1,
            credit_cards_redacted=0,
        )
        assert stats.total_redactions() == 4


class TestEmptyMessage:
    """Test edge cases with empty or minimal messages."""

    def test_empty_message(self):
        """Test sanitizing an empty message."""
        msg = ""
        sanitized, stats = sanitize_message(msg)
        assert sanitized == ""
        assert stats.total_redactions() == 0
        assert stats.chars_truncated == 0

    def test_whitespace_only(self):
        """Test sanitizing whitespace-only message."""
        msg = "   "
        sanitized, stats = sanitize_message(msg)
        assert sanitized == "   "
        assert stats.total_redactions() == 0

    def test_very_short_message(self):
        """Test sanitizing a single character."""
        msg = "H"
        sanitized, stats = sanitize_message(msg)
        assert sanitized == "H"
        assert stats.total_redactions() == 0


class TestPreserveNonPII:
    """Test that non-PII content is preserved."""

    def test_preserve_urls(self):
        """Test that regular URLs are not redacted."""
        msg = "Visit https://example.com for more info"
        sanitized, stats = sanitize_message(msg)
        assert "https://example.com" in sanitized
        assert stats.emails_redacted == 0

    def test_preserve_numbers(self):
        """Test that regular numbers are not redacted."""
        msg = "I have 5 tasks and 100 points"
        sanitized, stats = sanitize_message(msg)
        assert "5 tasks" in sanitized
        assert "100 points" in sanitized
        assert stats.total_redactions() == 0

    def test_preserve_dates(self):
        """Test that dates are not redacted."""
        msg = "Due on 2024-12-31"
        sanitized, stats = sanitize_message(msg)
        assert "2024-12-31" in sanitized
        assert stats.total_redactions() == 0


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_pii_at_message_boundary(self):
        """Test PII at the beginning and end of message."""
        msg = "john@example.com is my email end"
        sanitized, _ = sanitize_message(msg)
        assert sanitized.startswith(EMAIL_REDACTION)

    def test_pii_with_special_chars(self):
        """Test PII with special characters around it."""
        msg = "Email: (john@example.com) for help"
        sanitized, stats = sanitize_message(msg)
        assert EMAIL_REDACTION in sanitized
        assert "(john@example.com)" not in sanitized
        assert stats.emails_redacted == 1

    def test_overlapping_patterns(self):
        """Test that patterns don't interfere with each other."""
        msg = "SSN: 123-45-6789, email: test@test.com"
        sanitized, stats = sanitize_message(msg)
        assert stats.ssns_redacted == 1
        assert stats.emails_redacted == 1
        assert SSN_REDACTION in sanitized
        assert EMAIL_REDACTION in sanitized

    def test_max_length_zero(self):
        """Test handling zero max length."""
        msg = "Hello, world!"
        sanitized, stats = sanitize_message(msg, max_length=0)
        assert sanitized == ""
        assert stats.chars_truncated == len(msg)
