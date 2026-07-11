#!/usr/bin/env python3
"""
email_queue_worker.py — Email Queue Worker for the Revenue Email System.

Runs every 15 minutes (via Windows Task Scheduler).

Checks:
- Who needs a lead magnet email (never sent, not failed)
- Who needs a welcome email (lead_magnet sent > 24h ago)
- Who needs a nurture email (welcome sent > 48h ago, i.e. 72h from capture)
- Who needs a sales email (nurture sent > 96h ago, i.e. 168h from capture)
- Who has failed emails due for retry

Usage:
    python email_queue_worker.py          # normal run
    python email_queue_worker.py --force  # send ALL pending immediately (debug)
    python email_queue_worker.py --report # just generate report, don't send
    python email_queue_worker.py --sync   # sync from Netlify Blob then process
"""

import sys
import os
from datetime import datetime, timezone, timedelta

# Add Scripts dir to path so we can import email_lib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from email_lib import (
    SUBSCRIBERS_FILE, EVENTS_FILE, SEQUENCE_FILE, UNSUBSCRIBES_FILE,
    jsonl_read_all, jsonl_read_latest, jsonl_write_latest,
    get_subscriber, is_unsubscribed, log_event,
    get_sequence_status, update_sequence_status,
    send_email, build_email_for_stage,
    should_retry, RETRY_DELAYS,
    generate_daily_report, sync_subscribers_from_netlify,
    SEQUENCE, LEADS_DIR, ensure_dirs,
)

# Stage name → camelCase field name mapping
# Ensures consistent field names between overdue checks and failure writes
STAGE_FIELDS = {
    "lead_magnet": {"sent": "leadMagnetSent", "failed": "leadMagnetFailed"},
    "welcome":     {"sent": "welcomeSent",     "failed": "welcomeFailed"},
    "nurture":     {"sent": "nurtureSent",     "failed": "nurtureFailed"},
    "sales":       {"sent": "salesSent",       "failed": "salesFailed"},
}


def get_overdue_recipients(force: bool = False) -> list[dict]:
    """
    Find subscribers who need an email sent right now.

    Returns list of dicts with: email, firstName, stage, capturedAt
    """
    subscribers = jsonl_read_latest(SUBSCRIBERS_FILE)
    sequences = jsonl_read_latest(SEQUENCE_FILE)
    now = datetime.now(timezone.utc)

    due = []

    for email, sub in subscribers.items():
        if sub.get("status") != "active":
            continue
        if is_unsubscribed(email):
            continue

        firstName = sub.get("firstName", email.split("@")[0])
        captured_str = sub.get("capturedAt", "")
        try:
            captured_at = datetime.fromisoformat(captured_str)
            if captured_at.tzinfo is None:
                captured_at = captured_at.replace(tzinfo=timezone.utc)
        except (ValueError, TypeError):
            captured_at = now

        seq = get_sequence_status(email)
        hours_since_capture = (now - captured_at).total_seconds() / 3600

        # --- LEAD MAGNET (0h) ---
        sent_field = STAGE_FIELDS["lead_magnet"]["sent"]
        failed_field = STAGE_FIELDS["lead_magnet"]["failed"]
        if not seq.get(sent_field) and not seq.get(failed_field):
            if force or hours_since_capture >= 0:
                due.append({
                    "email": email,
                    "firstName": firstName,
                    "stage": "lead_magnet",
                    "capturedAt": captured_str,
                })
                print(f"  [QUEUE] {firstName} <{email}> -> lead_magnet ({hours_since_capture:.1f}h)")

        # --- WELCOME (24h) ---
        sent_field = STAGE_FIELDS["welcome"]["sent"]
        failed_field = STAGE_FIELDS["welcome"]["failed"]
        if seq.get("leadMagnetSent") and not seq.get(sent_field) and not seq.get(failed_field):
            if force or hours_since_capture >= 24:
                due.append({
                    "email": email,
                    "firstName": firstName,
                    "stage": "welcome",
                    "capturedAt": captured_str,
                })
                print(f"  [QUEUE] {firstName} <{email}> -> welcome ({hours_since_capture:.1f}h)")

        # --- NURTURE (72h) ---
        sent_field = STAGE_FIELDS["nurture"]["sent"]
        failed_field = STAGE_FIELDS["nurture"]["failed"]
        if seq.get("welcomeSent") and not seq.get(sent_field) and not seq.get(failed_field):
            if force or hours_since_capture >= 72:
                due.append({
                    "email": email,
                    "firstName": firstName,
                    "stage": "nurture",
                    "capturedAt": captured_str,
                })
                print(f"  [QUEUE] {firstName} <{email}> -> nurture ({hours_since_capture:.1f}h)")

        # --- SALES (168h) ---
        sent_field = STAGE_FIELDS["sales"]["sent"]
        failed_field = STAGE_FIELDS["sales"]["failed"]
        if seq.get("nurtureSent") and not seq.get(sent_field) and not seq.get(failed_field):
            if force or hours_since_capture >= 168:
                due.append({
                    "email": email,
                    "firstName": firstName,
                    "stage": "sales",
                    "capturedAt": captured_str,
                })
                print(f"  [QUEUE] {firstName} <{email}> -> sales ({hours_since_capture:.1f}h)")

    return due


