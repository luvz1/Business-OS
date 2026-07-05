"""Analytics Consumer — Performance Tracking & Feedback Loop.

Consumes pipeline publish results and feeds them into the CSV analytics system.
Closes the loop from published content → performance metrics → strategy insight.

Integration with Scripts/analytics.py for CSV persistence and insight generation.

Usage:
    from analytics_consumer import AnalyticsConsumer

    consumer = AnalyticsConsumer()
    consumer.log_publish({
        "platform": "tiktok",
        "topic": "Nervous System Regulation",
        "hook": "...",
        "video_path": "...",
    })
    insights = consumer.generate_insights()
"""

from __future__ import annotations

import csv
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, REPORTS_DIR, now_iso, short_id, call_llm, safe

# ── Paths ──────────────────────────────────────────────────────────────────────

# Use the analytics CSV from the existing analytics system
ANALYTICS_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent / "Analytics"
PERFORMANCE_CSV = ANALYTICS_DIR / "content-performance.csv"
LIVE_METRICS_JSON = ANALYTICS_DIR / "live-metrics.json"
FEEDBACK_REPORTS_DIR = REPORTS_DIR / "analytics-feedback"
FEEDBACK_REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# ── CSV Headers (mirrors Scripts/analytics.py PERFORMANCE_HEADERS) ──────────────

PERFORMANCE_HEADERS = [
    "date", "platform", "content_type", "hook", "technique", "goal",
    "pain", "desired_outcome", "views", "saves", "ctr", "comments",
    "clicks", "sales", "revenue", "notes",
]

# ── Metrics thresholds for sending feedback back to the pipeline ───────────────

FEEDBACK_THRESHOLDS = {
    "views_min": 100,         # Below this → "low reach" alert
    "ctr_min": 0.03,          # Below this → "weak hook/cta" alert
    "saves_min": 10,          # Below this → "low value signal" alert
    "sales_min": 1,           # Below this for product content → "no conversion" alert
}


