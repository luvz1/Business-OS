#!/usr/bin/env python3
"""
sync_from_netlify.py — Sync subscribers and events from Netlify Blob → local JSONL.

Bridge between the Netlify serverless functions (capture-email.js, track-event.js)
and the local Python email queue worker (email_queue_worker.py).

Usage:
    python Scripts/sync_from_netlify.py              # Sync both leads and events
    python Scripts/sync_from_netlify.py --leads-only  # Only sync subscriber leads
    python Scripts/sync_from_netlify.py --events-only # Only sync tracking events
    python Scripts/sync_from_netlify.py --watch       # Run continuously (sync every 60s)
"""

import sys
import os
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from email_lib import (
    REPO_ROOT, NETLIFY_SITE_ID, LEADS_DIR,
    SUBSCRIBERS_FILE, EVENTS_FILE,
    jsonl_append, jsonl_read_latest, jsonl_read_all,
    log_event, ensure_dirs,
)

BLOB_STORE_LEADS = "leads"
BLOB_STORE_EVENTS = "events"


def netlify_api(endpoint: str, method: str = "GET") -> dict:
    """Call Netlify REST API."""
    cmd = ["npx", "netlify", "api", endpoint, "--json"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0 and result.stdout.strip():
            return json.loads(result.stdout)
        else:
            if result.stderr:
                print(f"  [!] API error: {result.stderr[:200]}")
            return {}
    except Exception as e:
        print(f"  [!] API exception: {e}")
        return {}


def list_blobs(store_name: str) -> list:
    """List all blobs in a Netlify Blob store."""
    endpoint = f"sites/{NETLIFY_SITE_ID}/blobs/{store_name}?prefix="
    result = netlify_api(endpoint)
    if not result:
        return []
    # API response may have 'blobs' key or be an array
    blobs = result if isinstance(result, list) else result.get("blobs", [])
    if not blobs and isinstance(result, dict):
        # Try alternate response shape
        blobs = result.get("keys", [])
    return blobs


def read_blob(store_name: str, key: str) -> dict:
    """Read a single blob's content."""
    endpoint = f"sites/{NETLIFY_SITE_ID}/blobs/{store_name}/{key}"
    result = netlify_api(endpoint)
    return result if isinstance(result, dict) else {}


def sync_leads() -> int:
    """Sync subscriber leads from Netlify Blob to local subscribers.jsonl.
    Returns number of new leads synced."""
    print("\n--- Syncing Subscriber Leads ---")
    blobs = list_blobs(BLOB_STORE_LEADS)
    print(f"  Found {len(blobs)} leads in Netlify Blob store '{BLOB_STORE_LEADS}'")

    existing = jsonl_read_latest(SUBSCRIBERS_FILE)
    new_count = 0
    update_count = 0

    for blob in blobs:
        key = None
        if isinstance(blob, dict):
            key = blob.get("key", "")
        # If blobs don't have keys, try reading all
        if not key:
            continue

        data = read_blob(BLOB_STORE_LEADS, key)
        if not data:
            continue

        email = data.get("email", key)
        if not email:
            continue

        # Determine if new or existing
        if email not in existing:
            # New subscriber
            subscriber = {
                "email": email,
                "firstName": data.get("firstName", email.split("@")[0]),
                "source": data.get("source", "netlify-blob-sync"),
                "capturedAt": data.get("capturedAt", datetime.now(timezone.utc).isoformat()),
                "status": data.get("status", "active"),
                "sequenceStarted": False,
            }
            jsonl_append(SUBSCRIBERS_FILE, subscriber)
            log_event(email, "captured", {"source": "netlify-blob-sync"})
            new_count += 1
        else:
            # Update status if changed
            remote_status = data.get("status", "active")
            if remote_status != existing[email].get("status"):
                existing[email]["status"] = remote_status
                jsonl_append(SUBSCRIBERS_FILE, existing[email])
                update_count += 1

    print(f"  Result: {new_count} new, {update_count} updated")
    return new_count


def sync_events() -> int:
    """Sync tracking events from Netlify Blob to local email-events.jsonl.
    Returns number of new events synced."""
    print("\n--- Syncing Tracking Events ---")
    blobs = list_blobs(BLOB_STORE_EVENTS)
    print(f"  Found {len(blobs)} events in Netlify Blob store '{BLOB_STORE_EVENTS}'")

    existing_events = jsonl_read_all(EVENTS_FILE)
    existing_keys = set()
    for ev in existing_events:
        # Use timestamp+email+event as dedup key
        dedup_key = f"{ev.get('email')}_{ev.get('timestamp')}_{ev.get('event')}"
        existing_keys.add(dedup_key)

    new_count = 0

    for blob in blobs:
        key = None
        if isinstance(blob, dict):
            key = blob.get("key", "")
        if not key:
            continue

        data = read_blob(BLOB_STORE_EVENTS, key)
        if not data:
            continue

        email = data.get("email", "")
        if not email:
            continue

        dedup_key = f"{data.get('email')}_{data.get('timestamp')}_{data.get('event')}"
        if dedup_key in existing_keys:
            continue

        # New event — write it
        event_record = {
            "email": email,
            "event": data.get("event", "unknown"),
            "details": {
                k: v for k, v in data.items()
                if k not in ("email", "event", "timestamp", "ip", "userAgent", "referer")
            },
            "timestamp": data.get("timestamp", datetime.now(timezone.utc).isoformat()),
        }

        # Add request metadata if present
        for field in ("ip", "userAgent", "referer", "url"):
            if data.get(field):
                event_record["details"][field] = data[field]

        jsonl_append(EVENTS_FILE, event_record)
        new_count += 1

    print(f"  Result: {new_count} new events synced")
    return new_count


def main():
    args = sys.argv[1:]
    leads_only = "--leads-only" in args
    events_only = "--events-only" in args
    watch = "--watch" in args

    ensure_dirs()

    if watch:
        print(f"=== Netlify Blob Sync Watch Mode ===")
        print(f"Checking every 60 seconds. Press Ctrl+C to stop.\n")
        cycle = 0
        while True:
            cycle += 1
            print(f"\n[Cycle {cycle}] {datetime.now(timezone.utc).isoformat()}")
            if not events_only:
                sync_leads()
            if not leads_only:
                sync_events()
            time.sleep(60)
    else:
        print(f"=== Netlify Blob Sync ===")
        if not events_only:
            sync_leads()
        if not leads_only:
            sync_events()
        print("\nSync complete.")


if __name__ == "__main__":
    main()
