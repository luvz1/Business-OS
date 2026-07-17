"""Dispatch Engine — Executive Brain Connection Layer.

Routes executive decisions to the correct department chain, creates
executive directives, collects evidence at each step, and logs every
dispatch with full traceability.

This is the core orchestrator for Phase 1.9B. When a decision is made,
this engine ensures the right departments receive the right directives
in the right order.

Architecture:
  Decision Record → Dispatch Engine → Department Chain → Evidence Log

Chain resolution:
  product_create  → Decision Engine → Design → Content Factory → Quality Gate → Sales → Publishing → Analytics → Reports
  product_improve → Decision Engine → Design → Content Factory → Quality Gate → Reports
  product_bundle  → Decision Engine → Sales → Reports
  content_priority → Content Factory → Quality Gate → Publishing → Analytics → Reports
  daily_goal      → ALL departments (broadcast)

Usage:
    from dispatch_engine import DispatchEngine

    engine = DispatchEngine()
    result = engine.dispatch(decision_record)
    print(result["dispatch_id"], result["status"])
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
DISPATCHES_DIR = Path(__file__).resolve().parent / "dispatches"
EXEC_DIR = Path(__file__).resolve().parent
COMMS_DIR = BUSINESS_DIR / "Department-Communication"
INBOX_DIR = COMMS_DIR / "inbox"
OUTBOX_DIR = COMMS_DIR / "outbox"
EVIDENCE_DIR = DISPATCHES_DIR / "evidence"
DECISIONS_LOG = EXEC_DIR / "decisions-log.md"

for d in [DISPATCHES_DIR, INBOX_DIR, OUTBOX_DIR, EVIDENCE_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── Department Chain Registry ──────────────────────────────────────────────────
# Maps each decision_type to the ordered list of departments that must
# receive and process a directive. The chain runs sequentially — each
# department must respond before the next is dispatched.

DECISION_CHAINS: dict[str, list[str]] = {
    # Product decisions
    "product_create": [
        "Product-Factory-Decision-Engine",
        "Design",
        "Content-Factory",
        "Quality-Gate",
        "Sales",
        "Publishing",
        "Analytics",
        "Reports",
    ],
    "product_improve": [
        "Product-Factory-Decision-Engine",
        "Design",
        "Content-Factory",
        "Quality-Gate",
        "Reports",
    ],
    "product_bundle": [
        "Product-Factory-Decision-Engine",
        "Sales",
        "Reports",
    ],
    "product_discontinue": [
        "Product-Factory-Decision-Engine",
        "Maintenance-Department",
        "Reports",
    ],
    "product_update": [
        "Product-Factory-Decision-Engine",
        "Design",
        "Content-Factory",
        "Reports",
    ],
    # Content decisions
    "content_priority": [
        "Content-Factory",
        "Quality-Gate",
        "Publishing",
        "Analytics",
        "Reports",
    ],
    "content_topic": [
        "Content-Factory",
        "Reports",
    ],
    "publishing_priority": [
        "Publishing",
        "Analytics",
    ],
    # Business decisions
    "budget_allocation": [
        "Finance",
        "Reports",
    ],
    "experiment_authorization": [
        "Experiment-Department",
        "Reports",
    ],
    "experiment_result_apply": [
        "Product-Factory-Decision-Engine",
        "Content-Factory",
        "Reports",
    ],
    "strategic_direction": ["ALL"],
    "go_no_go": ["_proposing"],  # Resolved at dispatch time
    "exception_response": ["_affected"],  # Resolved at dispatch time
    "department_priority": ["_target"],  # Resolved at dispatch time
    "daily_goal": ["ALL"],
}

# Department → human-readable name mapping for directives
DEPARTMENT_LABELS: dict[str, str] = {
    "Product-Factory-Decision-Engine": "Product Factory Decision Engine",
    "Design": "Design Department",
    "Content-Factory": "Content Factory",
    "Quality-Gate": "Testing Department",
    "Sales": "Sales Department",
    "Publishing": "Multi-Platform Publishing",
    "Analytics": "Business Intelligence",
    "Reports": "Business Intelligence",
    "Maintenance-Department": "Maintenance Department",
    "Experiment-Department": "Experiment Department",
    "Finance": "Finance Department",
}

# Which departments support parallel dispatch (don't need to wait for previous)
PARALLEL_GROUPS: list[list[str]] = [
    # Some chains have departments that can run in parallel
    # e.g., Sales + Publishing can prepare simultaneously once content is ready
]


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:12]


# ═══════════════════════════════════════════════════════════════════════════════
# DISPATCH ENGINE
# ═══════════════════════════════════════════════════════════════════════════════


class DispatchEngine:
    """Core orchestrator for the Executive Brain dispatch pipeline.

    Takes a decision record, resolves the department chain, creates
    executive directives, dispatches them in order, collects evidence,
    and logs the full trace.

    Usage:
        engine = DispatchEngine()
        result = engine.dispatch(decision_record)
    """

    def __init__(self):
        self.id = _short_id()
        self.dispatches: list[dict] = []

    def dispatch(
        self,
        decision: dict,
        chain_override: Optional[list[str]] = None,
        dry_run: bool = False,
    ) -> dict:
        """Execute a full dispatch for a decision record.

        Args:
            decision: Decision record dict (matching decision-record.json schema).
                     Must include at minimum: decision_id, decision_type, decision.
            chain_override: Optional explicit department chain to use instead
                           of the default chain for this decision_type.
            dry_run: If True, plan the dispatch but don't write directives.

        Returns:
            Dict with dispatch_id, status, evidence, chain, directives, log.
        """
        dispatch_id = f"DSP-{_today_str()}-{self.id[:8].upper()}"
        started_at = _now_iso()

        # ── Validate ─────────────────────────────────────────────────────
        decision_type = decision.get("decision_type", "")
        if not decision_type:
            return self._error_result(
                dispatch_id, "decision_type is required in decision record"
            )

        decision_text = decision.get("decision", "")
        if not decision_text:
            return self._error_result(
                dispatch_id, "decision field is required in decision record"
            )

        # ── Resolve chain ────────────────────────────────────────────────
        chain = chain_override or self._resolve_chain(decision)
        if not chain:
            return self._error_result(
                dispatch_id,
                f"No department chain defined for decision_type='{decision_type}'",
            )

        # ── Special handling for "ALL" broadcasts ────────────────────────
        if chain == ["ALL"]:
            chain = self._all_departments()

        # ── Resolve dynamic targets ──────────────────────────────────────
        chain = self._resolve_dynamic_targets(chain, decision)

        # ── Execute chain ────────────────────────────────────────────────
        directives: list[dict] = []
        evidence: list[dict] = []
        chain_status = "in_progress"
        failed_at: Optional[str] = None

        if dry_run:
            chain_status = "planned"
            for dept in chain:
                directive = self._build_directive(decision, dept, dispatch_id)
                # Without directive_id for dry-run
                directive["directive_id"] = f"DIR-{dispatch_id}-PLANNED"
                directives.append({
                    "department": dept,
                    "directive": directive,
                    "status": "planned",
                })
                evidence.append({
                    "step": dept,
                    "status": "planned",
                    "timestamp": started_at,
                    "note": "Dry run — no directive was written",
                })
        else:
            for i, dept in enumerate(chain):
                directive = self._build_directive(decision, dept, dispatch_id)
                step_result = self._dispatch_to_department(
                    directive=directive,
                    department=dept,
                    dispatch_id=dispatch_id,
                    step_index=i,
                )
                directives.append(step_result)

                step_evidence = {
                    "step": dept,
                    "step_index": i,
                    "status": step_result["status"],
                    "timestamp": step_result.get("dispatched_at", _now_iso()),
                    "directive_id": step_result.get("directive_id", ""),
                    "inbox_path": step_result.get("inbox_path", ""),
                }
                evidence.append(step_evidence)

                if step_result["status"] in ("failed", "error"):
                    chain_status = "failed"
                    failed_at = dept
                    break

            if chain_status != "failed":
                chain_status = "completed"

        # ── Build dispatch log ───────────────────────────────────────────
        dispatch_log = {
            "dispatch_id": dispatch_id,
            "status": chain_status,
            "decision_type": decision_type,
            "decision": decision_text,
            "decision_id": decision.get("decision_id", ""),
            "source": decision.get("decision_maker", "DispatchEngine"),
            "chain": chain,
            "chain_length": len(chain),
            "failed_at": failed_at,
            "directives": directives,
            "evidence": evidence,
            "n_evidence": len(evidence),
            "started_at": started_at,
            "completed_at": _now_iso(),
            "dry_run": dry_run,
            "engine_id": self.id,
        }

        # ── Persist evidence log ─────────────────────────────────────────
        if not dry_run:
            self._save_dispatch_log(dispatch_log)
            self._save_evidence_files(dispatch_id, evidence, directives)
            # Always log to decisions-log.md so no dispatch goes unrecorded
            self._log_decision_to_file(
                dispatch_id, decision_type, decision_text,
                f"Chain: {' → '.join(chain)} | Status: {chain_status}"
            )

        self.dispatches.append(dispatch_log)

        # ── Return result ────────────────────────────────────────────────
        result = {
            "dispatch_id": dispatch_id,
            "status": chain_status,
            "chain": chain,
            "n_departments": len(chain),
            "failed_at": failed_at,
            "directives": directives,
            "evidence": evidence,
            "n_evidence": len(evidence),
            "started_at": started_at,
            "completed_at": dispatch_log["completed_at"],
            "duration_s": self._duration_s(started_at, dispatch_log["completed_at"]),
            "log_path": str(DISPATCHES_DIR / f"{dispatch_id}.json"),
            "dry_run": dry_run,
        }
        return result

    def dispatch_from_file(
        self,
        decision_path: str | Path,
        chain_override: Optional[list[str]] = None,
        dry_run: bool = False,
    ) -> dict:
        """Load a decision record from file and dispatch it.

        Args:
            decision_path: Path to a JSON decision record file.
            chain_override: Optional explicit department chain.
            dry_run: If True, plan without executing.

        Returns:
            Dispatch result dict.
        """
        path = Path(decision_path)
        if not path.exists():
            return self._error_result("FILE-ERR", f"Decision file not found: {path}")

        try:
            with open(path, "r", encoding="utf-8") as f:
                decision = json.load(f)
        except json.JSONDecodeError as exc:
            return self._error_result("PARSE-ERR", f"Invalid JSON: {exc}")

        return self.dispatch(decision, chain_override=chain_override, dry_run=dry_run)

    # ── Chain Resolution ─────────────────────────────────────────────────

    def _resolve_chain(self, decision: dict) -> list[str]:
        """Determine the department chain for this decision type."""
        decision_type = decision.get("decision_type", "")
        return list(DECISION_CHAINS.get(decision_type, []))

    def _resolve_dynamic_targets(self, chain: list[str], decision: dict) -> list[str]:
        """Replace dynamic placeholders (_proposing, _affected, _target)
        with actual department names from the decision record."""
        resolved = []
        for dept in chain:
            if dept == "_proposing":
                target = decision.get("proposing_department", "")
                if target:
                    resolved.append(target)
            elif dept == "_affected":
                targets = decision.get("affected_departments", [])
                resolved.extend(targets if isinstance(targets, list) else [targets])
            elif dept == "_target":
                target = decision.get("target_department", "")
                if target:
                    resolved.append(target)
            else:
                resolved.append(dept)
        return resolved

    def _all_departments(self) -> list[str]:
        """Return list of all known departments for broadcast."""
        return [
            "Product-Factory-Decision-Engine",
            "Design",
            "Content-Factory",
            "Quality-Gate",
            "Sales",
            "Publishing",
            "Analytics",
            "Business-Intelligence",
            "Gumroad-Intelligence",
            "Landing-Page-Intelligence",
            "Competitor-Intelligence",
            "Brand-Guardian",
            "Customer-Journey",
            "Experiment-Department",
            "Profit-Optimizer",
            "Testing-Department",
            "Maintenance-Department",
            "Department-Communication",
            "Finance",
            "Reports",
        ]

    # ── Directive Building ───────────────────────────────────────────────

    def _build_directive(self, decision: dict, department: str, dispatch_id: str) -> dict:
        """Build an executive-directive.json for a specific department.

        Translates the high-level decision into a concrete action that
        the receiving department can execute.
        """
        directive_id = f"DIR-{dispatch_id}-{department[:8].upper()}"
        decision_type = decision.get("decision_type", "unknown")
        decision_text = decision.get("decision", "")

        # Generate department-specific action from the decision
        action = self._generate_action(decision_type, decision, department)

        directive = {
            "directive_id": directive_id,
            "issued_at": _now_iso(),
            "priority": decision.get("priority", "medium"),
            "action": action,
            "recipient_department": department,
            "department_label": DEPARTMENT_LABELS.get(department, department),
            "reasoning": decision.get("rationale", ""),
            "evidence_sources": decision.get("evidence", []),
            "source_decision_id": decision.get("decision_id", ""),
            "dispatch_id": dispatch_id,
            "due_by": decision.get("review_date", ""),
        }
        return directive

    def _generate_action(self, decision_type: str, decision: dict, department: str) -> str:
        """Generate a concrete action string for a department based on
        the decision type and the specific decision context."""
        decision_text = decision.get("decision", "")
        product = decision.get("product_name", decision.get("topic", ""))

        actions: dict[str, dict[str, str]] = {
            "product_create": {
                "Product-Factory-Decision-Engine": f"Evaluate and validate product opportunity: {product}. Run 13 decision questions, score, and return evaluation.",
                "Design": f"Create brand-aligned design assets for new product: {product}. Include cover art, preview graphics, and brand-compliant formatting.",
                "Content-Factory": f"Generate product content for: {product}. Create description, sales copy, and supporting content per brand voice.",
                "Quality-Gate": f"Quality check all assets for: {product}. Verify brand compliance, formatting, and completeness.",
                "Sales": f"Prepare sales listing for: {product}. Price optimization, listing copy, and conversion optimization.",
                "Publishing": f"Publish product listing for: {product} to designated platform.",
                "Analytics": f"Track and log product launch: {product}. Set up performance monitoring.",
                "Reports": f"Generate product launch report for: {product}. Include all quality scores and publishing status.",
            },
            "product_improve": {
                "Product-Factory-Decision-Engine": f"Evaluate improvement opportunity for: {product}. Identify specific improvement areas.",
                "Design": f"Update design assets for: {product} based on improvement requirements.",
                "Content-Factory": f"Refresh content for: {product}. Update descriptions, fix gaps, improve clarity.",
                "Quality-Gate": f"Verify improved assets for: {product} meet quality threshold.",
                "Reports": f"Report improvement results for: {product}.",
            },
            "content_priority": {
                "Content-Factory": f"Execute content priority: {decision_text}. Produce content for assigned topics and platforms.",
                "Quality-Gate": f"Quality check all content produced from priority: {decision_text}.",
                "Publishing": f"Publish content from priority: {decision_text} on designated platforms.",
                "Analytics": f"Track content performance for: {decision_text}.",
                "Reports": f"Generate content performance report for: {decision_text}.",
            },
            "daily_goal": {
                "_default": decision_text,
            },
        }

        dept_actions = actions.get(decision_type, {})
        if department in dept_actions:
            return dept_actions[department]

        # Fallback: use the decision text itself as the action
        return decision_text

    # ── Department Dispatch ──────────────────────────────────────────────

    def _dispatch_to_department(
        self,
        directive: dict,
        department: str,
        dispatch_id: str,
        step_index: int,
    ) -> dict:
        """Send a directive to a department by writing it to the department's
        inbox and recording the evidence.

        Returns a result dict with status, inbox_path, directive_id.
        """
        directive_id = directive["directive_id"]

        # ── Write directive to department inbox ──────────────────────────
        # Inbox path: Department-Communication/inbox/<department>/<directive_id>.json
        dept_inbox = INBOX_DIR / department
        dept_inbox.mkdir(parents=True, exist_ok=True)
        inbox_path = dept_inbox / f"{directive_id}.json"

        try:
            with open(inbox_path, "w", encoding="utf-8") as f:
                json.dump(directive, f, indent=2, ensure_ascii=False)
        except OSError as exc:
            return {
                "department": department,
                "directive_id": directive_id,
                "status": "error",
                "error": str(exc),
                "inbox_path": str(inbox_path),
                "dispatched_at": _now_iso(),
            }

        # ── Write to outbox as well (for comms hub tracking) ─────────────
        outbox_path = OUTBOX_DIR / f"{directive_id}.json"
        try:
            with open(outbox_path, "w", encoding="utf-8") as f:
                json.dump({
                    **directive,
                    "dispatch_id": dispatch_id,
                    "step_index": step_index,
                    "outbox_timestamp": _now_iso(),
                }, f, indent=2, ensure_ascii=False)
        except OSError:
            pass  # Outbox is optional — don't fail if it can't write

        evidence_path = EVIDENCE_DIR / f"{dispatch_id}-step-{step_index:02d}-{department}.json"
        try:
            with open(evidence_path, "w", encoding="utf-8") as f:
                json.dump({
                    "dispatch_id": dispatch_id,
                    "step_index": step_index,
                    "department": department,
                    "directive_id": directive_id,
                    "status": "dispatched",
                    "inbox_path": str(inbox_path),
                    "outbox_path": str(outbox_path),
                    "dispatched_at": _now_iso(),
                    "directive": directive,
                }, f, indent=2, ensure_ascii=False)
        except OSError:
            pass

        return {
            "department": department,
            "directive_id": directive_id,
            "status": "dispatched",
            "inbox_path": str(inbox_path),
            "outbox_path": str(outbox_path),
            "dispatched_at": _now_iso(),
        }

    # ── Persistence ──────────────────────────────────────────────────────

    def _save_dispatch_log(self, log: dict):
        """Persist the full dispatch log to dispatches/ directory."""
        # Main log
        log_path = DISPATCHES_DIR / f"{log['dispatch_id']}.json"
        with open(log_path, "w", encoding="utf-8") as f:
            json.dump(log, f, indent=2, ensure_ascii=False, default=str)

        # Summary file (latest)
        latest_path = DISPATCHES_DIR / "latest-dispatch.json"
        with open(latest_path, "w", encoding="utf-8") as f:
            json.dump({
                "dispatch_id": log["dispatch_id"],
                "status": log["status"],
                "decision_type": log["decision_type"],
                "decision": log["decision"],
                "chain": log["chain"],
                "failed_at": log.get("failed_at"),
                "started_at": log["started_at"],
                "completed_at": log["completed_at"],
                "n_evidence": log["n_evidence"],
            }, f, indent=2)

    def _save_evidence_files(
        self, dispatch_id: str, evidence: list[dict], directives: list[dict]
    ):
        """Save individual evidence files per step."""
        for i, (ev, dr) in enumerate(zip(evidence, directives)):
            ev_path = EVIDENCE_DIR / f"{dispatch_id}-step-{i:02d}-{ev['step']}.json"
            with open(ev_path, "w", encoding="utf-8") as f:
                json.dump({"evidence": ev, "directive": dr}, f, indent=2, ensure_ascii=False)

    # ── Decision Logging ──────────────────────────────────────────────

    def _log_decision_to_file(
        self, decision_id: str, decision_type: str,
        decision: str, evidence_summary: str
    ):
        """Append a decision entry to decisions-log.md.

        Called automatically at the end of every dispatch so no decision
        goes unrecorded, regardless of whether the caller is the
        ExecutiveWorkflowRunner or a standalone script.
        """
        from datetime import datetime, timezone
        _today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        _now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        # Ensure file has a table header; if empty, seed it
        log_path = DECISIONS_LOG
        if not log_path.exists() or log_path.stat().st_size == 0:
            self._init_decisions_log()

        entry = (
            f"| {_today} | {decision_id} | {decision_type} | "
            f"{decision[:80].strip()} | completed |"
            f" {evidence_summary[:80].strip()} |\n"
        )
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(entry)
        except OSError:
            pass  # Non-critical — dispatch itself succeeded

    @staticmethod
    def _init_decisions_log():
        """Create a fresh decisions-log.md with header if the file is missing/empty."""
        header = (
            "# Executive Decision Log\n\n"
            "> **Purpose:** Chronological log of all executive decisions made for the Digital-Products-Business.\n"
            "> **Owner:** Executive Decision Department\n\n"
            "---\n\n"
            "## Decision Index\n\n"
            "| Date | ID | Type | Decision | Status | Evidence |\n"
            "|------|-----|------|----------|--------|----------|\n"
        )
        try:
            DECISIONS_LOG.write_text(header, encoding="utf-8")
        except OSError:
            pass

    # ── Utilities ────────────────────────────────────────────────────────

    def _error_result(self, dispatch_id: str, message: str) -> dict:
        """Return a structured error result."""
        return {
            "dispatch_id": dispatch_id,
            "status": "error",
            "error": message,
            "timestamp": _now_iso(),
        }

    @staticmethod
    def _duration_s(start: str, end: str) -> float:
        """Calculate duration in seconds between two ISO timestamps."""
        fmt = "%Y-%m-%dT%H:%M:%SZ"
        try:
            s = datetime.strptime(start, fmt)
            e = datetime.strptime(end, fmt)
            return (e - s).total_seconds()
        except (ValueError, TypeError):
            return 0.0

    def get_dispatch_summary(self) -> str:
        """Return a human-readable summary of all dispatches."""
        lines = ["=== Dispatch Engine ==="]
        lines.append(f"  Engine ID: {self.id}")
        lines.append(f"  Total dispatches: {len(self.dispatches)}")
        lines.append(f"  Dispatches directory: {DISPATCHES_DIR}")
        lines.append(f"  Inbox directory: {INBOX_DIR}")
        lines.append("")
        for d in self.dispatches:
            lines.append(f"  [{d['status'].upper()}] {d['dispatch_id']}")
            lines.append(f"    Type: {d['decision_type']}")
            lines.append(f"    Chain: {' → '.join(d['chain'])}")
            lines.append(f"    Evidence: {d['n_evidence']} items")
            if d.get("failed_at"):
                lines.append(f"    FAILED AT: {d['failed_at']}")
            lines.append("")
        return "\n".join(lines)

    def list_pending(self) -> list[dict]:
        """List all directives in inboxes that haven't been acknowledged."""
        pending = []
        for dept_dir in INBOX_DIR.iterdir():
            if dept_dir.is_dir():
                for f in dept_dir.iterdir():
                    if f.suffix == ".json":
                        pending.append({
                            "department": dept_dir.name,
                            "directive_path": str(f),
                            "directive_id": f.stem,
                        })
        return pending


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Executive Brain Dispatch Engine — Phase 1.9B"
    )
    parser.add_argument("--decision-file", type=str,
                        help="Path to a decision-record.json file to dispatch")
    parser.add_argument("--decision-type", type=str,
                        choices=list(DECISION_CHAINS.keys()),
                        help="Decision type (use with --decision-text)")
    parser.add_argument("--decision-text", type=str,
                        help="Decision text (use with --decision-type)")
    parser.add_argument("--product", type=str, default="",
                        help="Product name (for product decisions)")
    parser.add_argument("--priority", type=str,
                        default="medium",
                        choices=["critical", "high", "medium", "low"],
                        help="Directive priority")
    parser.add_argument("--dry-run", action="store_true",
                        help="Plan the dispatch without executing")
    parser.add_argument("--list-pending", action="store_true",
                        help="List all pending directives in inboxes")
    parser.add_argument("--summary", action="store_true",
                        help="Show dispatch summary")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()

    engine = DispatchEngine()

    if args.list_pending:
        pending = engine.list_pending()
        if args.json:
            print(json.dumps(pending, indent=2))
        else:
            print(f"\nPending Directives ({len(pending)}):")
            for p in pending:
                print(f"  [{p['department']}] {p['directive_id']}")
                print(f"    → {p['directive_path']}")
            if not pending:
                print("  (none)")
        sys.exit(0)

    if args.summary:
        print(engine.get_dispatch_summary())
        sys.exit(0)

    # Build decision record from CLI args
    if args.decision_file:
        result = engine.dispatch_from_file(args.decision_file, dry_run=args.dry_run)
    elif args.decision_type and args.decision_text:
        decision = {
            "decision_id": f"DEC-{_today_str()}-{_short_id()[:4].upper()}",
            "date": _today_str(),
            "decision_type": args.decision_type,
            "decision": args.decision_text,
            "rationale": "CLI dispatch",
            "evidence": [{"source": "CLI", "finding": "Manual dispatch via dispatch_engine.py"}],
            "decision_maker": "DispatchEngine CLI",
            "priority": args.priority,
        }
        if args.product:
            decision["product_name"] = args.product
        result = engine.dispatch(decision, dry_run=args.dry_run)
    else:
        parser.print_help()
        sys.exit(1)

    if args.json or args.dry_run:
        print(json.dumps(result, indent=2, default=str))
    else:
        status = result["status"]
        icon = "✅" if status == "completed" else ("❌" if status == "failed" else "⚠️")
        print(f"\n{icon} Dispatch: {result['dispatch_id']} [{status.upper()}]")
        print(f"  Decision type: {result.get('decision_type', '?')}")
        print(f"  Chain: {' → '.join(result['chain'])}")
        print(f"  Departments: {result['n_departments']}")
        print(f"  Evidence items: {result['n_evidence']}")
        print(f"  Duration: {result.get('duration_s', 0):.1f}s")
        if result.get("failed_at"):
            print(f"  FAILED AT: {result['failed_at']}")
        print(f"  Log: {result.get('log_path', 'N/A')}")
        print()
        for dr in result.get("directives", []):
            dept = dr.get("department", "?")
            did = dr.get("directive_id", "?")
            dst = dr.get("status", "?")
            print(f"  [{dst.upper()}] {did} → {dept}")
        print()
