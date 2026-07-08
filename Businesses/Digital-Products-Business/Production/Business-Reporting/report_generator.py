"""Report Generator — Unified business reporting engine.

Aggregates data from all existing analytics sources into structured reports
for daily, weekly, monthly, and executive consumption.

Data sources:
  - Analytics/kpi-YYYY-MM-DD.json          — Daily KPI snapshots
  - Analytics/kpi-history.json             — KPI trend data
  - Analytics/live-metrics.json            — Live system health
  - Analytics/content-memory.json           — Content factory performance
  - Analytics/revenue/revenue-dashboard-*.json  — Revenue data
  - Analytics/revenue/email-sales-stats.json    — Part 11 email/sales export
  - Analytics/revenue/publishing-stats.json     — Part 10 publishing export

Usage:
    from report_generator import ReportGenerator

    gen = ReportGenerator()
    daily = gen.daily_summary()
    weekly = gen.weekly_report()
    monthly = gen.monthly_review()
    executive = gen.executive_snapshot()
"""

from __future__ import annotations

import json
import logging
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent  # Business-OS
ANALYTICS_DIR = ROOT / "Analytics"
REVENUE_DIR = ANALYTICS_DIR / "revenue"
REPORTS_DIR = ANALYTICS_DIR / "reports"
DAILY_REPORTS_DIR = REPORTS_DIR / "daily"
WEEKLY_REPORTS_DIR = REPORTS_DIR / "weekly"
MONTHLY_REPORTS_DIR = REPORTS_DIR / "monthly"

