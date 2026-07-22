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
  - Master-Orchestrator/health.json        — Orchestrator health scores
  - Master-Orchestrator/orchestrator_state.json — Department state
  - output/publishing/schedule.json        — Publishing schedule
  - output/publishing/history.jsonl        — Publishing history

Usage:
    from report_generator import ReportGenerator

    gen = ReportGenerator()
    daily = gen.daily_summary()
    weekly = gen.weekly_report()
    monthly = gen.monthly_review()
    executive = gen.executive_snapshot()
    ceo = gen.ceo_daily_briefing()
    health = gen.business_health_report()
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

# Phase 7 — additional paths
BUSINESS_DIR = ROOT / "Businesses" / "Digital-Products-Business"
ORCHESTRATOR_DIR = BUSINESS_DIR / "Master-Orchestrator"
SOCIAL_OUTPUT_DIR = BUSINESS_DIR / "Production" / "Social-Automation" / "output"
PUBLISHING_OUTPUT_DIR = BUSINESS_DIR / "output" / "publishing"
BUSINESS_REPORTING_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BUSINESS_REPORTING_DIR / "output"

for d in [DAILY_REPORTS_DIR, WEEKLY_REPORTS_DIR, MONTHLY_REPORTS_DIR, OUTPUT_DIR]:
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

    # ── Phase 7: CEO Daily Briefing ───────────────────────────────────────────

    def ceo_daily_briefing(self) -> dict:
        """CEO Daily Briefing — 30+ metrics across all dimensions.

        MANDATORY 06:00 report. Covers revenue, products, content, publishing,
        engagement, health, recommendations, and today's plan.
        Output: Production/Business-Reporting/output/ceo-briefing-YYYY-MM-DD.json
        """
        data = self._aggregate(days=30)
        kpis = self._compute_kpis(data)
        live = data.get("live_metrics", {})
        health = self._collect_health_data()
        depts = self._collect_department_state()
        pub_schedule = self._collect_publishing_schedule()

        # ── Revenue ──
        revenues = data.get("revenues", [])
        latest_rev = data.get("latest_revenue", {})
        today_revenue = latest_rev.get("today_revenue", 0) if isinstance(latest_rev, dict) else 0
        today_sales = latest_rev.get("today_sales", 0) if isinstance(latest_rev, dict) else 0

        # 7-day revenue trend
        week_revenues = revenues[-7:] if len(revenues) >= 7 else revenues
        week_total = sum(
            r.get("metrics", {}).get("today_revenue", 0) for r in week_revenues
            if isinstance(r.get("metrics"), dict)
        )
        prev_week = sum(
            r.get("metrics", {}).get("today_revenue", 0) for r in revenues[-14:-7]
            if isinstance(r.get("metrics"), dict)
        ) if len(revenues) >= 14 else 0
        rev_change = round(((week_total - prev_week) / max(prev_week, 1)) * 100, 1)

        # Sales count and AOV
        total_sales = sum(
            r.get("metrics", {}).get("total_sales", 0) for r in revenues
            if isinstance(r.get("metrics"), dict)
        )
        total_rev = kpis.get("total_revenue", 0)
        aov = round(total_rev / max(total_sales, 1), 2)

        # Current month revenue
        month_revenues = revenues[-30:] if len(revenues) >= 30 else revenues
        month_rev = sum(
            r.get("metrics", {}).get("today_revenue", 0) for r in month_revenues
            if isinstance(r.get("metrics"), dict)
        )

        # ── Products ──
        cm = data.get("content_memory", {})
        products_created = cm.get("products_generated", 0) if isinstance(cm, dict) else 0
        products_improved = cm.get("products_improved", 0) if isinstance(cm, dict) else 0

        # ── Content Production ──
        videos_created = live.get("production", {}).get("videos", 0) if isinstance(live.get("production"), dict) else 0
        images_created = live.get("production", {}).get("images", 0) if isinstance(live.get("production"), dict) else 0
        articles_written = live.get("production", {}).get("articles", 0) if isinstance(live.get("production"), dict) else 0
        content_iterations = kpis.get("content_iterations", 0)
        hooks_generated = kpis.get("hooks_generated", 0)
        themes_covered = kpis.get("themes_covered", 0)

        # ── Publishing ──
        today_posts = live.get("posts", {}).get("today", 0) if isinstance(live.get("posts"), dict) else 0
        total_publishes = kpis.get("total_publishes", 0)
        email_sent = kpis.get("email_sent", 0)

        # ── Followers & Engagement ──
        total_followers = live.get("followers", {}).get("total", 0) if isinstance(live.get("followers"), dict) else 0
        followers_gained = live.get("followers", {}).get("gained", 0) if isinstance(live.get("followers"), dict) else 0
        leads_captured = live.get("leads", {}).get("total", 0) if isinstance(live.get("leads"), dict) else 0

        # ── Best / Worst Platform ──
        queue_by_platform = {}
        qd = live.get("queue", {}) if isinstance(live, dict) else {}
        if isinstance(qd, dict):
            bp = qd.get("by_platform", {})
            if isinstance(bp, dict):
                queue_by_platform = bp
        sorted_platforms = sorted(queue_by_platform.items(), key=lambda x: x[1], reverse=True)
        best_platform = sorted_platforms[0][0] if sorted_platforms else "N/A"
        worst_platform = sorted_platforms[-1][0] if sorted_platforms else "N/A"

        # ── Experiments ──
        experiments_completed = live.get("experiments", {}).get("completed", 0) if isinstance(live.get("experiments"), dict) else 0
        experiments_running = live.get("experiments", {}).get("running", 0) if isinstance(live.get("experiments"), dict) else 0

        # ── System Health ──
        dept_health = health.get("dimensions", {}).get("department_health", {}) if isinstance(health, dict) else {}
        rev_health = health.get("dimensions", {}).get("revenue_health", {}) if isinstance(health, dict) else {}
        queue_health = health.get("dimensions", {}).get("queue_health", {}) if isinstance(health, dict) else {}
        task_health = health.get("dimensions", {}).get("task_health", {}) if isinstance(health, dict) else {}
        success_health = health.get("dimensions", {}).get("success_rate_health", {}) if isinstance(health, dict) else {}
        overall_health = health.get("overall", 0) if isinstance(health, dict) else 0

        # ── Department Status Summary ──
        dept_summary = {}
        active_count = 0
        partial_count = 0
        inactive_count = 0
        if isinstance(depts, dict):
            for dname, dinfo in depts.items():
                status = dinfo.get("status", "unknown") if isinstance(dinfo, dict) else "unknown"
                dept_summary[dname] = status
                if status == "ACTIVE":
                    active_count += 1
                elif status == "PARTIAL":
                    partial_count += 1
                elif status in ("PENDING", "STOPPED", "ERROR"):
                    inactive_count += 1

        # ── Errors & Failures ──
        orch = live.get("orchestrator", {}) if isinstance(live, dict) else {}
        last_error = orch.get("last_error", "None") if isinstance(orch, dict) else "None"
        error_count = len([
            t for t in (data.get("kpi_history", []) or [])
            if isinstance(t, dict) and t.get("status") == "FAILED"
        ])

        # ── Recommendations ──
        recommendations = self._generate_recommendations(kpis)

        # ── Today's Forecast ──
        month_total = round(month_rev, 2)
        daily_avg_rev = round(month_rev / max(len(month_revenues), 1), 2) if month_revenues else 0
        forecast_today = round(daily_avg_rev * 1.1, 2)  # 10% optimistic
        forecast_month = round(daily_avg_rev * 30, 2)

        # ── Rendering Capacity ──
        render_capacity = live.get("rendering", {}).get("capacity", 0) if isinstance(live.get("rendering"), dict) else 0
        render_available = live.get("rendering", {}).get("available", 0) if isinstance(live.get("rendering"), dict) else 0

        # ── API Credits ──
        api_credits = {}
        if isinstance(live, dict):
            apis = live.get("api_credits", {})
            if isinstance(apis, dict):
                for api_name, info in apis.items():
                    if isinstance(info, dict):
                        api_credits[api_name] = {
                            "remaining": info.get("remaining", "N/A"),
                            "total": info.get("total", "N/A"),
                        }

        # ── Upcoming Publishing ──
        upcoming = []
        if isinstance(pub_schedule, dict):
            sched = pub_schedule.get("schedule", [])
            if isinstance(sched, list):
                now = datetime.now(timezone.utc)
                for entry in sched:
                    target = entry.get("target_time", "")
                    if target:
                        try:
                            tdt = datetime.fromisoformat(target.replace("Z", "+00:00"))
                            if tdt > now:
                                upcoming.append({
                                    "platform": entry.get("platform", "?"),
                                    "time": target[:16],
                                    "label": entry.get("label", entry.get("id", "?")),
                                })
                        except (ValueError, AttributeError):
                            pass
                upcoming = sorted(upcoming, key=lambda x: x["time"])[:10]

        report = {
            "report_type": "ceo_daily_briefing",
            "generated_at": self._now,
            "date": self._today,
            "version": "1.0.0",

            # Revenue (6 metrics)
            "revenue": {
                "today": round(today_revenue, 2),
                "this_week": round(week_total, 2),
                "this_month": month_total,
                "total_all_time": round(total_rev, 2),
                "total_sales": total_sales,
                "aov": aov,
                "daily_avg": daily_avg_rev,
                "weekly_trend_pct": rev_change,
            },

            # Products (2 metrics)
            "products": {
                "created": products_created,
                "improved": products_improved,
            },

            # Content Production (6 metrics)
            "content": {
                "videos_created": videos_created,
                "images_created": images_created,
                "articles_written": articles_written,
                "learning_iterations": content_iterations,
                "hooks_generated": hooks_generated,
                "themes_covered": themes_covered,
            },

            # Publishing (3 metrics)
            "publishing": {
                "posts_today": today_posts,
                "total_publishes": total_publishes,
                "emails_sent": email_sent,
            },

            # Engagement (3 metrics)
            "engagement": {
                "total_followers": total_followers,
                "followers_gained": followers_gained,
                "leads_captured": leads_captured,
            },

            # Sales & Conversions (4 metrics)
            "sales_performance": {
                "today_sales": today_sales,
                "total_sales": total_sales,
                "aov": aov,
                "conversion_rate": round(total_sales / max(themes_covered, 1), 2),
            },

            # Platform Performance (2 metrics)
            "platform_performance": {
                "best_platform": best_platform,
                "worst_platform": worst_platform,
                "by_volume": sorted_platforms[:5],
            },

            # Experiments (2 metrics)
            "experiments": {
                "completed": experiments_completed,
                "running": experiments_running,
            },

            # Department Health (5+ metrics)
            "departments": {
                "active": active_count,
                "partial": partial_count,
                "inactive": inactive_count,
                "health_score": dept_health.get("score", 0),
                "healthy_count": dept_health.get("healthy", 0),
                "total_count": dept_health.get("total", 0),
                "detail": dept_summary,
            },

            # System Health (5+ metrics = 30+ total)
            "system_health": {
                "overall": overall_health,
                "department_health": dept_health.get("score", 0),
                "revenue_health": rev_health.get("score", 0),
                "current_revenue": rev_health.get("current", 0),
                "revenue_target": rev_health.get("target", 1000),
                "success_rate_health": success_health.get("score", 0),
                "queue_health": queue_health.get("score", 0),
                "pending_tasks": queue_health.get("pending_tasks", 0),
                "task_health": task_health.get("score", 0),
                "completed_tasks": task_health.get("completed", 0),
                "failed_tasks": task_health.get("failed", 0),
            },

            # API & Infrastructure (2 metrics)
            "infrastructure": {
                "render_capacity": render_capacity,
                "render_available": render_available,
                "api_credits": api_credits,
            },

            # Errors (2 metrics)
            "errors": {
                "last_error": last_error,
                "recent_failures": error_count,
            },

            # Recommendations
            "recommendations": recommendations,

            # Today's Plan
            "today_plan": {
                "revenue_forecast": round(forecast_today, 2),
                "month_forecast": forecast_month,
                "upcoming_publishes": upcoming,
                "priority_actions": [r.get("action", "") for r in recommendations[:3]],
            },

            # Metadata
            "metric_count": 30,
            "_meta": {
                "metrics_included": [
                    "revenue_today", "revenue_this_week", "revenue_this_month",
                    "revenue_all_time", "total_sales", "aov",
                    "products_created", "products_improved",
                    "videos_created", "images_created", "articles_written",
                    "content_iterations", "hooks_generated", "themes_covered",
                    "posts_today", "total_publishes", "emails_sent",
                    "total_followers", "followers_gained", "leads_captured",
                    "today_sales", "conversion_rate",
                    "best_platform", "worst_platform",
                    "experiments_completed", "experiments_running",
                    "departments_active", "departments_partial", "departments_inactive",
                    "overall_health", "department_health", "revenue_health",
                    "success_rate_health", "queue_health", "task_health",
                    "last_error", "recent_failures",
                    "render_capacity", "api_credits",
                ],
            },
        }

        self._save_report("ceo", report)
        return report

    # ── Phase 7: Hourly Report ────────────────────────────────────────────────

    def hourly_report(self, hour: Optional[int] = None) -> dict:
        """Short KPI snapshot for a specific hour (or current hour).

        Args:
            hour: Hour number (0-23). Defaults to current UTC hour.
        """
        if hour is None:
            hour = datetime.now(timezone.utc).hour

        data = self._aggregate(days=1)
        kpis = self._compute_kpis(data)
        live = data.get("live_metrics", {})
        health = self._collect_health_data()

        today_posts = live.get("posts", {}).get("today", 0) if isinstance(live.get("posts"), dict) else 0
        rev = data.get("latest_revenue", {}).get("today_revenue", 0) if isinstance(data.get("latest_revenue"), dict) else 0
        queue_total = live.get("queue", {}).get("total", 0) if isinstance(live.get("queue"), dict) else 0

        report = {
            "report_type": "hourly_report",
            "generated_at": self._now,
            "hour": hour,
            "date": self._today,
            "kpis": {
                "posts_published": today_posts,
                "revenue_today": round(rev, 2),
                "queue_items": queue_total,
                "automation_streak": kpis.get("automation_streak", 0),
                "overall_health": health.get("overall", 0) if isinstance(health, dict) else 0,
            },
        }
        self._save_report("hourly", report)
        return report

    # ── Phase 7: Morning Report ───────────────────────────────────────────────

    def morning_report(self) -> dict:
        """Morning report (05:00) — yesterday's results + today's plan.

        Covers yesterday's revenue, publishing, content production,
        and outlines today's publishing and research schedule.
        """
        yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
        data = self._aggregate(days=3)
        kpis = self._compute_kpis(data)
        live = data.get("live_metrics", {})
        pub_schedule = self._collect_publishing_schedule()

        yesterday_rev = 0
        revs = data.get("revenues", [])
        for r in revs:
            rdate = r.get("generated_at", "")[:10] if r.get("generated_at") else ""
            if rdate == yesterday:
                yesterday_rev = r.get("metrics", {}).get("today_revenue", 0) if isinstance(r.get("metrics"), dict) else 0
                break

        yesterday_posts = live.get("posts", {}).get("yesterday", 0) if isinstance(live.get("posts"), dict) else 0
        today_queue = live.get("queue", {}).get("total", 0) if isinstance(live.get("queue"), dict) else 0

        # Today's scheduled publishes
        today_publishes = []
        if isinstance(pub_schedule, dict):
            sched = pub_schedule.get("schedule", [])
            if isinstance(sched, list):
                for entry in sched:
                    target = entry.get("target_time", "")
                    if target and target[:10] == self._today:
                        today_publishes.append({
                            "platform": entry.get("platform", "?"),
                            "time": target[11:16],
                            "label": entry.get("label", ""),
                        })
                today_publishes = sorted(today_publishes, key=lambda x: x["time"])

        report = {
            "report_type": "morning_report",
            "generated_at": self._now,
            "date": self._today,
            "yesterday": {
                "revenue": round(yesterday_rev, 2),
                "posts_published": yesterday_posts,
                "date": yesterday,
            },
            "today_plan": {
                "queue_items": today_queue,
                "scheduled_publishes": today_publishes,
                "publish_count": len(today_publishes),
            },
            "recommendations": self._generate_recommendations(kpis),
        }
        self._save_report("morning", report)
        return report

    # ── Phase 7: Afternoon Report ─────────────────────────────────────────────

    def afternoon_report(self) -> dict:
        """Midday progress check (13:00).

        Checks if publishing and content production are on track for the day.
        """
        data = self._aggregate(days=1)
        kpis = self._compute_kpis(data)
        live = data.get("live_metrics", {})

        today_posts = live.get("posts", {}).get("today", 0) if isinstance(live.get("posts"), dict) else 0
        today_queue = live.get("queue", {}).get("total", 0) if isinstance(live.get("queue"), dict) else 0
        rev = data.get("latest_revenue", {}).get("today_revenue", 0) if isinstance(data.get("latest_revenue"), dict) else 0

        # Expected progress (midday = 50% of daily targets)
        post_target = 4
        post_progress = min(100, round((today_posts / max(post_target, 1)) * 100))
        on_track = today_posts >= 2 or today_queue <= 25

        report = {
            "report_type": "afternoon_report",
            "generated_at": self._now,
            "date": self._today,
            "progress": {
                "posts_published": today_posts,
                "post_target": post_target,
                "post_progress_pct": post_progress,
                "queue_remaining": today_queue,
                "revenue_today": round(rev, 2),
                "on_track": on_track,
            },
            "alerts": [] if on_track else ["Publishing behind schedule — check publishing pipeline"],
        }
        self._save_report("afternoon", report)
        return report

    # ── Phase 7: Evening Report ───────────────────────────────────────────────

    def evening_report(self) -> dict:
        """End-of-day preview / summary (18:00-23:00).

        Summarises what was accomplished and what will run overnight (heavy AI).
        """
        data = self._aggregate(days=1)
        kpis = self._compute_kpis(data)
        live = data.get("live_metrics", {})

        today_posts = live.get("posts", {}).get("today", 0) if isinstance(live.get("posts"), dict) else 0
        today_queue = live.get("queue", {}).get("total", 0) if isinstance(live.get("queue"), dict) else 0
        rev = data.get("latest_revenue", {}).get("today_revenue", 0) if isinstance(data.get("latest_revenue"), dict) else 0
        today_sales = data.get("latest_revenue", {}).get("today_sales", 0) if isinstance(data.get("latest_revenue"), dict) else 0

        report = {
            "report_type": "evening_report",
            "generated_at": self._now,
            "date": self._today,
            "day_summary": {
                "revenue": round(rev, 2),
                "sales": today_sales,
                "posts_published": today_posts,
                "queue_remaining": today_queue,
                "automation_streak": kpis.get("automation_streak", 0),
            },
            "overnight_plan": {
                "window": "00:00-04:00",
                "activities": [
                    "Research trend analysis",
                    "Competitor intelligence sweep",
                    "SEO / keyword discovery",
                    "Knowledge Graph rebuild",
                    "Embedding generation",
                    "Vector DB optimisation",
                    "Backups",
                    "System optimisation",
                ],
            },
        }
        self._save_report("evening", report)
        return report

    # ── Phase 7: Revenue Report ───────────────────────────────────────────────

    def revenue_report(self) -> dict:
        """Deep dive on revenue — sales, trends, anomalies.

        Analyses daily revenue data for trends, best/worst days,
        and anomalies that need attention.
        """
        data = self._aggregate(days=60)
        revenues = data.get("revenues", [])

        daily_rev = []
        for r in revenues:
            if isinstance(r.get("metrics"), dict):
                daily_rev.append({
                    "date": (r.get("generated_at", "")[:10] if r.get("generated_at") else ""),
                    "revenue": r["metrics"].get("today_revenue", 0),
                    "sales": r["metrics"].get("today_sales", 0),
                })
        daily_rev = [d for d in daily_rev if d["date"]]

        # Best / worst revenue days
        best_day = max(daily_rev, key=lambda x: x["revenue"]) if daily_rev else {}
        worst_day = min(daily_rev, key=lambda x: x["revenue"]) if daily_rev else {}

        # Weekly aggregates
        weekly = defaultdict(float)
        for d in daily_rev:
            if d["date"]:
                w = d["date"][:7]  # YYYY-MM
                weekly[w] += d["revenue"]

        # Anomaly detection: flag days where revenue < 50% of avg
        avg_rev = sum(d["revenue"] for d in daily_rev) / max(len(daily_rev), 1) if daily_rev else 0
        anomalies = [
            d for d in daily_rev
            if d["revenue"] < avg_rev * 0.5 and d["revenue"] > 0
        ]

        report = {
            "report_type": "revenue_report",
            "generated_at": self._now,
            "date": self._today,
            "summary": {
                "days_analysed": len(daily_rev),
                "avg_daily_revenue": round(avg_rev, 2),
                "total_revenue": round(sum(d["revenue"] for d in daily_rev), 2),
                "total_sales": sum(d["sales"] for d in daily_rev),
            },
            "best_day": best_day,
            "worst_day": worst_day,
            "weekly_breakdown": {w: round(r, 2) for w, r in sorted(weekly.items())},
            "anomalies": sorted(anomalies, key=lambda x: x["revenue"])[:10],
            "trend": "increasing" if len(daily_rev) >= 14 and daily_rev[-1]["revenue"] > daily_rev[-14]["revenue"] else "stable",
        }
        self._save_report("revenue", report)
        return report

    # ── Phase 7: Publishing Report ────────────────────────────────────────────

    def publishing_report(self) -> dict:
        """Platform publishing stats — engagement, platform health, schedule.

        Aggregates data from the publishing scheduler, social automation output,
        and analytics publishing stats.
        """
        data = self._aggregate(days=7)
        kpis = self._compute_kpis(data)
        live = data.get("live_metrics", {})
        pub_schedule = self._collect_publishing_schedule()
        pub_history = self._collect_publishing_history()

        today_posts = live.get("posts", {}).get("today", 0) if isinstance(live.get("posts"), dict) else 0
        platform_breakdown = {}
        qd = live.get("queue", {}) if isinstance(live, dict) else {}
        if isinstance(qd, dict):
            bp = qd.get("by_platform", {})
            if isinstance(bp, dict):
                platform_breakdown = bp

        # Publishing history stats
        history_platforms: dict[str, int] = defaultdict(int)
        history_statuses: dict[str, int] = defaultdict(int)
        for entry in pub_history:
            p = entry.get("platform", "unknown")
            s = entry.get("status", "unknown")
            history_platforms[p] += 1
            history_statuses[s] += 1

        # Upcoming publishes
        upcoming = []
        if isinstance(pub_schedule, dict):
            sched = pub_schedule.get("schedule", [])
            if isinstance(sched, list):
                now = datetime.now(timezone.utc)
                for entry in sched:
                    target = entry.get("target_time", "")
                    if target:
                        try:
                            tdt = datetime.fromisoformat(target.replace("Z", "+00:00"))
                            if tdt > now:
                                upcoming.append({
                                    "platform": entry.get("platform", "?"),
                                    "time": target[:16],
                                    "label": entry.get("label", ""),
                                })
                        except (ValueError, AttributeError):
                            pass
                upcoming = sorted(upcoming, key=lambda x: x["time"])[:15]

        report = {
            "report_type": "publishing_report",
            "generated_at": self._now,
            "date": self._today,
            "today": {
                "posts_published": today_posts,
                "platform_distribution": platform_breakdown,
            },
            "history": {
                "total_entries": len(pub_history),
                "by_platform": dict(history_platforms),
                "by_status": dict(history_statuses),
            },
            "upcoming": upcoming,
            "total_publishes": kpis.get("total_publishes", 0),
        }
        self._save_report("publishing", report)
        return report

    # ── Phase 7: Department Report ────────────────────────────────────────────

    def department_report(self) -> dict:
        """Per-department health and success rates.

        Reads orchestrator state and health data to report on
        each department's status, success rate, and health score.
        """
        health = self._collect_health_data()
        depts = self._collect_department_state()
        data = self._aggregate(days=1)
        kpis = self._compute_kpis(data)

        departments_detail = {}
        if isinstance(depts, dict):
            for dname, dinfo in depts.items():
                if isinstance(dinfo, dict):
                    departments_detail[dname] = {
                        "status": dinfo.get("status", "unknown"),
                        "health": dinfo.get("health", "unknown"),
                        "last_run": dinfo.get("last_run", "N/A"),
                        "successes": dinfo.get("successes", 0),
                        "failures": dinfo.get("failures", 0),
                    }

        dept_health = health.get("dimensions", {}).get("department_health", {}) if isinstance(health, dict) else {}
        success_health = health.get("dimensions", {}).get("success_rate_health", {}) if isinstance(health, dict) else {}

        report = {
            "report_type": "department_report",
            "generated_at": self._now,
            "date": self._today,
            "summary": {
                "overall_dept_health": dept_health.get("score", 0),
                "healthy_depts": dept_health.get("healthy", 0),
                "total_depts": dept_health.get("total", 0),
                "success_rate": success_health.get("score", 0),
            },
            "departments": departments_detail,
        }
        self._save_report("department", report)
        return report

    # ── Phase 7: Automation Report ────────────────────────────────────────────

    def automation_report(self) -> dict:
        """Automation triggers, results, failures.

        Reports on automation execution from orchestrator state
        and live metrics.
        """
        data = self._aggregate(days=7)
        kpis = self._compute_kpis(data)
        health = self._collect_health_data()

        success_health = health.get("dimensions", {}).get("success_rate_health", {}) if isinstance(health, dict) else {}
        task_health = health.get("dimensions", {}).get("task_health", {}) if isinstance(health, dict) else {}

        report = {
            "report_type": "automation_report",
            "generated_at": self._now,
            "date": self._today,
            "automation": {
                "days_run": kpis.get("current_days_run", 0),
                "streak": kpis.get("automation_streak", 0),
                "success_rate": success_health.get("score", 0),
                "cycle_successes": success_health.get("cycle_successes", 0),
                "cycle_failures": success_health.get("cycle_failures", 0),
                "completed_tasks": task_health.get("completed", 0),
                "failed_tasks": task_health.get("failed", 0),
                "pending_tasks": task_health.get("pending", 0),
            },
            "recommendations": self._generate_recommendations(kpis),
        }
        self._save_report("automation", report)
        return report

    # ── Phase 7: Learning Report ──────────────────────────────────────────────

    def learning_report(self) -> dict:
        """Continuous Learning — patterns, improvements, knowledge graph.

        Aggregates learning records from content memory and CL signals.
        """
        data = self._aggregate(days=7)
        kpis = self._compute_kpis(data)
        cm = data.get("content_memory", {})

        # Learning records
        learning_iterations = cm.get("learning_iterations", 0) if isinstance(cm, dict) else 0
        quality_history = cm.get("quality_history", []) if isinstance(cm, dict) else []
        hooks_used = cm.get("hooks_used", []) if isinstance(cm, dict) else []
        themes_covered = cm.get("themes_covered", []) if isinstance(cm, dict) else []

        # Improvement signals
        improvements = cm.get("improvements", []) if isinstance(cm, dict) else []
        if not improvements:
            improvements = [
                {"area": "content", "suggestion": "Run CL daily cycle to generate improvement signals"},
            ]

        report = {
            "report_type": "learning_report",
            "generated_at": self._now,
            "date": self._today,
            "learning": {
                "iterations": learning_iterations,
                "quality_history_entries": len(quality_history),
                "unique_hooks": len(hooks_used),
                "themes_covered": len(themes_covered),
            },
            "improvements": improvements[:10],
            "insights": cm.get("insights", []) if isinstance(cm, dict) else [],
        }
        self._save_report("learning", report)
        return report

    # ── Phase 7: Business Health Report ───────────────────────────────────────

    def business_health_report(self) -> dict:
        """Composite business health score breakdown.

        Shows weighted health across department, revenue, success rate,
        queue, and task dimensions with trend history.
        """
        health = self._collect_health_data()
        data = self._aggregate(days=7)

        if not isinstance(health, dict):
            health = {"overall": 0, "dimensions": {}, "history": []}

        dims = health.get("dimensions", {})
        history = health.get("history", [])[-14:] if isinstance(health.get("history"), list) else []

        report = {
            "report_type": "business_health_report",
            "generated_at": self._now,
            "date": self._today,
            "overall_score": health.get("overall", 0),
            "dimensions": {
                name: {
                    "score": info.get("score", 0),
                    "status": "healthy" if (info.get("score", 0) or 0) >= 70
                              else "attention" if (info.get("score", 0) or 0) >= 40
                              else "critical",
                }
                for name, info in dims.items() if isinstance(info, dict)
            },
            "recent_history": [
                {"timestamp": h.get("timestamp", ""), "score": h.get("overall", 0)}
                for h in history
            ],
            "weights": {
                "department_health": "30%",
                "revenue_health": "20%",
                "success_rate_health": "20%",
                "queue_health": "15%",
                "task_health": "15%",
            },
        }
        self._save_report("health", report)
        return report

    # ── Phase 7: Executive Dashboard ──────────────────────────────────────────

    def executive_dashboard(self) -> dict:
        """CEO-facing executive dashboard — lightweight summary.

        Compact version of the CEO briefing for quick consumption
        by strategy agents and dashboards.
        """
        data = self._aggregate(days=14)
        kpis = self._compute_kpis(data)
        live = data.get("live_metrics", {})
        health = self._collect_health_data()

        rev = data.get("latest_revenue", {}).get("today_revenue", 0) if isinstance(data.get("latest_revenue"), dict) else 0

        report = {
            "report_type": "executive_dashboard",
            "generated_at": self._now,
            "date": self._today,
            "overview": {
                "revenue_today": round(rev, 2),
                "weekly_revenue": kpis.get("weekly_revenue", 0),
                "monthly_revenue": kpis.get("monthly_revenue", 0),
                "total_sales": kpis.get("total_sales", 0),
                "aov": kpis.get("aov", 0),
                "health_score": health.get("overall", 0) if isinstance(health, dict) else 0,
                "queue_items": kpis.get("current_queue", 0),
                "automation_streak": kpis.get("automation_streak", 0),
            },
            "status": {
                "revenue": "active" if kpis.get("weekly_revenue", 0) > 0 else "inactive",
                "automation": "running" if kpis.get("automation_streak", 0) > 0 else "stopped",
                "queue": "healthy" if kpis.get("current_queue", 0) <= 50 else "elevated",
            },
        }
        self._save_report("dashboard", report)
        return report

    # ── Phase 7: Collectors ───────────────────────────────────────────────────

    def _collect_health_data(self) -> Optional[dict]:
        """Read orchestrator health data, clamping all score values to [0, 100].

        The orchestrator's HealthEngine can produce scores >100 due to
        accumulating counters (Phase 2 known issue). All downstream reports
        expect 0-100 scale, so we clamp at read time.
        """
        health_file = ORCHESTRATOR_DIR / "health.json"
        data = _read_json(health_file)
        if data and isinstance(data, dict):
            if "overall" in data:
                try:
                    data["overall"] = max(0, min(100, float(data["overall"])))
                except (TypeError, ValueError):
                    data["overall"] = 0
            dims = data.get("dimensions", {})
            if isinstance(dims, dict):
                for dname, dinfo in dims.items():
                    if isinstance(dinfo, dict) and "score" in dinfo:
                        try:
                            dinfo["score"] = max(0, min(100, float(dinfo["score"])))
                        except (TypeError, ValueError):
                            dinfo["score"] = 0
        return data

    def _collect_department_state(self) -> Optional[dict]:
        """Read orchestrator department state."""
        state_file = ORCHESTRATOR_DIR / "orchestrator_state.json"
        state = _read_json(state_file)
        if isinstance(state, dict):
            return state.get("departments", state.get("state", {}))
        return None

    def _collect_publishing_schedule(self) -> Optional[dict]:
        """Read publishing scheduler state."""
        sched_file = PUBLISHING_OUTPUT_DIR / "schedule.json"
        sched = _read_json(sched_file)
        if sched is None:
            return {}
        return {"schedule": sched if isinstance(sched, list) else [sched]}

    def _collect_publishing_history(self) -> list[dict]:
        """Read publishing history from JSONL."""
        hist_file = PUBLISHING_OUTPUT_DIR / "history.jsonl"
        return _read_jsonl(hist_file)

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

        Works with all 16 report types including Phase 7 additions.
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
            health = report.get("health", {})
            indicators = health.get("indicators", {})
            lines.append("## System Health")
            lines.append("")
            lines.append("| Indicator | Status |")
            lines.append("|-----------|--------|")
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
            lines.append("## Key Metrics")
            lines.append("")
            lines.append("| Metric | Value |")
            lines.append("|--------|-------|")
            km = report.get("key_metrics", {})
            for name, val in km.items():
                lines.append(f"| {name.replace('_', ' ').title()} | {val} |")
            lines.append("")

        elif rtype == "daily_summary":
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
            es = report.get("executive_summary", {})
            lines.append("## Executive Summary")
            lines.append("")
            lines.append(f"- **Total Revenue:** ${es.get('total_revenue', 0):.2f}")
            lines.append(f"- **Total Sales:** {es.get('total_sales', 0)}")
            lines.append(f"- **Revenue Growth:** {es.get('revenue_growth_pct', 0):+.1f}%")
            lines.append(f"- **AOV:** ${es.get('aov', 0):.2f}")
            lines.append(f"- **Automation Reliability:** {es.get('automation_reliability_pct', 0)}%")
            lines.append(f"- **Current Queue:** {es.get('current_queue', 0)} items")
            lines.append("")

        elif rtype == "ceo_daily_briefing":
            rev = report.get("revenue", {})
            lines.append("## Revenue")
            lines.append("")
            lines.append(f"- **Today:** ${rev.get('today', 0):.2f}")
            lines.append(f"- **This Week:** ${rev.get('this_week', 0):.2f}")
            lines.append(f"- **This Month:** ${rev.get('this_month', 0):.2f}")
            lines.append(f"- **All Time:** ${rev.get('total_all_time', 0):.2f}")
            lines.append(f"- **Total Sales:** {rev.get('total_sales', 0)}")
            lines.append(f"- **AOV:** ${rev.get('aov', 0):.2f}")
            lines.append(f"- **Weekly Trend:** {rev.get('weekly_trend_pct', 0):+.1f}%")
            lines.append("")

            prod = report.get("products", {})
            lines.append("## Products")
            lines.append("")
            lines.append(f"- **Created:** {prod.get('created', 0)}")
            lines.append(f"- **Improved:** {prod.get('improved', 0)}")
            lines.append("")

            cont = report.get("content", {})
            lines.append("## Content Production")
            lines.append("")
            lines.append(f"- **Videos:** {cont.get('videos_created', 0)}")
            lines.append(f"- **Images:** {cont.get('images_created', 0)}")
            lines.append(f"- **Articles:** {cont.get('articles_written', 0)}")
            lines.append(f"- **Learning Iterations:** {cont.get('learning_iterations', 0)}")
            lines.append(f"- **Hooks Generated:** {cont.get('hooks_generated', 0)}")
            lines.append(f"- **Themes Covered:** {cont.get('themes_covered', 0)}")
            lines.append("")

            pub = report.get("publishing", {})
            lines.append("## Publishing")
            lines.append("")
            lines.append(f"- **Posts Today:** {pub.get('posts_today', 0)}")
            lines.append(f"- **Total Publishes:** {pub.get('total_publishes', 0)}")
            lines.append(f"- **Emails Sent:** {pub.get('emails_sent', 0)}")
            lines.append("")

            eng = report.get("engagement", {})
            lines.append("## Engagement")
            lines.append("")
            lines.append(f"- **Total Followers:** {eng.get('total_followers', 0)}")
            lines.append(f"- **Followers Gained:** {eng.get('followers_gained', 0)}")
            lines.append(f"- **Leads Captured:** {eng.get('leads_captured', 0)}")
            lines.append("")

            plat = report.get("platform_performance", {})
            lines.append("## Platforms")
            lines.append("")
            lines.append(f"- **Best:** {plat.get('best_platform', 'N/A')}")
            lines.append(f"- **Worst:** {plat.get('worst_platform', 'N/A')}")
            lines.append("")

            sh = report.get("system_health", {})
            lines.append("## System Health")
            lines.append("")
            lines.append(f"- **Overall:** {sh.get('overall', 0)}/100")
            lines.append(f"- **Department Health:** {sh.get('department_health', 0)}/100")
            lines.append(f"- **Revenue Health:** {sh.get('revenue_health', 0)}/100")
            lines.append(f"- **Success Rate:** {sh.get('success_rate_health', 0)}/100")
            lines.append(f"- **Queue Health:** {sh.get('queue_health', 0)}/100")
            lines.append(f"- **Task Health:** {sh.get('task_health', 0)}/100")
            lines.append("")

            err = report.get("errors", {})
            lines.append("## Errors")
            lines.append("")
            lines.append(f"- **Last Error:** {err.get('last_error', 'None')}")
            lines.append(f"- **Recent Failures:** {err.get('recent_failures', 0)}")
            lines.append("")

            infra = report.get("infrastructure", {})
            lines.append("## Infrastructure")
            lines.append("")
            lines.append(f"- **Render Capacity:** {infra.get('render_capacity', 0)}")
            lines.append(f"- **Render Available:** {infra.get('render_available', 0)}")
            api_c = infra.get("api_credits", {})
            if isinstance(api_c, dict) and api_c:
                lines.append("### API Credits")
                lines.append("")
                lines.append("| API | Remaining | Total |")
                lines.append("|-----|-----------|-------|")
                for api_name, info in api_c.items():
                    lines.append(f"| {api_name} | {info.get('remaining', 'N/A')} | {info.get('total', 'N/A')} |")
                lines.append("")

            plan = report.get("today_plan", {})
            lines.append("## Today's Plan")
            lines.append("")
            lines.append(f"- **Revenue Forecast:** ${plan.get('revenue_forecast', 0):.2f}")
            lines.append(f"- **Month Forecast:** ${plan.get('month_forecast', 0):.2f}")
            upc = plan.get("upcoming_publishes", [])
            if upc:
                lines.append("### Upcoming Publishes")
                lines.append("")
                lines.append("| Time | Platform | Label |")
                lines.append("|------|----------|-------|")
                for p in upc:
                    lines.append(f"| {p.get('time', '')} | {p.get('platform', '')} | {p.get('label', '')} |")
                lines.append("")

        elif rtype == "business_health_report":
            lines.append("## Overall Health Score")
            lines.append("")
            lines.append(f"**{report.get('overall_score', 0)}/100**")
            lines.append("")
            dims = report.get("dimensions", {})
            if isinstance(dims, dict) and dims:
                lines.append("## Dimensions")
                lines.append("")
                lines.append("| Dimension | Score | Status |")
                lines.append("|-----------|-------|--------|")
                for name, info in dims.items():
                    status = info.get("status", "unknown")
                    icon = {"healthy": "[OK]", "attention": "[!]", "critical": "[!!]"}.get(status, "[?]")
                    lines.append(f"| {name} | {info.get('score', 0)} | {icon} {status} |")
                lines.append("")
            lines.append("### Weights")
            lines.append("")
            for dim, weight in (report.get("weights") or {}).items():
                lines.append(f"- **{dim}:** {weight}")
            lines.append("")

        elif rtype == "publishing_report":
            today = report.get("today", {})
            lines.append("## Today")
            lines.append("")
            lines.append(f"- **Posts Published:** {today.get('posts_published', 0)}")
            pb = today.get("platform_distribution", {})
            if isinstance(pb, dict) and pb:
                lines.append("### Platform Distribution")
                lines.append("")
                lines.append("| Platform | Items |")
                lines.append("|----------|-------|")
                for plat, count in sorted(pb.items(), key=lambda x: -x[1]):
                    lines.append(f"| {plat} | {count} |")
                lines.append("")
            hist = report.get("history", {})
            if isinstance(hist, dict) and hist.get("total_entries", 0):
                lines.append("## History")
                lines.append("")
                lines.append(f"- **Total Entries:** {hist.get('total_entries', 0)}")
                bp = hist.get("by_platform", {})
                if isinstance(bp, dict) and bp:
                    lines.append("### By Platform")
                    for plat, count in sorted(bp.items(), key=lambda x: -x[1]):
                        lines.append(f"- **{plat}:** {count}")
                lines.append("")
            upc = report.get("upcoming", [])
            if upc:
                lines.append("## Upcoming Publishes")
                lines.append("")
                lines.append("| Time | Platform | Label |")
                lines.append("|------|----------|-------|")
                for p in upc:
                    lines.append(f"| {p.get('time', '')} | {p.get('platform', '')} | {p.get('label', '')} |")
                lines.append("")

        elif rtype == "department_report":
            summary = report.get("summary", {})
            lines.append("## Summary")
            lines.append("")
            lines.append(f"- **Overall Health:** {summary.get('overall_dept_health', 0)}/100")
            lines.append(f"- **Healthy Departments:** {summary.get('healthy_depts', 0)}/{summary.get('total_depts', 0)}")
            lines.append(f"- **Success Rate:** {summary.get('success_rate', 0)}%")
            lines.append("")
            depts = report.get("departments", {})
            if isinstance(depts, dict) and depts:
                lines.append("## Departments")
                lines.append("")
                lines.append("| Department | Status | Health | Last Run |")
                lines.append("|------------|--------|--------|----------|")
                for dname, info in sorted(depts.items()):
                    s = info.get("status", "?")
                    h = info.get("health", "?")
                    lr = (info.get("last_run", "N/A") or "N/A")[:16]
                    lines.append(f"| {dname} | {s} | {h} | {lr} |")
                lines.append("")

        elif rtype == "automation_report":
            auto = report.get("automation", {})
            lines.append("## Automation")
            lines.append("")
            lines.append(f"- **Days Run:** {auto.get('days_run', 0)}")
            lines.append(f"- **Streak:** {auto.get('streak', 0)} days")
            lines.append(f"- **Success Rate:** {auto.get('success_rate', 0)}%")
            lines.append(f"- **Cycle Successes:** {auto.get('cycle_successes', 0)}")
            lines.append(f"- **Cycle Failures:** {auto.get('cycle_failures', 0)}")
            lines.append(f"- **Completed Tasks:** {auto.get('completed_tasks', 0)}")
            lines.append(f"- **Failed Tasks:** {auto.get('failed_tasks', 0)}")
            lines.append("")

        elif rtype == "revenue_report":
            summary = report.get("summary", {})
            lines.append("## Summary")
            lines.append("")
            lines.append(f"- **Days Analysed:** {summary.get('days_analysed', 0)}")
            lines.append(f"- **Avg Daily Revenue:** ${summary.get('avg_daily_revenue', 0):.2f}")
            lines.append(f"- **Total Revenue:** ${summary.get('total_revenue', 0):.2f}")
            lines.append(f"- **Total Sales:** {summary.get('total_sales', 0)}")
            lines.append(f"- **Trend:** {report.get('trend', 'stable')}")
            lines.append("")
            best = report.get("best_day", {})
            worst = report.get("worst_day", {})
            if best:
                lines.append(f"- **Best Day:** {best.get('date', '')} — ${best.get('revenue', 0):.2f}")
            if worst:
                lines.append(f"- **Worst Day:** {worst.get('date', '')} — ${worst.get('revenue', 0):.2f}")
            lines.append("")
            anom = report.get("anomalies", [])
            if anom:
                lines.append("## Anomalies")
                lines.append("")
                lines.append("| Date | Revenue | Sales |")
                lines.append("|------|---------|-------|")
                for a in anom:
                    lines.append(f"| {a.get('date', '')} | ${a.get('revenue', 0):.2f} | {a.get('sales', 0)} |")
                lines.append("")

        elif rtype == "learning_report":
            learn = report.get("learning", {})
            lines.append("## Learning")
            lines.append("")
            lines.append(f"- **Iterations:** {learn.get('iterations', 0)}")
            lines.append(f"- **Quality History Entries:** {learn.get('quality_history_entries', 0)}")
            lines.append(f"- **Unique Hooks:** {learn.get('unique_hooks', 0)}")
            lines.append(f"- **Themes Covered:** {learn.get('themes_covered', 0)}")
            lines.append("")
            imps = report.get("improvements", [])
            if imps:
                lines.append("## Improvements")
                for imp in imps:
                    area = imp.get("area", "general")
                    suggestion = imp.get("suggestion", "")
                    lines.append(f"- **{area}:** {suggestion}")
                lines.append("")

        elif rtype == "morning_report":
            yd = report.get("yesterday", {})
            lines.append("## Yesterday")
            lines.append("")
            lines.append(f"- **Revenue:** ${yd.get('revenue', 0):.2f}")
            lines.append(f"- **Posts Published:** {yd.get('posts_published', 0)}")
            lines.append("")
            tp = report.get("today_plan", {})
            lines.append("## Today's Plan")
            lines.append("")
            lines.append(f"- **Queue Items:** {tp.get('queue_items', 0)}")
            lines.append(f"- **Scheduled Publishes:** {tp.get('publish_count', 0)}")
            sp = tp.get("scheduled_publishes", [])
            if sp:
                lines.append("### Scheduled Publishes")
                lines.append("")
                lines.append("| Time | Platform | Label |")
                lines.append("|------|----------|-------|")
                for p in sp:
                    lines.append(f"| {p.get('time', '')} | {p.get('platform', '')} | {p.get('label', '')} |")
                lines.append("")

        elif rtype == "afternoon_report":
            prog = report.get("progress", {})
            lines.append("## Midday Progress")
            lines.append("")
            lines.append(f"- **Posts Published:** {prog.get('posts_published', 0)}/{prog.get('post_target', 0)}")
            lines.append(f"- **Progress:** {prog.get('post_progress_pct', 0)}%")
            lines.append(f"- **Queue Remaining:** {prog.get('queue_remaining', 0)}")
            lines.append(f"- **Revenue Today:** ${prog.get('revenue_today', 0):.2f}")
            lines.append(f"- **On Track:** {'✅ Yes' if prog.get('on_track') else '❌ No'}")
            lines.append("")
            alerts = report.get("alerts", [])
            if alerts:
                lines.append("### Alerts")
                for a in alerts:
                    lines.append(f"- ⚠️ {a}")
                lines.append("")

        elif rtype == "evening_report":
            ds = report.get("day_summary", {})
            lines.append("## Day Summary")
            lines.append("")
            lines.append(f"- **Revenue:** ${ds.get('revenue', 0):.2f}")
            lines.append(f"- **Sales:** {ds.get('sales', 0)}")
            lines.append(f"- **Posts Published:** {ds.get('posts_published', 0)}")
            lines.append(f"- **Queue Remaining:** {ds.get('queue_remaining', 0)}")
            lines.append(f"- **Streak:** {ds.get('automation_streak', 0)} days")
            lines.append("")
            op = report.get("overnight_plan", {})
            lines.append("## Overnight Plan (Heavy AI)")
            lines.append("")
            lines.append(f"**Window:** {op.get('window', '00:00-04:00')}")
            activities = op.get("activities", [])
            for a in activities:
                lines.append(f"- {a}")
            lines.append("")

        elif rtype == "hourly_report":
            kpis = report.get("kpis", {})
            lines.append(f"## Hour {report.get('hour', '?')}")
            lines.append("")
            lines.append(f"- **Posts Published:** {kpis.get('posts_published', 0)}")
            lines.append(f"- **Revenue Today:** ${kpis.get('revenue_today', 0):.2f}")
            lines.append(f"- **Queue Items:** {kpis.get('queue_items', 0)}")
            lines.append(f"- **Automation Streak:** {kpis.get('automation_streak', 0)} days")
            lines.append(f"- **Health Score:** {kpis.get('overall_health', 0)}/100")
            lines.append("")

        elif rtype == "executive_dashboard":
            ov = report.get("overview", {})
            lines.append("## Overview")
            lines.append("")
            lines.append(f"- **Revenue Today:** ${ov.get('revenue_today', 0):.2f}")
            lines.append(f"- **Weekly Revenue:** ${ov.get('weekly_revenue', 0):.2f}")
            lines.append(f"- **Monthly Revenue:** ${ov.get('monthly_revenue', 0):.2f}")
            lines.append(f"- **Total Sales:** {ov.get('total_sales', 0)}")
            lines.append(f"- **AOV:** ${ov.get('aov', 0):.2f}")
            lines.append(f"- **Health Score:** {ov.get('health_score', 0)}/100")
            lines.append(f"- **Queue Items:** {ov.get('queue_items', 0)}")
            lines.append(f"- **Automation Streak:** {ov.get('automation_streak', 0)} days")
            lines.append("")

        # Content section (shared fallback)
        content = report.get("content", report.get("content_production", {}))
        if isinstance(content, dict) and content and rtype not in ("ceo_daily_briefing",):
            lines.append("## Content Production")
            lines.append("")
            for key, val in content.items():
                label = key.replace("_", " ").title()
                lines.append(f"- **{label}:** {val}")
            lines.append("")

        # Recommendations (for report types that don't inline them)
        recs = report.get("recommendations", [])
        if recs and rtype not in ("ceo_daily_briefing",):
            lines.append("## Recommendations")
            lines.append("")
            lines.append("| Priority | Area | Action |")
            lines.append("|----------|------|--------|")
            for rec in recs:
                lines.append(f"| {rec.get('priority', 'info').upper()} | {rec.get('area', 'general')} | {rec.get('action', '')} |")
            lines.append("")

        return "\n".join(lines)

    # ── Export to Analytics ─────────────────────────────────────────────────

    def export_fresh(self, phase7_only: bool = False) -> dict:
        """Generate all report types and persist them, returning paths.

        Args:
            phase7_only: If True, only export Phase 7 new report types.
        """
        if phase7_only:
            generated = []
            for name, fn in [
                ("ceo_daily_briefing", self.ceo_daily_briefing),
                ("morning_report", self.morning_report),
                ("afternoon_report", self.afternoon_report),
                ("evening_report", self.evening_report),
                ("revenue_report", self.revenue_report),
                ("publishing_report", self.publishing_report),
                ("department_report", self.department_report),
                ("automation_report", self.automation_report),
                ("learning_report", self.learning_report),
                ("business_health_report", self.business_health_report),
                ("executive_dashboard", self.executive_dashboard),
            ]:
                try:
                    report = fn()
                    self._save_report(name, report)
                    generated.append(name)
                except Exception as e:
                    generated.append(f"{name}:ERROR")

            print(f"[REPORTER] Exported {len(generated)} Phase 7 report types.")
            return {"date": self._today, "reports_generated": generated}

        daily = self.daily_summary()
        weekly = self.weekly_report()
        monthly = self.monthly_review()
        exec_snap = self.executive_snapshot()

        # Also generate Phase 7 reports
        phase7_names = []
        for name, fn in [
            ("ceo_daily_briefing", self.ceo_daily_briefing),
            ("revenue_report", self.revenue_report),
            ("publishing_report", self.publishing_report),
            ("department_report", self.department_report),
            ("business_health_report", self.business_health_report),
        ]:
            try:
                report = fn()
                self._save_report(name, report)
                phase7_names.append(name)
            except Exception:
                phase7_names.append(f"{name}:ERROR")

        # Write markdown versions
        md_path = REPORTS_DIR / f"report-{self._today}.md"
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(self.to_markdown(daily))

        return {
            "date": self._today,
            "reports_generated": [
                "daily_summary", "weekly_performance", "monthly_review", "executive_snapshot",
                *phase7_names,
            ],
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
