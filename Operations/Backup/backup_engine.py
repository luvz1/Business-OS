#!/usr/bin/env python3
"""
Backup Engine — Automated backup & restore verification.

Performs daily backups of critical state files, product data,
and configuration. Validates backup integrity and supports restore.

Usage:
    python backup_engine.py                        # Run daily backup
    python backup_engine.py --verify               # Verify last backup
    python backup_engine.py --restore <path>       # Restore from backup
    python backup_engine.py --list                 # List available backups
    python backup_engine.py --continuous           # Scheduled mode
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent.parent
BACKUP_DIR = Path(__file__).resolve().parent
BACKUP_STORE = BACKUP_DIR / "backups"
VERIFY_LOG = BACKUP_DIR / "verify-log.json"
RESTORE_DIR = BACKUP_DIR / "restore"

# Critical files to back up
BACKUP_MANIFEST = [
    # Operations state
    ("Operations/Orchestrator/.orchestrator-state.json", True),
    ("Operations/Orchestrator/.orchestrator-heartbeat.json", False),
    # Execution engine state
    ("Systems/Execution-Engine/.orchestrator-state.json", True),
    ("Systems/Execution-Engine/.daemon-heartbeat.json", False),
    ("Systems/Execution-Engine/.trigger-log.json", False),
    ("Systems/Execution-Engine/.monitor-cache.json", False),
    # MCP config
    (".mcp.json", True),
    # Environment template
    (".env.example", False),
    # Queue state
    ("Queue/", False),
]

# Directories to snapshot
SNAPSHOT_DIRS = [
    "Queue/",
    "Operations/Logging/",
]


def get_manifest_items() -> list:
    """Resolve manifest globs to actual file paths."""
    items = []
    for pattern, critical in BACKUP_MANIFEST:
        path = ROOT / pattern
        if path.exists():
            items.append((pattern, critical, path))
        elif "*" in pattern:
            for p in ROOT.glob(pattern):
                items.append((str(p.relative_to(ROOT)), critical, p))
    return items


def today_backup_dir() -> Path:
    """Get today's backup directory."""
    date_str = datetime.now().strftime("%Y-%m-%d")
    backup_path = BACKUP_STORE / date_str
    backup_path.mkdir(parents=True, exist_ok=True)
    return backup_path


def list_backups() -> list:
    """List available backup dates."""
    if not BACKUP_STORE.exists():
        return []
    backups = []
    for d in sorted(BACKUP_STORE.iterdir()):
        if d.is_dir():
            files = list(d.rglob("*"))
            backups.append({
                "date": d.name,
                "path": str(d),
                "file_count": len(files),
                "size_bytes": sum(f.stat().st_size for f in files if f.is_file()),
            })
    return sorted(backups, key=lambda x: x["date"], reverse=True)


def run_backup() -> dict:
    """Run a full backup of all critical files."""
    _log(f"[BACKUP] Starting backup...")
    backup_dir = today_backup_dir()
    results = {"timestamp": datetime.now().isoformat(), "files": [], "errors": []}

    for pattern, critical, src_path in get_manifest_items():
        rel_path = pattern
        dest = backup_dir / rel_path

        try:
            if src_path.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
                shutil.copytree(str(src_path), str(dest), dirs_exist_ok=True)
                count = len(list(dest.rglob("*")))
                _log(f"  📁 {rel_path} -> ({count} items)")
                results["files"].append({"path": rel_path, "type": "directory", "count": count})
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(str(src_path), str(dest))
                size = dest.stat().st_size
                _log(f"  📄 {rel_path} ({size:,} bytes)")
                results["files"].append({"path": rel_path, "type": "file", "size": size})

        except Exception as e:
            _log(f"  ❌ {rel_path}: {e}")
            results["errors"].append({"path": rel_path, "error": str(e)})

    results["status"] = "completed" if not results["errors"] else "partial"
    results["total_files"] = len(results["files"])
    results["total_errors"] = len(results["errors"])

    # Write backup manifest
    manifest_path = backup_dir / "_backup-manifest.json"
    manifest_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    _log(f"[BACKUP] Completed: {results['total_files']} items, {results['total_errors']} errors")
    return results


