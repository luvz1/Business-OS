"""Department Receiver — Standardized Connector for All Departments.

Every department in the executive brain uses this module to:
  1. Receive and validate executive directives
  2. Acknowledge receipt (standard acknowledgment format)
  3. Process the directive through the department's internal workflow
  4. Respond with structured status reports
  5. Escalate if the directive cannot be fulfilled

This is the receive-side of the dispatch loop. The DispatchEngine
sends directives to inboxes; this module picks them up and processes them.

Usage:
    from department_receiver import DepartmentReceiver

    receiver = DepartmentReceiver("Design")
    result = receiver.process_inbox()
    # Returns list of processed directives with status
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent
COMMS_DIR = Path(__file__).resolve().parent
INBOX_DIR = COMMS_DIR / "inbox"
OUTBOX_DIR = COMMS_DIR / "outbox"
ACK_DIR = COMMS_DIR / "acknowledgments"
RESPONSE_DIR = COMMS_DIR / "responses"
ARCHIVE_DIR = COMMS_DIR / "archive"

for d in [INBOX_DIR, OUTBOX_DIR, ACK_DIR, RESPONSE_DIR, ARCHIVE_DIR, INBOX_DIR]:
    d.mkdir(parents=True, exist_ok=True)


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:12]


class DepartmentReceiver:
    """Standard protocol for any department to receive and process directives.

    Each department creates a receiver with its own name, then processes
    incoming directives from its inbox.

    The workflow:
      1. List inbox for this department → find pending directives
      2. Validate each directive (schema check, required fields)
      3. Acknowledge receipt → write acknowledgment JSON
      4. Process via department workflow
      5. Respond with structured result
      6. Archive the processed directive

    Args:
        department_name: Canonical department name matching the inbox
                        subdirectory (e.g., "Design", "Content-Factory").
    """

    def __init__(self, department_name: str):
        self.name = department_name
        self.inbox_dir = INBOX_DIR / department_name
        self.inbox_dir.mkdir(parents=True, exist_ok=True)
        self.processed: list[dict] = []

    # ═══════════════════════════════════════════════════════════════════════
    # INBOX OPERATIONS
    # ═══════════════════════════════════════════════════════════════════════

    def list_pending(self) -> list[dict]:
        """List all pending (unprocessed) directives in this department's inbox.

        Returns:
            List of dicts with file path and basic metadata.
        """
        pending = []
        if not self.inbox_dir.exists():
            return pending

        for f in sorted(self.inbox_dir.iterdir()):
            if f.suffix == ".json":
                meta = self._read_meta(f)
                if meta:
                    pending.append({
                        "path": str(f),
                        "filename": f.name,
                        "directive_id": meta.get("directive_id", f.stem),
                        "priority": meta.get("priority", "medium"),
                        "issued_at": meta.get("issued_at", ""),
                        "recipient": meta.get("recipient_department", ""),
                        "action": meta.get("action", "")[:100],
                    })
        return pending

    def count_pending(self) -> int:
        """Return number of pending directives."""
        return len(self.list_pending())

    # ═══════════════════════════════════════════════════════════════════════
    # PROCESSING
    # ═══════════════════════════════════════════════════════════════════════

    def process_inbox(self, process_func: Optional[callable] = None) -> list[dict]:
        """Process all pending directives in this department's inbox.

        For each directive:
          1. Read and validate
          2. Acknowledge receipt
          3. Call process_func(directive) if provided, or default handling
          4. Write response
          5. Archive the directive

        Args:
            process_func: Optional callable that receives the directive dict
                         and returns a result dict with keys:
                           - status: "completed" | "failed" | "deferred"
                           - output: Any (work product, evidence, etc.)
                           - message: Human-readable status message

        Returns:
            List of processing result dicts, one per directive.
        """
        pending = self.list_pending()
        if not pending:
            return []

        results = []
        for item in pending:
            result = self._process_single(item, process_func)
            results.append(result)
            self.processed.append(result)

        return results

    def _process_single(
        self, item: dict, process_func: Optional[callable] = None
    ) -> dict:
        """Process a single directive from the inbox."""
        path = Path(item["path"])
        directive_id = item["directive_id"]
        started_at = _now_iso()

        # ── Read ─────────────────────────────────────────────────────────
        try:
            with open(path, "r", encoding="utf-8") as f:
                directive = json.load(f)
        except (json.JSONDecodeError, OSError) as exc:
            return self._error_result(directive_id, f"Cannot read directive: {exc}")

        # ── Validate ─────────────────────────────────────────────────────
        validation = self._validate(directive)
        if not validation["valid"]:
            return self._error_result(
                directive_id,
                f"Validation failed: {', '.join(validation['errors'])}",
            )

        # ── Acknowledge ──────────────────────────────────────────────────
        ack = self._acknowledge(directive)

        # ── Process ──────────────────────────────────────────────────────
        if process_func:
            try:
                process_result = process_func(directive)
            except Exception as exc:
                process_result = {
                    "status": "failed",
                    "error": str(exc),
                    "output": None,
                    "message": f"Exception during processing: {exc}",
                }
        else:
            # Default: mark as received and ready for manual processing
            process_result = {
                "status": "received",
                "output": None,
                "message": f"Directive {directive_id} received by {self.name}. "
                           "Ready for processing.",
            }

        # ── Build response ───────────────────────────────────────────────
        response = self._build_response(directive, ack, process_result, started_at)

        # ── Write response ───────────────────────────────────────────────
        self._save_response(directive_id, response)

        # ── Archive ──────────────────────────────────────────────────────
        self._archive_directive(directive_id, path)

        return response

    # ═══════════════════════════════════════════════════════════════════════
    # VALIDATION
    # ═══════════════════════════════════════════════════════════════════════

    def _validate(self, directive: dict) -> dict:
        """Validate that a directive has all required fields."""
        errors = []
        required = ["directive_id", "action", "recipient_department", "issued_at"]

        for field in required:
            if field not in directive or not directive.get(field):
                errors.append(f"Missing required field: {field}")

        # Verify it's addressed to this department
        recipient = directive.get("recipient_department", "")
        if recipient and recipient != self.name:
            # Cross-department routing is valid for comms hub, warn but don't reject
            pass

        return {"valid": len(errors) == 0, "errors": errors}

    # ═══════════════════════════════════════════════════════════════════════
    # ACKNOWLEDGMENT
    # ═══════════════════════════════════════════════════════════════════════

    def _acknowledge(self, directive: dict) -> dict:
        """Send acknowledgment that this department received the directive."""
        ack = {
            "acknowledgment_id": f"ACK-{_today_str()}-{_short_id()[:4].upper()}",
            "directive_id": directive["directive_id"],
            "department": self.name,
            "status": "acknowledged",
            "received_at": _now_iso(),
            "message": f"{self.name} has received directive {directive['directive_id']}",
        }

        # Save acknowledgment
        ack_path = ACK_DIR / f"{directive['directive_id']}-ack.json"
        with open(ack_path, "w", encoding="utf-8") as f:
            json.dump(ack, f, indent=2, ensure_ascii=False)

        # Also write to outbox for dispatch engine visibility
        outbox_ack = OUTBOX_DIR / f"{directive['directive_id']}-ack.json"
        with open(outbox_ack, "w", encoding="utf-8") as f:
            json.dump(ack, f, indent=2, ensure_ascii=False)

        return ack

    # ═══════════════════════════════════════════════════════════════════════
    # RESPONSE BUILDING
    # ═══════════════════════════════════════════════════════════════════════

    def _build_response(
        self,
        directive: dict,
        acknowledgment: dict,
        process_result: dict,
        started_at: str,
    ) -> dict:
        """Build a structured response for a processed directive."""
        return {
            "response_id": f"RSP-{_today_str()}-{_short_id()[:4].upper()}",
            "directive_id": directive["directive_id"],
            "dispatch_id": directive.get("dispatch_id", ""),
            "department": self.name,
            "status": process_result.get("status", "received"),
            "output": process_result.get("output"),
            "message": process_result.get("message", ""),
            "errors": process_result.get("errors", []),
            "acknowledgment": acknowledgment,
            "processing_started_at": started_at,
            "processing_completed_at": _now_iso(),
            "department_status": {
                "department": self.name,
                "status": "operational",
                "last_activity": _now_iso(),
            },
        }

    def _save_response(self, directive_id: str, response: dict):
        """Persist the response to the responses directory."""
        rsp_path = RESPONSE_DIR / f"{directive_id}-response.json"
        with open(rsp_path, "w", encoding="utf-8") as f:
            json.dump(response, f, indent=2, ensure_ascii=False, default=str)

    # ═══════════════════════════════════════════════════════════════════════
    # ARCHIVING
    # ═══════════════════════════════════════════════════════════════════════

    def _archive_directive(self, directive_id: str, inbox_path: Path):
        """Move a processed directive from inbox to archive."""
        archive_subdir = ARCHIVE_DIR / self.name
        archive_subdir.mkdir(parents=True, exist_ok=True)
        archive_path = archive_subdir / f"{directive_id}.json"

        try:
            # Copy to archive
            content = inbox_path.read_text(encoding="utf-8")
            archive_path.write_text(content, encoding="utf-8")
            # Remove from inbox
            inbox_path.unlink()
        except OSError:
            pass  # Non-critical — directive remains in inbox

    # ═══════════════════════════════════════════════════════════════════════
    # UTILITIES
    # ═══════════════════════════════════════════════════════════════════════

    def _error_result(self, directive_id: str, error: str) -> dict:
        return {
            "response_id": f"ERR-{_short_id()[:8].upper()}",
            "directive_id": directive_id,
            "department": self.name,
            "status": "error",
            "error": error,
            "timestamp": _now_iso(),
        }

    @staticmethod
    def _read_meta(path: Path) -> Optional[dict]:
        """Read just the metadata fields from a JSON file (first 4KB)."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read(4096)
            data = json.loads(content)
            return {
                "directive_id": data.get("directive_id", ""),
                "priority": data.get("priority", "medium"),
                "issued_at": data.get("issued_at", ""),
                "recipient_department": data.get("recipient_department", ""),
                "action": data.get("action", ""),
            }
        except (json.JSONDecodeError, OSError):
            return None

    def get_processing_summary(self) -> str:
        """Return human-readable summary of processed directives."""
        lines = [f"=== Department: {self.name} ==="]
        if not self.processed:
            lines.append("  No directives processed this session.")
        for r in self.processed:
            status = r.get("status", "?")
            did = r.get("directive_id", "?")
            msg = r.get("message", "")[:80]
            lines.append(f"  [{status.upper()}] {did}: {msg}")
        return "\n".join(lines)

    def get_status_report(self) -> dict:
        """Generate a department-status.json compliant status report."""
        pending = self.list_pending()
        return {
            "department": self.name,
            "date": _today_str(),
            "status": "operational",
            "metrics": {
                "pending_directives": len(pending),
                "processed_this_session": len(self.processed),
            },
            "blocking_issues": [],
            "pending_decisions": [],
            "work_completed": [
                r.get("message", "") for r in self.processed[-5:]
            ],
            "work_planned": [
                p.get("action", "")[:80] for p in pending[:5]
            ],
        }


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Department Receiver — Standard Department Connector"
    )
    parser.add_argument("--department", required=True,
                        help="Department name (e.g., Design, Content-Factory)")
    parser.add_argument("--process", action="store_true",
                        help="Process all pending directives")
    parser.add_argument("--list", action="store_true",
                        help="List pending directives")
    parser.add_argument("--status", action="store_true",
                        help="Generate department status report")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()

    receiver = DepartmentReceiver(args.department)

    if args.list:
        pending = receiver.list_pending()
        if args.json:
            print(json.dumps(pending, indent=2))
        else:
            print(f"\nPending directives for {args.department}: {len(pending)}")
            for p in pending:
                print(f"  [{p['priority'].upper()}] {p['directive_id']}")
                print(f"    Action: {p['action']}")
                print(f"    Issued: {p['issued_at']}")
                print(f"    File: {p['path']}")
            if not pending:
                print("  (none — inbox is empty)")
        sys.exit(0)

    if args.status:
        report = receiver.get_status_report()
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(f"\nStatus Report: {args.department}")
            print(f"  Status: {report['status']}")
            print(f"  Pending directives: {report['metrics']['pending_directives']}")
            print(f"  Processed this session: {report['metrics']['processed_this_session']}")
        sys.exit(0)

    if args.process:
        results = receiver.process_inbox()
        if args.json:
            print(json.dumps(results, indent=2, default=str))
        else:
            print(f"\nProcessing {len(results)} directives for {args.department}:")
            for r in results:
                status = r.get("status", "?")
                did = r.get("directive_id", "?")
                msg = r.get("message", "")[:100]
                print(f"  [{status.upper()}] {did}: {msg}")
                if r.get("errors"):
                    for e in r["errors"]:
                        print(f"    Error: {e}")
        sys.exit(0)

    parser.print_help()
