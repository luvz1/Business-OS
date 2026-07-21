#!/usr/bin/env python3
"""
Structured Logger — Centralized JSONL logging for all Operations subsystems.

All components write structured log entries with correlation IDs,
department IDs, and pipeline IDs for traceability.

Usage (import):
    from Operations.Logging.structured_logger import StructuredLogger
    logger = StructuredLogger("orchestrator")
    logger.info("Phase started", phase=3, pipeline_id="pipe-123")

Usage (CLI):
    python structured_logger.py --recent            # Show recent log entries
    python structured_logger.py --tail              # Tail the log file
    python structured_logger.py --query <key=val>   # Query specific entries
    python structured_logger.py --stats             # Show log statistics
"""

import argparse
import json
import os
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, Any

ROOT = Path(__file__).resolve().parent.parent.parent
LOGS_DIR = ROOT / "Logs"
LOG_FILE = LOGS_DIR / "operations.jsonl"

# Log levels
LEVELS = {"DEBUG": 10, "INFO": 20, "WARN": 30, "ERROR": 40, "FATAL": 50}


class StructuredLogger:
    """Structured JSONL logger for Operations subsystems."""

    def __init__(self, component: str, log_path: Optional[Path] = None):
        self.component = component
        self.log_path = log_path or LOG_FILE
        self._correlation_id: Optional[str] = None

    def set_correlation_id(self, cid: str):
        """Set a correlation ID for tracing a transaction across components."""
        self._correlation_id = cid

    def _write(self, level: str, message: str, **kwargs):
        """Write a structured log entry."""
        entry = {
            "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            "level": level,
            "component": self.component,
            "message": message,
            "correlation_id": self._correlation_id or str(uuid.uuid4())[:8],
            "pipeline_id": kwargs.pop("pipeline_id", None),
            "department_id": kwargs.pop("department_id", "ops"),
            "phase": kwargs.pop("phase", None),
            "elapsed_ms": kwargs.pop("elapsed_ms", None),
            "data": kwargs if kwargs else None,
        }
        # Remove None values for cleanliness
        entry = {k: v for k, v in entry.items() if v is not None}

        try:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, default=str) + "\n")
        except Exception:
            pass

    def debug(self, message: str, **kwargs):
        self._write("DEBUG", message, **kwargs)

    def info(self, message: str, **kwargs):
        self._write("INFO", message, **kwargs)

    def warn(self, message: str, **kwargs):
        self._write("WARN", message, **kwargs)

    def error(self, message: str, **kwargs):
        self._write("ERROR", message, **kwargs)

    def fatal(self, message: str, **kwargs):
        self._write("FATAL", message, **kwargs)

    def query(self, **filters) -> list:
        """Query log entries by field-value pairs."""
        results = []
        if not self.log_path.exists():
            return results

        for line in self.log_path.read_text(encoding="utf-8").strip().split("\n"):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                match = True
                for key, value in filters.items():
                    if entry.get(key) != value:
                        match = False
                        break
                if match:
                    results.append(entry)
            except Exception:
                continue

        return results

    def stats(self) -> dict:
        """Return log statistics."""
        stats = {
            "total_entries": 0,
            "by_level": {},
            "by_component": {},
            "first_entry": None,
            "last_entry": None,
        }

        if not self.log_path.exists():
            return stats

        lines = self.log_path.read_text(encoding="utf-8").strip().split("\n")
        for line in lines:
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                stats["total_entries"] += 1

                level = entry.get("level", "UNKNOWN")
                stats["by_level"][level] = stats["by_level"].get(level, 0) + 1

                component = entry.get("component", "unknown")
                stats["by_component"][component] = stats["by_component"].get(component, 0) + 1

                ts = entry.get("timestamp", "")
                if ts:
                    if not stats["first_entry"] or ts < stats["first_entry"]:
                        stats["first_entry"] = ts
                    if not stats["last_entry"] or ts > stats["last_entry"]:
                        stats["last_entry"] = ts
            except Exception:
                continue

        return stats

    def recent(self, count: int = 20, min_level: str = "INFO") -> list:
        """Get recent log entries above a minimum level."""
        threshold = LEVELS.get(min_level, 20)
        entries = []
        if not self.log_path.exists():
            return entries

        lines = self.log_path.read_text(encoding="utf-8").strip().split("\n")
        for line in reversed(lines):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                if LEVELS.get(entry.get("level", "INFO"), 20) >= threshold:
                    entries.append(entry)
                    if len(entries) >= count:
                        break
            except Exception:
                continue

        return entries


# ── CLI ───────────────────────────────────────────────────────────────

def tail_log(lines: int = 20):
    """Tail the log file like `tail -f`."""
    if not LOG_FILE.exists():
        print("No log file found")
        return
    entries = []
    all_lines = LOG_FILE.read_text(encoding="utf-8").strip().split("\n")
    for line in all_lines[-lines:]:
        try:
            entries.append(json.loads(line))
        except Exception:
            entries.append({"raw": line})
    print(json.dumps(entries, indent=2, default=str))


def main():
    parser = argparse.ArgumentParser(description="Structured Logger")
    parser.add_argument("--recent", type=int, nargs="?", const=20, help="Show recent log entries")
    parser.add_argument("--tail", type=int, nargs="?", const=20, help="Tail the log file")
    parser.add_argument("--query", type=str, help="Query by field=value")
    parser.add_argument("--stats", action="store_true", help="Show log statistics")
    args = parser.parse_args()

    logger = StructuredLogger("cli")

    if args.stats:
        stats = logger.stats()
        print(f"Total entries: {stats['total_entries']}")
        print(f"By level: {json.dumps(stats['by_level'], indent=2)}")
        print(f"By component: {json.dumps(stats['by_component'], indent=2)}")
        print(f"Range: {stats['first_entry']} -> {stats['last_entry']}")
        return

    if args.query:
        try:
            key, value = args.query.split("=", 1)
            results = logger.query(**{key.strip(): value.strip()})
            print(json.dumps(results, indent=2, default=str))
        except ValueError:
            print("Use --query key=value")
        return

    if args.tail is not None:
        tail_log(args.tail)
        return

    if args.recent is not None:
        entries = logger.recent(args.recent)
        print(json.dumps(entries, indent=2, default=str))
        return

    # Default: show last 20 entries
    tail_log(20)


if __name__ == "__main__":
    main()