def get_retry_candidates() -> list[dict]:
    """
    Find subscribers whose failed emails are due for retry.

    Returns list of dicts with: email, firstName, stage, failedAttempts
    """
    sequences = jsonl_read_latest(SEQUENCE_FILE)
    subscribers = jsonl_read_latest(SUBSCRIBERS_FILE)
    now = datetime.now(timezone.utc)

    candidates = []

    for email, seq in sequences.items():
        failed_attempts = seq.get("failedAttempts", 0)
        if failed_attempts == 0:
            continue

        # Determine which stage failed — iterate through stages, find the first one marked failed
        for stage_name, fields in STAGE_FIELDS.items():
            sent_field = fields["sent"]
            failed_field = fields["failed"]
            if seq.get(failed_field) and not seq.get(sent_field):
                sub = subscribers.get(email, {})
                if sub.get("status") != "active":
                    continue
                if is_unsubscribed(email):
                    continue

                delay = should_retry(seq)
                if delay is not None:
                    next_delay_name = RETRY_DELAYS[failed_attempts - 1][0] if failed_attempts <= len(RETRY_DELAYS) else "maxed"
                    print(f"  [RETRY] {email} stage={stage_name} attempt={failed_attempts+1}/{len(RETRY_DELAYS)} delay={next_delay_name}")
                    candidates.append({
                        "email": email,
                        "firstName": sub.get("firstName", email.split("@")[0]),
                        "stage": stage_name,
                        "failedAttempts": failed_attempts,
                    })
                break

    return candidates


