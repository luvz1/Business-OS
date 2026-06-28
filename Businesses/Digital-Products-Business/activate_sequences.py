#!/usr/bin/env python3
"""
activate_sequences.py — One-time activation of the email nurture sequence.

What it does:
  1. Reads all active subscribers from Leads/subscribers.jsonl
  2. Sends the lead magnet email immediately to each one
  3. Resets capturedAt to now so the 24h/72h/168h sequence timing works correctly
  4. Marks sequenceStarted=True so the queue worker picks them up going forward

Safe to re-run: skips subscribers who already have a lead_magnet sent status.

Usage:
    python activate_sequences.py              # Normal activation
    python activate_sequences.py --force      # Re-send to everyone (even already-sent)
    python activate_sequences.py --dry-run    # Show what would happen, don't send
    python activate_sequences.py --status     # Check activation status of all subscribers
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Ensure Scripts dir is importable for email_lib
_SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent / "Scripts"
sys.path.insert(0, str(_SCRIPTS_DIR))

from email_lib import (
    SUBSCRIBERS_FILE, EVENTS_FILE, SEQUENCE_FILE,
    jsonl_read_latest, jsonl_read_all, jsonl_append,
    get_subscriber, is_unsubscribed, get_sequence_status,
    update_sequence_status, log_event,
    build_email_for_stage, send_email,
    RESEND_API_KEY, LEADS_DIR, ensure_dirs,
)


def _validate_config() -> bool:
    """Check Resend API key is present and Leads dirs exist."""
    if not RESEND_API_KEY or RESEND_API_KEY.startswith("re_"):
        print("  [OK] Resend API key is configured.")
    else:
        print(f"  [WARN] RESEND_API_KEY looks unusual: {RESEND_API_KEY[:8]}...")
    ensure_dirs()
    return True


def get_pending_subscribers(force: bool = False) -> list[dict]:
    """Get subscribers who need the lead magnet email sent."""
    subscribers = jsonl_read_latest(SUBSCRIBERS_FILE)
    pending = []

    for email, sub in subscribers.items():
        if sub.get("status") != "active":
            continue
        if is_unsubscribed(email):
            continue

        seq = get_sequence_status(email)
        lead_sent = seq.get("leadMagnetSent", False)

        if force or not lead_sent:
            pending.append({
                "email": email,
                "firstName": sub.get("firstName", email.split("@")[0]),
                "capturedAt": sub.get("capturedAt", ""),
                "already_sent": bool(lead_sent),
            })

    return pending


def send_lead_magnet(sub: dict, dry_run: bool = False) -> dict:
    """Send the lead magnet email to one subscriber. Returns result dict."""
    email = sub["email"]
    first_name = sub["firstName"]

    subject, html = build_email_for_stage("lead_magnet", email, first_name)

    if dry_run:
        return {"email": email, "sent": True, "id": "dry-run"}

    result = send_email(email, subject, html)
    return {
        "email": email,
        "sent": result.get("sent", False),
        "id": result.get("id", ""),
        "error": result.get("error", ""),
    }


def activate_subscriber(email: str, first_name: str, dry_run: bool = False) -> dict:
    """
    Activate one subscriber in the sequence.

    1. Reset capturedAt to now (so 24h/72h/168h timing works forward)
    2. Update sequence status to mark lead_magnet as sent
    3. Log the activation event
    """
    now_iso = datetime.now(timezone.utc).isoformat()

    if dry_run:
        return {
            "email": email,
            "action": "would_activate",
            "capturedAt_reset_to": now_iso,
        }

    # Reset capturedAt so the queue worker's timing starts from today
    sub = get_subscriber(email)
    if sub:
        sub["capturedAt"] = now_iso
        sub["sequenceStarted"] = True
        jsonl_append(SUBSCRIBERS_FILE, sub)

    # Mark lead_magnet as sent so queue worker picks up from welcome
    update_sequence_status(email, {
        "leadMagnetSent": True,
        "stage": "lead_magnet",
        "leadMagnetSentAt": now_iso,
    })

    log_event(email, "sequence_activated", {
        "stage": "lead_magnet",
        "sentAt": now_iso,
    })

    return {
        "email": email,
        "action": "activated",
        "capturedAt_reset_to": now_iso,
    }


def print_status_report():
    """Print activation status for all subscribers."""
    subscribers = jsonl_read_latest(SUBSCRIBERS_FILE)
    sequences = jsonl_read_latest(SEQUENCE_FILE)

    if not subscribers:
        print("  No subscribers found.")
        return

    print(f"\n  {'='*56}")
    print(f"  SEQUENCE ACTIVATION STATUS")
    print(f"  {'='*56}")
    print(f"  {'Email':30s} {'Stage':14s} {'Lead Magnet':>11s}")
    print(f"  {'-'*56}")

    active_count = 0
    for email, sub in sorted(subscribers.items()):
        if sub.get("status") != "active":
            continue
        active_count += 1
        seq = get_sequence_status(email)
        lead_sent = "✅" if seq.get("leadMagnetSent") else "❌"
        stage = seq.get("stage", "—") or "—"
        print(f"  {email:30s} {stage:14s} {lead_sent:>11s}")

    print(f"  {'-'*56}")
    print(f"  Active subscribers: {active_count}")
    print(f"  Total in DB: {len(subscribers)}")

    # Count stages
    stage_counts = {}
    for seq in sequences.values():
        s = seq.get("stage", "none") or "none"
        stage_counts[s] = stage_counts.get(s, 0) + 1
    if stage_counts:
        print(f"  By stage: {json.dumps(stage_counts)}")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Activate email nurture sequence for existing subscribers.")
    parser.add_argument("--dry-run", action="store_true", help="Show what would happen without sending")
    parser.add_argument("--force", action="store_true", help="Re-send lead magnet even if already sent")
    parser.add_argument("--status", action="store_true", help="Show activation status report")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  EMAIL NURTURE SEQUENCE ACTIVATION")
    print(f"  {'='*60}")
    print(f"  {datetime.now(timezone.utc).isoformat()}")

    if args.status:
        print_status_report()
        return

    # Validate config
    _validate_config()

    # Get pending subscribers
    pending = get_pending_subscribers(force=args.force)
    if not pending:
        print("\n  No pending subscribers found. All activated already.")
        print("  Use --force to re-send.")
        return

    print(f"\n  Found {len(pending)} subscriber(s) needing activation:")

    sent_count = 0
    fail_count = 0
    already_sent_count = 0

    for sub in pending:
        email = sub["email"]
        first_name = sub["firstName"]
        already = sub.get("already_sent", False)

        label = f"  [{first_name:15s} <{email}>]"
        if already:
            label += " (already sent — force)"
            already_sent_count += 1

        if args.dry_run:
            print(f"  [DRY-RUN] Would activate {email} ({first_name})")
            sent_count += 1
            continue

        # Send the lead magnet email
        result = send_lead_magnet(sub, dry_run=False)
        if result.get("sent"):
            print(f"  ✅ {label} Lead magnet sent: {result.get('id', '?')[:12]}...")
            # Activate in sequence (reset timing, mark sent)
            activate_subscriber(email, first_name)
            sent_count += 1
        else:
            print(f"  ❌ {label} FAILED: {result.get('error', 'Unknown error')[:80]}")
            fail_count += 1

    # Summary
    print(f"\n  {'='*60}")
    print(f"  ACTIVATION SUMMARY")
    print(f"  {'='*60}")
    print(f"  Sent:       {sent_count}")
    if fail_count:
        print(f"  Failed:     {fail_count}")
    if already_sent_count:
        print(f"  Re-sent:    {already_sent_count} (--force)")
    print(f"  Dry run:    {'Yes' if args.dry_run else 'No'}")
    print(f"\n  Queue worker is now active for the next sequence stages.")
    print(f"  Run: python {_SCRIPTS_DIR}/email_queue_worker.py")
    print(f"  (or let Windows Task Scheduler run it every 15 minutes)")
    print()


if __name__ == "__main__":
    main()
