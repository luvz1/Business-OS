"""Content Analytics — measures content publishing performance.

Tracks which content types and topics perform best
across platforms, showing success rates by content category.

Usage:
    from content.core import ContentAnalytics
    ca = ContentAnalytics()
    report = ca.analyze()
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
STORE_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector" / "analytics-store.json"
CONTENT_DIR = ROOT / "Analytics" / "content"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


class ContentAnalytics:
    """Content performance analysis."""

    def __init__(self, store_path: Path | None = None):
        self.store_path = store_path or STORE_PATH

    def analyze(self, store: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze content performance from store records."""
        if store is None:
            store = load_json(self.store_path) or {"records": []}
        records = store.get("records", [])

        # ── Action breakdown ──
        action_counts: dict[str, int] = defaultdict(int)
        for r in records:
            action_counts[r.get("action", "unknown")] += 1

        # ── Daily volume ──
        daily_volume: dict[str, int] = defaultdict(int)
        for r in records:
            day = r.get("timestamp", "")[:10]
            if day:
                daily_volume[day] += 1

        # ── Recent days (last 7) ──
        recent_days = sorted(daily_volume.keys())[-7:]

        # ── Post metadata stats (from post_id prefix or content_type if present) ──
        content_types: dict[str, int] = defaultdict(int)
        for r in records:
            ctype = r.get("content_type") or r.get("metadata", {}).get("content_type") or "unknown"
            content_types[ctype] += 1

        total = len(records)

        return {
            "generated_at": now_iso(),
            "total_records": total,
            "action_breakdown": dict(action_counts),
            "daily_volume": {d: daily_volume[d] for d in recent_days},
            "content_types": dict(content_types),
        }

    def save_report(self, report: dict[str, Any] | None = None) -> Path:
        """Save content analytics report."""
        if report is None:
            report = self.analyze()

        CONTENT_DIR.mkdir(parents=True, exist_ok=True)
        path = CONTENT_DIR / f"content-{datetime.now().strftime('%Y-%m-%d')}.json"
        path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return path


if __name__ == "__main__":
    ca = ContentAnalytics()
    report = ca.analyze()
    ca.save_report(report)
    print(f"Content Analytics:")
    print(f"  Total records: {report['total_records']}")
    print(f"  Actions: {', '.join(f'{k}={v}' for k, v in report['action_breakdown'].items())}")
    print(f"  Content types: {', '.join(f'{k}={v}' for k, v in report['content_types'].items())}")
