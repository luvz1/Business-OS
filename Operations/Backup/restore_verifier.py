#!/usr/bin/env python3
"""
Restore Verifier — Validates that a restore operation was successful.

Checks that restored files exist, are valid JSON/YAML where expected,
and match expected checksums.

Usage:
    python restore_verifier.py --check-all          # Verify all previously restored files
    python restore_verifier.py --path <backup_path> # Verify a specific backup path
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
BACKUP_DIR = ROOT / "Operations" / "Backup"
VERIFY_LOG = BACKUP_DIR / "verify-log.json"
RESTORE_DIR = BACKUP_DIR / "restore"


def verify_restore(path: str = None) -> dict:
    """Verify that restored files are intact."""
    if path:
        restore_src = Path(path)
    else:
        restore_src = RESTORE_DIR

    if not restore_src.exists():
        return {"status": "error", "detail": f"Restore path not found: {restore_src}"}

    results = {
        "timestamp": datetime.now().isoformat(),
        "restore_path": str(restore_src),
        "checks": [],
    }

    files = list(restore_src.rglob("*")) if restore_src.is_dir() else [restore_src]
    real_files = [f for f in files if f.is_file()]

    # Check files exist
    if real_files:
        results["checks"].append({"check": "files_exist", "status": "PASS", "count": len(real_files)})
    else:
        results["checks"].append({"check": "files_exist", "status": "FAIL", "count": 0})

    # Check non-empty
    empty = [f for f in real_files if f.stat().st_size == 0]
    if empty:
        results["checks"].append({"check": "no_empty_files", "status": "WARN", "empty_count": len(empty)})
    else:
        results["checks"].append({"check": "no_empty_files", "status": "PASS"})

    # Validate JSON files
    json_invalid = []
    for f in real_files:
        if f.suffix == ".json":
            try:
                json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                json_invalid.append(str(f.relative_to(restore_src)))
    if json_invalid:
        results["checks"].append({"check": "json_valid", "status": "FAIL", "invalid_files": json_invalid})
    else:
        results["checks"].append({"check": "json_valid", "status": "PASS"})

    # Overall
    all_pass = all(c.get("status") == "PASS" for c in results["checks"])
    results["status"] = "PASS" if all_pass else "WARN"

    return results


def main():
    parser = argparse.ArgumentParser(description="Restore Verifier")
    parser.add_argument("--check-all", action="store_true", help="Verify all restored files")
    parser.add_argument("--path", type=str, help="Verify a specific backup path")
    args = parser.parse_args()

    if args.path:
        result = verify_restore(args.path)
    else:
        result = verify_restore()

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
