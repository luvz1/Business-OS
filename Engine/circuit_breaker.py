"""
Simple circuit breaker for platform publishing.
Prevents hammering a failing platform with retries.
"""

from enum import Enum
from datetime import datetime, timedelta
from typing import Optional


class CircuitState(Enum):
    CLOSED = "closed"        # Normal operation
    OPEN = "open"            # Failing — skip requests
    HALF_OPEN = "half_open"  # Testing if recovered


class CircuitBreaker:
    """
    Circuit breaker per platform.

    - Starts CLOSED (normal operation)
    - Opens after FAILURE_THRESHOLD consecutive failures
    - Stays OPEN for RECOVERY_TIMEOUT seconds
    - Then transitions to HALF_OPEN
    - One test request determines CLOSED (success) or OPEN (failure again)
    """

    FAILURE_THRESHOLD = 3
    RECOVERY_TIMEOUT_S = 300  # 5 minutes

    def __init__(self, platform: str):
        self.platform = platform
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None

    def record_success(self):
        self.state = CircuitState.CLOSED
        self.failure_count = 0

    def record_failure(self):
        self.failure_count += 1
        self.last_failure_time = datetime.now()

        if self.failure_count >= self.FAILURE_THRESHOLD:
            self.state = CircuitState.OPEN
            print(f"[CIRCUIT] {self.platform} — OPEN after {self.failure_count} failures")

    def allow_request(self) -> bool:
        if self.state == CircuitState.CLOSED:
            return True

        if self.state == CircuitState.OPEN:
            if self.last_failure_time:
                elapsed = (datetime.now() - self.last_failure_time).total_seconds()
                if elapsed >= self.RECOVERY_TIMEOUT_S:
                    self.state = CircuitState.HALF_OPEN
                    print(f"[CIRCUIT] {self.platform} — HALF_OPEN, testing recovery")
                    return True
            return False

        if self.state == CircuitState.HALF_OPEN:
            return True  # Allow one test request

        return False

    @property
    def summary(self) -> dict:
        return {
            "platform": self.platform,
            "state": self.state.value,
            "failure_count": self.failure_count,
        }
