"""Email Library — shared lead management and email sending for the pipeline.

Provides the glue layer between:
  - Netlify capture function (writes leads → consumed here)
  - Production/Email-Sales-Pipeline (SequenceEngine, EmailClient)
  - Sales/Leads/ (CSV/JSONL lead storage)

Usage:
    from email_lib import LeadManager, send_nurture_sequence

    # Process a new lead capture
    manager = LeadManager()
    manager.add_lead("user@example.com", "User", source="landing-page")
    seq_id = send_nurture_sequence("user@example.com", "User")
"""

from __future__ import annotations

import csv
import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────────
PROJECT_DIR = Path(__file__).resolve().parent.parent
SALES_DIR = PROJECT_DIR / "Sales"
LEADS_DIR = SALES_DIR / "Leads"
LEADS_CSV = LEADS_DIR / "leads.csv"
LEADS_JSONL = LEADS_DIR / "leads.jsonl"
EMAIL_PIPELINE_DIR = PROJECT_DIR / "Production" / "Email-Sales-Pipeline"

# ── Lead Manager ───────────────────────────────────────────────────────────────


class LeadManager:
    """Manages lead storage: add, list, find leads.

    Reads/writes both CSV (human-readable) and JSONL (programmatic) lead stores.
    """

    def __init__(self):
        LEADS_DIR.mkdir(parents=True, exist_ok=True)

    def add_lead(
        self,
        email: str,
        name: str = "",
        source: str = "landing-page",
        product: str = "the-calm-mind-blueprint",
    ) -> dict:
        """Add a new lead to the lead store.

        Args:
            email: Subscriber email address.
            name: Subscriber's first name (for personalisation).
            source: Acquisition source (landing-page, gumroad, etc.).
            product: Product permalink for the lead magnet.

        Returns:
            Lead dict (new or existing if duplicate).
        """
        email = email.strip().lower()
        now = datetime.now(timezone.utc).isoformat()

        # Check for existing lead
        existing = self.get_lead(email)
        if existing:
            return existing

        lead = {
            "email": email,
            "name": name or email.split("@")[0],
            "source": source,
            "product": product,
            "status": "active",
            "captured_at": now,
            "sequence_type": "lead_nurture",
            "sequence_id": "",
            "emails_sent": [],
        }

        # Write to JSONL
        LEADS_DIR.mkdir(parents=True, exist_ok=True)
        with open(LEADS_JSONL, "a", encoding="utf-8") as f:
            f.write(json.dumps(lead) + "\n")

        # Append to CSV
        csv_exists = LEADS_CSV.exists()
        with open(LEADS_CSV, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not csv_exists:
                writer.writerow([
                    "email", "name", "source", "product", "status",
                    "captured_at", "sequence_type", "sequence_id",
                ])
            writer.writerow([
                lead["email"], lead["name"], lead["source"], lead["product"],
                lead["status"], lead["captured_at"], lead["sequence_type"],
                lead["sequence_id"],
            ])

        logger.info(f"Lead captured: {email} from {source}")
        return lead

    def get_lead(self, email: str) -> Optional[dict]:
        """Find a lead by email address."""
        email = email.strip().lower()
        if not LEADS_JSONL.exists():
            return None
        with open(LEADS_JSONL, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    lead = json.loads(line)
                    if lead.get("email", "").lower() == email:
                        return lead
                except json.JSONDecodeError:
                    continue
        return None

    def list_leads(
        self,
        status: Optional[str] = None,
        limit: int = 100,
    ) -> list[dict]:
        """List all leads with optional status filter."""
        if not LEADS_JSONL.exists():
            return []
        leads = []
        with open(LEADS_JSONL, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    lead = json.loads(line)
                    if status and lead.get("status") != status:
                        continue
                    leads.append(lead)
                except json.JSONDecodeError:
                    continue
        return leads[:limit]

    def mark_sequence_started(self, email: str, sequence_id: str) -> bool:
        """Mark a lead as having their email sequence started."""
        return self._update_lead(email, {"sequence_id": sequence_id})

    def mark_email_sent(self, email: str, step_key: str) -> bool:
        """Record that an email was sent to this lead."""
        lead = self.get_lead(email)
        if not lead:
            return False
        emails_sent = lead.get("emails_sent", [])
        if step_key not in emails_sent:
            emails_sent.append(step_key)
        return self._update_lead(email, {"emails_sent": emails_sent})

    def _update_lead(self, email: str, updates: dict) -> bool:
        """Update a lead record in-place in the JSONL file."""
        email = email.strip().lower()
        if not LEADS_JSONL.exists():
            return False

        lines = []
        found = False
        with open(LEADS_JSONL, "r", encoding="utf-8") as f:
            for line in f:
                line_stripped = line.strip()
                if not line_stripped:
                    lines.append(line)
                    continue
                try:
                    lead = json.loads(line_stripped)
                    if lead.get("email", "").lower() == email:
                        lead.update(updates)
                        lines.append(json.dumps(lead) + "\n")
                        found = True
                    else:
                        lines.append(line)
                except json.JSONDecodeError:
                    lines.append(line)

        if found:
            LEADS_DIR.mkdir(parents=True, exist_ok=True)
            with open(LEADS_JSONL, "w", encoding="utf-8") as f:
                f.writelines(lines)
        return found

    def count(self) -> dict:
        """Return lead count breakdown by status."""
        if not LEADS_JSONL.exists():
            return {"total": 0, "active": 0, "total_sent": 0}
        total = 0
        active = 0
        total_sent = 0
        with open(LEADS_JSONL, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    lead = json.loads(line)
                    total += 1
                    if lead.get("status") == "active":
                        active += 1
                    total_sent += len(lead.get("emails_sent", []))
                except json.JSONDecodeError:
                    continue
        return {"total": total, "active": active, "total_sent": total_sent}


# ── Sequence Helpers ───────────────────────────────────────────────────────────


def send_nurture_sequence(
    email: str,
    name: str = "",
    download_link: str = "https://blueprintstudios.site/7-day-anxiety-relief-quick-start-guide.pdf",
    checkout_link: str = "https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint",
) -> Optional[str]:
    """Register a 7-day lead nurture sequence for a new subscriber.

    Args:
        email: Subscriber email.
        name: Optional subscriber name for personalisation.
        download_link: Direct download URL for the free lead magnet.
        checkout_link: Product checkout URL for purchase CTAs.

    Returns:
        Sequence ID if registered, None if Resend not configured.
    """
    try:
        sys.path.insert(0, str(EMAIL_PIPELINE_DIR))
        from email_sequences import SequenceEngine
    except ImportError:
        logger.error("Cannot import SequenceEngine from Production/Email-Sales-Pipeline")
        return None

    engine = SequenceEngine()
    sequence_id = engine.register_lead_nurture(
        email=email,
        customer_name=name,
        download_link=download_link,
        checkout_link=checkout_link,
    )

    if sequence_id:
        manager = LeadManager()
        manager.mark_sequence_started(email, sequence_id)

    return sequence_id


def send_post_purchase_sequence(
    email: str,
    product_permalink: str,
    customer_name: str = "",
) -> Optional[str]:
    """Register a post-purchase email sequence (Day 0/3/7).

    Args:
        email: Customer email.
        product_permalink: Gumroad product permalink (e.g., "nsr-toolkit").
        customer_name: Optional customer name.

    Returns:
        Sequence ID if registered.
    """
    try:
        sys.path.insert(0, str(EMAIL_PIPELINE_DIR))
        from email_sequences import SequenceEngine
    except ImportError:
        logger.error("Cannot import SequenceEngine")
        return None

    engine = SequenceEngine()
    return engine.register_post_purchase(
        email=email,
        product_permalink=product_permalink,
        customer_name=customer_name,
    )


def process_due_emails() -> list[dict]:
    """Process all email sequences whose next step is due.

    Returns:
        List of send result dicts.
    """
    try:
        sys.path.insert(0, str(EMAIL_PIPELINE_DIR))
        from email_sequences import SequenceEngine
    except ImportError:
        logger.error("Cannot import SequenceEngine")
        return []

    engine = SequenceEngine()
    results = engine.process_due_steps()

    # Track sent emails
    manager = LeadManager()
    for r in results:
        if r.get("status") == "sent":
            step_id = r.get("step_id", "")
            email = r.get("to", "")
            if email and step_id:
                manager.mark_email_sent(email, step_id)

    return results


# ── CLI ────────────────────────────────────────────────────────────────────────


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="The Calm Mind — Email Library & Lead Management"
    )
    parser.add_argument("--add-lead", metavar="EMAIL", help="Add a new lead")
    parser.add_argument("--name", default="", help="Lead name (with --add-lead)")
    parser.add_argument("--source", default="landing-page", help="Lead source")
    parser.add_argument("--list-leads", action="store_true", help="List all leads")
    parser.add_argument("--start-nurture", metavar="EMAIL", help="Start nurture sequence for lead")
    parser.add_argument("--process", action="store_true", help="Process due email steps")
    parser.add_argument("--count", action="store_true", help="Show lead counts")

    args = parser.parse_args()

    manager = LeadManager()

    if args.add_lead:
        lead = manager.add_lead(args.add_lead, name=args.name, source=args.source)
        print(f"Lead added: {lead['email']}")
        return

    if args.list_leads:
        leads = manager.list_leads()
        if not leads:
            print("No leads found.")
            return
        print(f"\nLeads ({len(leads)}):")
        for l in leads:
            sent = len(l.get("emails_sent", []))
            print(f"  {l['email']:40s} status={l.get('status','?'):8s} sent={sent}")
        return

    if args.start_nurture:
        seq_id = send_nurture_sequence(args.start_nurture, name=args.name)
        if seq_id:
            print(f"Nurture sequence started: {seq_id}")
        else:
            print("Failed to start nurture sequence (check RESEND_API_KEY config)")
        return

    if args.process:
        results = process_due_emails()
        sent = sum(1 for r in results if r.get("status") == "sent")
        failed = sum(1 for r in results if r.get("status") == "failed")
        print(f"Processed: {len(results)} steps ({sent} sent, {failed} failed)")
        return

    if args.count:
        counts = manager.count()
        print(f"Total leads: {counts['total']}")
        print(f"Active:      {counts['active']}")
        print(f"Total sent:  {counts['total_sent']}")
        return

    parser.print_help()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s [%(name)s] %(message)s")
    main()
