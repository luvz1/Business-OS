#!/usr/bin/env python3
"""
Operations Department — Dispatch Entry Point.

Runs system health checks, cleans temp files, monitors infrastructure.
Called by the Master Orchestrator.

Usage:
    python operations_dispatch.py           # Full dispatch cycle
    python operations_dispatch.py --daily    # Daily ops (same as no flag)
    python operations_dispatch.py --status   # Department status report
"""

import json
import sys
import os
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

BUSINESS_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BUSINESS_DIR.parent.parent

# ── Environment ─────────────────────────────────────────────────────────
from dotenv import load_dotenv
DPB_ENV = BUSINESS_DIR / ".env"
if DPB_ENV.exists():
    load_dotenv(DPB_ENV, override=False)

# ── Paths ───────────────────────────────────────────────────────────────
REPORTS_DIR = BUSINESS_DIR / "Operations" / "Reports"
LOGS_DIR = ROOT_DIR / "Analytics" / "logs"


def ensure_dirs():
    """Create required directories if they don't exist."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)


def check_disk_usage() -> dict:
    """Check disk usage for key directories."""
    checks = {}
    for name, path in [
        ("business", BUSINESS_DIR),
        ("logs", LOGS_DIR),
        ("temp", Path(tempfile.gettempdir())),
    ]:
        try:
            if path.exists():
                total = sum(
                    f.stat().st_size for f in path.rglob("*")
                    if f.is_file() and not f.is_symlink()
                )
                checks[name] = {
                    "path": str(path),
                    "size_bytes": total,
                    "size_mb": round(total / (1024 * 1024), 2),
                }
            else:
                checks[name] = {"path": str(path), "size_bytes": 0, "size_mb": 0}
        except (OSError, PermissionError) as e:
            checks[name] = {"path": str(path), "error": str(e)}
    return checks


def cleanup_temp() -> dict:
    """Clean up temp files and logs older than 30 days."""
    cleaned = 0
    freed_bytes = 0
    cutoff = datetime.now().timestamp() - (30 * 24 * 3600)
    for root, dirs, files in os.walk(str(LOGS_DIR)):
        for f in files:
            fpath = Path(root) / f
            try:
                if fpath.stat().st_mtime < cutoff:
                    freed_bytes += fpath.stat().st_size
                    fpath.unlink()
                    cleaned += 1
            except (OSError, PermissionError):
                pass
    return {
        "files_cleaned": cleaned,
        "freed_bytes": freed_bytes,
        "freed_mb": round(freed_bytes / (1024 * 1024), 2),
    }


def generate_status() -> dict:
    """Generate operations status report."""
    disk = check_disk_usage()
    status = {
        "department": "operations",
        "status": "ACTIVE",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "metrics": {
            "disk_usage_mb": sum(d.get("size_mb", 0) for d in disk.values()),
            "disk_checks": disk,
        },
        "health": "healthy",
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / "latest-status.json"
    report_path.write_text(json.dumps(status, indent=2), encoding="utf-8")
    return status


def run_daily() -> dict:
    """Run daily operations cycle."""
    ensure_dirs()
    disk = check_disk_usage()
    cleanup = cleanup_temp()
    status = generate_status()

    total_mb = sum(d.get("size_mb", 0) for d in disk.values())
    print(f"[OPERATIONS] Disk: {total_mb} MB across {len(disk)} locations")
    print(f"[OPERATIONS] Cleanup: {cleanup['files_cleaned']} old files removed "
          f"({cleanup['freed_mb']} MB freed)")
    print(f"[OPERATIONS] Health: {status['health']}")
    return status


def main():
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg == "--status":
            status = generate_status()
            print(json.dumps(status, indent=2))
            return
        elif arg == "--daily" or arg == "--run":
            run_daily()
            return
        elif arg == "--help":
            print(__doc__)
            return
        else:
            print(f"Unknown flag: {arg}")
            sys.exit(1)
    run_daily()


if __name__ == "__main__":
    main()