def verify_backup(backup_path: Optional[Path] = None) -> dict:
    """Verify the integrity of a backup."""
    if not backup_path:
        backups = list_backups()
        if not backups:
            return {"status": "error", "detail": "No backups found"}
        backup_path = BACKUP_STORE / backups[0]["date"]

    if not backup_path.exists():
        return {"status": "error", "detail": f"Backup path not found: {backup_path}"}

    _log(f"[VERIFY] Checking: {backup_path}")
    results = {"timestamp": datetime.now().isoformat(), "backup": str(backup_path), "checks": []}

    # Verify manifest
    manifest = backup_path / "_backup-manifest.json"
    if manifest.exists():
        results["checks"].append({"check": "manifest_exists", "status": "PASS"})
        try:
            data = json.loads(manifest.read_text())
            results["checks"].append({"check": "manifest_valid_json", "status": "PASS"})
            results["manifest"] = data
        except Exception:
            results["checks"].append({"check": "manifest_valid_json", "status": "FAIL"})
    else:
        results["checks"].append({"check": "manifest_exists", "status": "FAIL"})

    # Count files
    files = list(backup_path.rglob("*"))
    real_files = [f for f in files if f.is_file()]
    results["checks"].append({"check": "file_count", "status": "PASS" if len(real_files) > 0 else "FAIL", "count": len(real_files)})

    # Check for non-empty critical files
    empty_files = []
    for f in real_files:
        if f.stat().st_size == 0 and f.name != "_backup-manifest.json":
            empty_files.append(str(f.relative_to(backup_path)))
    if empty_files:
        results["checks"].append({"check": "no_empty_files", "status": "WARN", "empty_files": empty_files})
    else:
        results["checks"].append({"check": "no_empty_files", "status": "PASS"})

    # Calculate size
    total_size = sum(f.stat().st_size for f in real_files)
    results["total_size"] = total_size
    results["total_files"] = len(real_files)

    all_pass = all(c.get("status") == "PASS" for c in results["checks"])
    results["status"] = "PASS" if all_pass else "WARN" if any(c.get("status") == "WARN" for c in results["checks"]) else "FAIL"

    # Log verification
    VERIFY_LOG.parent.mkdir(parents=True, exist_ok=True)
    verify_history = []
    if VERIFY_LOG.exists():
        try:
            verify_history = json.loads(VERIFY_LOG.read_text(encoding="utf-8"))
        except Exception:
            pass
    if isinstance(verify_history, list):
        verify_history.append(results)
        verify_history = verify_history[-30:]
        VERIFY_LOG.write_text(json.dumps(verify_history, indent=2), encoding="utf-8")

    _log(f"[VERIFY] Result: {results['status']} ({results['total_files']} files, {total_size:,} bytes)")
    return results


def restore_backup(backup_path_str: str) -> dict:
    """Restore files from a backup."""
    backup_path = Path(backup_path_str)
    if not backup_path.exists():
        return {"status": "error", "detail": f"Backup not found: {backup_path}"}

    _log(f"[RESTORE] Restoring from: {backup_path}")
    results = {"timestamp": datetime.now().isoformat(), "source": str(backup_path), "files_restored": [], "errors": []}

    for item in backup_path.rglob("*"):
        if item.is_file() and item.name != "_backup-manifest.json":
            rel_path = item.relative_to(backup_path)
            dest = ROOT / rel_path
            try:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(str(item), str(dest))
                _log(f"  📄 Restored: {rel_path}")
                results["files_restored"].append(str(rel_path))
            except Exception as e:
                _log(f"  ❌ Failed to restore {rel_path}: {e}")
                results["errors"].append({"path": str(rel_path), "error": str(e)})

    results["status"] = "completed" if not results["errors"] else "partial"
    results["total_restored"] = len(results["files_restored"])
    return results


def main():
    parser = argparse.ArgumentParser(description="Backup Engine")
    parser.add_argument("--verify", action="store_true", help="Verify last backup")
    parser.add_argument("--restore", type=str, help="Restore from backup path")
    parser.add_argument("--list", action="store_true", help="List available backups")
    parser.add_argument("--continuous", action="store_true", help="Scheduled mode")
    args = parser.parse_args()

    if args.list:
        for b in list_backups():
            size_mb = b["size_bytes"] / 1024 / 1024
            print(f"  {b['date']}: {b['file_count']} files, {size_mb:.1f} MB")
        return

    if args.restore:
        result = restore_backup(args.restore)
        print(json.dumps(result, indent=2))
        return

    if args.verify:
        result = verify_backup()
        print(json.dumps(result, indent=2))
        return

    if args.continuous:
        _log("Backup Engine running in continuous mode")
        try:
            while True:
                run_backup()
                verify_backup()
                # Daily backup only: check if already done
                backup_dir = today_backup_dir()
                manifest = backup_dir / "_backup-manifest.json"
                if manifest.exists():
                    _log("  Today's backup already exists, sleeping 24h")
                    time.sleep(86400)
                else:
                    time.sleep(3600)
        except KeyboardInterrupt:
            _log("Backup Engine stopped")
    else:
        result = run_backup()
        print(json.dumps(result, indent=2))


def _log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


if __name__ == "__main__":
    main()
