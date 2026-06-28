"""
Scheduler — manages publish scheduling and determines when cycles should fire.

Provides utility functions for schedule validation, time-window checking,
and cycle readiness.
"""

import logging
from datetime import datetime, timezone
from typing import Optional

logger = logging.getLogger(__name__)


def parse_cycle_time(time_str: str) -> tuple:
    """
    Parse a cycle time string into (hour, minute).

    Args:
        time_str: Time in 'HH:MM' format (e.g. '12:00').

    Returns:
        Tuple of (hour, minute).
    """
    parts = time_str.strip().split(":")
    return int(parts[0]), int(parts[1])


def is_cycle_due(
    cycle_hour: int,
    cycle_minute: int,
    grace_minutes: int = 15,
    current_time: Optional[datetime] = None,
) -> bool:
    """
    Check if a cycle is due to fire within the grace window past its
    scheduled time.

    Args:
        cycle_hour: Scheduled hour (0-23).
        cycle_minute: Scheduled minute (0-59).
        grace_minutes: How long after scheduled time the cycle is still
                       considered 'due' (default 15 min).
        current_time: Override current UTC time (for testing).

    Returns:
        True if current time is at or past the cycle time and within the
        grace window.
    """
    if current_time is None:
        current_time = datetime.now(timezone.utc)

    scheduled = current_time.replace(
        hour=cycle_hour, minute=cycle_minute, second=0, microsecond=0
    )
    grace_end = scheduled.replace(minute=cycle_minute + grace_minutes)

    return scheduled <= current_time <= grace_end


def format_scheduled_time(hour: int, minute: int) -> str:
    """Format (hour, minute) as a human-readable time string."""
    period = "AM" if hour < 12 else "PM"
    h12 = hour % 12
    if h12 == 0:
        h12 = 12
    return f"{h12}:{minute:02d} {period} UTC"
