#!/usr/bin/env python3
"""
Audit Trail — Tracks all security-relevant events.

Logs authentication attempts, configuration changes, access events,
and other security-significant operations to an append-only audit log.

Usage:
    python audit_trail.py                          # Show recent audit events
    python audit_trail.py --event <type> <detail>  # Log an audit event
    python audit_trail.py --export                 # Export audit log
    python audit_trail.py --query <key=val>        # Query audit events
"""

import argparse
import json
import sys
import uuid
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
AUDIT_LOG = Path(__file__).parent / "audit-log.jsonl"

# Event types
EVENT_TYPES = [
    "auth_success", "auth_failure", "auth_expired",
    "config_change", "key_rotation", "key_access",
    "file_access", "file_modify",
    "system_start", "system_stop", "system_restart",
    "user_action", "admin_action",
]


def log_event(event_type: str, detail: str, severity: str = "INFO", **kwargs) -> dict:
    """Log an audit event."""
    entry = {
        "id": str(uuid.uuid4())[:12],
        "timestamp": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "type": event_type,
        "severity": severity,
        "detail": detail,
    }
    if kwargs:
        entry["data"] = kwargs

    path = Path(__file__).parent / AUDIT_LOG
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, default=str) + "\n")

    return entry


def query_log(**filters) -> list:
    """Query the audit log by field-value pairs."""
    results = []
    path = Path(__file__).parent / AUDIT_LOG
    if not path.exists():
        return results

    for line in path.read_text(encoding="utf-8").strip().split("\n"):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
            match = True
            for key, value in filters.items():
                if entry.get(key) != value:
                    match = False
                    break
            if match:
                results.append(entry)
        except Exception:
            continue

    return results


def export_log() -> list:
    """Export the full audit log."""
    results = []
    path = Path(__file__).parent / AUDIT_LOG
    if not path.exists():
        return results
    for line in path.read_text(encoding="utf-8").strip().split("\n"):
        if line.strip():
            try:
                results.append(json.loads(line))
            except Exception:
                results.append({"raw": line})
    return results


def show_recent(count: int = 20):
    """Show recent audit events."""
    entries = query_log()
    entries.reverse()
    for entry in entries[:count]:
        ts = entry.get("timestamp", "?")[11:19]
        etype = entry.get("type", "?")
        sev = entry.get("severity", "?")
        detail = entry.get("detail", "")
        print(f"  [{ts}] {sev:5s} {etype:20s} {detail}")


def main():
    parser = argparse.ArgumentParser(description="Audit Trail")
    parser.add_argument("--event", nargs=2, metavar=("TYPE", "DETAIL"), help="Log an audit event")
    parser.add_argument("--severity", type=str, default="INFO", help="Event severity")
    parser.add_argument("--export", action="store_true", help="Export audit log")
    parser.add_argument("--query", type=str, help="Query by key=value")
    args = parser.parse_args()

    if args.event:
        event_type, detail = args.event
        entry = log_event(event_type, detail, severity=args.severity)
        print(json.dumps(entry, indent=2))
        return

    if args.export:
        entries = export_log()
        print(json.dumps(entries, indent=2, default=str))
        return

    if args.query:
        try:
            key, value = args.query.split("=", 1)
            results = query_log(**{key.strip(): value.strip()})
            for r in results:
                print(json.dumps(r))
        except ValueError:
            print("Use --query key=value")
        return

    # Default: show recent
    print(f"\nRecent audit events:")
    show_recent(30)


if __name__ == "__main__":
    main()
