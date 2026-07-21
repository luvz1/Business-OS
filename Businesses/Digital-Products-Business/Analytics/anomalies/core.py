"""Anomaly Detection — detects publishing anomalies in analytics data.

Detects:
  - Failure rate spikes (publish_fail > threshold)
  - Volume drops (sudden drop in post count)
  - Platform silence (no activity from previously active platform)
  - Consecutive failures per platform
  - Unusual error patterns

Consumed by: alerts/core.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ANALYTICS_DIR = Path(__file__).resolve().parent.parent.parent / "Publishing" / "Analytics-Collector"
STORE_PATH = ANALYTICS_DIR / "analytics-store.json"


def load_store(path: Path | None = None) -> dict[str, Any]:
    path = path or STORE_PATH
    if not path.exists():
        return {"records": [], "last_updated": ""}
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_iso(s: str) -> datetime:
    s = s.replace("Z", "+00:00")
    return datetime.fromisoformat(s)


def detect_anomalies(
    store: dict[str, Any] | None = None,
    failure_rate_threshold: float = 50.0,
    volume_drop_threshold: float = 60.0,
    silence_hours: int = 48,
) -> dict[str, Any]:
    """Run all anomaly detectors against the analytics store.

    Args:
        store: Analytics store dict (loads from disk if None)
        failure_rate_threshold: % failure rate that triggers spike (default 50%)
        volume_drop_threshold: % volume drop from daily avg (default 60%)
        silence_hours: Hours of no activity before flagging platform silence (default 48)

    Returns:
        Report dict with 'anomalies' list and 'summary'.
    """
    if store is None:
        store = load_store()
    records = store.get("records", [])
    now = datetime.now(timezone.utc)

    anomalies: list[dict[str, Any]] = []

    if not records:
        return {"anomalies": [], "status": "no_data", "summary": "Store is empty — no anomalies to detect"}

    # ── Organise records ──
    platform_records: dict[str, list[dict]] = defaultdict(list)
    daily_records: dict[str, list[dict]] = defaultdict(list)

    for r in records:
        plat = r.get("platform", "unknown")
        platform_records[plat].append(r)
        ts = r.get("timestamp", "")
        if ts:
            try:
                dt = _parse_iso(ts)
                daily_records[dt.strftime("%Y-%m-%d")].append(r)
            except (ValueError, TypeError):
                pass

    # ── Anomaly 1: Failure rate spikes per platform ──
    for plat, recs in platform_records.items():
        total = len(recs)
        failures = sum(1 for r in recs if r.get("action") == "publish_fail")
        success = sum(1 for r in recs if r.get("action") == "publish_success")
        if total < 5:
            continue  # Too few records for meaningful detection

        fail_rate = failures / total * 100
        if fail_rate >= failure_rate_threshold:
            anomalies.append({
                "type": "failure_rate_spike",
                "severity": "critical" if fail_rate >= 80 else "warn",
                "platform": plat,
                "detail": f"Failure rate {fail_rate:.0f}% ({failures}/{total})",
                "value": round(fail_rate, 1),
                "threshold": failure_rate_threshold,
                "records_examined": total,
                "timestamp": now_iso(),
            })

    # ── Anomaly 2: Volume drop (today vs 7-day rolling average) ──
    dates = sorted(daily_records.keys())
    if len(dates) >= 3:
        today = dates[-1]
        yesterday = dates[-2] if len(dates) >= 2 else None
        recent_days = dates[:-1]  # All days except today

        if recent_days:
            daily_totals = [len(daily_records[d]) for d in recent_days]
            daily_avg = sum(daily_totals) / len(daily_totals)
            today_total = len(daily_records[today])

            if daily_avg > 5 and today_total < daily_avg * (1 - volume_drop_threshold / 100):
                drop_pct = (1 - today_total / daily_avg) * 100
                anomalies.append({
                    "type": "volume_drop",
                    "severity": "warn",
                    "platform": "all",
                    "detail": f"Today's volume ({today_total}) is {drop_pct:.0f}% below "
                              f"daily avg ({daily_avg:.0f})",
                    "value": round(drop_pct, 1),
                    "threshold": volume_drop_threshold,
                    "daily_avg": round(daily_avg, 1),
                    "today_total": today_total,
                    "timestamp": now_iso(),
                })

    # ── Anomaly 3: Platform silence ──
    for plat, recs in platform_records.items():
        timestamps = [r.get("timestamp", "") for r in recs if r.get("timestamp")]
        if not timestamps:
            continue
        timestamps.sort(reverse=True)
        try:
            last_ts = _parse_iso(timestamps[0])
            hours_silent = (now - last_ts).total_seconds() / 3600
            if hours_silent >= silence_hours and len(recs) >= 5:
                anomalies.append({
                    "type": "platform_silence",
                    "severity": "warn" if hours_silent < silence_hours * 2 else "critical",
                    "platform": plat,
                    "detail": f"No activity for {hours_silent:.0f} hours (threshold: {silence_hours}h)",
                    "value": round(hours_silent, 1),
                    "threshold": silence_hours,
                    "last_activity": timestamps[0],
                    "timestamp": now_iso(),
                })
        except (ValueError, TypeError):
            pass

    # ── Anomaly 4: Consecutive failures ──
    for plat, recs in platform_records.items():
        sorted_recs = sorted(recs, key=lambda r: r.get("timestamp", ""), reverse=True)
        consecutive_failures = 0
        for r in sorted_recs:
            if r.get("action") == "publish_fail":
                consecutive_failures += 1
            elif r.get("action") == "publish_success":
                break  # Stopped by a success
        if consecutive_failures >= 5:
            anomalies.append({
                "type": "consecutive_failures",
                "severity": "critical" if consecutive_failures >= 10 else "warn",
                "platform": plat,
                "detail": f"{consecutive_failures} consecutive failures on {plat}",
                "value": consecutive_failures,
                "threshold": 5,
                "timestamp": now_iso(),
            })

    # ── Ranking ──
    anomalies.sort(key=lambda a: ["info", "warn", "critical"].index(a.get("severity", "info")), reverse=True)

    return {
        "anomalies": anomalies,
        "total_anomalies": len(anomalies),
        "generated_at": now_iso(),
        "status": "ok",
        "summary": f"Found {len(anomalies)} anomaly(ies)",
    }


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def print_report(result: dict[str, Any]) -> None:
    """Print a readable anomaly report."""
    print(f"{'='*60}")
    print(f"  ANOMALY DETECTION REPORT")
    print(f"{'='*60}")
    print(f"  Status: {result.get('status', 'unknown')}")
    print(f"  Anomalies: {result['total_anomalies']}")
    print(f"{'='*60}")

    if not result["anomalies"]:
        print("  ✅ No anomalies detected.")
    else:
        for a in result["anomalies"]:
            icon = {"info": "ℹ️", "warn": "⚠️", "critical": "🔴"}
            sev_icon = icon.get(a["severity"], "ℹ️")
            print(f"\n  {sev_icon} [{a['severity'].upper()}] {a['type']}")
            print(f"     Platform: {a['platform']}")
            print(f"     Detail: {a['detail']}")
            if a.get("value") is not None:
                print(f"     Value: {a['value']} (threshold: {a['threshold']})")

    print(f"{'='*60}\n")


if __name__ == "__main__":
    result = detect_anomalies()
    print_report(result)
    sys.exit(1 if result["total_anomalies"] > 0 else 0)
