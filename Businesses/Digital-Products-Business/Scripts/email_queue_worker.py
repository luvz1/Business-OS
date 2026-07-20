"""Email Queue Worker — processes captured leads and sends due emails.

Designed to run every 15 minutes via Windows Task Scheduler (or GitHub Actions cron).

Pipeline (one cycle):
  1. Load sequences from Email-Sales-Pipeline state
  2. Start nurture sequences for any lead with status="active" and no sequence_id
  3. Process due email steps from all active sequences
  4. Export analytics snapshot to Analytics/revenue/
  5. Log results

Usage:
    python email_queue_worker.py --run          # Full cycle
    python email_queue_worker.py --check-only   # Show what would be done
    python email_queue_worker.py --import-leads  # Import new leads from Netlify Blob (future)
"""

from __future__ import annotations

import json
import logging
import os
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# Ensure Scripts/ is on path for our own imports
_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from email_lib import LeadManager, send_nurture_sequence, process_due_emails

logger = logging.getLogger("queue_worker")

# ── Paths ──────────────────────────────────────────────────────────────────────
PROJECT_DIR = _SCRIPTS_DIR.parent
ANALYTICS_DIR = PROJECT_DIR / "Analytics" / "revenue"
LEADS_JSONL = PROJECT_DIR / "Sales" / "Leads" / "leads.jsonl"

# ── Core Cycle ─────────────────────────────────────────────────────────────────


def run_cycle() -> dict:
    """Run one full queue worker cycle.

    Returns:
        Dict with cycle stats: {new_sequences, due_sent, due_failed, total_cycles}
    """
    stats: dict[str, Any] = {
        "started_at": datetime.now(timezone.utc).isoformat(),
        "new_sequences": 0,
        "due_sent": 0,
        "due_failed": 0,
        "errors": [],
    }

    # 1. Load leads and start nurture sequences for unassigned active leads
    manager = LeadManager()
    active_leads = manager.list_leads(status="active")

    for lead in active_leads:
        email = lead.get("email", "")
        name = lead.get("name", "")
        if not email:
            continue

        # Only start a sequence if this lead doesn't already have one
        if lead.get("sequence_id"):
            continue

        try:
            seq_id = send_nurture_sequence(email, name=name)
            if seq_id:
                stats["new_sequences"] += 1
                logger.info(f"Started nurture for {email} → {seq_id}")
            else:
                logger.warning(f"Could not start nurture for {email} (check RESEND_API_KEY)")
        except ImportError as e:
            msg = f"Import error for {email}: {e}"
            logger.error(msg)
            stats["errors"].append(msg)
        except Exception as e:
            msg = f"Failed to start nurture for {email}: {e}"
            logger.error(msg)
            stats["errors"].append(msg)

    # 2. Process due email steps from all sequences
    try:
        results = process_due_emails()
        for r in results:
            status = r.get("status", "unknown")
            if status == "sent":
                stats["due_sent"] += 1
            elif status == "failed":
                stats["due_failed"] += 1
    except Exception as e:
        msg = f"Failed to process due steps: {e}"
        logger.error(msg)
        stats["errors"].append(msg)

    stats["finished_at"] = datetime.now(timezone.utc).isoformat()
    stats["duration_s"] = _duration_seconds(stats["started_at"], stats["finished_at"])

    return stats


