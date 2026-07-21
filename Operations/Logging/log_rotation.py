#!/usr/bin/env python3
"""
Log Rotation — Automatic log file management.

Rotates log files by size and age. Archives old logs and
cleans up expired ones.

Usage:
    python log_rotation.py                         # Single rotation pass
    python log_rotation.py --continuous            # Watch & rotate
    python log_rotation.py --force                 # Force rotation all logs
"""

import argparse
import gzip
import json
import os
import shutil
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
LOGS_DIR = ROOT / "Logs"
ARCHIVE_DIR = LOGS_DIR / "archive"
STATE_FILE = Path(__file__).parent / ".log-rotation-state.json"

MAX_LOG_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_LOG_AGE_DAYS = 30
MAX_ARCHIVE_COUNT = 10


def should_rotate(log_path: Path) -> bool:
    """Check if a log file should be rotated."""
    if not log_path.exists():
        return False
    size = log_path.stat().st_size
    return size > MAX_LOG_SIZE


def rotate_log(log_path: Path) -> dict:
    """Rotate a single log file."""
    result = {"file": str(log_path), "rotated": False}

    if not log_path.exists():
        return result

    size = log_path.stat().st_size
    if size <= MAX_LOG_SIZE:
        return result

    # Create archive name with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    stem = log_path.stem
    archive_name = f"{stem}-{timestamp}.log.gz"
    archive_path = ARCHIVE_DIR / archive_name

    try:
        ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

        # Compress
        with open(log_path, "rb") as f_in:
            with gzip.open(archive_path, "wb") as f_out:
                shutil.copyfileobj(f_in, f_out)

        # Truncate original (don't delete)
        log_path.write_text("", encoding="utf-8")
        result["rotated"] = True
        result["archive"] = str(archive_path)
        result["original_size"] = size
        result["compressed_size"] = archive_path.stat().st_size

    except Exception as e:
        result["error"] = str(e)

    return result


def clean_old_archives() -> dict:
    """Remove archives older than MAX_LOG_AGE_DAYS."""
    if not ARCHIVE_DIR.exists():
        return {"removed": 0}

    cutoff = datetime.now() - timedelta(days=MAX_LOG_AGE_DAYS)
    removed = 0

    for f in ARCHIVE_DIR.iterdir():
        if f.is_file():
            mtime = datetime.fromtimestamp(f.stat().st_mtime)
            if mtime < cutoff:
                f.unlink()
                removed += 1

    return {"removed": removed}


def limit_archive_count() -> dict:
    """Keep only the most recent MAX_ARCHIVE_COUNT archives."""
    if not ARCHIVE_DIR.exists():
        return {"removed": 0}

    archives = sorted(ARCHIVE_DIR.iterdir(), key=lambda f: f.stat().st_mtime, reverse=True)
    removed = 0
    for f in archives[MAX_ARCHIVE_COUNT:]:
        f.unlink()
        removed += 1

    return {"removed": removed}


def save_rotation_state(state: dict):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def run_rotation() -> dict:
    """Run one rotation pass across all log files."""
    results = {"timestamp": datetime.now().isoformat(), "rotated": [], "cleanup": None}

    # Find all log files
    log_files = list(LOGS_DIR.glob("*.log")) + list(LOGS_DIR.glob("*.err")) + list(LOGS_DIR.glob("*.jsonl"))

    for log_file in log_files:
        if should_rotate(log_file):
            result = rotate_log(log_file)
            results["rotated"].append(result)
            if result["rotated"]:
                _log(f"  Rotated: {log_file.name} ({result['original_size']:,} -> {result['compressed_size']:,} bytes)")

    # Cleanup
    cleanup = clean_old_archives()
    limit = limit_archive_count()
    results["cleanup"] = {"old_archives_removed": cleanup["removed"], "excess_archives_removed": limit["removed"]}

    state = {"last_rotation": datetime.now().isoformat(), "files_rotated": len(results["rotated"])}
    save_rotation_state(state)

    return results


def main():
    parser = argparse.ArgumentParser(description="Log Rotation Manager")
    parser.add_argument("--continuous", action="store_true", help="Watch & rotate")
    parser.add_argument("--force", action="store_true", help="Force rotation all logs")
    parser.add_argument("--interval", type=int, default=3600, help="Check interval (seconds)")
    args = parser.parse_args()

    if args.force:
        # Force rotation: treat all logs as over limit
        global MAX_LOG_SIZE
        MAX_LOG_SIZE = 0
        result = run_rotation()
        print(json.dumps(result, indent=2))
        return

    if args.continuous:
        _log(f"Log Rotation watching (interval={args.interval}s)")
        try:
            while True:
                run_rotation()
                time.sleep(args.interval)
        except KeyboardInterrupt:
            _log("Log Rotation stopped")
    else:
        result = run_rotation()
        print(json.dumps(result, indent=2))


def _log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


if __name__ == "__main__":
    main()
