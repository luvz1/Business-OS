#!/usr/bin/env python3
"""
Maintenance Runner — Automated maintenance operations.

Runs weekly cleanup: archive old products, purge logs, prune analytics,
remove temp files, compact state files, and generate maintenance reports.

Usage:
    python maintenance_runner.py                   # Run weekly maintenance
    python maintenance_runner.py --dry-run         # Report without making changes
    python maintenance_runner.py --full            # Deep maintenance (all subsystems)
    python maintenance_runner.py --quick           # Quick maintenance (logs only)
    python maintenance_runner.py --schedule        # Check if maintenance is due
"""

import argparse
import json
import os
import shutil
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
MAINT_DIR = Path(__file__).resolve().parent
STATE_FILE = MAINT_DIR / ".maintenance-state.json"

# Retention periods
LOG_RETENTION_DAYS = 30
STATE_RETENTION_DAYS = 90
TEMP_FILE_AGE_HOURS = 24


def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"last_maintenance": None, "total_runs": 0, "total_cleaned": 0}


def save_state(state: dict):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def clean_logs(dry_run: bool = False) -> dict:
    """Purge log files older than retention period."""
    logs_dir = ROOT / "Logs"
    archive_dir = logs_dir / "archive"
    result = {"action": "clean_logs", "deleted": 0, "freed_bytes": 0}

    for target in [logs_dir, archive_dir]:
        if not target.exists():
            continue
        cutoff = datetime.now() - timedelta(days=LOG_RETENTION_DAYS)
        for f in target.iterdir():
            if f.is_file():
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                if mtime < cutoff:
                    result["freed_bytes"] += f.stat().st_size
                    result["deleted"] += 1
                    if not dry_run:
                        f.unlink()

    return result


def clean_temp_files(dry_run: bool = False) -> dict:
    """Remove temporary files."""
    result = {"action": "clean_temp", "deleted": 0, "freed_bytes": 0}
    pattern_dirs = [
        ROOT / "__pycache__",
    ]

    for d in pattern_dirs:
        if not d.exists():
            continue
        for f in d.rglob("*.pyc"):
            result["freed_bytes"] += f.stat().st_size
            result["deleted"] += 1
            if not dry_run:
                f.unlink()

    # Clean temp .pyc files scattered around
    for f in ROOT.rglob("*.pyc"):
        if "__pycache__" not in str(f):
            result["freed_bytes"] += f.stat().st_size
            result["deleted"] += 1
            if not dry_run:
                f.unlink()
                # Also remove the corresponding .py file's compiled directory if empty

    return result


def compact_state_files(dry_run: bool = False) -> dict:
    """Compact and prune state files."""
    result = {"action": "compact_state", "pruned": 0}

    # Prune orchestrator phase history to 30 entries
    state_files = [
        ROOT / "Operations" / "Orchestrator" / ".orchestrator-state.json",
        ROOT / "Systems" / "Execution-Engine" / ".orchestrator-state.json",
    ]

    for sf in state_files:
        if not sf.exists():
            continue
        try:
            state = json.loads(sf.read_text(encoding="utf-8"))
            changed = False

            # Prune phase history
            if "phase_history" in state and len(state["phase_history"]) > 30:
                state["phase_history"] = state["phase_history"][-30:]
                changed = True
                result["pruned"] += 1

            if changed and not dry_run:
                sf.write_text(json.dumps(state, indent=2), encoding="utf-8")
        except Exception:
            continue

    return result


def clean_analytics(dry_run: bool = False) -> dict:
    """Prune old analytics data."""
    result = {"action": "clean_analytics", "pruned": 0}

    # KPI history in Analytics/
    kpi_files = list((ROOT / "Analytics").rglob("kpi-history*"))
    for f in kpi_files:
        if f.exists() and f.stat().st_size > 500000:  # >500KB
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                if isinstance(data, list) and len(data) > 90:
                    data = data[-90:]
                    result["pruned"] += len(data)
                    if not dry_run:
                        f.write_text(json.dumps(data, indent=2), encoding="utf-8")
            except Exception:
                continue

    return result


