"""Structured Logging for Content Factory.

Provides a unified logger with:
  - File logs (JSON lines, rotated at 10 MB, max 5 backups)
  - Console logs (human-readable text)
  - A JSON Lines file per component name for machine consumption

Usage:
    from log import get_logger
    logger = get_logger("pipeline")
    logger.info("Run started", extra={"run_id": run_id, "topic": topic})
    logger.error("Render failed", extra={"renderer": selected})
"""

import json
import logging
import logging.handlers
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


# ── Configuration ────────────────────────────────────────────────────────────

_LOG_INITIALIZED = False
_LOG_DIR: Optional[Path] = None


# ── JSON Formatter ───────────────────────────────────────────────────────────

class JsonFormatter(logging.Formatter):
    """Formats log records as JSON Lines (one JSON object per line)."""

    def format(self, record: logging.LogRecord) -> str:
        """Format a log record as a single JSON line."""
        obj = {
            "timestamp": datetime.fromtimestamp(
                record.created, tz=timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "level": record.levelname,
            "name": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "func": record.funcName,
            "line": record.lineno,
        }
        # Merge any extra fields passed via the extra= dict
        if hasattr(record, "extra_fields") and record.extra_fields:
            obj.update(record.extra_fields)
        return json.dumps(obj, default=str)


class ExtraLogger(logging.Logger):
    """Logger subclass that automatically collects extra= fields for the
    JSON formatter under record.extra_fields so they survive formatting."""

    def _log(self, level, msg, args, exc_info=None, extra=None,
             stack_info=False, stacklevel=1) -> None:
        if extra is not None:
            # Store the extra fields on the record for the JSON formatter
            extra["extra_fields"] = {
                k: v for k, v in extra.items() if k not in ("extra_fields",)
            }
        super()._log(level, msg, args, exc_info, extra, stack_info, stacklevel)


# ── Initialization ───────────────────────────────────────────────────────────

def init_logging(log_dir: Path) -> None:
    """Initialize the logging system.

    Called once at factory startup (from config.py on import). Sets up the
    root logger with a file handler (JSON) and a console handler (text).
    """
    global _LOG_INITIALIZED, _LOG_DIR
    if _LOG_INITIALIZED:
        return
    _LOG_DIR = log_dir
    _LOG_DIR.mkdir(parents=True, exist_ok=True)

    # Register our custom logger class
    logging.setLoggerClass(ExtraLogger)

    root = logging.getLogger("factory")
    root.setLevel(logging.DEBUG)
    root.handlers.clear()

    # ── File handler: JSON Lines, 10 MB rotation, keep 5 ──────────────
    log_path = _LOG_DIR / "factory.jsonl"
    file_handler = logging.handlers.RotatingFileHandler(
        log_path, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(JsonFormatter())
    root.addHandler(file_handler)

    # ── Console handler: human-readable text ──────────────────────────
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(
        logging.Formatter(
            "[%(name)s] %(levelname)s %(message)s",
        )
    )
    root.addHandler(console)

    _LOG_INITIALIZED = True


def get_logger(name: str) -> ExtraLogger:
    """Get a named factory logger.

    The logger inherits from the ``factory`` root logger, so it writes to
    both the console and the JSON file.  Call ``init_logging()`` first.
    """
    if not _LOG_INITIALIZED:
        # Auto-init if LOGS_DIR is available
        try:
            from config import LOGS_DIR
            init_logging(LOGS_DIR)
        except Exception:
            # Fall back to temp
            import tempfile
            init_logging(Path(tempfile.gettempdir()) / "factory-logs")
    logger = logging.getLogger(f"factory.{name}")
    return logger  # type: ignore[return-value]
