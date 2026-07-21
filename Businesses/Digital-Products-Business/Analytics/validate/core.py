"""Analytics Data Validation — quality gate for analytics store records.

Validates every record in the analytics store for:
  - Required fields (platform, action, timestamp)
  - Platform name normalization (no variant duplicates)
  - Timestamp format validity
  - Action values (must be canonical)
  - Duplicate detection
  - Data freshness

Usage:
    from validate.core import validate_store, print_report
    report = validate_store()
    print_report(report)
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Path to the analytics store
ANALYTICS_DIR = Path(__file__).resolve().parent.parent.parent / "Publishing" / "Analytics-Collector"
STORE_PATH = ANALYTICS_DIR / "analytics-store.json"

VALID_ACTIONS = {"publish_success", "publish_fail", "publish_attempt", "schedule", "log"}
CANONICAL_PLATFORMS = {
    "TikTok", "Pinterest", "Instagram", "Instagram Story", "Instagram Reels",
    "Facebook", "LinkedIn", "X", "Bluesky", "YouTube", "Reddit", "Quora",
    "Medium", "Threads", "System",
}


def load_store(path: Path | None = None) -> dict[str, Any]:
    path = path or STORE_PATH
    if not path.exists():
        return {"records": [], "last_updated": ""}
    return json.loads(path.read_text(encoding="utf-8"))


def validate_store(store: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run all validation checks on the analytics store.

    Returns a structured report dict.
    """
    if store is None:
        store = load_store()

    records = store.get("records", [])
    report: dict[str, Any] = {
        "total_records": len(records),
        "last_updated": store.get("last_updated", "unknown"),
        "checks": {},
        "issues": [],
        "warnings": [],
        "pass": True,
    }

    # ── Check 1: Empty store ──
    if not records:
        report["checks"]["has_data"] = {"pass": False, "detail": "Store has zero records"}
        report["pass"] = False
        return report
    report["checks"]["has_data"] = {"pass": True, "detail": f"{len(records)} records"}

    # ── Check 2: Required fields ──
    missing_fields: dict[str, int] = Counter()
    for i, r in enumerate(records):
        for field in ("platform", "action", "timestamp"):
            if not r.get(field):
                missing_fields[field] += 1
    if missing_fields:
        report["checks"]["required_fields"] = {
            "pass": False,
            "detail": {k: f"{v} records missing '{k}'" for k, v in missing_fields.items()},
        }
        report["issues"].append(f"{sum(missing_fields.values())} records have missing required fields")
        report["pass"] = False
    else:
        report["checks"]["required_fields"] = {"pass": True, "detail": "All records have required fields"}

    # ── Check 3: Platform normalization ──
    raw_platforms = Counter(r.get("platform", "") for r in records)
    non_canonical = {p: c for p, c in raw_platforms.items() if p not in CANONICAL_PLATFORMS}
    if non_canonical:
        report["checks"]["platform_normalization"] = {
            "pass": False,
            "detail": f"{len(non_canonical)} non-canonical platform names: {dict(non_canonical)}",
        }
        for p, c in non_canonical.items():
            report["warnings"].append(f"Platform '{p}' ({c} records) is not canonical")
        report["pass"] = False
    else:
        report["checks"]["platform_normalization"] = {
            "pass": True,
            "detail": f"All {len(raw_platforms)} platforms are canonical",
        }

    # ── Check 4: Action values ──
    raw_actions = Counter(r.get("action", "") for r in records)
    invalid_actions = {a: c for a, c in raw_actions.items() if a not in VALID_ACTIONS}
    if invalid_actions:
        report["checks"]["action_values"] = {
            "pass": False,
            "detail": f"Invalid actions: {dict(invalid_actions)}",
        }
        for a, c in invalid_actions.items():
            report["issues"].append(f"Action '{a}' ({c} records) is not a valid action")
        report["pass"] = False
    else:
        report["checks"]["action_values"] = {"pass": True, "detail": "All actions are valid"}

    # ── Check 5: Timestamp format ──
    bad_timestamps = 0
    for r in records:
        ts = r.get("timestamp", "")
        if ts and not _is_valid_iso(ts):
            bad_timestamps += 1
    if bad_timestamps:
        report["checks"]["timestamp_format"] = {
            "pass": False,
            "detail": f"{bad_timestamps} records with invalid timestamps",
        }
        report["issues"].append(f"{bad_timestamps} records have malformed timestamps")
        report["pass"] = False
    else:
        report["checks"]["timestamp_format"] = {"pass": True, "detail": "All timestamps are valid ISO 8601"}

    # ── Check 6: Duplicate detection ──
    dedup_keys = Counter(
        (r.get("post_id", ""), r.get("action", ""), r.get("timestamp", ""))
        for r in records
    )
    duplicates = {k: c for k, c in dedup_keys.items() if c > 1}
    if duplicates:
        total_dupes = sum(c - 1 for c in duplicates.values())
        report["checks"]["duplicates"] = {
            "pass": False,
            "detail": f"{total_dupes} duplicate records ({len(duplicates)} duplicate keys)",
        }
        report["warnings"].append(f"Found {total_dupes} duplicate records")
        report["pass"] = False
    else:
        report["checks"]["duplicates"] = {"pass": True, "detail": "No duplicates found"}

    # ── Check 7: Data freshness ──
    timestamps = [
        r.get("timestamp", "") for r in records if r.get("timestamp")
    ]
    if timestamps:
        timestamps.sort(reverse=True)
        latest_ts = timestamps[0]
        try:
            dt = _parse_iso(latest_ts)
            age = datetime.now(timezone.utc) - dt
            hours_old = age.total_seconds() / 3600
            if hours_old > 48:
                report["checks"]["freshness"] = {
                    "pass": False,
                    "detail": f"Most recent record is {hours_old:.0f} hours old ({latest_ts})",
                }
                report["warnings"].append(f"Data is {hours_old:.0f} hours stale")
            else:
                report["checks"]["freshness"] = {
                    "pass": True,
                    "detail": f"Most recent record is {hours_old:.1f} hours old ({latest_ts})",
                }
        except (ValueError, TypeError):
            report["checks"]["freshness"] = {"pass": False, "detail": "Could not parse latest timestamp"}

    # ── Summary ──
    report["total_issues"] = len(report["issues"])
    report["total_warnings"] = len(report["warnings"])
    report["platforms_found"] = dict(raw_platforms.most_common())
    report["actions_found"] = dict(raw_actions.most_common())

    return report