class AnalyticsConsumer:
    """Logs pipeline publish results to analytics and generates feedback.

    Integrates with the existing Scripts/analytics.py system through the
    shared CSV format. Also maintains a live-metrics JSON for quick system
    health checks.
    """

    def __init__(self):
        self.id = short_id()
        self.log_entries: list[dict] = []
        self._ensure_csv()

    # ── Public API ──────────────────────────────────────────────────────────────

    def log_publish(self, result: dict) -> dict:
        """Log a publish result to the analytics CSV.

        Args:
            result: Publish result dict from PublishingBridge or pipeline run.
                    Expected keys: platform, content_type, hook, status, post_id,
                                   topic, video_path, content, etc.

        Returns:
            Feedback dict with suggestions for improvement, or empty dict if
            no feedback yet (metrics are zero because nothing is published).
        """
        content = result.get("content", {}) or result
        platform = result.get("platform", "unknown")
        content_type = result.get("content_type", "educational")
        hook = content.get("hook", content.get("hook_preview", "")) or result.get("hook", "")

        # Look up the technique/goal/pain from content if available
        technique = result.get("technique", "") or content.get("technique", "")
        goal = result.get("goal", "") or content.get("goal", "")
        pain = result.get("pain", "") or content.get("pain", "")

        # Build the CSV row
        row = {
            "date": now_iso()[:10],  # YYYY-MM-DD
            "platform": platform,
            "content_type": content_type,
            "hook": hook[:120] if hook else "",
            "technique": technique,
            "goal": goal,
            "pain": pain,
            "desired_outcome": content.get("outcome", ""),
            "views": 0,
            "saves": 0,
            "ctr": 0.0,
            "comments": 0,
            "clicks": 0,
            "sales": 0,
            "revenue": 0.0,
            "notes": f"Published via Content Factory pipeline | post_id={result.get('post_id', 'N/A')}",
        }

        # Append to CSV
        self._append_row(row)

        # Store in memory
        self.log_entries.append(row)

        print(f"[ANALYTICS] Logged publish to {platform}: \"{row['hook'][:50]}...\"")

        # Return content feedback (empty for initial log — no metrics yet)
        return self._generate_initial_feedback(row)

    def log_performance(
        self,
        platform: str,
        content_type: str,
        hook: str,
        views: int = 0,
        saves: int = 0,
        ctr: float = 0.0,
        comments: int = 0,
        clicks: int = 0,
        sales: int = 0,
        revenue: float = 0.0,
        **extra,
    ) -> None:
        """Log performance metrics manually (e.g., after checking analytics).

        This is called later when real metrics come in from the platform.
        """
        row = {
            "date": now_iso()[:10],
            "platform": platform,
            "content_type": content_type,
            "hook": hook[:120] if hook else "",
            "technique": extra.get("technique", ""),
            "goal": extra.get("goal", ""),
            "pain": extra.get("pain", ""),
            "desired_outcome": extra.get("outcome", ""),
            "views": views,
            "saves": saves,
            "ctr": ctr,
            "comments": comments,
            "clicks": clicks,
            "sales": sales,
            "revenue": revenue,
            "notes": extra.get("notes", ""),
        }
        self._append_row(row)
        self.log_entries.append(row)
        self._update_live_metrics(platform)

    def generate_insights(self) -> dict:
        """Generate insights from logged performance data.

        Reads the CSV and produces:
          - Best-performing platforms by views/saves/CTR
          - Best-performing hooks
          - Best-performing content types
          - Recommendations for next content batch

        Returns dict with insights, or empty if no data.
        """
        try:
            rows = self._read_csv()
        except (FileNotFoundError, csv.Error):
            return {"insights": [], "note": "No performance data yet."}

        if not rows:
            return {"insights": [], "note": "No performance data yet."}

        # Aggregate by platform
        platform_stats: dict[str, dict] = {}
        for row in rows:
            plat = row.get("platform", "unknown")
            if plat not in platform_stats:
                platform_stats[plat] = {"views": 0, "saves": 0, "comments": 0,
                                         "clicks": 0, "sales": 0, "revenue": 0.0, "count": 0}
            s = platform_stats[plat]
            s["views"] += int(row.get("views", 0) or 0)
            s["saves"] += int(row.get("saves", 0) or 0)
            s["comments"] += int(row.get("comments", 0) or 0)
            s["clicks"] += int(row.get("clicks", 0) or 0)
            s["sales"] += int(row.get("sales", 0) or 0)
            s["revenue"] += float(row.get("revenue", 0) or 0)
            s["count"] += 1

        # Calculate averages
        for plat, stats in platform_stats.items():
            stats["avg_views"] = stats["views"] / max(stats["count"], 1)
            stats["avg_saves"] = stats["saves"] / max(stats["count"], 1)

        # Best hook by views
        best_hook = max(rows, key=lambda r: int(r.get("views", 0) or 0)) if rows else {}

        insights = {
            "total_publishes": len(rows),
            "platform_stats": platform_stats,
            "best_hook": {
                "text": best_hook.get("hook", "")[:80],
                "views": best_hook.get("views", 0),
                "platform": best_hook.get("platform", ""),
            },
            "recommendations": self._generate_recommendations(rows, platform_stats),
            "generated_at": now_iso(),
        }

        return insights

    def generate_feedback_report(self) -> str:
        """Generate a markdown feedback report and save it to disk."""
        insights = self.generate_insights()
        timestamp = now_iso().replace(":", "-")

        lines = [
            f"# Analytics Feedback Report",
            f"> Generated: {now_iso()}",
            f"",
            f"## Overview",
            f"",
            f"- **Total publishes logged:** {insights.get('total_publishes', 0)}",
            f"- **Platforms active:** {len(insights.get('platform_stats', {}))}",
            f"",
        ]

        # Platform breakdown
        lines.append(f"## Platform Performance")
        lines.append(f"")
        lines.append(f"| Platform | Publishes | Total Views | Avg Views | Total Saves | Total Sales | Revenue |")
        lines.append(f"|----------|-----------|-------------|-----------|-------------|-------------|---------|")
        for plat, stats in sorted(insights.get("platform_stats", {}).items()):
            lines.append(
                f"| {plat} | {stats['count']} | {stats['views']} | "
                f"{stats.get('avg_views', 0):.0f} | {stats['saves']} | "
                f"{stats['sales']} | ${stats['revenue']:.2f} |"
            )

        # Recommendations
        lines.append(f"")
        lines.append(f"## Recommendations")
        lines.append(f"")
        for rec in insights.get("recommendations", []):
            lines.append(f"- **{rec.get('type', '')}:** {rec.get('message', '')}")

        lines.append(f"")
        lines.append(f"---")
        lines.append(f"*Report generated by AnalyticsConsumer ({self.id})*")

        report = "\n".join(lines)
        report_path = FEEDBACK_REPORTS_DIR / f"feedback-{timestamp}.md"
        report_path.write_text(report, encoding="utf-8")
        print(f"[ANALYTICS] Feedback report saved: {report_path}")

        return report

    # ── Feedback Loop ──────────────────────────────────────────────────────────

    def _generate_initial_feedback(self, row: dict) -> dict:
        """Generate initial content feedback (before real metrics arrive)."""
        # Without real metrics, give qualitative feedback based on content
        hook_length = len(row.get("hook", ""))
        has_technique = bool(row.get("technique"))
        has_pain = bool(row.get("pain"))

        suggestions = []
        if hook_length < 10:
            suggestions.append("Hook too short — test longer hooks for better stop-scroll")
        elif hook_length > 120:
            suggestions.append("Hook may be too long for short-form platforms")
        if not has_technique:
            suggestions.append("Add a recognized technique (e.g., 'physiological sigh') for authority")
        if not has_pain:
            suggestions.append("Explicitly name the pain point in content")

        return {
            "feedback_type": "initial",
            "suggestions": suggestions,
            "hook_length": hook_length,
        }

    def _generate_recommendations(
        self, rows: list[dict], platform_stats: dict
    ) -> list[dict]:
        """Generate actionable recommendations from performance data."""
        recommendations = []

        for plat, stats in platform_stats.items():
            if stats["count"] >= 3 and stats.get("avg_views", 0) < FEEDBACK_THRESHOLDS["views_min"]:
                recommendations.append({
                    "type": "low_reach",
                    "platform": plat,
                    "message": f"Content on {plat} averaging {stats['avg_views']:.0f} views — "
                               f"review hooks and posting times. Target >{FEEDBACK_THRESHOLDS['views_min']}.",
                })

        # Find top content types
        type_stats: dict[str, dict] = {}
        for row in rows:
            ct = row.get("content_type", "unknown")
            if ct not in type_stats:
                type_stats[ct] = {"views": 0, "count": 0}
            type_stats[ct]["views"] += int(row.get("views", 0) or 0)
            type_stats[ct]["count"] += 1

        if type_stats:
            best_type = max(type_stats.items(), key=lambda x: x[1]["views"])
            recommendations.append({
                "type": "content_type_performance",
                "message": f"Best performing content type: '{best_type[0]}' "
                           f"({best_type[1]['views']} total views across "
                           f"{best_type[1]['count']} posts). Consider increasing production.",
            })

        return recommendations

    # ── CSV Persistence ────────────────────────────────────────────────────────

    def _ensure_csv(self):
        """Create the CSV with headers if it doesn't exist."""
        PERFORMANCE_CSV.parent.mkdir(parents=True, exist_ok=True)
        if not PERFORMANCE_CSV.exists():
            with open(PERFORMANCE_CSV, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(PERFORMANCE_HEADERS)
            print(f"[ANALYTICS] Created performance CSV: {PERFORMANCE_CSV}")

    def _append_row(self, row: dict):
        """Append a row to the performance CSV."""
        try:
            with open(PERFORMANCE_CSV, "a", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=PERFORMANCE_HEADERS)
                writer.writerow(row)
        except OSError as e:
            print(f"[ANALYTICS] Failed to write CSV: {e}")

    def _read_csv(self) -> list[dict]:
        """Read all rows from the performance CSV."""
        rows = []
        with open(PERFORMANCE_CSV, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
        return rows

    # ── Live Metrics ──────────────────────────────────────────────────────────

    def _update_live_metrics(self, platform: str):
        """Increment live metrics JSON with a new publish."""
        try:
            if LIVE_METRICS_JSON.exists():
                metrics = json.loads(LIVE_METRICS_JSON.read_text(encoding="utf-8"))
            else:
                metrics = {
                    "timestamp": now_iso(),
                    "date": now_iso()[:10],
                    "posts": {"today": 0, "all_time": 0, "by_platform": {}},
                }
        except (json.JSONDecodeError, OSError):
            metrics = {
                "timestamp": now_iso(),
                "date": now_iso()[:10],
                "posts": {"today": 0, "all_time": 0, "by_platform": {}},
            }

        metrics["timestamp"] = now_iso()
        metrics["date"] = now_iso()[:10]
        metrics["posts"]["all_time"] = metrics["posts"].get("all_time", 0) + 1

        by_platform: dict = metrics["posts"].get("by_platform", {})
        by_platform[platform] = by_platform.get(platform, 0) + 1
        metrics["posts"]["by_platform"] = by_platform

        # Check if today's date matches to count today properly
        today = now_iso()[:10]
        if metrics.get("date") == today:
            metrics["posts"]["today"] = sum(by_platform.values())  # rough
        else:
            metrics["posts"]["today"] = 1

        try:
            LIVE_METRICS_JSON.write_text(
                json.dumps(metrics, indent=2), encoding="utf-8"
            )
        except OSError as e:
            print(f"[ANALYTICS] Failed to update live metrics: {e}")


# ── CLI Entry Point ────────────────────────────────────────────────────────────

def main():
    """CLI entry point for testing."""
    import argparse

    parser = argparse.ArgumentParser(description="Analytics Consumer")
    parser.add_argument("--action", choices=["log", "insights", "report", "metrics"],
                        default="insights")
    parser.add_argument("--platform", default="tiktok")
    parser.add_argument("--hook", default="Test hook from CLI")
    args = parser.parse_args()

    consumer = AnalyticsConsumer()

    if args.action == "log":
        result = consumer.log_publish({
            "platform": args.platform,
            "content_type": "educational",
            "hook": args.hook,
            "status": "published",
            "post_id": "test-001",
        })
        print(f"Logged: {result}")
    elif args.action == "insights":
        insights = consumer.generate_insights()
        print(json.dumps(insights, indent=2))
    elif args.action == "report":
        report = consumer.generate_feedback_report()
        print(report[:500])
        print(f"\n... (full report saved to {FEEDBACK_REPORTS_DIR})")
    elif args.action == "metrics":
        consumer._update_live_metrics(args.platform)
        print(f"Updated live metrics for {args.platform}")


if __name__ == "__main__":
    main()
