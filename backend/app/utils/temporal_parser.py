"""Temporal parsing utility for natural language dates.

Reference: spec.md Section 5 (Temporal Parsing Edge Cases).
Task: T-007 (MCP Tool: create_task).
Uses dateparser to convert "tomorrow", "next Monday", etc. to datetime.
"""

from datetime import datetime, timezone
from typing import Optional

import dateparser
import pytz


def parse_due_date(date_text: str, user_timezone: str = "UTC") -> Optional[datetime]:
    """Parse natural language date into a timezone-aware datetime object.

    Args:
        date_text: Natural language date (e.g., "tomorrow", "next Friday").
        user_timezone: User's timezone (e.g., "America/New_York"). Default is UTC.

    Returns:
        Optional[datetime]: Timezone-aware datetime object or None if parsing fails.

    Raises:
        ValueError: If the parsed date is in the past.
    """
    # Get current time in user's timezone for relative base
    try:
        tz = pytz.timezone(user_timezone)
    except pytz.UnknownTimeZoneError:
        tz = pytz.UTC

    now = datetime.now(tz)

    # dateparser settings
    settings = {
        "PREFER_DATES_FROM": "future",  # "Friday" means next Friday, not last
        "TIMEZONE": user_timezone,
        "RETURN_AS_TIMEZONE_AWARE": True,
        "RELATIVE_BASE": now,
        "DATE_ORDER": "MDY",
    }

    parsed = dateparser.parse(date_text, settings=settings)

    if parsed is None:
        return None

    # Handle case where dateparser might return naive datetime despite settings
    if parsed.tzinfo is None:
        parsed = tz.localize(parsed)

    # Convert to UTC for database storage
    parsed_utc = parsed.astimezone(pytz.UTC)

    # Validate: due dates must be in the future
    # We allow a small buffer (1 minute) for "now" or very close times
    if parsed_utc < (datetime.now(timezone.utc)):
        # But wait, if user said "today 3pm" and it's 2:59pm, that's fine.
        # If they said "yesterday", that's not fine.
        # Let's check against now with a 5 minute buffer.
        if (datetime.now(timezone.utc) - parsed_utc).total_seconds() > 300:
            raise ValueError(
                f"Due date must be in the future. Parsed '{date_text}' as "
                f"{parsed_utc.isoformat()} which is in the past."
            )

    return parsed_utc
