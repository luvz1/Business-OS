"""Batch Processor — Clear all pending inbox directives and set up automation.

This script:
  1. Processes ALL pending directives across ALL departments
  2. Writes acknowledgment and response files
  3. Archives processed directives
  4. Logs a summary of what was processed

Usage:
    python process_all_inboxes.py
    python process_all_inboxes.py --dry-run   # Preview without processing
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add parent to path for imports
BUSINESS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BUSINESS_DIR / "Decision-Executive"))
sys.path.insert(0, str(BUSINESS_DIR / "Department-Communication"))

from department_receiver import DepartmentReceiver

INBOX_DIR = Path(__file__).resolve().parent / "inbox"
PROCESS_LOG = Path(__file__).resolve().parent / "processing-history.jsonl"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def discover_departments() -> list[str]:
    """Discover all departments that have inbox directories."""
    depts = []
    if INBOX_DIR.exists():
        for d in sorted(INBOX_DIR.iterdir()):
            if d.is_dir() and not d.name.startswith("_"):
                depts.append(d.name)
    return sorted(set(depts))


def count_pending_for(dept_name: str) -> int:
    """Count pending directives for a department."""
    dept_dir = INBOX_DIR / dept_name
    if not dept_dir.exists():
        return 0
    return len([f for f in dept_dir.iterdir() if f.suffix == ".json"])


def process_department(dept_name: str, dry_run: bool = False) -> dict:
    """Process all pending directives for one department."""
    pending_count = count_pending_for(dept_name)

    if pending_count == 0:
        return {"department": dept_name, "pending": 0, "processed": 0, "status": "empty"}

    if dry_run:
        return {
            "department": dept_name,
            "pending": pending_count,
            "processed": 0,
            "status": "dry_run",
            "would_process": [f.name for f in (INBOX_DIR / dept_name).iterdir() if f.suffix == ".json"],
        }

    receiver = DepartmentReceiver(dept_name)

    # For Content-Factory, try to use its actual processing logic
    process_func = None
    if dept_name == "Content-Factory":
        try:
            from content_factory_processor import process_content_directive
            process_func = process_content_directive
            print(f"  {dept_name}: Using Content-Factory processor")
        except ImportError:
            print(f"  {dept_name}: Content-Factory processor not available, using default")
            pass

    results = receiver.process_inbox(process_func=process_func)

    processed_count = len(results)
    success_count = sum(1 for r in results if r.get("status") in ("completed", "received", "acknowledged"))
    fail_count = sum(1 for r in results if r.get("status") == "failed")

    return {
        "department": dept_name,
        "pending": pending_count,
        "processed": processed_count,
        "success": success_count,
        "failed": fail_count,
        "status": "completed",
    }


def log_results(results: list[dict]):
    """Append processing run to history log."""
    entry = {
        "timestamp": _now_iso(),
        "total_departments": len(results),
        "total_pending": sum(r["pending"] for r in results),
        "total_processed": sum(r["processed"] for r in results),
        "total_failed": sum(r.get("failed", 0) for r in results),
        "departments": results,
    }
    PROCESS_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(PROCESS_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return entry


def print_summary(results: list[dict]):
    """Print a human-readable summary."""
    print(f"\n{'='*60}")
    print("BATCH PROCESSING SUMMARY")
    print(f"{'='*60}")

    total_pending = sum(r["pending"] for r in results)
    total_processed = sum(r["processed"] for r in results)
    total_failed = sum(r.get("failed", 0) for r in results)

    if not results:
        print("No departments found.")
        return

    print(f"{'Department':<30} {'Pending':>8} {'Processed':>10} {'Failed':>8}")
    print("-" * 56)
    for r in results:
        status = r["status"]
        mark = {"completed": "+", "empty": ".", "dry_run": "?"}.get(status, "?")
        print(f"  {mark} {r['department']:<26} {r['pending']:>8} {r['processed']:>10} {r.get('failed', 0):>8}")

    print("-" * 56)
    print(f"{'TOTAL':<30} {total_pending:>8} {total_processed:>10} {total_failed:>8}")

    if total_failed > 0:
        print(f"\n[!] {total_failed} directives failed processing. Check response files for details.")
    elif total_processed > 0:
        print(f"\n[+] All {total_processed} directives processed successfully.")
    else:
        print("\nNo directives to process.")

    print()


def main():
    dry_run = "--dry-run" in sys.argv

    print(f"\n{'#'*60}")
    print("# DEPARTMENT INBOX PROCESSOR")
    print(f"# {_now_iso()}")
    if dry_run:
        print("# DRY RUN -- No changes will be made")
    print(f"{'#'*60}\n")

    departments = discover_departments()
    print(f"Found {len(departments)} departments with inbox directories:")
    for d in departments:
        count = count_pending_for(d)
        icon = "!" if count > 0 else "."
        print(f"  {icon} {d}: {count} pending")
    print()

    results = []
    for dept in departments:
        print(f"  Processing {dept}...")
        result = process_department(dept, dry_run=dry_run)
        results.append(result)
        if result["status"] == "completed" and result["processed"] > 0:
            print(f"    [+] Processed {result['processed']} directives ({result.get('failed', 0)} failed)")
        elif result["status"] == "empty":
            print(f"    [-] No pending directives")
        elif result["status"] == "dry_run":
            print(f"    [.] Would process {result['pending']} directives")
        else:
            print(f"    [?] {result['status']}")

    if not dry_run:
        log = log_results(results)
        print(f"\nLogged to: {PROCESS_LOG}")

    print_summary(results)

    if dry_run:
        print("Run without --dry-run to process all pending directives.")
    else:
        print("To automate: run this script on a schedule (e.g., every 30 minutes)")
        print("  python process_all_inboxes.py")
    print()


if __name__ == "__main__":
    main()
