"""Marketing Analytics — tracks publishing performance by platform.

Provides per-platform metrics (volume, success rate, trends)
to inform marketing channel strategy.

Usage:
    from marketing.core import MarketingAnalytics
    ma = MarketingAnalytics()
    report = ma.analyze()
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
STORE_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector" / "analytics-store.json"
MARKETING_DIR = ROOT / "Analytics" / "marketing"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


class MarketingAnalytics:
    """Platform-level marketing performance analysis."""

    def __init__(self, store_path: Path | None = None):
        self.store_path = store_path or STORE_PATH

    def analyze(self, store: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze marketing performance per platform."""
        if store is None:
            store = load_json(self.store_path) or {"records": []}
        records = store.get("records", [])

        # ── Volume by platform ──
        platform_data: dict[str, dict[str, int]] = defaultdict(
            lambda: {"total": 0, "success": 0, "fail": 0, "attempt": 0}
        )
        for r in records:
            plat = r.get("platform", "unknown")
            action = r.get("action", "")
            platform_data[plat]["total"] += 1
            if action == "publish_success":
                platform_data[plat]["success"] += 1
            elif action == "publish_fail":
                platform_data[plat]["fail"] += 1
            elif action == "publish_attempt":
                platform_data[plat]["attempt"] += 1

        # ── Ranked performance ──
        ranked = []
        for plat, d in platform_data.items():
            success_rate = round(d["success"] / max(d["total"], 1) * 100, 1)
            ranked.append({
                "platform": plat,
                "total": d["total"],
                "success": d["success"],
                "fail": d["fail"],
                "success_rate": success_rate,
                "share": round(d["total"] / max(len(records), 1) * 100, 1),
            })

        ranked.sort(key=lambda x: x["total"], reverse=True)

        # ── Top platforms ──
        top_platforms = [p["platform"] for p in ranked[:3]] if ranked else []

        return {
            "generated_at": now_iso(),
            "total_posts": len(records),
            "platforms_used": len(platform_data),
            "top_platforms": top_platforms,
            "platforms": ranked,
        }

    def save_report(self, report: dict[str, Any] | None = None) -> Path:
        """Save marketing analytics report."""
        if report is None:
            report = self.analyze()

        MARKETING_DIR.mkdir(parents=True, exist_ok=True)
        path = MARKETING_DIR / f"marketing-{datetime.now().strftime('%Y-%m-%d')}.json"
        path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return path


if __name__ == "__main__":
    ma = MarketingAnalytics()
    report = ma.analyze()
    ma.save_report(report)
    print(f"Marketing Analytics:")
    print(f"  Total posts: {report['total_posts']}")
    print(f"  Platforms used: {report['platforms_used']}")
    print(f"  Top platforms: {', '.join(report['top_platforms'])}")
    for p in report["platforms"][:5]:
        print(f"  {p['platform']}: {p['total']} posts, {p['success_rate']}% success")