def process_queue(force: bool = False):
    """
    Main queue processor: find overdue emails and retries, send them.
    Returns (sent_count, fail_count).
    """
    ensure_dirs()
    print("\n========== EMAIL QUEUE WORKER ==========")
    print(f"Time: {datetime.now(timezone.utc).isoformat()}")

    # Find who needs what
    print("\n--- Overdue recipients ---")
    recipients = get_overdue_recipients(force)
    print(f"\n  Result: {len(recipients)} pending")

    if not recipients:
        print("  (none)")

    # Find retry candidates
    print("\n--- Retry candidates ---")
    retry = get_retry_candidates()
    print(f"\n  Result: {len(retry)} candidates")

    all_needs = recipients + retry

    if not all_needs:
        print("\n  No emails to send.")
        return 0, 0

    sent_count = 0
    fail_count = 0

    print(f"\n--- Sending {len(all_needs)} emails ---")

    for item in all_needs:
        email = item["email"]
        first_name = item["firstName"]
        stage = item["stage"]
        is_retry = item in retry

        # Double-check unsubscribe
        if is_unsubscribed(email):
            print(f"  SKIP {email} — unsubscribed")
            continue

        # Get subscriber to check status
        sub = get_subscriber(email)
        if not sub or sub.get("status") != "active":
            print(f"  SKIP {email} — inactive")
            continue

        print(f"\n  SENDING {stage.upper()} to {first_name} <{email}>" + (" (RETRY)" if is_retry else ""))

        # Build and send
        try:
            subject, html = build_email_for_stage(stage, email, first_name)
        except ValueError as e:
            print(f"  ERROR building template: {e}")
            log_event(email, "failed", {"stage": stage, "error": str(e)})
            fail_count += 1
            continue

        result = send_email(email, subject, html)
        fields = STAGE_FIELDS[stage]

        if result.get("sent"):
            # SUCCESS
            sent_count += 1
            update_sequence_status(email, {
                fields["sent"]: True,
                fields["failed"]: False,
                "stage": stage,
                "failedAttempts": 0,
                "lastAttemptAt": datetime.now(timezone.utc).isoformat(),
                "nextRetryAt": None,
            })

            log_event(email, "sent", {
                "stage": stage,
                "emailId": result.get("id", "unknown"),
                "subject": subject,
            })

            print(f"  SENT! ID: {result.get('id', 'unknown')}")

            # Mark sequence as started on first email
            if not sub.get("sequenceStarted"):
                sub["sequenceStarted"] = True
                jsonl_write_latest(SUBSCRIBERS_FILE, sub)

        else:
            # FAILURE
            fail_count += 1
            error = result.get("error", "Unknown error")

            seq = get_sequence_status(email)
            failed_attempts = seq.get("failedAttempts", 0) + 1

            next_retry = None
            if failed_attempts <= len(RETRY_DELAYS):
                delay = RETRY_DELAYS[failed_attempts - 1][1]
                next_retry = (datetime.now(timezone.utc) + delay).isoformat()
                delay_name = RETRY_DELAYS[failed_attempts - 1][0]
                print(f"  FAILED ({error}) — attempt {failed_attempts}/{len(RETRY_DELAYS)}, retry in {delay_name}")
            else:
                # Permanently failed
                update_sequence_status(email, {
                    fields["failed"]: True,
                    "stage": f"{stage}_failed",
                    "failedAttempts": failed_attempts,
                    "lastAttemptAt": datetime.now(timezone.utc).isoformat(),
                    "nextRetryAt": None,
                })
                print(f"  PERMANENT FAILURE ({error}) — {failed_attempts} attempts exhausted")
                log_event(email, "permanent_failure", {
                    "stage": stage,
                    "error": error,
                    "attempts": failed_attempts,
                })
                continue  # no further updates needed

            if next_retry:
                update_sequence_status(email, {
                    fields["failed"]: True,
                    fields["sent"]: False,
                    "failedAttempts": failed_attempts,
                    "lastAttemptAt": datetime.now(timezone.utc).isoformat(),
                    "nextRetryAt": next_retry,
                })

            log_event(email, "failed", {
                "stage": stage,
                "error": error,
                "attempt": failed_attempts,
                "maxAttempts": len(RETRY_DELAYS),
                "nextRetryIn": RETRY_DELAYS[failed_attempts - 1][0] if failed_attempts <= len(RETRY_DELAYS) else "none",
            })

    print(f"\n  Done: {sent_count} sent, {fail_count} failed")
    return sent_count, fail_count


def process_failed_queue_recovery():
    """
    One-time recovery: scan all sequence-status records and re-queue
    any that have failedAttempts > 0 but are not yet at max retries and are due.
    """
    sequences = jsonl_read_latest(SEQUENCE_FILE)
    recovered = 0

    for email, seq in sequences.items():
        attempts = seq.get("failedAttempts", 0)
        if attempts == 0:
            continue
        if attempts > len(RETRY_DELAYS):
            continue
        if is_unsubscribed(email):
            continue

        next_retry_str = seq.get("nextRetryAt")
        if next_retry_str:
            next_retry = datetime.fromisoformat(next_retry_str)
            if next_retry.tzinfo is None:
                next_retry = next_retry.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) >= next_retry:
                recovered += 1

    if recovered:
        print(f"  Recovery: {recovered} emails due for retry from failed queue")
    return recovered


def main():
    force = "--force" in sys.argv
    report_only = "--report" in sys.argv
    do_sync = "--sync" in sys.argv

    ensure_dirs()

    if do_sync:
        print("\n--- Syncing from Netlify Blob ---")
        count = sync_subscribers_from_netlify()
        print(f"  Synced {count} new subscribers")

    if report_only:
        print("\n--- Generating Daily Report ---")
        report = generate_daily_report()
        print(json.dumps(report, indent=2, default=str))
        return

    # Check for failed queue recovery
    print("\n--- Checking failed queue for recovery ---")
    process_failed_queue_recovery()

    # Process the queue
    sent, failed = process_queue(force)

    # Generate daily report
    print("\n--- Generating Daily Report ---")
    try:
        report = generate_daily_report()
        print(f"  Total subscribers: {report['totals']['totalSubscribers']}")
        print(f"  Emails sent today: {report['today']['emailsSent']}")
        print(f"  Emails opened today: {report['today']['emailsOpened']}")
    except Exception as e:
        print(f"  Report error: {e}")

    print("\n========== WORKER COMPLETE ==========")
    if sent > 0 or failed > 0:
        print(f"Summary: {sent} sent, {failed} failed")
    else:
        print("Summary: No emails processed")


if __name__ == "__main__":
    main()