for d in [DAILY_REPORTS_DIR, WEEKLY_REPORTS_DIR, MONTHLY_REPORTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── Data Source Reader ─────────────────────────────────────────────────────────

def _read_json(path: Path) -> Optional[dict]:
    """Safely read a JSON file, returning None if it doesn't exist or is invalid."""
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        logger.warning(f"Failed to parse {path}")
        return None


def _read_jsonl(path: Path) -> list[dict]:
    """Read a JSONL file into a list of dicts."""
    if not path.exists():
        return []
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return records


def _date_range(days: int) -> list[str]:
    """Return a list of date strings from `days` ago to today."""
    today = datetime.now(timezone.utc)
    return [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(days - 1, -1, -1)]


# ── Report Generator ───────────────────────────────────────────────────────────

class ReportGenerator:
    """Central business reporting engine.

    Aggregates data from across the Business-OS analytics ecosystem
    and produces structured reports in multiple formats.
    """

    def __init__(self):
        self._today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        self._now = datetime.now(timezone.utc).isoformat()

    # ── Data Collection ─────────────────────────────────────────────────────

    def _collect_kpi_data(self, days: int = 30) -> list[dict]:
        """Collect daily KPI snapshots for the last N days."""
        kpis = []
        for date in _date_range(days):
            kpi_file = ANALYTICS_DIR / f"kpi-{date}.json"
            data = _read_json(kpi_file)
            if data:
                kpis.append(data)
        return kpis

    def _collect_revenue_data(self, days: int = 30) -> list[dict]:
        """Collect daily revenue dashboards for the last N days."""
        revenues = []
        for date in _date_range(days):
            rev_file = REVENUE_DIR / f"revenue-dashboard-{date}.json"
            data = _read_json(rev_file)
            if data:
                revenues.append(data)
        return revenues

    def _collect_part10_data(self) -> Optional[dict]:
        """Collect publishing stats from Part 10 if available."""
        return _read_json(REVENUE_DIR / "publishing-stats.json")

    def _collect_part11_data(self) -> Optional[dict]:
        """Collect email/sales stats from Part 11 if available."""
        return _read_json(REVENUE_DIR / "email-sales-stats.json")

    # ── Core Aggregation ────────────────────────────────────────────────────

    def _aggregate(self, days: int = 30) -> dict:
        """Aggregate all available data into a structured snapshot.

        Args:
            days: Number of days to look back.

        Returns:
            Unified data dict with all available metrics.
        """
        kpis = self._collect_kpi_data(days)
        revenues = self._collect_revenue_data(days)
        live = _read_json(ANALYTICS_DIR / "live-metrics.json")
        kpi_history = _read_json(ANALYTICS_DIR / "kpi-history.json") or []
        content_memory = _read_json(ANALYTICS_DIR / "content-memory.json")
        latest_revenue = _read_json(REVENUE_DIR / "latest-revenue.json")
        publishing_stats = self._collect_part10_data()
        email_sales_stats = self._collect_part11_data()

        return {
            "generated_at": self._now,
            "period_days": days,
            "date_range": {
                "start": (datetime.now(timezone.utc) - timedelta(days=days - 1)).strftime("%Y-%m-%d"),
                "end": self._today,
            },
            "kpis": kpis,
            "kpi_history": kpi_history if isinstance(kpi_history, list) else [kpi_history] if kpi_history else [],
            "revenues": revenues,
            "latest_revenue": latest_revenue or {},
            "live_metrics": live or {},
            "content_memory": content_memory or {},
            "publishing": publishing_stats or {},
            "email_sales": email_sales_stats or {},
        }

    # ── KPIs ────────────────────────────────────────────────────────────────

    def _compute_kpis(self, data: dict) -> dict:
        """Compute derived KPIs from aggregated data."""
        kpis = data.get("kpis", [])
        revenues = data.get("revenues", [])
        live = data.get("live_metrics", {})

        # Queue metrics (from KPI files)
        queue_totals = [k.get("queue", {}).get("total", 0) for k in kpis if k.get("queue")]
        current_queue = queue_totals[-1] if queue_totals else 0
        avg_queue = round(sum(queue_totals) / len(queue_totals), 1) if queue_totals else 0
        queue_trend = (
            "increasing" if len(queue_totals) >= 7 and queue_totals[-1] > queue_totals[-7]
            else "decreasing" if len(queue_totals) >= 7 and queue_totals[-1] < queue_totals[-7]
            else "stable"
        )

        # Orchestrator metrics
        days_run = [k.get("orchestrator", {}).get("days_run", 0) for k in kpis if k.get("orchestrator")]
        current_days_run = days_run[-1] if days_run else live.get("orchestrator", {}).get("days_run", 0)
        automation_streak = max(days_run) if days_run else 0

        # Revenue metrics
        revenue_totals = [
            r.get("metrics", {}).get("total_revenue", 0)
            for r in revenues
            if r.get("metrics")
        ]
        total_revenue = revenue_totals[-1] if revenue_totals else 0
        weekly_revenue = sum(
            r.get("metrics", {}).get("week_revenue", 0)
            for r in revenues[-7:]
            if r.get("metrics")
        )
        monthly_revenue = sum(
            r.get("metrics", {}).get("month_revenue", 0)
            for r in revenues[-30:]
            if r.get("metrics")
        )
        sales_count = sum(
            r.get("metrics", {}).get("total_sales", 0)
            for r in revenues
            if r.get("metrics")
        )
        aov = round(total_revenue / sales_count, 2) if sales_count else 0.0

        # Sales trend
        if len(revenues) >= 7:
            week_ago = sum(r.get("metrics", {}).get("total_revenue", 0) for r in revenues[-14:-7])
            recent_week = sum(r.get("metrics", {}).get("total_revenue", 0) for r in revenues[-7:])
            revenue_change_pct = round(
                ((recent_week - week_ago) / week_ago * 100) if week_ago else 0, 1
            )
        else:
            revenue_change_pct = 0.0

        # Publishing metrics (from Part 10)
        pub = data.get("publishing", {})
        pub_emails = pub.get("stats", {}) if isinstance(pub, dict) else {}
        total_publishes = pub_emails.get("total", 0) if isinstance(pub_emails, dict) else 0

        # Email metrics (from Part 11)
        es = data.get("email_sales", {})
        emails = es.get("emails", {}) if isinstance(es, dict) else {}
        email_sent = emails.get("sent", 0) if isinstance(emails, dict) else 0
        email_success = emails.get("success_rate", 0) if isinstance(emails, dict) else 0

        # Content memory metrics
        cm = data.get("content_memory", {})
        quality_iterations = cm.get("learning_iterations", 0) if isinstance(cm, dict) else 0
        hooks_count = len(cm.get("hooks_used", [])) if isinstance(cm, dict) else 0
        themes_count = len(cm.get("themes_covered", [])) if isinstance(cm, dict) else 0

        return {
            "current_queue": current_queue,
            "avg_queue": avg_queue,
            "queue_trend": queue_trend,
            "automation_streak": automation_streak,
            "current_days_run": current_days_run,
            "total_revenue": round(total_revenue, 2),
            "weekly_revenue": round(weekly_revenue, 2),
            "monthly_revenue": round(monthly_revenue, 2),
            "total_sales": sales_count,
            "aov": aov,
            "revenue_trend_pct": revenue_change_pct,
            "total_publishes": total_publishes,
            "email_sent": email_sent,
            "email_success_rate": email_success,
            "content_iterations": quality_iterations,
            "hooks_generated": hooks_count,
            "themes_covered": themes_count,
            "data_completeness": self._score_completeness(data),
        }

    def _score_completeness(self, data: dict) -> dict:
        """Score data completeness across sources."""
        return {
            "kpis": len(data.get("kpis", [])) > 0,
            "revenues": len(data.get("revenues", [])) > 0,
            "live_metrics": bool(data.get("live_metrics", {})),
            "kpi_history": bool(data.get("kpi_history", [])),
            "content_memory": bool(data.get("content_memory", {})),
            "publishing_stats": bool(data.get("publishing", {})),
            "email_sales_stats": bool(data.get("email_sales", {})),
            "available_sources": sum([
                len(data.get("kpis", [])) > 0,
                len(data.get("revenues", [])) > 0,
                bool(data.get("live_metrics", {})),
                bool(data.get("kpi_history", [])),
                bool(data.get("content_memory", {})),
                bool(data.get("publishing", {})),
                bool(data.get("email_sales", {})),
            ]),
            "total_possible": 7,
        }

    # ── Report Generation ───────────────────────────────────────────────────

    def daily_summary(self) -> dict:
        """Generate a daily business summary report.

        Aggregates today's numbers from all available sources
        into a concise daily snapshot.
        """
        data = self._aggregate(days=30)
        kpis = self._compute_kpis(data)
        live = data.get("live_metrics", {})

        # Today's specific metrics from live metrics
        today_posts = live.get("posts", {}).get("today", 0) if isinstance(live.get("posts"), dict) else 0
        today_queue = live.get("queue", {}).get("total", 0) if isinstance(live.get("queue"), dict) else 0
        today_orch = live.get("orchestrator", {}).get("today_status", "N/A") if isinstance(live.get("orchestrator"), dict) else "N/A"

        # Revenue from latest dashboard
        latest_rev = data.get("latest_revenue", {})
        today_revenue = latest_rev.get("today_revenue", 0) if isinstance(latest_rev, dict) else 0
        today_sales = latest_rev.get("today_sales", 0) if isinstance(latest_rev, dict) else 0

        # Platform breakdown from live metrics
        platform_breakdown = {}
        queue_data = live.get("queue", {}) if isinstance(live, dict) else {}
        if isinstance(queue_data, dict):
            by_platform = queue_data.get("by_platform", {})
            if isinstance(by_platform, dict):
                platform_breakdown = by_platform

        # KPI history for trends
        kpi_history = data.get("kpi_history", [])
        recent_history = kpi_history[-14:] if len(kpi_history) > 14 else kpi_history

        # Content memory highlights
        cm = data.get("content_memory", {})
        quality_history = cm.get("quality_history", []) if isinstance(cm, dict) else []

        report = {
            "report_type": "daily_summary",
            "generated_at": self._now,
            "date": self._today,
            "highlights": {
                "status": "operational" if today_posts >= 0 else "unknown",
                "queue_health": "healthy" if today_queue <= 50 else "elevated" if today_queue <= 100 else "high",
                "orchestrator": today_orch,
                "data_sources": kpis.get("data_completeness", {}),
            },
            "today": {
                "queue_items": today_queue,
                "posts_published": today_posts,
                "revenue": round(today_revenue, 2),
                "sales": today_sales,
                "automation_days_run": kpis.get("current_days_run", 0),
                "platform_breakdown": platform_breakdown,
            },
            "rolling_metrics": {
                "avg_queue_7d": kpis.get("avg_queue", 0),
                "queue_trend": kpis.get("queue_trend", "stable"),
                "automation_streak": kpis.get("automation_streak", 0),
                "total_revenue": kpis.get("total_revenue", 0),
                "weekly_revenue": kpis.get("weekly_revenue", 0),
                "monthly_revenue": kpis.get("monthly_revenue", 0),
                "total_sales": kpis.get("total_sales", 0),
                "aov": kpis.get("aov", 0),
                "revenue_trend_pct": kpis.get("revenue_trend_pct", 0),
            },
            "content": {
                "iterations": kpis.get("content_iterations", 0),
                "hooks_generated": kpis.get("hooks_generated", 0),
                "themes_covered": kpis.get("themes_covered", 0),
                "total_publishes": kpis.get("total_publishes", 0),
                "email_sent": kpis.get("email_sent", 0),
            },
            "recent_history": recent_history,
            "quality_history": quality_history,
        }

        # Persist
        self._save_report("daily", report)
        return report

    def weekly_report(self) -> dict:
        """Generate a weekly business performance report.

        Covers the last 7 days with deeper analysis on trends,
        content output, revenue performance, and platform health.
        """
        data = self._aggregate(days=14)  # Look back 14 days for comparison
        kpis = self._compute_kpis(data)

        # Revenue trends for the week
        revenues = data.get("revenues", [])
        week_revenues = revenues[-7:] if len(revenues) >= 7 else revenues
        revenue_daily = [
            {
                "date": r.get("generated_at", "")[:10] if r.get("generated_at") else "",
                "revenue": r.get("metrics", {}).get("today_revenue", 0) if isinstance(r.get("metrics"), dict) else 0,
                "sales": r.get("metrics", {}).get("today_sales", 0) if isinstance(r.get("metrics"), dict) else 0,
            }
            for r in week_revenues
        ]

        # KPI trends for the week
        kpis_data = data.get("kpis", [])[-7:] if len(data.get("kpis", [])) >= 7 else data.get("kpis", [])
        queue_by_day = [
            {
                "date": k.get("date", ""),
                "queue_total": k.get("queue", {}).get("total", 0) if isinstance(k.get("queue"), dict) else 0,
                "orchestrator_completed": k.get("orchestrator", {}).get("today_completed", 0) if isinstance(k.get("orchestrator"), dict) else 0,
            }
            for k in kpis_data
        ]

        # Platform distribution (latest snapshot)
        live = data.get("live_metrics", {})
        queue = live.get("queue", {}) if isinstance(live, dict) else {}
        platform_dist = queue.get("by_platform", {}) if isinstance(queue, dict) else {}

        report = {
            "report_type": "weekly_performance",
            "generated_at": self._now,
            "week_ending": self._today,
            "period": {
                "start": (datetime.now(timezone.utc) - timedelta(days=6)).strftime("%Y-%m-%d"),
                "end": self._today,
            },
            "summary": {
                "total_revenue": kpis.get("weekly_revenue", 0),
                "total_sales": kpis.get("total_sales", 0),
                "aov": kpis.get("aov", 0),
                "avg_daily_queue": kpis.get("avg_queue", 0),
                "automation_days": kpis.get("current_days_run", 0),
                "revenue_vs_prior_week_pct": kpis.get("revenue_trend_pct", 0),
            },
            "revenue_trend": {
                "daily": revenue_daily,
                "total": kpis.get("weekly_revenue", 0),
                "month_to_date": kpis.get("monthly_revenue", 0),
                "trend": kpis.get("revenue_trend_pct", 0),
            },
            "operations": {
                "queue_trend": queue_by_day,
                "current_platform_distribution": platform_dist if isinstance(platform_dist, dict) else {},
                "automation_streak": kpis.get("automation_streak", 0),
            },
            "content": {
                "iterations": kpis.get("content_iterations", 0),
                "hooks_generated": kpis.get("hooks_generated", 0),
                "themes_covered": kpis.get("themes_covered", 0),
                "total_publishes": kpis.get("total_publishes", 0),
                "email_sent": kpis.get("email_sent", 0),
            },
        }

        # Include Part 10/11 data if available
        pub = data.get("publishing", {})
        if pub:
            report["publishing"] = pub.get("stats", pub)
        es = data.get("email_sales", {})
        if es:
            report["email_sales"] = es.get("emails", es)

        self._save_report("weekly", report)
        return report

    def monthly_review(self) -> dict:
        """Generate a comprehensive monthly business review.

        Covers the last 30 days with full analysis across all dimensions:
        revenue, operations, content production, system health, growth.
        """
        data = self._aggregate(days=60)  # Look back 60 days for comparison
        kpis = self._compute_kpis(data)

        # Revenue analysis
        revenues = data.get("revenues", [])
        monthly_revenues = revenues[-30:] if len(revenues) >= 30 else revenues

        previous_month = revenues[-60:-30] if len(revenues) >= 60 else []

        current_month_total = sum(
            r.get("metrics", {}).get("today_revenue", 0)
            for r in monthly_revenues
            if isinstance(r.get("metrics"), dict)
        )
        previous_month_total = sum(
            r.get("metrics", {}).get("today_revenue", 0)
            for r in previous_month
            if isinstance(r.get("metrics"), dict)
        )
        revenue_growth_pct = round(
            ((current_month_total - previous_month_total) / previous_month_total * 100)
            if previous_month_total else 0, 1
        )

        current_month_sales = sum(
            r.get("metrics", {}).get("today_sales", 0)
            for r in monthly_revenues
            if isinstance(r.get("metrics"), dict)
        )

        # KPI trend analysis (30-day)
        kpi_history = data.get("kpi_history", [])
        monthly_kpis = [k for k in kpi_history if k.get("date", "") >= self._today[:7]] if kpi_history else []

        daily_kpi_data = data.get("kpis", [])[-30:] if len(data.get("kpis", [])) >= 30 else data.get("kpis", [])

        # Automation reliability
        total_expected_phases = len(daily_kpi_data) * 9  # 9 phases expected per day
        total_completed = sum(
            k.get("orchestrator", {}).get("today_completed", 0) if isinstance(k.get("orchestrator"), dict) else 0
            for k in daily_kpi_data
        )
        automation_reliability = round(
            (total_completed / total_expected_phases * 100) if total_expected_phases else 0, 1
        )

        # Platform distribution over time
        platform_totals: dict[str, int] = defaultdict(int)
        for k in daily_kpi_data:
            queue_data = k.get("queue", {}) if isinstance(k, dict) else {}
            if isinstance(queue_data, dict):
                by_platform = queue_data.get("by_platform", {})
                if isinstance(by_platform, dict):
                    for platform, count in by_platform.items():
                        platform_totals[platform] += count

        total_platform = sum(platform_totals.values()) or 1

        report = {
            "report_type": "monthly_review",
            "generated_at": self._now,
            "month": self._today[:7],
            "period": {
                "start": (datetime.now(timezone.utc) - timedelta(days=29)).strftime("%Y-%m-%d"),
                "end": self._today,
            },
            "executive_summary": {
                "total_revenue": round(current_month_total, 2),
                "total_sales": current_month_sales,
                "revenue_growth_pct": revenue_growth_pct,
                "aov": kpis.get("aov", 0),
                "automation_reliability_pct": automation_reliability,
                "current_queue": kpis.get("current_queue", 0),
                "data_sources_available": kpis.get("data_completeness", {}).get("available_sources", 0),
            },
            "revenue": {
                "current_month": round(current_month_total, 2),
                "previous_month": round(previous_month_total, 2),
                "growth_pct": revenue_growth_pct,
                "total_sales": current_month_sales,
                "aov": kpis.get("aov", 0),
                "daily_breakdown": [
                    {
                        "date": r.get("generated_at", "")[:10] if r.get("generated_at") else "",
                        "revenue": r.get("metrics", {}).get("today_revenue", 0) if isinstance(r.get("metrics"), dict) else 0,
                        "sales": r.get("metrics", {}).get("today_sales", 0) if isinstance(r.get("metrics"), dict) else 0,
                    }
                    for r in monthly_revenues
                ],
            },
            "operations": {
                "automation_days_run": kpis.get("current_days_run", 0),
                "automation_reliability_pct": automation_reliability,
                "avg_daily_queue": kpis.get("avg_queue", 0),
                "queue_trend": kpis.get("queue_trend", "stable"),
                "platform_distribution": {
                    platform: {
                        "count": count,
                        "pct": round(count / total_platform * 100, 1),
                    }
                    for platform, count in sorted(platform_totals.items(), key=lambda x: -x[1])
                },
            },
            "content_production": {
                "learning_iterations": kpis.get("content_iterations", 0),
                "hooks_generated": kpis.get("hooks_generated", 0),
                "themes_covered": kpis.get("themes_covered", 0),
                "total_publishes": kpis.get("total_publishes", 0),
                "email_sent": kpis.get("email_sent", 0),
            },
            "growth_metrics": {
                "revenue_growth_pct": revenue_growth_pct,
                "automation_streak": kpis.get("automation_streak", 0),
                "data_completeness": kpis.get("data_completeness", {}),
            },
            "recommendations": self._generate_recommendations(kpis),
        }

        # Include Part 10/11 data if available
        pub = data.get("publishing", {})
        if pub:
            report["publishing"] = pub
        es = data.get("email_sales", {})
        if es:
            report["email_sales"] = es

        self._save_report("monthly", report)
        return report

    def executive_snapshot(self) -> dict:
        """Generate an executive-level snapshot for CEO/Strategy agents.

        Concise, high-level metrics with alerts and recommendations.
        """
        data = self._aggregate(days=30)
        kpis = self._compute_kpis(data)
        live = data.get("live_metrics", {})

        # Determine overall health
        queue_ok = kpis.get("current_queue", 0) <= 50
        revenue_ok = kpis.get("weekly_revenue", 0) > 0
        automation_ok = kpis.get("automation_streak", 0) > 0
        data_ok = kpis.get("data_completeness", {}).get("available_sources", 0) >= 4

        health_issues = []
        if not queue_ok:
            health_issues.append("Queue elevated — needs processing")
        if not revenue_ok:
            health_issues.append("No revenue detected this period")
        if not automation_ok:
            health_issues.append("Automation not running")
        if not data_ok:
            health_issues.append("Limited data sources available")

        report = {
            "report_type": "executive_snapshot",
            "generated_at": self._now,
            "date": self._today,
            "health": {
                "overall": "healthy" if len(health_issues) == 0 else "attention" if len(health_issues) <= 2 else "critical",
                "indicators": {
                    "queue": "healthy" if queue_ok else "elevated",
                    "revenue": "active" if revenue_ok else "inactive",
                    "automation": "running" if automation_ok else "stopped",
                    "data": "adequate" if data_ok else "limited",
                },
                "issues": health_issues,
            },
            "key_metrics": {
                "total_revenue": kpis.get("total_revenue", 0),
                "weekly_revenue": kpis.get("weekly_revenue", 0),
                "monthly_revenue": kpis.get("monthly_revenue", 0),
                "total_sales": kpis.get("total_sales", 0),
                "aov": kpis.get("aov", 0),
                "revenue_trend": f"{kpis.get('revenue_trend_pct', 0):+.1f}% vs prior week",
                "automation_streak": f"{kpis.get('automation_streak', 0)} days",
                "current_queue": kpis.get("current_queue", 0),
            },
            "alerts": [
                {
                    "type": "info" if not issue.startswith("No revenue") else "warning",
                    "message": issue,
                }
                for issue in health_issues
            ],
            "recommendations": self._generate_recommendations(kpis),
        }

        # System status
        orch = live.get("orchestrator", {}) if isinstance(live, dict) else {}
        report["system_status"] = {
            "orchestrator": orch.get("today_status", "N/A") if isinstance(orch, dict) else "N/A",
            "last_run": orch.get("last_run", "N/A") if isinstance(orch, dict) else "N/A",
        }

        if isinstance(live, dict):
            mcp_status = live.get("mcp", {})
            if isinstance(mcp_status, dict):
                report["system_status"]["mcp"] = {
                    name: info.get("status", "unknown") if isinstance(info, dict) else "unknown"
                    for name, info in mcp_status.items()
                }

        self._save_report("daily", report)
        return report

    # ── Recommendations ─────────────────────────────────────────────────────

    @staticmethod
    def _generate_recommendations(kpis: dict) -> list[dict]:
        """Generate actionable recommendations based on KPI analysis."""
        recommendations = []

        if kpis.get("current_queue", 0) > 75:
            recommendations.append({
                "priority": "high",
                "area": "operations",
                "action": "Queue is elevated. Process pending content to reduce backlog.",
                "metric": f"Queue: {kpis.get('current_queue', 0)} items",
            })

        if kpis.get("revenue_trend_pct", 0) < -20:
            recommendations.append({
                "priority": "high",
                "area": "revenue",
                "action": "Revenue declining. Review sales funnel and content publishing cadence.",
                "metric": f"Revenue change: {kpis.get('revenue_trend_pct', 0)}%",
            })

        if kpis.get("content_iterations", 0) == 0:
            recommendations.append({
                "priority": "medium",
                "area": "content",
                "action": "No content iterations recorded. Run Content Factory pipeline to generate new content.",
                "metric": "Iterations: 0",
            })

        if kpis.get("email_sent", 0) == 0:
            recommendations.append({
                "priority": "low",
                "area": "email",
                "action": "Email pipeline not yet active. Set up sequence processing or onboard first customers.",
                "metric": "Emails sent: 0",
            })

        if not kpis.get("data_completeness", {}).get("publishing_stats", False):
            recommendations.append({
                "priority": "low",
                "area": "integration",
                "action": "Publishing stats not yet exported. Run 'python cli.py export' from Publishing-Execution-Manager.",
                "metric": "Missing: publishing-stats.json",
            })

        if not kpis.get("data_completeness", {}).get("email_sales_stats", False):
            recommendations.append({
                "priority": "low",
                "area": "integration",
                "action": "Email/Sales stats not yet exported. Run 'python cli.py export' from Email-Sales-Pipeline.",
                "metric": "Missing: email-sales-stats.json",
            })

        return recommendations

    # ── Persistence ─────────────────────────────────────────────────────────

    def _save_report(self, report_type: str, report: dict) -> None:
        """Save a generated report to disk with metadata wrapper."""
        date_key = self._today
        if report_type == "weekly":
            # Use week-ending date
            pass  # date_key is fine as-is

        # Determine subdirectory
        if report_type == "monthly":
            report_dir = MONTHLY_REPORTS_DIR
            filename = f"monthly-review-{date_key}.json"
        elif report_type == "weekly":
            report_dir = WEEKLY_REPORTS_DIR
            filename = f"weekly-report-{date_key}.json"
        else:
            report_dir = DAILY_REPORTS_DIR
            filename = f"daily-summary-{date_key}.json"

        path = report_dir / filename
        report_dir.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, default=str)

        # Also store as latest
        latest_path = REPORTS_DIR / f"latest-{report_type}.json"
        with open(latest_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, default=str)

    # ── Markdown Rendering ──────────────────────────────────────────────────

    @staticmethod
    def to_markdown(report: dict) -> str:
        """Render a structured report dict as human-readable markdown.

        Works with daily_summary, weekly_performance, monthly_review,
        and executive_snapshot report types.
        """
        rtype = report.get("report_type", "unknown")
        date = report.get("date", report.get("week_ending", report.get("month", "unknown")))
        gen_at = report.get("generated_at", "")

        lines = [
            f"# Business Report — {date}",
            f"",
            f"> **Type:** {rtype.replace('_', ' ').title()}",
            f"> **Generated:** {gen_at[:19]}",
            f"",
        ]

        if rtype == "executive_snapshot":
            # Health section
            health = report.get("health", {})
            overall = health.get("overall", "unknown")
            indicators = health.get("indicators", {})
            lines.append("## System Health")
            lines.append("")
            lines.append(f"| Indicator | Status |")
            lines.append(f"|-----------|--------|")
            for name, status in indicators.items():
                icon = "[OK]" if status in ("healthy", "active", "running", "adequate") else "[!!]"
                lines.append(f"| {name.title()} | {icon} {status} |")
            lines.append("")

            issues = health.get("issues", [])
            if issues:
                lines.append("### Issues")
                for issue in issues:
                    lines.append(f"- {issue}")
                lines.append("")

            # Key metrics
            lines.append("## Key Metrics")
            lines.append("")
            lines.append("| Metric | Value |")
            lines.append("|--------|-------|")
            km = report.get("key_metrics", {})
            for name, val in km.items():
                lines.append(f"| {name.replace('_', ' ').title()} | {val} |")
            lines.append("")

        elif rtype == "daily_summary":
            # Today
            today = report.get("today", {})
            lines.append("## Today")
            lines.append("")
            lines.append(f"- **Queue Items:** {today.get('queue_items', 0)}")
            lines.append(f"- **Posts Published:** {today.get('posts_published', 0)}")
            lines.append(f"- **Revenue:** ${today.get('revenue', 0):.2f}")
            lines.append(f"- **Sales:** {today.get('sales', 0)}")
            lines.append(f"- **Automation Days Run:** {today.get('automation_days_run', 0)}")
            lines.append("")

            pb = today.get("platform_breakdown", {})
            if isinstance(pb, dict) and pb:
                lines.append("### Platform Queue Breakdown")
                lines.append("")
                lines.append("| Platform | Items |")
                lines.append("|----------|-------|")
                for platform, count in sorted(pb.items(), key=lambda x: -x[1]):
                    lines.append(f"| {platform} | {count} |")
                lines.append("")

            # Rolling metrics
            rm = report.get("rolling_metrics", {})
            lines.append("## Rolling (30-Day)")
            lines.append("")
            lines.append(f"- **Avg Queue (7d):** {rm.get('avg_queue_7d', 0)}")
            lines.append(f"- **Queue Trend:** {rm.get('queue_trend', 'stable')}")
            lines.append(f"- **Total Revenue:** ${rm.get('total_revenue', 0):.2f}")
            lines.append(f"- **Weekly Revenue:** ${rm.get('weekly_revenue', 0):.2f}")
            lines.append(f"- **Monthly Revenue:** ${rm.get('monthly_revenue', 0):.2f}")
            lines.append(f"- **Total Sales:** {rm.get('total_sales', 0)}")
            lines.append(f"- **AOV:** ${rm.get('aov', 0):.2f}")
            lines.append(f"- **Revenue Trend:** {rm.get('revenue_trend_pct', 0):+.1f}% vs prior week")
            lines.append("")

        elif rtype == "weekly_performance":
            summary = report.get("summary", {})
            lines.append("## Weekly Summary")
            lines.append("")
            lines.append(f"- **Total Revenue:** ${summary.get('total_revenue', 0):.2f}")
            lines.append(f"- **Total Sales:** {summary.get('total_sales', 0)}")
            lines.append(f"- **AOV:** ${summary.get('aov', 0):.2f}")
            lines.append(f"- **Avg Daily Queue:** {summary.get('avg_daily_queue', 0)}")
            lines.append(f"- **Automation Days:** {summary.get('automation_days', 0)}")
            lines.append(f"- **Revenue vs Prior Week:** {summary.get('revenue_vs_prior_week_pct', 0):+.1f}%")
            lines.append("")

            # Revenue trend
            rt = report.get("revenue_trend", {})
            daily = rt.get("daily", [])
            if daily:
                lines.append("## Daily Revenue (This Week)")
                lines.append("")
                lines.append("| Date | Revenue | Sales |")
                lines.append("|------|---------|-------|")
                for d in daily:
                    lines.append(f"| {d.get('date', '')} | ${d.get('revenue', 0):.2f} | {d.get('sales', 0)} |")
                lines.append("")

            # Operations
            ops = report.get("operations", {})
            q_trend = ops.get("queue_trend", [])
            if q_trend:
                lines.append("## Queue Trend (This Week)")
                lines.append("")
                lines.append("| Date | Queue | Phases Done |")
                lines.append("|------|-------|-------------|")
                for q in q_trend:
                    lines.append(f"| {q.get('date', '')} | {q.get('queue_total', 0)} | {q.get('orchestrator_completed', 0)}/9 |")
                lines.append("")

        elif rtype == "monthly_review":
            exec_summary = report.get("executive_summary", {})
            lines.append("## Executive Summary")
            lines.append("")
            lines.append(f"- **Total Revenue:** ${exec_summary.get('total_revenue', 0):.2f}")
            lines.append(f"- **Total Sales:** {exec_summary.get('total_sales', 0)}")
            lines.append(f"- **Revenue Growth:** {exec_summary.get('revenue_growth_pct', 0):+.1f}%")
            lines.append(f"- **AOV:** ${exec_summary.get('aov', 0):.2f}")
            lines.append(f"- **Automation Reliability:** {exec_summary.get('automation_reliability_pct', 0)}%")
            lines.append(f"- **Current Queue:** {exec_summary.get('current_queue', 0)} items")
            lines.append("")

            # Revenue section
            rev = report.get("revenue", {})
            lines.append("## Revenue")
            lines.append("")
            lines.append(f"- **Current Month:** ${rev.get('current_month', 0):.2f}")
            lines.append(f"- **Previous Month:** ${rev.get('previous_month', 0):.2f}")
            lines.append(f"- **Growth:** {rev.get('growth_pct', 0):+.1f}%")
            lines.append(f"- **Total Sales:** {rev.get('total_sales', 0)}")
            lines.append(f"- **AOV:** ${rev.get('aov', 0):.2f}")
            lines.append("")

            # Operations
            ops = report.get("operations", {})
            lines.append("## Operations")
            lines.append("")
            lines.append(f"- **Automation Days Run:** {ops.get('automation_days_run', 0)}")
            lines.append(f"- **Reliability:** {ops.get('automation_reliability_pct', 0)}%")
            lines.append(f"- **Avg Daily Queue:** {ops.get('avg_daily_queue', 0)}")
            lines.append(f"- **Queue Trend:** {ops.get('queue_trend', 'stable')}")
            lines.append("")

            pd = ops.get("platform_distribution", {})
            if isinstance(pd, dict) and pd:
                lines.append("### Platform Distribution")
                lines.append("")
                lines.append("| Platform | Items | Share |")
                lines.append("|----------|-------|-------|")
                for platform, info in sorted(pd.items(), key=lambda x: -x[1]["count"]):
                    lines.append(f"| {platform} | {info['count']} | {info['pct']}% |")
                lines.append("")

        # Content section (shared across types)
        content = report.get("content", report.get("content_production", {}))
        if isinstance(content, dict) and content:
            lines.append("## Content Production")
            lines.append("")
            for key, val in content.items():
                label = key.replace("_", " ").title()
                lines.append(f"- **{label}:** {val}")
            lines.append("")

        # Recommendations (executive + monthly)
        recs = report.get("recommendations", [])
        if recs:
            lines.append("## Recommendations")
            lines.append("")
            lines.append("| Priority | Area | Action |")
            lines.append("|----------|------|--------|")
            for rec in recs:
                lines.append(f"| {rec.get('priority', 'info').upper()} | {rec.get('area', 'general')} | {rec.get('action', '')} |")
            lines.append("")

        return "\n".join(lines)

    # ── Export to Analytics ─────────────────────────────────────────────────

    def export_fresh(self) -> dict:
        """Generate all report types and persist them, returning paths."""
        daily = self.daily_summary()
        weekly = self.weekly_report()
        monthly = self.monthly_review()
        exec_snap = self.executive_snapshot()

        # Write markdown versions
        md_path = REPORTS_DIR / f"report-{self._today}.md"
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(self.to_markdown(daily))

        return {
            "date": self._today,
            "reports_generated": ["daily_summary", "weekly_performance", "monthly_review", "executive_snapshot"],
            "markdown_report": str(md_path),
            "daily": str(DAILY_REPORTS_DIR / f"daily-summary-{self._today}.json"),
            "weekly": str(WEEKLY_REPORTS_DIR / f"weekly-report-{self._today}.json"),
            "monthly": str(MONTHLY_REPORTS_DIR / f"monthly-review-{self._today}.json"),
            "executive": str(REPORTS_DIR / "latest-executive_snapshot.json"),
        }


def validate_reporting_config() -> dict:
    """Validate the reporting system configuration."""
    return {
        "analytics_dir_exists": ANALYTICS_DIR.exists(),
        "revenue_dir_exists": REVENUE_DIR.exists(),
        "reports_dirs_ready": all([
            DAILY_REPORTS_DIR.exists(),
            WEEKLY_REPORTS_DIR.exists(),
            MONTHLY_REPORTS_DIR.exists(),
        ]),
        "data_files_count": len(list(ANALYTICS_DIR.glob("kpi-*.json"))),
        "revenue_files_count": len(list(REVENUE_DIR.glob("revenue-dashboard-*.json"))),
    }
