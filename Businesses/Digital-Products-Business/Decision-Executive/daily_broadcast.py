"""Daily Priority Broadcast — automated morning priorities workflow.

This script is designed to be run:
  1. As a GitHub Action cron (daily at 7:00 AM UTC / 8:00 AM local)
  2. Manually: python daily_broadcast.py

Generates today's morning priorities, dispatches them to all departments
via the dispatch engine, and logs the decisions.

Usage:
    python daily_broadcast.py                          # Generate + dispatch broadcasts
    python daily_broadcast.py --dry-run                 # Preview without dispatching
    python daily_broadcast.py --date 2026-07-17         # Generate for a specific date
    python daily_broadcast.py --check-last              # Check when last broadcast ran
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent
EXEC_DIR = Path(__file__).resolve().parent

# Ensure we can import from sibling modules
sys.path.insert(0, str(EXEC_DIR))
sys.path.insert(0, str(BUSINESS_DIR))

BROADCASTS_DIR = EXEC_DIR / "broadcasts"
PRIORITIES_DIR = EXEC_DIR / "daily-priorities"
DECISIONS_LOG = EXEC_DIR / "decisions-log.md"

for d in [BROADCASTS_DIR, PRIORITIES_DIR]:
    d.mkdir(parents=True, exist_ok=True)


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


# ═══════════════════════════════════════════════════════════════════════════════
# BROADCAST GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════


class DailyBroadcast:
    """Generate and dispatch daily morning priority broadcasts.

    This is a lightweight wrapper around the Executive Workflow Runner's
    daily_morning_priorities method, designed for cron/CI execution.
    """

    def __init__(self):
        self.today = _today_str()
        self.timestamp = _now_iso()

    # ═══════════════════════════════════════════════════════════════════════
    # PRIORITY GENERATION
    # ═══════════════════════════════════════════════════════════════════════

    def get_top_priorities(self) -> list[dict]:
        """Generate today's top company-wide priorities.

        These are context-aware defaults that can be customised
        seasonally or when specific strategic initiatives are active.
        """
        return [
            {
                "priority": "Execute content production pipeline — produce platform-native content for today",
                "department": "Content-Factory",
                "action": "Produce minimum 2 content pieces for priority platforms (TikTok, Pinterest, Instagram)",
                "deadline": f"{self.today}T16:00:00Z",
            },
            {
                "priority": "Publish and distribute content across social platforms",
                "department": "Publishing",
                "action": "Schedule and publish produced content; verify delivery via dashboard",
                "deadline": f"{self.today}T18:00:00Z",
            },
            {
                "priority": "Monitor today's business metrics and alert on anomalies",
                "department": "Business-Intelligence",
                "action": "Check revenue, engagement, pipeline status; flag anything unusual",
                "deadline": f"{self.today}T09:00:00Z",
            },
            {
                "priority": "Process quality gate for any products completing production today",
                "department": "Quality-Gate",
                "action": "Review and approve/disapprove any products reaching quality gate",
                "deadline": f"{self.today}T20:00:00Z",
            },
            {
                "priority": "Update department inboxes — acknowledge and respond to pending directives",
                "department": "Department-Communication",
                "action": "Ensure all department inboxes are current and no directives are stale",
                "deadline": f"{self.today}T12:00:00Z",
            },
        ]

    def get_department_priorities(self) -> dict[str, list[dict]]:
        """Generate per-department priorities for today."""
        return {
            "Content-Factory": [
                {"action": "Produce 2+ native content pieces for priority platforms",
                 "priority": "high",
                 "reason": "Content pipeline feeds all publishing activity"},
                {"action": "Verify content quality and platform suitability",
                 "priority": "medium",
                 "reason": "Avoid platform-specific rejection"},
            ],
            "Publishing": [
                {"action": "Publish produced content to social platforms",
                 "priority": "high",
                 "reason": "Content delivery is the primary value-creation mechanism"},
                {"action": "Verify delivery status and log results",
                 "priority": "medium",
                 "reason": "Track publishing reliability"},
            ],
            "Design": [
                {"action": "Fulfill any pending design requests from active dispatches",
                 "priority": "medium",
                 "reason": "Design assets are needed for product launches"},
            ],
            "Analytics": [
                {"action": "Compile daily performance snapshot",
                 "priority": "medium",
                 "reason": "Executive visibility into business health"},
            ],
            "Business-Intelligence": [
                {"action": "Generate daily intelligence report",
                 "priority": "high",
                 "reason": "Morning data collection for executive awareness"},
                {"action": "Check for anomalies in metrics",
                 "priority": "medium",
                 "reason": "Early detection of problems"},
            ],
            "Product": [
                {"action": "Review product pipeline status for items nearing launch",
                 "priority": "medium",
                 "reason": "Ensure launch readiness"},
            ],
            "Sales": [
                {"action": "Monitor sales channels for any orders or issues",
                 "priority": "low",
                 "reason": "Pre-revenue phase — maintain readiness"},
            ],
            "Quality-Gate": [
                {"action": "Process any items awaiting quality review",
                 "priority": "high",
                 "reason": "Quality gate is a mandatory stage in every product dispatch"},
            ],
        }

    # ═══════════════════════════════════════════════════════════════════════
    # BROADCAST EXECUTION
    # ═══════════════════════════════════════════════════════════════════════

    def run(self, date: str = "", dry_run: bool = False) -> dict:
        """Generate and dispatch the daily morning priority broadcast.

        Args:
            date: Optional date override (YYYY-MM-DD).
            dry_run: If True, preview broadcast without dispatching.

        Returns:
            Dict with broadcast results.
        """
        date = date or self.today
        broadcast_id = f"BRD-{date}"
        top_priorities = self.get_top_priorities()
        department_priorities = self.get_department_priorities()
        strategic_context = (
            f"Standard operating day for Digital-Products-Business. "
            f"Focus on consistent content production and publishing. "
            f"All products are in draft — continue pipeline execution."
        )
        revenue_target = 71.0

        # ── Build broadcast ────────────────────────────────────────────────
        broadcast = {
            "broadcast_id": broadcast_id,
            "date": date,
            "issued_at": self.timestamp,
            "strategic_context": strategic_context,
            "revenue_target": revenue_target,
            "top_priorities": top_priorities,
            "department_priorities": department_priorities,
        }

        # Save broadcast
        broadcast_path = BROADCASTS_DIR / f"{broadcast_id}.json"
        with open(broadcast_path, "w", encoding="utf-8") as f:
            json.dump(broadcast, f, indent=2, ensure_ascii=False)

        # Also write to daily-priorities/
        daily_path = PRIORITIES_DIR / f"{date}.json"
        with open(daily_path, "w", encoding="utf-8") as f:
            json.dump(broadcast, f, indent=2, ensure_ascii=False)

        if dry_run:
            return {
                "status": "dry_run",
                "broadcast_id": broadcast_id,
                "date": date,
                "broadcast": broadcast,
                "message": "Dry run — broadcast built but NOT dispatched",
            }

        # ── Dispatch via dispatch engine ───────────────────────────────────
        try:
            from dispatch_engine import DispatchEngine

            engine = DispatchEngine()
            dispatch_result = engine.dispatch({
                "decision_id": f"DEC-{date}-DAILY",
                "date": date,
                "decision_type": "daily_goal",
                "decision": strategic_context,
                "rationale": "Scheduled daily morning priorities broadcast",
                "evidence": [{"source": "DailyBroadcast automation",
                              "finding": "Scheduled daily priorities workflow"}],
                "decision_maker": "DailyBroadcast (automated)",
                "priority": "high",
                "target_department": "ALL",
            })

            dispatch_status = dispatch_result.get("status", "completed")
        except Exception as exc:
            dispatch_status = f"dispatch_error: {exc}"

        # ── Log to decisions-log.md ─────────────────────────────────────────
        priority_items = "; ".join(
            f"{p['priority'][:60]}" for p in top_priorities[:3]
        )
        log_entry = (
            f"| {date} | {broadcast_id} | daily_goal | "
            f"Daily priorities for {date}: {priority_items} | "
            f"{dispatch_status} | "
            f"Broadcast to {len(top_priorities)} priorities, {len(department_priorities)} departments |\n"
        )
        if DECISIONS_LOG.exists():
            with open(DECISIONS_LOG, "a", encoding="utf-8") as f:
                f.write(log_entry)

        # ── Check last broadcast timing ────────────────────────────────────
        last_broadcast = self._find_last_broadcast()

        return {
            "status": "completed",
            "broadcast_id": broadcast_id,
            "date": date,
            "strategic_context": strategic_context,
            "n_priorities": len(top_priorities),
            "n_departments": len(department_priorities),
            "dispatch_status": dispatch_status,
            "broadcast_path": str(broadcast_path),
            "last_broadcast": last_broadcast,
            "completed_at": _now_iso(),
        }

    def _find_last_broadcast(self) -> dict:
        """Find the most recent broadcast."""
        broadcasts = sorted(BROADCASTS_DIR.glob("BRD-*.json"), reverse=True)
        if not broadcasts:
            return {"exists": False, "message": "No prior broadcasts found"}

        latest = broadcasts[0]
        try:
            data = json.loads(latest.read_text(encoding="utf-8"))
            return {
                "exists": True,
                "date": data.get("date", ""),
                "issued_at": data.get("issued_at", ""),
                "file": latest.name,
            }
        except (json.JSONDecodeError, OSError):
            return {"exists": True, "error": "Cannot parse", "file": latest.name}


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Daily Priority Broadcast — automated morning priorities"
    )
    parser.add_argument("--date", type=str, default="",
                        help="Date override (YYYY-MM-DD)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview broadcast without dispatching")
    parser.add_argument("--check-last", action="store_true",
                        help="Show last broadcast info without generating new one")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()
    broadcast = DailyBroadcast()

    if args.check_last:
        last = broadcast._find_last_broadcast()
        if args.json:
            print(json.dumps(last, indent=2))
        else:
            if last.get("exists"):
                print(f"\n  Last broadcast: {last.get('date', '?')} at {last.get('issued_at', '?')}")
                print(f"  File: {last.get('file', '?')}")
            else:
                print(f"\n  {last.get('message', 'No broadcasts found')}")
        return 0

    result = broadcast.run(date=args.date, dry_run=args.dry_run)

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        mode = "DRY RUN" if args.dry_run else "LIVE"
        print(f"\n  {'='*60}")
        print(f"  DAILY PRIORITY BROADCAST [{mode}]")
        print(f"  {'='*60}")
        print(f"  Date:          {result['date']}")
        print(f"  Broadcast ID:  {result['broadcast_id']}")
        print(f"  Status:        {result['status']}")
        print(f"  Priorities:    {result.get('n_priorities', len(broadcast.get_top_priorities()))}")
        print(f"  Departments:   {result.get('n_departments', len(broadcast.get_department_priorities()))}")
        print(f"  {'='*60}")
        print()
        for p in broadcast.get_top_priorities():
            print(f"  🔴 {p['priority'][:80]}")
            print(f"     → {p['department']} | deadline: {p.get('deadline', '?')}")
            print()
        print(f"  Context: {result.get('strategic_context', '')}")

        last = result.get("last_broadcast", {"exists": False})
        if last.get("exists"):
            print(f"  Last broadcast was {last.get('date', '?')} "
                  f"({last.get('file', '?')})")

    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
