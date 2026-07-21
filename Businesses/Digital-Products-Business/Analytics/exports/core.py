"""Analytics Exports — export analytics data to various formats.

Supports:
  - CSV export of analytics records
  - JSON export of summarized analytics
  - Summary text report

Usage:
    from exports.core import AnalyticsExporter
    exporter = AnalyticsExporter()
    exporter.export_csv()
    exporter.export_json()
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
STORE_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector" / "analytics-store.json"
EXPORTS_DIR = ROOT / "Analytics" / "exports"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


class AnalyticsExporter:
    """Export analytics data in various formats."""

    def __init__(self, store_path: Path | None = None):
        self.store_path = store_path or STORE_PATH

    def load_store(self) -> dict[str, Any]:
        return load_json(self.store_path) or {"records": []}

    def export_csv(self, output_path: Path | None = None) -> Path:
        """Export analytics records as CSV."""
        store = self.load_store()
        records = store.get("records", [])

        if not output_path:
            EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
            output_path = EXPORTS_DIR / f"analytics-export-{datetime.now().strftime('%Y-%m-%d')}.csv"

        if not records:
            # Write header-only CSV
            output_path.write_text("timestamp,platform,action,post_id\n", encoding="utf-8")
            return output_path

        fields = ["timestamp", "platform", "action", "post_id"]
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            for r in records:
                writer.writerow(r)

        print(f"  CSV export: {output_path} ({len(records)} rows)")
        return output_path

    def export_json(self, output_path: Path | None = None) -> Path:
        """Export summarized analytics as a flat JSON file."""
        store = self.load_store()
        records = store.get("records", [])

        summary = {
            "exported_at": now_iso(),
            "total_records": len(records),
            "records": records,
        }

        if not output_path:
            EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
            output_path = EXPORTS_DIR / f"analytics-export-{datetime.now().strftime('%Y-%m-%d')}.json"

        output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"  JSON export: {output_path} ({len(records)} records)")
        return output_path

    def generate_summary_report(self) -> str:
        """Generate a plain-text summary report."""
        store = self.load_store()
        records = store.get("records", [])

        total = len(records)
        successes = sum(1 for r in records if r.get("action") == "publish_success")
        failures = sum(1 for r in records if r.get("action") == "publish_fail")
        rate = round(successes / max(total, 1) * 100, 1)

        platform_counts = defaultdict(int)
        for r in records:
            platform_counts[r.get("platform", "unknown")] += 1

        lines = [
            "=" * 50,
            "  ANALYTICS SUMMARY REPORT",
            "=" * 50,
            f"  Generated: {now_iso()[:19]}",
            f"  Total records: {total}",
            f"  Successes: {successes}",
            f"  Failures: {failures}",
            f"  Success rate: {rate}%",
            "",
            "  By Platform:",
        ]

        for plat, count in sorted(platform_counts.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"    {plat}: {count}")

        lines.append("=" * 50)
        return "\n".join(lines)

    def save_summary_report(self) -> Path:
        """Save summary report to disk."""
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        path = EXPORTS_DIR / f"analytics-summary-{datetime.now().strftime('%Y-%m-%d')}.txt"
        report = self.generate_summary_report()
        path.write_text(report, encoding="utf-8")
        print(f"  Summary report: {path}")
        return path


if __name__ == "__main__":
    exporter = AnalyticsExporter()
    exporter.export_csv()
    exporter.export_json()
    exporter.save_summary_report()
    print("\nExports complete.")
