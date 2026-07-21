"""Analytics Event System — structured event log for analytics pipeline.

Every significant action (ingestion, KPI generation, validation, alerts,
dashboard generation) emits an event. Events are consumed by:
  - Anomaly detection (spikes in failure rates)
  - Alerts    (trigger thresholds)
  - Funnels   (track conversion through stages)
  - Auditing  (see what happened when)

Event schema:
  {
    "event_id":   "evt_<uuid>",
    "source":     "pipeline | validation | anomaly | alert | funnel",
    "type":       "ingestion.complete | kpi.generated | alert.triggered | ...",
    "timestamp":  "2026-07-20T15:00:00Z",
    "data":       { ... },       # event-specific payload
    "severity":   "info | warn | error | critical"
  }
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

EVENTS_DIR = Path(__file__).resolve().parent
EVENTS_FILE = EVENTS_DIR / "events.jsonl"

SEVERITY_ORDER = {"info": 0, "warn": 1, "error": 2, "critical": 3}


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def emit(
    source: str,
    event_type: str,
    data: dict[str, Any] | None = None,
    severity: str = "info",
) -> dict[str, Any]:
    """Emit an analytics event.

    Args:
        source: Component that generated the event (pipeline, validation, etc.)
        event_type: Dot-notation type (ingestion.complete, kpi.generated, ...)
        data: Event-specific payload dict
        severity: info | warn | error | critical

    Returns: The event dict
    """
    event = {
        "event_id": f"evt_{uuid.uuid4().hex[:12]}",
        "source": source,
        "type": event_type,
        "timestamp": now_iso(),
        "data": data or {},
        "severity": severity if severity in SEVERITY_ORDER else "info",
    }
    try:
        EVENTS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(EVENTS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
    except OSError:
        pass  # Non-fatal: events are written to the events file, but
              # failing silently is acceptable
    return event


def list_events(
    source: str | None = None,
    event_type: str | None = None,
    severity: str | None = None,
    limit: int = 100,
    since: str | None = None,
) -> list[dict[str, Any]]:
    """List events, optionally filtered.

    Args:
        source: Filter by source component
        event_type: Filter by event type (prefix match, e.g. "ingestion" matches "ingestion.complete")
        severity: Filter by minimum severity (includes all >= this level)
        limit: Max events to return
        since: ISO timestamp — only events after this time
    """
    if not EVENTS_FILE.exists():
        return []

    events: list[dict[str, Any]] = []
    try:
        with open(EVENTS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except OSError:
        return []

    # Apply filters
    if source:
        events = [e for e in events if e.get("source") == source]
    if event_type:
        events = [e for e in events if e.get("type", "").startswith(event_type)]
    if severity:
        min_level = SEVERITY_ORDER.get(severity, 0)
        events = [e for e in events if SEVERITY_ORDER.get(e.get("severity", "info"), 0) >= min_level]
    if since:
        events = [e for e in events if e.get("timestamp", "") >= since]

    events.sort(key=lambda e: e.get("timestamp", ""), reverse=True)
    return events[:limit]


def count_by_type(limit: int = 20) -> dict[str, int]:
    """Count events grouped by type."""
    if not EVENTS_FILE.exists():
        return {}
    from collections import Counter
    counts: Counter = Counter()
    try:
        with open(EVENTS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    event = json.loads(line)
                    counts[event.get("type", "unknown")] += 1
                except json.JSONDecodeError:
                    continue
    except OSError:
        pass
    return dict(counts.most_common(limit))


def clear_events() -> int:
    """Delete all events. Returns number of cleared events."""
    count = 0
    if EVENTS_FILE.exists():
        try:
            with open(EVENTS_FILE, "r") as f:
                count = sum(1 for _ in f if _.strip())
            EVENTS_FILE.write_text("")
        except OSError:
            pass
    return count


def get_stats() -> dict[str, Any]:
    """Get event system statistics."""
    if not EVENTS_FILE.exists():
        return {"total_events": 0, "sources": {}, "severity_breakdown": {}}
    total = 0
    from collections import Counter
    sources: Counter = Counter()
    severities: Counter = Counter()
    try:
        with open(EVENTS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    event = json.loads(line)
                    total += 1
                    sources[event.get("source", "unknown")] += 1
                    severities[event.get("severity", "info")] += 1
                except json.JSONDecodeError:
                    continue
    except OSError:
        pass
    return {
        "total_events": total,
        "sources": dict(sources.most_common()),
        "severity_breakdown": dict(severities.most_common()),
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Analytics Event System")
    parser.add_argument("--list", action="store_true", help="List recent events")
    parser.add_argument("--stats", action="store_true", help="Show event stats")
    parser.add_argument("--source", help="Filter by source")
    parser.add_argument("--type", help="Filter by event type")
    parser.add_argument("--severity", help="Filter by minimum severity")
    parser.add_argument("--limit", type=int, default=20, help="Max events to show")
    parser.add_argument("--emit", help="Emit a test event (provide type)")
    parser.add_argument("--data", help="JSON data for test event")
    parser.add_argument("--clear", action="store_true", help="Clear all events")

    args = parser.parse_args()
    if args.emit:
        data = json.loads(args.data) if args.data else {}
        evt = emit("cli", args.emit, data)
        print(f"Emitted: {evt['event_id']} ({evt['type']})")
    elif args.list:
        events = list_events(args.source, args.type, args.severity, args.limit)
        print(f"Events ({len(events)}):")
        for e in events:
            print(f"  [{e['severity'].upper():8}] {e['timestamp'][:19]}  {e['type']}  ({e['source']})")
            if e["data"]:
                print(f"    data: {json.dumps(e['data'], default=str)}")
    elif args.stats:
        stats = get_stats()
        print(json.dumps(stats, indent=2))
    elif args.clear:
        n = clear_events()
        print(f"Cleared {n} events")
    else:
        parser.print_help()
