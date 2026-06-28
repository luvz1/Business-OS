"""
Exponential backoff retry engine for pipeline agent execution.
Provides retryable/non-retryable classification and platform-specific policies.
"""

import time
import random
from typing import Callable, TypeVar, Any

T = TypeVar("T")


def retry_with_backoff(
    fn: Callable[[], T],
    retries: int = 3,
    base_delay_s: float = 30.0,
    max_delay_s: float = 300.0,
    jitter: bool = True,
) -> T:
    """
    Execute a function with exponential backoff retry.

    Delay pattern: base_delay * (2 ^ attempt) + jitter
    Attempt 0: 30s + jitter
    Attempt 1: 60s + jitter
    Attempt 2: 120s + jitter
    Attempt 3: 240s + jitter (capped at max_delay)

    Returns the function result on success.
    Raises the last exception if all retries exhausted.
    """
    last_exception = None

    for attempt in range(retries + 1):
        try:
            return fn()
        except Exception as e:
            last_exception = e
            if attempt < retries:
                delay = min(base_delay_s * (2 ** attempt), max_delay_s)
                if jitter:
                    delay *= random.uniform(0.8, 1.2)
                print(f"[RETRY] Attempt {attempt + 1}/{retries} failed: {e}")
                print(f"[RETRY] Waiting {delay:.0f}s before retry...")
                time.sleep(delay)
            else:
                print(f"[RETRY] All {retries + 1} attempts exhausted")

    raise last_exception


class RetryableError(Exception):
    """Base exception for retryable operations."""
    pass


class NonRetryableError(Exception):
    """Exception for operations that should NOT be retried."""
    pass


def is_retryable(response_code: int) -> bool:
    """Determine if an HTTP status code warrants a retry."""
    retryable = {429, 500, 502, 503, 504}
    return response_code in retryable


def is_non_retryable(response_code: int) -> bool:
    """Determine if an HTTP status code means 'don't retry'."""
    non_retryable = {400, 401, 403, 404, 422}
    return response_code in non_retryable


# Platform-specific retry policies
PLATFORM_RETRY_POLICIES = {
    "tiktok":         {"retries": 3, "base_delay_s": 30, "jitter": True},
    "instagram":      {"retries": 3, "base_delay_s": 30, "jitter": True},
    "instagram_story": {"retries": 3, "base_delay_s": 30, "jitter": True},
    "pinterest":      {"retries": 3, "base_delay_s": 30, "jitter": True},
    "reddit":         {"retries": 2, "base_delay_s": 60, "jitter": True},
    "bluesky":        {"retries": 2, "base_delay_s": 60, "jitter": True},
    "quora":          {"retries": 2, "base_delay_s": 60, "jitter": True},
    "media_ai":       {"retries": 2, "base_delay_s": 60, "jitter": True},
}


def get_platform_retry_policy(platform: str) -> dict:
    """Get the retry policy for a specific platform."""
    return PLATFORM_RETRY_POLICIES.get(
        platform,
        {"retries": 3, "base_delay_s": 30, "jitter": True},
    )
