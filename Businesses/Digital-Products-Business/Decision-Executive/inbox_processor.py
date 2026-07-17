"""Inbox Processor — Batch process all pending executive directives.

Runs the DepartmentReceiver acknowledgment pipeline across ALL departments
with pending directives. For each directive:
  1. Validate required fields
  2. Acknowledge receipt (write acknowledgment JSON)
  3. Process (default: mark as "received" for manual handling)
  4. Build structured response
  5. Archive from inbox

Usage:
    python inbox_processor.py                          # Process all departments
    python inbox_processor.py --department Design      # Single department
    python inbox_processor.py --list                   # Count only
    python inbox_processor.py --status                 # Summary report
    python inbox_processor.py --report                 # Generate status report JSON
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent
COMMS_DIR = BUSINESS_DIR / "Department-Communication"

# Ensure import paths resolve
sys.path.insert(0, str(COMMS_DIR))
sys.path.insert(0, str(BUSINESS_DIR))
INBOX_DIR = COMMS_DIR / "inbox"
OUTBOX_DIR = COMMS_DIR / "outbox"
ACK_DIR = COMMS_DIR / "acknowledgments"
RESPONSE_DIR = COMMS_DIR / "responses"
ARCHIVE_DIR = COMMS_DIR / "archive"
REPORTS_DIR = BUSINESS_DIR / "Decision-Executive" / "quality" / "reports"

for d in [REPORTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Department directories that have inbox subdirectories
DEPARTMENTS_WITH_CODE = [
    "Analytics", "Brand-Guardian", "Business-Intelligence",
    "Competitor-Intelligence", "Content-Factory", "Customer-Journey",
    "Department-Communication", "Design", "Experiment-Department",
    "Finance", "Gumroad-Intelligence", "Landing-Page-Intelligence",
    "Maintenance-Department", "Product", "Product-Factory-Decision-Engine",
    "Profit-Optimizer", "Publishing", "Quality-Gate", "Reports",
    "Sales", "Testing-Department",
]


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:12]


# ═══════════════════════════════════════════════════════════════════════════════
# INBOX PROCESSOR
# ═══════════════════════════════════════════════════════════════════════════════


class InboxProcessor:
    """Batch processor for all department inboxes.

    Iterates over every department with a non-empty inbox and runs
    the standard acknowledgement pipeline using DepartmentReceiver.
    """

    def __init__(self):
        from department_receiver import DepartmentReceiver
        self.Receiver = DepartmentReceiver
        self.processed_count = 0
        self.error_count = 0
        self.department_results: list[dict] = []

    # ═══════════════════════════════════════════════════════════════════════
    # DISCOVERY
    # ═══════════════════════════════════════════════════════════════════════

    def discover_departments(self) -> list[dict]:
        """Find all departments with pending inbox files.

        Returns:
            List of dicts: {department, count, sample_actions}.
        """
        departments = []
        if not INBOX_DIR.exists():
            return departments

        for d in sorted(INBOX_DIR.iterdir()):
            if not d.is_dir():
                continue
            dept_name = d.name
            json_files = list(d.glob("*.json"))
            if not json_files:
                continue

            # Read sample actions (metadata only, first 3)
            sample_actions = []
            for f in sorted(json_files)[:3]:
                try:
                    meta = json.loads(open(f, "r", encoding="utf-8").read(4096))
                    action = meta.get("action", "")[:80]
                    sample_actions.append(action or f.stem)
                except (json.JSONDecodeError, OSError):
                    sample_actions.append(f.stem)

            departments.append({
                "department": dept_name,
                "count": len(json_files),
                "sample_actions": sample_actions,
            })

        return departments

    # ═══════════════════════════════════════════════════════════════════════
    # BATCH PROCESSING
    # ═══════════════════════════════════════════════════════════════════════

    def process_all(self, department_names: Optional[list[str]] = None) -> dict:
        """Process all pending directives across departments.

        Args:
            department_names: Optional list to filter specific departments.
                              If None, processes ALL departments with pending
                              directives.

        Returns:
            Summary dict with results per department.
        """
        self.processed_count = 0
        self.error_count = 0
        self.department_results = []

        departments = self.discover_departments()
        if not departments:
            return {
                "summary": {
                    "total_departments": 0,
                    "total_processed": 0,
                    "total_errors": 0,
                    "status": "no_pending",
                },
                "departments": [],
            }

        for dept_info in departments:
            dept_name = dept_info["department"]
            if department_names and dept_name not in department_names:
                continue

            dept_result = self._process_department(dept_name)
            self.department_results.append(dept_result)
            self.processed_count += dept_result["processed"]
            self.error_count += dept_result["errors"]

        return self._build_summary()

    def _process_department(self, department_name: str) -> dict:
        """Process all directives for a single department."""
        try:
            receiver = self.Receiver(department_name)
            results = receiver.process_inbox()
        except Exception as exc:
            return {
                "department": department_name,
                "processed": 0,
                "errors": 1,
                "error": str(exc),
                "results": [],
            }

        processed = [r for r in results if r.get("status") != "error"]
        errors = [r for r in results if r.get("status") == "error"]

        return {
            "department": department_name,
            "processed": len(processed),
            "errors": len(errors),
            "error": None,
            "results": results,
        }

    # ═══════════════════════════════════════════════════════════════════════
    # REPORTING
    # ═══════════════════════════════════════════════════════════════════════

    def _build_summary(self) -> dict:
        """Build the processing summary."""
        total_pending = sum(
            d["processed"] + d["errors"] for d in self.department_results
        )

        summary = {
            "summary": {
                "total_departments": len(self.department_results),
                "total_processed": self.processed_count,
                "total_errors": self.error_count,
                "total_pending_after": 0,  # We'll check below
                "status": "completed" if self.error_count == 0 else "completed_with_errors",
            },
            "departments": [
                {
                    "department": d["department"],
                    "processed": d["processed"],
                    "errors": d["errors"],
                    "error": d["error"],
                }
                for d in self.department_results
            ],
            "generated_at": _now_iso(),
        }

        # Post-processing: count remaining pending
        remaining = self.discover_departments()
        summary["summary"]["total_pending_after"] = sum(r["count"] for r in remaining)

        return summary

    def generate_status_report(self) -> dict:
        """Generate an executive-level status report after processing."""
        departments = self.discover_departments()
        remaining = sum(d["count"] for d in departments)

        # Check if we processed already
        summary = {
            "report_id": f"INBOX-STATUS-{_today_str()}-{_short_id()[:4].upper()}",
            "generated_at": _now_iso(),
            "date": _today_str(),
            "departments_with_pending": len(departments),
            "total_pending_directives": remaining,
            "recently_processed": self.processed_count if hasattr(self, 'processed_count') else 0,
            "departments": departments,
        }

        # Save
        report_path = REPORTS_DIR / f"inbox-status-{_today_str()}.json"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

        return summary


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Inbox Processor — Batch process all pending directives"
    )
    parser.add_argument("--department", type=str, default="",
                        help="Process a single department only")
    parser.add_argument("--list", action="store_true",
                        help="List departments with pending directives")
    parser.add_argument("--process", action="store_true",
                        help="Process all pending directives (default if no --list or --status)")
    parser.add_argument("--status", action="store_true",
                        help="Show inbox status report")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()
    processor = InboxProcessor()

    if args.status:
        report = processor.generate_status_report()
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(f"\n  Inbox Status Report — {report['date']}")
            print(f"  Departments with pending: {report['departments_with_pending']}")
            print(f"  Total pending directives: {report['total_pending_directives']}")
            print()
            if report["departments"]:
                print(f"  {'Department':30s} {'Pending':>8s}  Sample Actions")
                print(f"  {'-'*30} {'-'*8}  {'-'*40}")
                for d in report["departments"]:
                    sample = d["sample_actions"][0][:40] if d["sample_actions"] else ""
                    print(f"  {d['department']:30s} {d['count']:>8d}  {sample}")
            else:
                print("  No pending directives — all inboxes are clean.")
        return 0

    if args.list:
        departments = processor.discover_departments()
        if args.json:
            print(json.dumps(departments, indent=2))
        else:
            print(f"\n  Departments with pending directives: {len(departments)}")
            for d in departments:
                sample = d["sample_actions"][0][:50] if d["sample_actions"] else ""
                print(f"  {d['department']:30s} {d['count']:>3d}  {sample}")
        return 0

    # Default or --process: process all
    if args.department:
        dept_list = [args.department]
    else:
        dept_list = None

    summary = processor.process_all(department_names=dept_list)

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        s = summary["summary"]
        print(f"\n  {'='*60}")
        print(f"  INBOX PROCESSING SUMMARY")
        print(f"  {'='*60}")
        print(f"  Departments:    {s['total_departments']}")
        print(f"  Processed:      {s['total_processed']}")
        print(f"  Errors:         {s['total_errors']}")
        print(f"  Remaining:      {s['total_pending_after']}")
        print(f"  Status:         {s['status'].upper()}")
        print(f"  {'='*60}")
        print()
        for d in summary["departments"]:
            icon = "✅" if d["errors"] == 0 else "⚠️"
            print(f"  {icon} {d['department']:30s} "
                  f"processed={d['processed']} errors={d['errors']}")
            if d.get("error"):
                print(f"     Error: {d['error']}")

    return 0 if summary["summary"]["status"] != "completed_with_errors" else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