def check_only() -> dict:
    """Show what the worker would do without executing anything.

    Returns:
        Dict with pending info.
    """
    manager = LeadManager()
    active_leads = manager.list_leads(status="active")
    pending_leads = [l for l in active_leads if not l.get("sequence_id")]

    # Load sequences to see pending steps
    sequences_path = _find_sequences_file()
    pending_steps = 0
    if sequences_path and sequences_path.exists():
        try:
            data = json.loads(sequences_path.read_text(encoding="utf-8"))
            sequences = data if isinstance(data, list) else data.get("sequences", [])
            now = datetime.now(timezone.utc)
            for seq in sequences:
                for step in seq.get("steps", []):
                    scheduled = step.get("scheduled_at", "")
                    if scheduled and step.get("status") == "pending":
                        try:
                            sched_dt = datetime.fromisoformat(scheduled)
                            if sched_dt <= now:
                                pending_steps += 1
                        except (ValueError, TypeError):
                            continue
        except (json.JSONDecodeError, KeyError):
            pass

    counts = manager.count()
    return {
        "total_leads": counts["total"],
        "active_leads": len(active_leads),
        "pending_nurture_starts": len(pending_leads),
        "pending_due_steps": pending_steps,
    }


def import_leads_from_blob() -> dict:
    """Stub: import leads captured in Netlify Blob storage.

    This is a placeholder for the Netlify → local sync step. The Netlify
    capture function stores leads to Netlify Blob and also calls this script
    via a post-capture hook.

    Returns:
        Dict with import stats.
    """
    # TODO: Implement Netlify Blob SDK read when needed
    logger.info("Netlify Blob import: not yet implemented (leads written via capture-email.js directly)")
    return {"imported": 0, "source": "netlify-blob"}


# ── Helpers ────────────────────────────────────────────────────────────────────


def _find_sequences_file() -> Optional[Path]:
    """Find the sequences.json file used by the SequenceEngine."""
    candidates = [
        PROJECT_DIR / "Production" / "Email-Sales-Pipeline" / "sequences.json",
        PROJECT_DIR / "Production" / "Email-Sales-Pipeline" / "data" / "sequences.json",
        PROJECT_DIR / "Sales" / "Email-Sequences" / "sequences.json",
    ]
    for p in candidates:
        if p.exists():
            return p
    return None


def _duration_seconds(start_iso: str, end_iso: str) -> float:
    try:
        start = datetime.fromisoformat(start_iso)
        end = datetime.fromisoformat(end_iso)
        return (end - start).total_seconds()
    except (ValueError, TypeError):
        return 0.0


def _save_cycle_log(stats: dict):
    """Append a cycle result to the queue worker log."""
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
    log_path = ANALYTICS_DIR / "queue-worker-log.jsonl"
    stats["timestamp"] = stats.get("started_at", datetime.now(timezone.utc).isoformat())
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(stats) + "\n")


# ── CLI ────────────────────────────────────────────────────────────────────────


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="The Calm Mind — Email Queue Worker (15-min cron cycle)"
    )
    parser.add_argument(
        "--run",
        action="store_true",
        help="Run one full queue worker cycle",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Show pending work without executing",
    )
    parser.add_argument(
        "--import-leads",
        action="store_true",
        help="Import leads from Netlify Blob storage",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show debug-level logging",
    )

    args = parser.parse_args()

    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(name)s] %(levelname)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    if args.run:
        logger.info("Starting queue worker cycle...")
        stats = run_cycle()
        _save_cycle_log(stats)
        print(f"\n=== Queue Worker Cycle Complete ===")
        print(f"  New sequences started:  {stats['new_sequences']}")
        print(f"  Emails sent:           {stats['due_sent']}")
        print(f"  Emails failed:         {stats['due_failed']}")
        print(f"  Duration:              {stats['duration_s']:.1f}s")
        if stats["errors"]:
            print(f"  Errors:                {len(stats['errors'])}")
            for err in stats["errors"]:
                print(f"    • {err}")
        return

    if args.check_only:
        info = check_only()
        print(f"\n=== Queue Worker Status ===")
        print(f"  Total leads:           {info['total_leads']}")
        print(f"  Active leads:          {info['active_leads']}")
        print(f"  Pending nurture starts:{info['pending_nurture_starts']}")
        print(f"  Pending due steps:     {info['pending_due_steps']}")
        return

    if args.import_leads:
        result = import_leads_from_blob()
        print(f"Imported {result['imported']} leads from {result['source']}")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
