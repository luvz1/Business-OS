"""
Centralized error handling for the orchestration pipeline.
Provides error severity classification, structured logging, and operator notification.
"""

import json
from enum import Enum
from datetime import datetime
from pathlib import Path

from Engine.config import ANALYTICS_DIR, DASHBOARD_DIR

ERROR_LOG = ANALYTICS_DIR / "errors" / "error-log.jsonl"


class ErrorSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class PipelineError(Exception):
    """Raised when a critical pipeline step fails."""

    def __init__(self, message: str, step: str, error: str = None):
        super().__init__(message)
        self.step = step
        self.error = error


def handle_step_error(
    step_name: str,
    error: str,
    severity: ErrorSeverity = ErrorSeverity.ERROR,
):
    """Log an error and determine the appropriate response."""
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "step": step_name,
        "severity": severity.value,
        "error": error,
    }

    # Log to file
    ERROR_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(ERROR_LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")

    # Console output
    print(f"[{severity.value.upper()}] {step_name}: {error[:200]}")

    # Determine response
    if severity == ErrorSeverity.CRITICAL:
        _notify_operator(entry)
        raise PipelineError(error, step=step_name, error=error)


def _notify_operator(entry: dict):
    """Send notification for critical errors."""
    # Phase 1: Write to Dashboard/errors/
    # Phase 2: Send via Hermes/Telegram
    # Phase 3: Email via Resend
    error_dir = DASHBOARD_DIR / "errors"
    error_dir.mkdir(parents=True, exist_ok=True)
    safe_ts = entry["timestamp"].replace(":", "-")
    (error_dir / f"critical-{entry['step']}-{safe_ts}.json").write_text(
        json.dumps(entry, indent=2)
    )
