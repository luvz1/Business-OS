#!/usr/bin/env python3
"""
Sales-Agent — Agent Script

End-to-end sales pipeline orchestrator for the Digital-Products-Business.
Owns lead management, email sequence processing, analytics, and reporting.

Connects to:
  - Production/Email-Sales-Pipeline/ (SequenceEngine, EmailClient, EmailSalesLog)
  - Scripts/email_lib.py (LeadManager)
  - Scripts/email_queue_worker.py (queue cycle)
  - Products/Gumroad/ (GumroadManager for product sales info)

Usage:
    python agent.py --status              # Pipeline health overview
    python agent.py --process             # Run one queue cycle
    python agent.py --report              # Export analytics snapshot
    python agent.py --lead <email>        # Look up a lead
    python agent.py --start-nurture <email>  # Start nurture for a lead
    python agent.py --leads [--status active]  # List leads (optional status filter)
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [Sales-Agent] %(levelname)s %(message)s",
)
logger = logging.getLogger("Sales-Agent")

# ── Paths ──────────────────────────────────────────────────────────────────────
AGENT_DIR = Path(__file__).resolve().parent
DPB_DIR = AGENT_DIR.parent / "Businesses" / "Digital-Products-Business"
SCRIPTS_DIR = DPB_DIR / "Scripts"
PIPELINE_DIR = DPB_DIR / "Production" / "Email-Sales-Pipeline"
SALES_DIR = DPB_DIR / "Sales"
LEADS_DIR = SALES_DIR / "Leads"
GUMROAD_DIR = DPB_DIR / "Products" / "Gumroad"
ANALYTICS_DIR = DPB_DIR / "Analytics" / "revenue"


def _ensure_imports():
    """Ensure Scripts/ and Pipeline dirs are on sys.path."""
    for p in [str(SCRIPTS_DIR), str(PIPELINE_DIR)]:
        if p not in sys.path:
            sys.path.insert(0, p)


# ── Status ─────────────────────────────────────────────────────────────────────


def show_status() -> dict:
    """Show pipeline health overview."""
    _ensure_imports()
    from email_lib import LeadManager
    from email_sequences import SequenceEngine

    manager = LeadManager()
    counts = manager.count()

    engine = SequenceEngine()
    stats = engine.get_stats()

    # Count pending due steps
    pending_steps = 0
    now = datetime.now(timezone.utc)
    sequences_path = PIPELINE_DIR / "sequences.json"
    if sequences_path.exists():
        try:
            data = json.loads(sequences_path.read_text(encoding="utf-8"))
            sequences = data if isinstance(data, list) else data.get("sequences", [])
            for seq in sequences:
                for step in seq.get("steps", []):
                    if step.get("status") == "pending":
                        scheduled = step.get("scheduled_at", "")
                        if scheduled:
                            try:
                                if datetime.fromisoformat(scheduled) <= now:
                                    pending_steps += 1
                            except (ValueError, TypeError):
                                continue
        except (json.JSONDecodeError, KeyError):
            pass

    # Check Gumroad product listings
    gumroad_products = 0
    gumroad_path = GUMROAD_DIR / "gumroad_manager.py"
    gumroad_available = gumroad_path.exists()

    status = {
        "pipeline_health": "operational" if counts["total"] >= 0 else "unknown",
        "leads": {
            "total": counts["total"],
            "active": counts["active"],
        },
        "sequences": {
            "total": stats.get("total_sequences", 0),
            "lead_nurture": stats.get("lead_nurture", 0),
            "emails_sent_total": counts["total_sent"],
            "pending_due_steps": pending_steps,
        },
        "gumroad": {
            "connected": gumroad_available,
            "products": gumroad_products,
        },
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    # Display
    print(f"\n{'=' * 50}")
    print(f"  Sales-Agent — Pipeline Status")
    print(f"{'=' * 50}")
    print(f"  Timestamp:          {status['timestamp'][:19]}")
    print(f"  Pipeline:           🟢 {status['pipeline_health'].title()}")
    print()
    print(f"  ── Leads ──")
    print(f"    Total:            {status['leads']['total']}")
    print(f"    Active:           {status['leads']['active']}")
    print()
    print(f"  ── Email Sequences ──")
    print(f"    Total sequences:  {status['sequences']['total']}")
    print(f"    Lead nurture:     {status['sequences']['lead_nurture']}")
    print(f"    Emails sent:      {status['sequences']['emails_sent_total']}")
    print(f"    Pending sends:    {status['sequences']['pending_due_steps']}")
    print()
    print(f"  ── Gumroad ──")
    print(f"    Manager found:    {'✅' if status['gumroad']['connected'] else '❌'}")
    print()
    return status


# ── Process Queue ──────────────────────────────────────────────────────────────


def process_queue() -> dict:
    """Run one full queue worker cycle."""
    _ensure_imports()
    logger.info("Running queue cycle...")
    from email_queue_worker import run_cycle

    stats = run_cycle()
    print(f"\n  === Queue Cycle Complete ===")
    print(f"    New nurture sequences:  {stats['new_sequences']}")
    print(f"    Emails sent:            {stats['due_sent']}")
    print(f"    Emails failed:          {stats['due_failed']}")
    print(f"    Duration:               {stats['duration_s']:.1f}s")
    if stats["errors"]:
        print(f"    Errors ({len(stats['errors'])}):")
        for e in stats["errors"]:
            print(f"      • {e}")
    return stats


# ── Analytics Report ────────────────────────────────────────────────────────────


def generate_report() -> dict:
    """Export analytics snapshot from email pipeline."""
    _ensure_imports()
    from email_log import EmailSalesLog

    log = EmailSalesLog()
    stats = log.get_stats()
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = ANALYTICS_DIR / "sales-agent-report.json"

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": "Sales-Agent",
        "stats": stats,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"\n  === Analytics Report ===")
    print(f"    Report saved:      {report_path}")
    print(f"    Total sends:       {stats.get('total_sends', 0)}")
    print(f"    Total sequences:   {stats.get('total_sequences', 0)}")
    print(f"    Lead nurture:      {stats.get('lead_nurture', 0)}")
    print(f"    Post-purchase:     {stats.get('post_purchase', 0)}")

    return report


# ── Lead Lookup ────────────────────────────────────────────────────────────────


def lookup_lead(email: str) -> Optional[dict]:
    """Look up a lead by email."""
    _ensure_imports()
    from email_lib import LeadManager

    manager = LeadManager()
    lead = manager.get_lead(email)
    if not lead:
        print(f"Lead not found: {email}")
        return None

    print(f"\n  === Lead: {email} ===")
    print(f"    Name:            {lead.get('name', 'N/A')}")
    print(f"    Source:          {lead.get('source', 'N/A')}")
    print(f"    Status:          {lead.get('status', 'N/A')}")
    print(f"    Product:         {lead.get('product', 'N/A')}")
    print(f"    Captured:        {lead.get('captured_at', 'N/A')}")
    print(f"    Sequence:        {lead.get('sequence_type', 'N/A')}")
    print(f"    Sequence ID:     {lead.get('sequence_id', 'N/A')}")
    emails_sent = lead.get("emails_sent", [])
    print(f"    Emails sent:     {len(emails_sent)}")
    for s in emails_sent:
        print(f"      • {s}")
    return lead


# ── Start Nurture ──────────────────────────────────────────────────────────────


def start_nurture(email: str) -> Optional[str]:
    """Start a nurture sequence for a lead."""
    _ensure_imports()
    from email_lib import send_nurture_sequence

    seq_id = send_nurture_sequence(email)
    if seq_id:
        print(f"Nurture sequence started for {email} → {seq_id}")
    else:
        print(f"Failed to start nurture for {email} (check RESEND_API_KEY)")
    return seq_id


# ── List Leads ──────────────────────────────────────────────────────────────────


def list_leads(status: Optional[str] = None):
    """List leads with optional status filter."""
    _ensure_imports()
    from email_lib import LeadManager

    manager = LeadManager()
    leads = manager.list_leads(status=status)
    if not leads:
        print("No leads found.")
        return

    print(f"\n  === Leads ({len(leads)}) ===")
    print(f"  {'Email':40s} {'Status':10s} {'Source':16s} {'Sent':>4s}")
    print(f"  {'─' * 72}")
    for l in leads:
        sent = len(l.get("emails_sent", []))
        print(f"  {l['email']:40s} {l.get('status','?'):10s} {l.get('source','?'):16s} {sent:4d}")


# ── CLI ────────────────────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(
        description="Sales-Agent — Sales pipeline orchestrator"
    )
    parser.add_argument("--status", action="store_true", help="Pipeline health overview")
    parser.add_argument("--process", action="store_true", help="Run one queue cycle")
    parser.add_argument("--report", action="store_true", help="Export analytics snapshot")
    parser.add_argument("--lead", metavar="EMAIL", help="Look up a lead by email")
    parser.add_argument("--start-nurture", metavar="EMAIL", help="Start nurture for a lead")
    parser.add_argument("--leads", action="store_true", help="List leads")
    parser.add_argument("--status-filter", metavar="STATUS", default="", help="Filter leads by status (e.g. 'active')")
    parser.add_argument("--json", action="store_true", help="Output as JSON (with --status or --report)")

    args = parser.parse_args()

    if args.status:
        result = show_status()
        if args.json:
            print(json.dumps(result, indent=2))
        return

    if args.process:
        result = process_queue()
        if args.json:
            print(json.dumps(result, indent=2))
        return

    if args.report:
        result = generate_report()
        if args.json:
            print(json.dumps(result, indent=2))
        return

    if args.lead:
        lookup_lead(args.lead)
        return

    if args.start_nurture:
        start_nurture(args.start_nurture)
        return

    if args.leads:
        list_leads(status=args.status_filter or None)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
