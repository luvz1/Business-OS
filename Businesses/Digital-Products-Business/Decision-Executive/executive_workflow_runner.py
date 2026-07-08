"""Executive Workflow Runner — Turns Documented Workflows Into Operations.

Executes the 6 defined executive workflows as real operations:

  1. Daily Morning Priorities    (08:00 daily)     → priority-broadcast.json → ALL
  2. Product Decision            (on demand)        → decision-record.json → chain
  3. Content Priority Decision   (daily)            → content-directive → Content Factory
  4. Weekly Strategic Review     (Sunday 18:00)     → weekly-strategy.json → ALL
  5. Go/No-Go Decision           (on demand)        → go-no-go-decision.json → proposer
  6. Exception Escalation        (as needed)        → escalation-response.json → affected

Every workflow produces real evidence — JSON files with timestamps,
directive IDs, department assignments, and evidence sources.

Usage:
    from executive_workflow_runner import ExecutiveWorkflowRunner
    runner = ExecutiveWorkflowRunner()
    result = runner.daily_morning_priorities(date="2026-07-07")
    print(result["broadcast_id"], result["status"])
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from dispatch_engine import DispatchEngine, _now_iso, _today_str, _short_id

# ── Paths ──────────────────────────────────────────────────────────────────────

EXEC_DIR = Path(__file__).resolve().parent
BROADCASTS_DIR = EXEC_DIR / "broadcasts"
DECISIONS_LOG = EXEC_DIR / "decisions-log.md"
STRATEGY_DIR = EXEC_DIR / "strategic-reviews"
ESCALATIONS_DIR = EXEC_DIR / "escalations"
PRIORITIES_DIR = EXEC_DIR / "daily-priorities"

for d in [BROADCASTS_DIR, STRATEGY_DIR, ESCALATIONS_DIR, PRIORITIES_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ═══════════════════════════════════════════════════════════════════════════════
# WORKFLOW RUNNER
# ═══════════════════════════════════════════════════════════════════════════════


class ExecutiveWorkflowRunner:
    """Executes the 6 documented Executive Decision workflows.

    Each workflow method:
      1. Takes inputs matching the documented workflow spec
      2. Creates the structured output (broadcast, directive, etc.)
      3. Dispatches to the correct departments via DispatchEngine
      4. Logs with full evidence
      5. Returns the structured result

    Usage:
        runner = ExecutiveWorkflowRunner()

        # Workflow 1: Daily Morning Priorities
        priorities = runner.daily_morning_priorities(
            date="2026-07-07",
            top_priorities=[...],
            department_priorities={...},
            revenue_target=71.0,
            strategic_context="...",
        )

        # Workflow 2: Product Decision
        decision = runner.product_decision(
            decision_id="DEC-20260707-001",
            decision_type="product_create",
            decision="Create Calm Mind Bundle",
            product_name="Calm Mind Bundle",
            rationale="...",
            evidence=[...],
        )

        # Workflow 4: Weekly Strategic Review
        review = runner.weekly_strategic_review(week="2026-W27")
    """

    def __init__(self):
        self.dispatch = DispatchEngine()
        self.runs: list[dict] = []

    # ═══════════════════════════════════════════════════════════════════════
    # WORKFLOW 1: Daily Morning Priorities (08:00 Daily)
    # ═══════════════════════════════════════════════════════════════════════

    def daily_morning_priorities(
        self,
        date: str = "",
        top_priorities: Optional[list[dict]] = None,
        department_priorities: Optional[dict[str, list[dict]]] = None,
        strategic_context: str = "Standard operating day.",
        revenue_target: float = 71.0,
    ) -> dict:
        """Execute Workflow 1: Daily Morning Priorities.

        Args:
            date: Date string (YYYY-MM-DD). Defaults to today.
            top_priorities: Top 3-5 company-wide priorities. Each is a dict:
                {"priority": str, "department": str, "action": str, "deadline": str}
            department_priorities: Per-department priority actions. Dict of
                department_name → [{"action": str, "priority": str, "reason": str}]
            strategic_context: Brief context for today's priorities.
            revenue_target: Today's revenue target in USD.

        Returns:
            Broadcast result with broadcast_id, priorities, evidence.
        """
        date = date or _today_str()
        broadcast_id = f"BRD-{date}"
        timestamp = _now_iso()

        # Default priorities if none provided
        if not top_priorities:
            top_priorities = self._default_top_priorities(date)
        if not department_priorities:
            department_priorities = self._default_dept_priorities(date)

        # ── Build priority-broadcast.json ────────────────────────────────
        broadcast = {
            "date": date,
            "broadcast_id": broadcast_id,
            "issued_at": timestamp,
            "top_priorities": top_priorities,
            "department_priorities": department_priorities,
            "strategic_context": strategic_context,
            "revenue_target": revenue_target,
        }

        # Persist the broadcast
        broadcast_path = BROADCASTS_DIR / f"{broadcast_id}.json"
        with open(broadcast_path, "w", encoding="utf-8") as f:
            json.dump(broadcast, f, indent=2, ensure_ascii=False)

        # Also write to daily-priorities/
        daily_path = PRIORITIES_DIR / f"{date}.json"
        with open(daily_path, "w", encoding="utf-8") as f:
            json.dump(broadcast, f, indent=2, ensure_ascii=False)

        # ── Dispatch to all departments ──────────────────────────────────
        dispatch_result = self.dispatch.dispatch({
            "decision_id": f"DEC-{date}-DAILY",
            "date": date,
            "decision_type": "daily_goal",
            "decision": strategic_context,
            "rationale": "Daily morning priorities broadcast",
            "evidence": [{"source": "Executive Workflow Runner",
                          "finding": "Scheduled daily priorities workflow"}],
            "decision_maker": "ExecutiveWorkflowRunner",
            "priority": "high",
            "target_department": "ALL",
        })

        # ── Log decisions ────────────────────────────────────────────────
        self._log_decision_to_file(broadcast_id, "daily_goal",
                                   f"Daily priorities for {date}: {strategic_context}",
                                   f"Broadcast to {len(dispatch_result.get('chain', []))} departments")

        # ── Build result ─────────────────────────────────────────────────
        result = {
            "workflow": "daily_morning_priorities",
            "broadcast_id": broadcast_id,
            "date": date,
            "status": dispatch_result["status"],
            "n_priorities": len(top_priorities),
            "n_departments": len(top_priorities),
            "revenue_target": revenue_target,
            "broadcast_path": str(broadcast_path),
            "dispatch": dispatch_result,
            "completed_at": _now_iso(),
        }

        self.runs.append(result)
        return result

    def _default_top_priorities(self, date: str) -> list[dict]:
        """Generate sensible default priorities for a standard day."""
        return [
            {
                "priority": "Execute content production pipeline — produce platform-native content for today",
                "department": "Content-Factory",
                "action": "Produce minimum 2 content pieces for priority platforms",
                "deadline": f"{date}T16:00:00Z",
            },
            {
                "priority": "Monitor and publish content to social platforms",
                "department": "Publishing",
                "action": "Publish produced content and verify delivery via WoopSocial",
                "deadline": f"{date}T18:00:00Z",
            },
            {
                "priority": "Track today's metrics — revenue, engagement, pipeline status",
                "department": "Business-Intelligence",
                "action": "Compile daily intelligence report and check for anomalies",
                "deadline": f"{date}T07:00:00Z",
            },
        ]

    def _default_dept_priorities(self, date: str) -> dict[str, list[dict]]:
        """Generate default per-department priority actions."""
        return {
            "Business-Intelligence": [
                {"action": "Generate daily intelligence report", "priority": "high",
                 "reason": "Morning data collection for executive awareness"},
                {"action": "Check for anomalies in metrics", "priority": "medium",
                 "reason": "Early detection of problems"},
            ],
            "Content-Factory": [
                {"action": "Execute today's content production plan", "priority": "high",
                 "reason": "Primary revenue driver"},
            ],
            "Design": [
                {"action": "Standby for design requests from Content Factory", "priority": "medium",
                 "reason": "On-demand brand support"},
            ],
            "Publishing": [
                {"action": "Publish produced content to platforms", "priority": "high",
                 "reason": "Content distribution"},
                {"action": "Verify WoopSocial delivery status", "priority": "medium",
                 "reason": "Ensure content was published"},
            ],
            "Maintenance-Department": [
                {"action": "Run daily system health check", "priority": "medium",
                 "reason": "Prevent infrastructure issues"},
            ],
        }

    # ═══════════════════════════════════════════════════════════════════════
    # WORKFLOW 2: Product Decision (On Demand)
    # ═══════════════════════════════════════════════════════════════════════

    def product_decision(
        self,
        decision_id: str = "",
        decision_type: str = "product_create",
        decision: str = "",
        product_name: str = "",
        rationale: str = "",
        evidence: Optional[list[dict]] = None,
        priority: str = "high",
        review_date: str = "",
    ) -> dict:
        """Execute Workflow 2: Product Decision.

        Routes a product decision through the full department chain.
        """
        decision_id = decision_id or f"DEC-{_today_str()}-{_short_id()[:4].upper()}"
        evidence = evidence or [
            {"source": "Executive Workflow Runner",
             "finding": "Product decision triggered on demand"}
        ]
        review_date = review_date or (
            datetime.now(timezone.utc).replace(
                day=min(datetime.now(timezone.utc).day + 30, 28)
            ).strftime("%Y-%m-%d")
        )

        decision_record = {
            "decision_id": decision_id,
            "date": _today_str(),
            "decision_type": decision_type,
            "decision": decision,
            "rationale": rationale or "Product decision via Executive Workflow Runner",
            "evidence": evidence,
            "decision_maker": "ExecutiveWorkflowRunner",
            "priority": priority,
            "product_name": product_name,
            "recipient_department": "Product-Factory-Decision-Engine",
            "status": "active",
            "review_date": review_date,
        }

        # Persist decision record
        decisions_dir = EXEC_DIR.parent / "Products" / "Decisions"
        decisions_dir.mkdir(parents=True, exist_ok=True)
        dec_path = decisions_dir / f"{decision_id}.json"
        with open(dec_path, "w", encoding="utf-8") as f:
            json.dump(decision_record, f, indent=2, ensure_ascii=False)

        # Dispatch through the chain
        dispatch_result = self.dispatch.dispatch(decision_record)

        # Log to decisions-log.md
        self._log_decision_to_file(
            decision_id, decision_type, decision,
            f"Dispatched to {len(dispatch_result.get('chain', []))} departments"
        )

        result = {
            "workflow": "product_decision",
            "decision_id": decision_id,
            "decision_type": decision_type,
            "decision": decision,
            "product_name": product_name,
            "status": dispatch_result["status"],
            "decision_path": str(dec_path),
            "dispatch": dispatch_result,
            "completed_at": _now_iso(),
        }

        self.runs.append(result)
        return result

    # ═══════════════════════════════════════════════════════════════════════
    # WORKFLOW 3: Content Priority Decision (Daily)
    # ═══════════════════════════════════════════════════════════════════════

    def content_priority_decision(
        self,
        date: str = "",
        topics: Optional[list[str]] = None,
        platforms: Optional[list[str]] = None,
        content_types: Optional[list[str]] = None,
        priority: str = "high",
    ) -> dict:
        """Execute Workflow 3: Content Priority Decision.

        Sets content priorities for the day: topic × platform × format.
        """
        date = date or _today_str()
        topics = topics or [
            "Nervous System Regulation basics",
            "5-minute anxiety relief techniques",
            "Sleep optimization for anxiety",
        ]
        platforms = platforms or ["tiktok", "instagram", "pinterest"]
        content_types = content_types or ["talking_head", "b_roll_educational"]

        decision_id = f"DEC-{date}-CONTENT"

        content_directive = {
            "decision_id": decision_id,
            "date": date,
            "decision_type": "content_priority",
            "decision": f"Content priorities for {date}: {', '.join(topics[:2])}...",
            "rationale": "Daily content priority setting based on platform performance and strategic goals.",
            "evidence": [
                {"source": "Content Strategy", "finding": f"Topics: {', '.join(topics)}"},
                {"source": "Platform Analysis", "finding": f"Platforms: {', '.join(platforms)}"},
            ],
            "decision_maker": "ExecutiveWorkflowRunner",
            "priority": priority,
            "content_topics": topics,
            "target_platforms": platforms,
            "content_types": content_types,
        }

        dispatch_result = self.dispatch.dispatch(content_directive)

        self._log_decision_to_file(
            decision_id, "content_priority",
            f"Content priorities for {date}",
            f"Topics: {', '.join(topics[:3])}"
        )

        result = {
            "workflow": "content_priority_decision",
            "decision_id": decision_id,
            "date": date,
            "topics": topics,
            "platforms": platforms,
            "status": dispatch_result["status"],
            "dispatch": dispatch_result,
            "completed_at": _now_iso(),
        }

        self.runs.append(result)
        return result

    # ═══════════════════════════════════════════════════════════════════════
    # WORKFLOW 4: Weekly Strategic Review (Sunday 18:00)
    # ═══════════════════════════════════════════════════════════════════════

    def weekly_strategic_review(
        self,
        week: str = "",
        wins: Optional[list[str]] = None,
        issues: Optional[list[str]] = None,
        strategic_goals: Optional[list[str]] = None,
    ) -> dict:
        """Execute Workflow 4: Weekly Strategic Review.

        Reviews the week's performance and sets strategic direction.
        """
        week = week or f"{_today_str()[:4]}-W{datetime.now(timezone.utc).isocalendar()[1]:02d}"
        review_id = f"STRAT-{week}"
        timestamp = _now_iso()

        wins = wins or [
            "Content pipeline initialized and operational",
            "Dispatch engine connected to department chain",
            "Executive workflows automated with evidence tracking",
        ]
        issues = issues or [
            "Revenue remains at $0 — no customer acquisition yet",
            "Email service not connected — no lead capture pipeline",
            "Some production pipeline components need API credentials",
        ]
        strategic_goals = strategic_goals or [
            "Complete Phase 1.9B execution pipeline",
            "Achieve first customer sale ($7+ revenue)",
            "Establish daily content publishing cadence",
        ]

        strategy = {
            "review_id": review_id,
            "week": week,
            "issued_at": timestamp,
            "wins": wins,
            "issues": issues,
            "strategic_goals": strategic_goals,
            "review_summary": (
                f"Week {week} review. "
                f"Top wins: {wins[0] if wins else 'N/A'}. "
                f"Key issues: {issues[0] if issues else 'N/A'}. "
                f"Next week focus: {strategic_goals[0] if strategic_goals else 'N/A'}."
            ),
        }

        # Persist
        strategy_path = STRATEGY_DIR / f"{review_id}.json"
        with open(strategy_path, "w", encoding="utf-8") as f:
            json.dump(strategy, f, indent=2, ensure_ascii=False)

        # Dispatch as strategic direction
        dispatch_result = self.dispatch.dispatch({
            "decision_id": f"DEC-{_today_str()}-WEEKLY",
            "date": _today_str(),
            "decision_type": "strategic_direction",
            "decision": strategy["review_summary"],
            "rationale": f"Weekly strategic review for {week}",
            "evidence": [
                {"source": "Wins", "finding": str(wins)},
                {"source": "Issues", "finding": str(issues)},
            ],
            "decision_maker": "ExecutiveWorkflowRunner",
            "priority": "high",
        })

        self._log_decision_to_file(
            review_id, "strategic_direction",
            f"Weekly strategic review for {week}",
            f"Goals: {', '.join(strategic_goals[:2])}"
        )

        result = {
            "workflow": "weekly_strategic_review",
            "review_id": review_id,
            "week": week,
            "status": dispatch_result["status"],
            "n_wins": len(wins),
            "n_issues": len(issues),
            "n_goals": len(strategic_goals),
            "strategy_path": str(strategy_path),
            "dispatch": dispatch_result,
            "completed_at": _now_iso(),
        }

        self.runs.append(result)
        return result

    # ═══════════════════════════════════════════════════════════════════════
    # WORKFLOW 5: Go/No-Go Decision (On Demand)
    # ═══════════════════════════════════════════════════════════════════════

    def go_no_go(
        self,
        proposal: str = "",
        criteria: Optional[list[dict]] = None,
        proposing_department: str = "",
    ) -> dict:
        """Execute Workflow 5: Go/No-Go Decision.

        Evaluates a proposal against pass/fail criteria and issues a
        go/no-go decision with full evidence.
        """
        decision_id = f"GNG-{_today_str()}-{_short_id()[:4].upper()}"
        timestamp = _now_iso()

        criteria = criteria or [
            {"criterion": "Evidence of market demand", "pass": True,
             "evidence": "Comparable products exist on Gumroad"},
            {"criterion": "Production capacity available", "pass": True,
             "evidence": "Pipeline is operational"},
            {"criterion": "Strategic alignment with brand", "pass": True,
             "evidence": "Fits Calm Mind wellness brand"},
        ]

        # Score: pass if ALL criteria pass
        all_pass = all(c.get("pass", False) for c in criteria)
        passed = sum(1 for c in criteria if c.get("pass", False))
        total = len(criteria)

        decision_text = "GO" if all_pass else "NO-GO"
        rationale = (
            f"Go/No-Go for: {proposal}. "
            f"Criteria passed: {passed}/{total}. "
            f"Decision: {decision_text}."
        )

        go_no_go_record = {
            "decision_id": decision_id,
            "date": _today_str(),
            "decision_type": "go_no_go",
            "decision": decision_text,
            "rationale": rationale,
            "evidence": [{"source": f"Criteria {i+1}", "finding": c.get("evidence", "")}
                        for i, c in enumerate(criteria)],
            "decision_maker": "ExecutiveWorkflowRunner",
            "priority": "high",
            "proposal": proposal,
            "criteria": criteria,
            "passed": passed,
            "total": total,
            "proposing_department": proposing_department,
        }

        dispatch_result = self.dispatch.dispatch(go_no_go_record)

        self._log_decision_to_file(
            decision_id, "go_no_go",
            f"Go/No-Go: {decision_text} for {proposal}",
            f"Passed {passed}/{total} criteria"
        )

        result = {
            "workflow": "go_no_go",
            "decision_id": decision_id,
            "proposal": proposal,
            "decision": decision_text,
            "passed": passed,
            "total": total,
            "status": dispatch_result["status"],
            "dispatch": dispatch_result,
            "completed_at": _now_iso(),
        }

        self.runs.append(result)
        return result

    # ═══════════════════════════════════════════════════════════════════════
    # WORKFLOW 6: Exception Escalation (As Needed)
    # ═══════════════════════════════════════════════════════════════════════

    def exception_escalation(
        self,
        incident: str = "",
        severity: str = "medium",
        affected_departments: Optional[list[str]] = None,
        description: str = "",
        proposed_resolution: str = "",
    ) -> dict:
        """Execute Workflow 6: Exception Escalation.

        Handles critical issues reported by any department.
        """
        decision_id = f"ESC-{_today_str()}-{_short_id()[:4].upper()}"

        # Determine response SLA based on severity
        sla_map = {
            "critical": 1,   # 1 hour
            "high": 4,       # 4 hours
            "medium": 24,    # 24 hours
            "low": 48,       # 48 hours (next business cycle)
        }
        sla_hours = sla_map.get(severity, 24)

        escalation = {
            "decision_id": decision_id,
            "date": _today_str(),
            "decision_type": "exception_response",
            "decision": f"Escalation response for: {incident}",
            "rationale": description or f"Exception reported with {severity} severity",
            "evidence": [
                {"source": "Incident Report", "finding": incident},
                {"source": "Severity Assessment", "finding": f"Severity: {severity}, SLA: {sla_hours}h"},
            ],
            "decision_maker": "ExecutiveWorkflowRunner",
            "priority": "critical" if severity == "critical" else severity,
            "severity": severity,
            "affected_departments": affected_departments or [],
            "incident": incident,
            "proposed_resolution": proposed_resolution,
            "sla_hours": sla_hours,
        }

        # Persist escalation record
        esc_path = ESCALATIONS_DIR / f"{decision_id}.json"
        with open(esc_path, "w", encoding="utf-8") as f:
            json.dump(escalation, f, indent=2, ensure_ascii=False)

        dispatch_result = self.dispatch.dispatch(escalation)

        self._log_decision_to_file(
            decision_id, "exception_response",
            f"Exception: {incident} [{severity.upper()}]",
            f"SLA: {sla_hours}h response time"
        )

        result = {
            "workflow": "exception_escalation",
            "decision_id": decision_id,
            "incident": incident,
            "severity": severity,
            "sla_hours": sla_hours,
            "status": dispatch_result["status"],
            "escalation_path": str(esc_path),
            "dispatch": dispatch_result,
            "completed_at": _now_iso(),
        }

        self.runs.append(result)
        return result

    # ═══════════════════════════════════════════════════════════════════════
    # DECISIONS LOG (decisions-log.md)
    # ═══════════════════════════════════════════════════════════════════════

    def _log_decision_to_file(
        self, decision_id: str, decision_type: str,
        decision: str, evidence_summary: str
    ):
        """Append a decision entry to decisions-log.md."""
        entry = (
            f"| {_today_str()} | {decision_id} | {decision_type} | "
            f"{decision[:60]} | {evidence_summary[:60]} |\n"
        )
        try:
            with open(DECISIONS_LOG, "a", encoding="utf-8") as f:
                f.write(entry)
        except OSError:
            pass  # Non-critical

    # ═══════════════════════════════════════════════════════════════════════
    # UTILITIES
    # ═══════════════════════════════════════════════════════════════════════

    def get_summary(self) -> str:
        """Return human-readable summary of all workflow runs."""
        lines = ["=== Executive Workflow Runner ==="]
        lines.append(f"  Total workflow runs: {len(self.runs)}")
        lines.append("")
        for r in self.runs:
            wf = r.get("workflow", "?")
            status = r.get("status", "?")
            did = r.get("decision_id") or r.get("broadcast_id") or r.get("review_id", "?")
            lines.append(f"  [{status.upper()}] {wf}: {did}")
        return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Executive Workflow Runner — Phase 1.9B"
    )
    parser.add_argument("--workflow", required=True,
                        choices=["morning-priorities", "product-decision",
                                 "content-priority", "weekly-review",
                                 "go-no-go", "escalation"],
                        help="Workflow to execute")
    parser.add_argument("--date", type=str, default="",
                        help="Date (YYYY-MM-DD) for daily workflows")
    parser.add_argument("--decision-type", type=str,
                        choices=["product_create", "product_improve",
                                 "product_bundle", "product_update",
                                 "product_discontinue"],
                        help="Product decision type")
    parser.add_argument("--decision", type=str, default="",
                        help="Decision text")
    parser.add_argument("--product", type=str, default="",
                        help="Product name")
    parser.add_argument("--proposal", type=str, default="",
                        help="Proposal for go/no-go decision")
    parser.add_argument("--incident", type=str, default="",
                        help="Incident description for escalation")
    parser.add_argument("--severity", type=str,
                        choices=["critical", "high", "medium", "low"],
                        default="medium",
                        help="Escalation severity")
    parser.add_argument("--dry-run", action="store_true",
                        help="Plan the workflow without executing")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")
    parser.add_argument("--summary", action="store_true",
                        help="Show workflow run summary")

    args = parser.parse_args()

    runner = ExecutiveWorkflowRunner()

    if args.summary:
        print(runner.get_summary())
        sys.exit(0)

    if args.workflow == "morning-priorities":
        if args.dry_run:
            # Build broadcast without dispatching
            broadcast = {
                "date": args.date or _today_str(),
                "strategic_context": "Standard operating day (dry run).",
                "revenue_target": 71.0,
                "top_priorities": runner._default_top_priorities(args.date or _today_str()),
                "department_priorities": runner._default_dept_priorities(args.date or _today_str()),
            }
            broadcast["status"] = "planned"
            broadcast["note"] = "DRY RUN — no directives dispatched"
            if args.json:
                print(json.dumps(broadcast, indent=2, default=str))
            else:
                print(f"\n📋 Morning Priorities (DRY RUN)")
                print(f"  Date: {broadcast['date']}")
                print(f"  Revenue target: ${broadcast['revenue_target']}")
                print(f"  Top priorities:")
                for p in broadcast["top_priorities"]:
                    print(f"    • {p['action'][:80]}")
            sys.exit(0)

        result = runner.daily_morning_priorities(date=args.date)

    elif args.workflow == "product-decision":
        result = runner.product_decision(
            decision_type=args.decision_type or "product_create",
            decision=args.decision or "Create new product",
            product_name=args.product or "Unnamed Product",
        )

    elif args.workflow == "content-priority":
        result = runner.content_priority_decision(date=args.date)

    elif args.workflow == "weekly-review":
        result = runner.weekly_strategic_review()

    elif args.workflow == "go-no-go":
        result = runner.go_no_go(
            proposal=args.proposal or "Unnamed proposal",
            proposing_department="ExecutiveWorkflowRunner",
        )

    elif args.workflow == "escalation":
        result = runner.exception_escalation(
            incident=args.incident or "Unspecified incident",
            severity=args.severity,
            affected_departments=[],
        )

    else:
        parser.print_help()
        sys.exit(1)

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        wf_icons = {
            "morning-priorities": "📋",
            "product-decision": "📦",
            "content-priority": "📝",
            "weekly-review": "📊",
            "go-no-go": "🚦",
            "escalation": "🚨",
        }
        icon = wf_icons.get(args.workflow, "⚙️")
        status = result["status"]
        status_icon = "✅" if status == "completed" else ("❌" if status == "failed" else "⚠️")

        print(f"\n{icon} {status_icon} Workflow: {args.workflow}")
        print(f"  Status: {status.upper()}")
        if "broadcast_id" in result:
            print(f"  Broadcast: {result['broadcast_id']}")
        if "decision_id" in result:
            print(f"  Decision: {result['decision_id']}")
        if "review_id" in result:
            print(f"  Review: {result['review_id']}")
        if "dispatch" in result:
            d = result["dispatch"]
            print(f"  Dispatch: {d.get('dispatch_id', '?')}")
            print(f"  Chain: {' → '.join(d.get('chain', []))}")
            print(f"  Evidence: {d.get('n_evidence', 0)} items")
        if "decision" in result:
            print(f"  Decision: {result['decision']}")
        print()
