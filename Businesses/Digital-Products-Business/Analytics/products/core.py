"""Product Analytics — tracks product performance metrics.

Monitors product-related publishing activity: product launches,
updates, and sales-related content performance.

Usage:
    from products.core import ProductAnalytics
    pa = ProductAnalytics()
    report = pa.analyze()
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
STORE_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector" / "analytics-store.json"
PRODUCTS_DIR = ROOT / "Analytics" / "products"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


class ProductAnalytics:
    """Product performance analysis from publishing data."""

    def __init__(self, store_path: Path | None = None):
        self.store_path = store_path or STORE_PATH

    def analyze(self, store: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze product-related publishing."""
        if store is None:
            store = load_json(self.store_path) or {"records": []}
        records = store.get("records", [])

        # ── Product-related posts (from metadata or content_type) ──
        product_records = [
            r for r in records
            if r.get("metadata", {}).get("product_id")
            or r.get("content_type") in ("product", "promotion", "offer")
        ]

        platform_counts: dict[str, int] = defaultdict(int)
        for r in product_records:
            platform_counts[r.get("platform", "unknown")] += 1

        # Recent product posts (last 30)
        recent = product_records[-30:] if product_records else []

        return {
            "generated_at": now_iso(),
            "total_product_posts": len(product_records),
            "by_platform": dict(platform_counts),
            "recent_count": len(recent),
            "note": "Product analytics available when records include product_id in metadata",
        }

    def save_report(self, report: dict[str, Any] | None = None) -> Path:
        """Save product analytics report."""
        if report is None:
            report = self.analyze()

        PRODUCTS_DIR.mkdir(parents=True, exist_ok=True)
        path = PRODUCTS_DIR / f"products-{datetime.now().strftime('%Y-%m-%d')}.json"
        path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return path


if __name__ == "__main__":
    pa = ProductAnalytics()
    report = pa.analyze()
    pa.save_report(report)
    print(f"Product Analytics:")
    print(f"  Total product posts: {report['total_product_posts']}")
    print(f"  Platforms: {', '.join(f'{k}={v}' for k, v in report['by_platform'].items())}")