def _is_valid_iso(ts: str) -> bool:
    try:
        _parse_iso(ts)
        return True
    except (ValueError, TypeError):
        return False


def _parse_iso(s: str) -> datetime:
    s = s.replace("Z", "+00:00")
    return datetime.fromisoformat(s)


def print_report(report: dict[str, Any]) -> None:
    """Print a readable validation report."""
    status = "✅ PASS" if report["pass"] else "❌ FAIL"
    print(f"{'='*60}")
    print(f"  ANALYTICS VALIDATION REPORT")
    print(f"{'='*60}")
    print(f"  Status: {status}")
    print(f"  Records: {report['total_records']}")
    print(f"  Last updated: {report['last_updated']}")
    print(f"  Issues: {report['total_issues']}  Warnings: {report['total_warnings']}")
    print(f"{'='*60}")

    for check_name, check in sorted(report.get("checks", {}).items()):
        icon = "✅" if check["pass"] else "❌"
        print(f"  {icon} {check_name}: {check['detail']}")

    if report.get("issues"):
        print(f"\n  ── Issues ──")
        for issue in report["issues"]:
            print(f"    ⛔ {issue}")

    if report.get("warnings"):
        print(f"\n  ── Warnings ──")
        for warn in report["warnings"]:
            print(f"    ⚠️  {warn}")

    if report.get("platforms_found"):
        print(f"\n  ── Platforms ──")
        for p, c in report["platforms_found"].items():
            print(f"    {p}: {c}")

    print(f"{'='*60}\n")


if __name__ == "__main__":
    report = validate_store()
    print_report(report)
    sys.exit(0 if report["pass"] else 1)