def clean_products(dry_run: bool = False) -> dict:
    """Archive old product output files."""
    result = {"action": "clean_products", "archived": 0}

    # Products/Factory/output - keep last 30 days
    factory_dir = ROOT / "Businesses" / "Digital-Products-Business" / "Products" / "Factory" / "output"
    if factory_dir.exists():
        cutoff = datetime.now() - timedelta(days=STATE_RETENTION_DAYS)
        for f in factory_dir.iterdir():
            if f.is_file() and f.suffix == ".json":
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                if mtime < cutoff:
                    if not dry_run:
                        f.unlink()
                    result["archived"] += 1

    return result


def run_maintenance(dry_run: bool = False, level: str = "quick") -> dict:
    """Run all maintenance tasks."""
    _log(f"[MAINT] Starting {'DRY RUN' if dry_run else 'maintenance'} ({level})")

    results = {"timestamp": datetime.now().isoformat(), "dry_run": dry_run, "level": level, "tasks": []}

    tasks = [clean_logs]
    if level in ("full", "standard"):
        tasks.extend([clean_temp_files, compact_state_files, clean_analytics])

    if level == "full":
        tasks.append(clean_products)

    for task_fn in tasks:
        task_name = task_fn.__name__
        _log(f"  Running: {task_name}")
        try:
            task_result = task_fn(dry_run=dry_run)
            results["tasks"].append(task_result)
            if task_result.get("deleted", 0) > 0 or task_result.get("pruned", 0) > 0:
                _log(f"    {task_result}")
        except Exception as e:
            _log(f"    Error: {e}")
            results["tasks"].append({"action": task_name, "error": str(e)})

    # Summary
    total_deleted = sum(t.get("deleted", 0) for t in results["tasks"])
    total_freed = sum(t.get("freed_bytes", 0) for t in results["tasks"])
    results["total_cleaned"] = total_deleted
    results["total_freed_bytes"] = total_freed

    # Save state
    state = load_state()
    state["last_maintenance"] = datetime.now().isoformat()
    state["total_runs"] = state.get("total_runs", 0) + 1
    state["total_cleaned"] = state.get("total_cleaned", 0) + total_deleted
    if not dry_run:
        save_state(state)

    return results


def check_schedule() -> dict:
    """Check if maintenance is due."""
    state = load_state()
    last = state.get("last_maintenance")
    if not last:
        return {"due": True, "reason": "Never run", "days_since": None}

    last_time = datetime.fromisoformat(last)
    days_since = (datetime.now() - last_time).days
    due = days_since >= 7  # Weekly maintenance

    return {
        "due": due,
        "last_maintenance": last,
        "days_since": days_since,
        "reason": f"{days_since} days since last maintenance {'(due)' if due else '(not due)'}",
    }


def main():
    parser = argparse.ArgumentParser(description="Maintenance Runner")
    parser.add_argument("--dry-run", action="store_true", help="Report without changes")
    parser.add_argument("--full", action="store_true", help="Deep maintenance")
    parser.add_argument("--quick", action="store_true", help="Quick maintenance (logs only)")
    parser.add_argument("--schedule", action="store_true", help="Check if maintenance is due")
    args = parser.parse_args()

    if args.schedule:
        schedule = check_schedule()
        icon = "⚠️" if schedule["due"] else "✅"
        print(f"{icon} {schedule['reason']}")
        if schedule["last_maintenance"]:
            print(f"  Last: {schedule['last_maintenance']}")
        return

    level = "full" if args.full else "quick" if args.quick else "standard"
    results = run_maintenance(dry_run=args.dry_run, level=level)
    print(json.dumps(results, indent=2))


def _log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


if __name__ == "__main__":
    main()
