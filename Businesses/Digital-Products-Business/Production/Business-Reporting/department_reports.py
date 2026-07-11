"""Department Reports — 15 Department-Specific Report Generators.

Each department gets its own report generator that collects department-specific
data, computes KPIs, and generates structured reports in the standard format.

Departments:
  1. CEO (Executive Intelligence)
  2. COO (Operations)
  3. CSO (Strategy)
  4. CMO (Marketing)
  5. Sales
  6. Product
  7. Revenue
  8. Finance
  9. Content-Strategy
  10. Content-Writing
  11. Content-Agent
  12. Multi-Platform Publishing
  13. Daily-Report
  14. Product-Builder
  15. Operations (COO Detail)

Usage:
    from department_reports import DepartmentReportFactory

    factory = DepartmentReportFactory()
    ceo_report = factory.generate("ceo")
    marketing_report = factory.generate("marketing")
    factory.generate_all()  # All 15 departments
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

# ── Paths ─────────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent  # Business-OS
ANALYTICS_DIR = ROOT / "Analytics"
REVENUE_DIR = ANALYTICS_DIR / "revenue"
REPORTS_DIR = ANALYTICS_DIR / "reports"
DEPT_REPORTS_DIR = REPORTS_DIR / "departments"
BUSINESS_DIR = ROOT / "Businesses" / "Digital-Products-Business"
MEMORY_DIR = ROOT / "Memory"
AGENTS_DIR = ROOT / "Agents"
QUEUE_DIR = ROOT / "Queue"

DEPT_REPORTS_DIR.mkdir(parents=True, exist_ok=True)


# ── Helpers ───────────────────────────────────────────────────────────────────────

def _read_json(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_memory(agent_name: str) -> Optional[str]:
    """Read an agent's memory.md file."""
    path = AGENTS_DIR / agent_name / "memory.md"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return None


def _safe(val: Any, default: Any = 0) -> Any:
    return val if val is not None else default


# ═══════════════════════════════════════════════════════════════════════════════════
# BASE DEPARTMENT REPORT
# ═══════════════════════════════════════════════════════════════════════════════════

class BaseDepartmentReport:
    """Base class for all department reports."""

    department_name = ""
    department_id = ""

    def __init__(self):
        self._today = _today()
        self._now = _now()

    def generate(self) -> dict:
        """Generate the department report. Override in subclasses."""
        raise NotImplementedError

    def _save(self, report: dict) -> None:
        """Save report to disk."""
        dept_dir = DEPT_REPORTS_DIR / self.department_id
        dept_dir.mkdir(parents=True, exist_ok=True)
        path = dept_dir / f"{self.department_id}-report-{self._today}.json"
        path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")

        # Latest copy
        latest = dept_dir / f"latest-{self.department_id}.json"
        latest.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")

    def _collect_kpi_data(self, days: int = 30) -> list[dict]:
        kpis = []
        for i in range(days - 1, -1, -1):
            date = (datetime.now(timezone.utc) - timedelta(days=i)).strftime("%Y-%m-%d")
            data = _read_json(ANALYTICS_DIR / f"kpi-{date}.json")
            if data:
                kpis.append(data)
        return kpis

    def _collect_revenue_data(self, days: int = 30) -> list[dict]:
        revs = []
        for i in range(days - 1, -1, -1):
            date = (datetime.now(timezone.utc) - timedelta(days=i)).strftime("%Y-%m-%d")
            data = _read_json(REVENUE_DIR / f"revenue-dashboard-{date}.json")
            if data:
                revs.append(data)
        return revs

    def _read_latest_revenue(self) -> dict:
        return _read_json(REVENUE_DIR / "latest-revenue.json") or {}

    def _read_live_metrics(self) -> dict:
        return _read_json(ANALYTICS_DIR / "live-metrics.json") or {}


# ═══════════════════════════════════════════════════════════════════════════════════
# 1. CEO REPORT — Executive Intelligence
# ═══════════════════════════════════════════════════════════════════════════════════

class CEOReport(BaseDepartmentReport):
    """CEO department — executive intelligence & strategic guidance."""

    department_name = "CEO (Executive Intelligence)"
    department_id = "ceo"

    def generate(self) -> dict:
        kpis = self._collect_kpi_data(30)
        revs = self._collect_revenue_data(30)
        live = self._read_live_metrics()
        latest_rev = self._read_latest_revenue()

        # Revenue metrics
        total_rev = sum(r.get("metrics", {}).get("total_revenue", 0) for r in revs if r.get("metrics"))
        today_rev = latest_rev.get("today_revenue", 0)
        weekly_rev = sum(r.get("metrics", {}).get("week_revenue", 0) for r in revs[-7:] if r.get("metrics"))
        monthly_rev = sum(r.get("metrics", {}).get("month_revenue", 0) for r in revs[-30:] if r.get("metrics"))
        total_sales = sum(r.get("metrics", {}).get("total_sales", 0) for r in revs if r.get("metrics"))
        aov = round(total_rev / total_sales, 2) if total_sales else 0

        # Automation / queue
        days_run = sum(1 for k in kpis if k.get("orchestrator"))
        current_queue = 0
        if kpis:
            last_kpi = kpis[-1]
            current_queue = last_kpi.get("queue", {}).get("total", 0) if last_kpi.get("queue") else 0

        # Agent memory highlights
        ceo_memory = _read_memory("CEO-Agent")
        memory_sections = []
        if ceo_memory:
            for line in ceo_memory.split("\n"):
                if line.startswith("## "):
                    memory_sections.append(line.strip("# ").strip())

        # Platform breakdown
        platform_breakdown = {}
        queue = live.get("queue", {}) if isinstance(live, dict) else {}
        if isinstance(queue, dict):
            by_platform = queue.get("by_platform", {})
            if isinstance(by_platform, dict):
                platform_breakdown = by_platform

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "executive_summary": {
                "total_revenue": round(total_rev, 2),
                "today_revenue": round(today_rev, 2),
                "weekly_revenue": round(weekly_rev, 2),
                "monthly_revenue": round(monthly_rev, 2),
                "total_sales": total_sales,
                "aov": aov,
                "automation_days_run": days_run,
                "current_queue_items": current_queue,
            },
            "revenue_health": {
                "status": "active" if total_rev > 0 else "inactive",
                "revenue_trend": "increasing" if weekly_rev > 0 else "flat",
                "sales_pipeline": "engaged" if total_sales > 0 else "needs_activation",
            },
            "platform_coverage": {
                platform: count for platform, count in platform_breakdown.items()
            } if platform_breakdown else {"status": "no_platform_data"},
            "agent_memory_sections": memory_sections[:10] if memory_sections else ["No memory data"],
            "strategic_recommendations": self._recommendations(total_rev, today_rev, current_queue, days_run),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(total_rev: float, today_rev: float, queue: int, days_run: int) -> list[dict]:
        recs = []
        if today_rev == 0 and total_rev == 0:
            recs.append({"priority": "critical", "area": "revenue", "action": "No revenue detected. Verify Gumroad integration and publishing pipeline."})
        if queue > 75:
            recs.append({"priority": "high", "area": "operations", "action": f"Queue elevated ({queue} items). Prioritize content processing."})
        if days_run == 0:
            recs.append({"priority": "high", "area": "automation", "action": "Automation not running. Check orchestrator health."})
        recs.append({"priority": "medium", "area": "growth", "action": "Review content performance data and optimize top-performing formats."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 2. COO REPORT — Operations
# ═══════════════════════════════════════════════════════════════════════════════════

class COOReport(BaseDepartmentReport):
    """COO department — operations, queue management, system health."""

    department_name = "COO (Operations)"
    department_id = "coo"

    def generate(self) -> dict:
        kpis = self._collect_kpi_data(30)
        live = self._read_live_metrics()

        queue_data = live.get("queue", {}) if isinstance(live, dict) else {}
        queue_by_platform = queue_data.get("by_platform", {}) if isinstance(queue_data, dict) else {}
        queue_total = queue_data.get("total", 0) if isinstance(queue_data, dict) else 0

        # Queue trend over 7 days
        queue_trend = []
        for k in kpis[-7:]:
            if isinstance(k, dict):
                q = k.get("queue", {}) if isinstance(k, dict) else {}
                if isinstance(q, dict):
                    queue_trend.append({
                        "date": k.get("date", ""),
                        "total": q.get("total", 0),
                        "completed": q.get("completed", 0),
                    })

        # System health indicators
        mcp_status = {}
        if isinstance(live, dict):
            mcp = live.get("mcp", {})
            if isinstance(mcp, dict):
                mcp_status = {name: info.get("status", "unknown") if isinstance(info, dict) else "unknown"
                              for name, info in mcp.items()}

        days_run = sum(1 for k in kpis if k.get("orchestrator"))
        coo_memory = _read_memory("COO-Agent")

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "queue_status": {
                "current_total": queue_total,
                "by_platform": queue_by_platform if isinstance(queue_by_platform, dict) else {},
                "trend_7d": queue_trend,
            },
            "system_health": {
                "mcp_servers": mcp_status,
                "automation_days_run": days_run,
                "orchestrator_status": live.get("orchestrator", {}).get("today_status", "unknown") if isinstance(live.get("orchestrator"), dict) else "unknown",
            },
            "performance_metrics": {
                "avg_processing_time": "N/A",
                "queue_clear_rate": "N/A",
                "uptime_pct": round(days_run / 30 * 100, 1) if days_run else 0,
            },
            "operational_recommendations": self._recommendations(queue_total, days_run),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(queue: int, days_run: int) -> list[dict]:
        recs = []
        if queue > 100:
            recs.append({"priority": "critical", "area": "queue", "action": "Queue overload. Increase processing capacity or reduce content intake."})
        elif queue > 50:
            recs.append({"priority": "high", "area": "queue", "action": f"Queue at {queue} items. Schedule additional processing runs."})
        if days_run < 7:
            recs.append({"priority": "high", "area": "automation", "action": "Automation has low uptime. Verify scheduler and orchestrator config."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 3. CSO REPORT — Strategy
# ═══════════════════════════════════════════════════════════════════════════════════

class CSOReport(BaseDepartmentReport):
    """CSO department — competitive intelligence, market positioning, strategy."""

    department_name = "CSO (Strategy)"
    department_id = "cso"

    def generate(self) -> dict:
        kpis = self._collect_kpi_data(30)
        revs = self._collect_revenue_data(30)
        live = self._read_live_metrics()
        cso_memory = _read_memory("CSO-Agent")

        # Content distribution strategy
        queue = live.get("queue", {}) if isinstance(live, dict) else {}
        by_platform = queue.get("by_platform", {}) if isinstance(queue, dict) else {}
        total_items = sum(by_platform.values()) if isinstance(by_platform, dict) else 0

        platform_share = {}
        if isinstance(by_platform, dict) and total_items:
            for p, c in by_platform.items():
                platform_share[p] = round(c / total_items * 100, 1)

        # Revenue by platform (from revenue dashboards)
        platform_revenue = {}
        for r in revs:
            metrics = r.get("metrics", {}) if isinstance(r, dict) else {}
            if isinstance(metrics, dict):
                for p in ["tiktok", "instagram", "pinterest", "youtube", "bluesky"]:
                    val = metrics.get(f"{p}_revenue", 0)
                    if val:
                        platform_revenue[p] = platform_revenue.get(p, 0) + val

        total_rev = sum(rev.get("metrics", {}).get("total_revenue", 0) for rev in revs if rev.get("metrics"))

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "content_distribution": {
                "by_platform": by_platform if isinstance(by_platform, dict) else {},
                "platform_share_pct": platform_share,
            },
            "revenue_by_channel": platform_revenue if platform_revenue else {"status": "no_channel_data"},
            "competitive_position": {
                "total_market_reach": total_items,
                "revenue_generated": round(total_rev, 2),
                "channel_diversity": len(by_platform) if isinstance(by_platform, dict) else 0,
            },
            "strategic_growth_areas": self._identify_growth_areas(platform_share, total_rev),
        }
        self._save(report)
        return report

    @staticmethod
    def _identify_growth_areas(platform_share: dict, total_rev: float) -> list[dict]:
        areas = []
        if not platform_share:
            areas.append({"priority": "high", "area": "content_distribution", "action": "No platform distribution data. Start publishing to increase market presence."})
        else:
            for p, share in sorted(platform_share.items(), key=lambda x: -x[1]):
                if share < 10:
                    areas.append({"priority": "medium", "area": p, "action": f"Low share ({share}%). Increase content output for this channel."})
        if total_rev == 0:
            areas.append({"priority": "critical", "area": "monetization", "action": "No revenue generated. Review monetization strategy and product offers."})
        return areas


# ═══════════════════════════════════════════════════════════════════════════════════
# 4. CMO REPORT — Marketing
# ═══════════════════════════════════════════════════════════════════════════════════

class CMOReport(BaseDepartmentReport):
    """CMO department — marketing campaigns, audience growth, brand awareness."""

    department_name = "CMO (Marketing)"
    department_id = "marketing"

    def generate(self) -> dict:
        kpis = self._collect_kpi_data(30)
        live = self._read_live_metrics()
        marketing_memory = _read_memory("Marketing-Agent")

        queue = live.get("queue", {}) if isinstance(live, dict) else {}
        by_platform = queue.get("by_platform", {}) if isinstance(queue, dict) else {}

        # Content output over 30 days
        total_content = sum(by_platform.values()) if isinstance(by_platform, dict) else 0
        content_per_platform = by_platform if isinstance(by_platform, dict) else {}

        # Publishing metrics (from Part 10)
        pub_stats = _read_json(REVENUE_DIR / "publishing-stats.json") or {}
        pub_stats_data = pub_stats.get("stats", {}) if isinstance(pub_stats, dict) else {}
        total_publishes = pub_stats_data.get("total", 0) if isinstance(pub_stats_data, dict) else 0

        # Email metrics (from Part 11)
        email_sales = _read_json(REVENUE_DIR / "email-sales-stats.json") or {}
        email_data = email_sales.get("emails", {}) if isinstance(email_sales, dict) else {}
        email_sent = email_data.get("sent", 0) if isinstance(email_data, dict) else 0
        email_success = email_data.get("success_rate", 0) if isinstance(email_data, dict) else 0

        # Content memory insights
        content_memory = _read_json(ANALYTICS_DIR / "content-memory.json") or {}
        hooks_count = len(content_memory.get("hooks_used", [])) if isinstance(content_memory, dict) else 0
        themes_count = len(content_memory.get("themes_covered", [])) if isinstance(content_memory, dict) else 0

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "content_output": {
                "total_30d": total_content,
                "by_platform": content_per_platform,
                "total_publishes": total_publishes,
            },
            "email_marketing": {
                "sent": email_sent,
                "success_rate_pct": email_success,
            },
            "brand_reach": {
                "hooks_generated": hooks_count,
                "themes_covered": themes_count,
                "platforms_active": len(content_per_platform),
            },
            "marketing_recommendations": self._recommendations(total_content, email_sent),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(content: int, emails: int) -> list[dict]:
        recs = []
        if content < 10:
            recs.append({"priority": "high", "area": "content", "action": "Low content output. Ramp up production across all platforms."})
        if emails == 0:
            recs.append({"priority": "medium", "area": "email", "action": "Email marketing inactive. Set up email sequences."})
        recs.append({"priority": "low", "area": "growth", "action": "Test new content formats and expand to additional platforms."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 5. SALES REPORT
# ═══════════════════════════════════════════════════════════════════════════════════

class SalesReport(BaseDepartmentReport):
    """Sales department — revenue, conversions, offers, product sales."""

    department_name = "Sales"
    department_id = "sales"

    def generate(self) -> dict:
        revs = self._collect_revenue_data(30)
        latest_rev = self._read_latest_revenue()
        sales_memory = _read_memory("Sales-Agent")

        total_rev = sum(r.get("metrics", {}).get("total_revenue", 0) for r in revs if r.get("metrics"))
        today_rev = latest_rev.get("today_revenue", 0)
        today_sales = latest_rev.get("today_sales", 0)
        total_sales = sum(r.get("metrics", {}).get("total_sales", 0) for r in revs if r.get("metrics"))
        aov = round(total_rev / total_sales, 2) if total_sales else 0

        # Gumroad product data
        gumroad_data = _read_json(ROOT / "Analytics" / "gumroad-sales.json") or {}

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "revenue_summary": {
                "total_revenue": round(total_rev, 2),
                "today_revenue": round(today_rev, 2),
                "today_sales": today_sales,
                "total_sales": total_sales,
                "aov": aov,
            },
            "products": {
                "total_products": len(gumroad_data.get("products", [])) if isinstance(gumroad_data, dict) else 0,
                "best_sellers": gumroad_data.get("best_sellers", []) if isinstance(gumroad_data, dict) else [],
            },
            "conversion_metrics": {
                "revenue_per_sale": aov,
                "sales_velocity": round(total_sales / 30, 1) if total_sales else 0,
            },
            "sales_recommendations": self._recommendations(total_rev, total_sales),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(total_rev: float, total_sales: int) -> list[dict]:
        recs = []
        if total_rev == 0:
            recs.append({"priority": "critical", "area": "revenue", "action": "No sales yet. Activate Gumroad products and drive traffic through content."})
        if total_sales < 5:
            recs.append({"priority": "high", "area": "conversion", "action": "Low sales volume. Optimize CTAs and offer placement in content."})
        recs.append({"priority": "low", "area": "upsell", "action": "Review product bundling opportunities to increase AOV."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 6. PRODUCT REPORT
# ═══════════════════════════════════════════════════════════════════════════════════

class ProductReport(BaseDepartmentReport):
    """Product department — product portfolio, quality, lifecycle."""

    department_name = "Product"
    department_id = "product"

    def generate(self) -> dict:
        products_dir = BUSINESS_DIR / "Products"
        product_files = list(products_dir.glob("*.md")) if products_dir.exists() else []
        product_memory = _read_memory("Product-Agent")
        revs = self._collect_revenue_data(30)

        total_rev = sum(r.get("metrics", {}).get("total_revenue", 0) for r in revs if r.get("metrics"))

        # Product categories from filenames
        product_categories = defaultdict(list)
        for pf in product_files:
            name = pf.stem.replace("-", " ").title()
            content = pf.read_text(encoding="utf-8") if pf.exists() else ""
            if "journal" in pf.stem.lower():
                product_categories["journals"].append(name)
            elif "workbook" in pf.stem.lower() or "worksheet" in pf.stem.lower():
                product_categories["workbooks"].append(name)
            elif "tracker" in pf.stem.lower() or "planner" in pf.stem.lower():
                product_categories["planners"].append(name)
            else:
                product_categories["other"].append(name)

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "product_portfolio": {
                "total_products": len(product_files),
                "categories": {k: len(v) for k, v in product_categories.items()},
                "products_by_category": dict(product_categories),
            },
            "revenue_by_product": {
                "total_product_revenue": round(total_rev, 2),
            },
            "product_health": {
                "avg_products_per_category": round(len(product_files) / max(len(product_categories), 1), 1),
                "coverage_gaps": self._find_gaps(product_categories),
            },
            "product_recommendations": self._recommendations(len(product_files), total_rev),
        }
        self._save(report)
        return report

    @staticmethod
    def _find_gaps(categories: dict) -> list[str]:
        gaps = []
        if "workbooks" not in categories or len(categories.get("workbooks", [])) < 2:
            gaps.append("More workbooks needed")
        if "planners" not in categories or len(categories.get("planners", [])) < 2:
            gaps.append("Expand planner category")
        if "journals" not in categories or len(categories.get("journals", [])) < 2:
            gaps.append("Add more journal products")
        return gaps

    @staticmethod
    def _recommendations(count: int, rev: float) -> list[dict]:
        recs = []
        if count < 10:
            recs.append({"priority": "high", "area": "catalog", "action": f"Only {count} products. Expand product catalog to 20+."})
        if rev == 0:
            recs.append({"priority": "critical", "area": "monetization", "action": "Products exist but no revenue. Verify Gumroad integration and product links."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 7. REVENUE REPORT
# ═══════════════════════════════════════════════════════════════════════════════════

class RevenueReport(BaseDepartmentReport):
    """Revenue department — daily revenue, trends, growth analysis."""

    department_name = "Revenue"
    department_id = "revenue"

    def generate(self) -> dict:
        revs = self._collect_revenue_data(60)  # 60 days for comparison
        latest_rev = self._read_latest_revenue()
        revenue_memory = _read_memory("Revenue-Agent")

        current_month = revs[-30:] if len(revs) >= 30 else revs
        previous_month = revs[-60:-30] if len(revs) >= 60 else []

        current_total = sum(r.get("metrics", {}).get("total_revenue", 0) for r in current_month if r.get("metrics"))
        previous_total = sum(r.get("metrics", {}).get("total_revenue", 0) for r in previous_month if r.get("metrics"))
        growth = round((current_total - previous_total) / previous_total * 100, 1) if previous_total else 0

        today_rev = latest_rev.get("today_revenue", 0)
        today_sales = latest_rev.get("today_sales", 0)

        daily_trend = []
        for r in revs[-14:]:
            if isinstance(r, dict):
                metrics = r.get("metrics", {}) if isinstance(r, dict) else {}
                if isinstance(metrics, dict):
                    daily_trend.append({
                        "date": r.get("generated_at", "")[:10] if r.get("generated_at") else "",
                        "revenue": metrics.get("today_revenue", 0),
                        "sales": metrics.get("today_sales", 0),
                    })

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "revenue_summary": {
                "today_revenue": round(today_rev, 2),
                "today_sales": today_sales,
                "current_month_revenue": round(current_total, 2),
                "previous_month_revenue": round(previous_total, 2),
                "growth_pct": growth,
                "daily_trend_14d": daily_trend,
            },
            "revenue_health": {
                "status": "growing" if growth > 0 else "declining" if growth < 0 else "flat",
                "avg_daily_revenue_7d": round(sum(r.get("metrics", {}).get("today_revenue", 0) for r in revs[-7:] if r.get("metrics")) / 7, 2) if revs else 0,
            },
            "revenue_recommendations": self._recommendations(today_rev, growth),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(today_rev: float, growth: float) -> list[dict]:
        recs = []
        if today_rev == 0:
            recs.append({"priority": "critical", "area": "revenue", "action": "Zero revenue today. Investigate Gumroad and traffic sources."})
        if growth < -20:
            recs.append({"priority": "high", "area": "growth", "action": f"Revenue declining ({growth}%). Review monetization strategy."})
        if growth > 20:
            recs.append({"priority": "low", "area": "optimization", "action": "Positive momentum. Double down on working channels."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 8. FINANCE REPORT
# ═══════════════════════════════════════════════════════════════════════════════════

class FinanceReport(BaseDepartmentReport):
    """Finance department — costs, profitability, financial health."""

    department_name = "Finance"
    department_id = "finance"

    def generate(self) -> dict:
        revs = self._collect_revenue_data(30)
        latest_rev = self._read_latest_revenue()
        finance_memory = _read_memory("Finance-Agent")

        total_rev = sum(r.get("metrics", {}).get("total_revenue", 0) for r in revs if r.get("metrics"))
        today_rev = latest_rev.get("today_revenue", 0)
        total_sales = sum(r.get("metrics", {}).get("total_sales", 0) for r in revs if r.get("metrics"))
        aov = round(total_rev / total_sales, 2) if total_sales else 0

        # Estimated costs (API keys, infrastructure)
        estimated_costs = {
            "api_costs_monthly": 0,
            "infrastructure": 0,
            "tools_subscriptions": 0,
        }

        monthly_rev = sum(r.get("metrics", {}).get("month_revenue", 0) for r in revs[-30:] if r.get("metrics"))

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "financial_summary": {
                "total_revenue": round(total_rev, 2),
                "today_revenue": round(today_rev, 2),
                "monthly_revenue": round(monthly_rev, 2),
                "total_sales": total_sales,
                "aov": aov,
            },
            "estimated_costs": estimated_costs,
            "profitability": {
                "estimated_monthly_profit": round(monthly_rev - sum(estimated_costs.values()), 2),
                "margin_pct": round((monthly_rev - sum(estimated_costs.values())) / monthly_rev * 100, 1) if monthly_rev else 0,
                "status": "pre_revenue" if total_rev == 0 else "operational",
            },
            "financial_recommendations": self._recommendations(total_rev, monthly_rev),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(total_rev: float, monthly_rev: float) -> list[dict]:
        recs = []
        if total_rev == 0:
            recs.append({"priority": "critical", "area": "revenue", "action": "Pre-revenue. Focus on activating first sales channel to establish cash flow."})
        if monthly_rev < 100:
            recs.append({"priority": "high", "area": "growth", "action": "Monthly revenue below $100. Scale content production to drive sales."})
        recs.append({"priority": "low", "area": "costs", "action": "Review API usage and tool subscriptions for cost optimization."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 9. CONTENT-STRATEGY REPORT
# ═══════════════════════════════════════════════════════════════════════════════════

class ContentStrategyReport(BaseDepartmentReport):
    """Content-Strategy department — content themes, angles, performance."""

    department_name = "Content-Strategy"
    department_id = "content_strategy"

    def generate(self) -> dict:
        content_memory = _read_json(ANALYTICS_DIR / "content-memory.json") or {}
        cs_memory = _read_memory("Content-Strategy-Agent")
        kpis = self._collect_kpi_data(30)

        hooks = content_memory.get("hooks_used", []) if isinstance(content_memory, dict) else []
        themes = content_memory.get("themes_covered", []) if isinstance(content_memory, dict) else []
        quality_history = content_memory.get("quality_history", []) if isinstance(content_memory, dict) else []
        iterations = content_memory.get("learning_iterations", 0) if isinstance(content_memory, dict) else 0

        # Average quality score
        avg_quality = 0
        if quality_history:
            scores = [q.get("score", 0) for q in quality_history if isinstance(q, dict)]
            avg_quality = round(sum(scores) / len(scores), 1) if scores else 0

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "content_strategy": {
                "themes_covered": themes if isinstance(themes, list) else [],
                "hooks_generated": hooks if isinstance(hooks, list) else [],
                "learning_iterations": iterations,
                "avg_quality_score": avg_quality,
            },
            "strategy_effectiveness": {
                "total_themes": len(themes) if isinstance(themes, list) else 0,
                "total_hooks": len(hooks) if isinstance(hooks, list) else 0,
                "quality_trend": "improving" if avg_quality >= 7 else "needs_improvement",
            },
            "content_recommendations": self._recommendations(themes, hooks, avg_quality),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(themes, hooks, quality):
        recs = []
        if isinstance(themes, list) and len(themes) < 5:
            recs.append({"priority": "medium", "area": "themes", "action": "Limited content themes. Expand to cover related topics."})
        if isinstance(hooks, list) and len(hooks) < 10:
            recs.append({"priority": "medium", "area": "hooks", "action": "Hook library small. Generate more hooks and test variants."})
        if quality < 7:
            recs.append({"priority": "high", "area": "quality", "action": f"Avg quality score {quality}/10. Improve content quality through iteration."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 10. CONTENT-WRITING REPORT
# ══════════════════════════════════════════════════════════════════════════════════

class ContentWritingReport(BaseDepartmentReport):
    """Content-Writing department — script output, word count, writing quality."""

    department_name = "Content-Writing"
    department_id = "content_writing"

    def generate(self) -> dict:
        cw_memory = _read_memory("Content-Writing-Agent")
        content_memory = _read_json(ANALYTICS_DIR / "content-memory.json") or {}
        kpis = self._collect_kpi_data(30)

        quality_history = content_memory.get("quality_history", []) if isinstance(content_memory, dict) else []
        iterations = content_memory.get("learning_iterations", 0) if isinstance(content_memory, dict) else 0
        avg_quality = 0
        if quality_history:
            scores = [q.get("score", 0) for q in quality_history if isinstance(q, dict)]
            avg_quality = round(sum(scores) / len(scores), 1) if scores else 0

        # Content output from queue
        live = self._read_live_metrics()
        queue = live.get("queue", {}) if isinstance(live, dict) else {}
        by_platform = queue.get("by_platform", {}) if isinstance(queue, dict) else {}
        total_items = sum(by_platform.values()) if isinstance(by_platform, dict) else 0

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "writing_output": {
                "scripts_generated": total_items,
                "content_iterations": iterations,
                "avg_quality_score": avg_quality,
            },
            "quality_metrics": {
                "last_score": quality_history[-1].get("score", 0) if quality_history else 0,
                "quality_gate_pass_rate": round(
                    sum(1 for q in quality_history if isinstance(q, dict) and q.get("score", 0) >= 8) / max(len(quality_history), 1) * 100, 1
                ) if quality_history else 0,
            },
            "writing_recommendations": self._recommendations(total_items, avg_quality),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(count: int, quality: float) -> list[dict]:
        recs = []
        if count < 10:
            recs.append({"priority": "high", "area": "output", "action": "Low content output. Increase script generation cadence."})
        if quality < 8:
            recs.append({"priority": "high", "area": "quality", "action": f"Content quality below 8.0. Focus on hook strength and retention."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 11. CONTENT-AGENT REPORT
# ══════════════════════════════════════════════════════════════════════════════════

class ContentAgentReport(BaseDepartmentReport):
    """Content-Agent department — multi-modal content (video, image, text)."""

    department_name = "Content-Agent"
    department_id = "content_agent"

    def generate(self) -> dict:
        content_memory = _read_json(ANALYTICS_DIR / "content-memory.json") or {}
        live = self._read_live_metrics()
        kpis = self._collect_kpi_data(30)

        # Content type breakdown (video vs text)
        queue = live.get("queue", {}) if isinstance(live, dict) else {}
        by_platform = queue.get("by_platform", {}) if isinstance(queue, dict) else {}

        calls = content_memory.get("llm_calls", {}) if isinstance(content_memory, dict) else {}
        tokens_used = content_memory.get("tokens_used", 0) if isinstance(content_memory, dict) else 0
        iterations = content_memory.get("learning_iterations", 0) if isinstance(content_memory, dict) else 0

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "content_operations": {
                "platform_breakdown": by_platform if isinstance(by_platform, dict) else {},
                "learning_iterations": iterations,
            },
            "resource_usage": {
                "llm_calls": calls if isinstance(calls, dict) else {},
                "tokens_used": tokens_used,
            },
            "agent_recommendations": self._recommendations(by_platform, iterations),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(by_platform, iterations):
        recs = []
        if isinstance(by_platform, dict) and not by_platform:
            recs.append({"priority": "high", "area": "production", "action": "No content in queue. Activate pipeline to start production."})
        if iterations < 5:
            recs.append({"priority": "medium", "area": "learning", "action": "Low learning iterations. Run Content Factory to gather performance data."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 12. MULTI-PLATFORM PUBLISHING REPORT
# ══════════════════════════════════════════════════════════════════════════════════

class PublishingReport(BaseDepartmentReport):
    """Multi-Platform Publishing department — publish success, platform distribution."""

    department_name = "Multi-Platform Publishing"
    department_id = "publishing"

    def generate(self) -> dict:
        pub_stats = _read_json(REVENUE_DIR / "publishing-stats.json") or {}
        pub_data = pub_stats.get("stats", pub_stats) if isinstance(pub_stats, dict) else {}
        live = self._read_live_metrics()
        pub_memory = _read_memory("Multi-Platform-Publishing-Agent")

        queue = live.get("queue", {}) if isinstance(live, dict) else {}
        by_platform = queue.get("by_platform", {}) if isinstance(queue, dict) else {}

        total_pub = pub_data.get("total", 0) if isinstance(pub_data, dict) else 0
        success_rate = pub_data.get("success_rate", 0) if isinstance(pub_data, dict) else 0
        failed_pub = pub_data.get("failed", 0) if isinstance(pub_data, dict) else 0

        # WoopSocial accounts availability
        woop_accounts = {
            "tiktok": "141093572425285632",
            "instagram": "141831129308069888",
            "pinterest": "141088766566596608",
        }

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "publishing_summary": {
                "total_publishes": total_pub,
                "success_rate_pct": success_rate,
                "failed_publishes": failed_pub,
                "queue_by_platform": by_platform if isinstance(by_platform, dict) else {},
            },
            "platform_availability": {
                platform: "configured" for platform in woop_accounts
            },
            "publishing_recommendations": self._recommendations(total_pub, success_rate),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(total: int, rate: float) -> list[dict]:
        recs = []
        if total == 0:
            recs.append({"priority": "critical", "area": "publishing", "action": "No content published. Verify WoopSocial API key and account connections."})
        if rate < 80:
            recs.append({"priority": "high", "area": "reliability", "action": f"Publishing success rate {rate}%. Investigate failed deliveries."})
        recs.append({"priority": "low", "area": "expansion", "action": "Add Bluesky and YouTube Shorts to auto-publish pipeline."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 13. DAILY-REPORT REPORT
# ══════════════════════════════════════════════════════════════════════════════════

class DailyReportReport(BaseDepartmentReport):
    """Daily-Report department — reporting system health, report generation stats."""

    department_name = "Daily-Report"
    department_id = "daily_report"

    def generate(self) -> dict:
        # Check existing reports
        daily_dir = REPORTS_DIR / "daily"
        weekly_dir = REPORTS_DIR / "weekly"
        monthly_dir = REPORTS_DIR / "monthly"
        dept_dir = DEPT_REPORTS_DIR

        daily_reports = list(daily_dir.glob("*.json")) if daily_dir.exists() else []
        weekly_reports = list(weekly_dir.glob("*.json")) if weekly_dir.exists() else []
        monthly_reports = list(monthly_dir.glob("*.json")) if monthly_dir.exists() else []
        dept_reports = list(dept_dir.glob("**/*.json")) if dept_dir.exists() else []

        report_memory = _read_memory("Daily-Report-Agent")

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "reporting_health": {
                "daily_reports_generated": len(daily_reports),
                "weekly_reports_generated": len(weekly_reports),
                "monthly_reports_generated": len(monthly_reports),
                "department_reports_generated": len(dept_reports),
                "last_daily_report": str(daily_reports[-1].name) if daily_reports else "none",
                "last_weekly_report": str(weekly_reports[-1].name) if weekly_reports else "none",
                "last_monthly_report": str(monthly_reports[-1].name) if monthly_reports else "none",
            },
            "report_generation": {
                "today": _today(),
                "all_reports_available": all([len(daily_reports) > 0, len(weekly_reports) > 0, len(monthly_reports) > 0]),
            },
            "reporting_recommendations": self._recommendations(daily_reports, weekly_reports, monthly_reports),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(daily, weekly, monthly):
        recs = []
        if not daily:
            recs.append({"priority": "high", "area": "daily", "action": "No daily reports generated. Run reporting system."})
        if not weekly:
            recs.append({"priority": "medium", "area": "weekly", "action": "No weekly reports. Schedule weekly report generation."})
        if not monthly:
            recs.append({"priority": "medium", "area": "monthly", "action": "No monthly reports. Schedule monthly review generation."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 14. PRODUCT-BUILDER REPORT
# ══════════════════════════════════════════════════════════════════════════════════

class ProductBuilderReport(BaseDepartmentReport):
    """Product-Builder department — product creation, iteration, quality."""

    department_name = "Product-Builder"
    department_id = "product_builder"

    def generate(self) -> dict:
        products_dir = BUSINESS_DIR / "Products"
        product_files = list(products_dir.glob("*.md")) if products_dir.exists() else []
        gumroad_data = _read_json(ROOT / "Analytics" / "gumroad-sales.json") or {}

        products = []
        for pf in product_files:
            content = pf.read_text(encoding="utf-8")
            products.append({
                "name": pf.stem.replace("-", " ").title(),
                "file": pf.name,
                "size_kb": round(pf.stat().st_size / 1024, 1),
            })

        builder_memory = _read_memory("Product-Builder-Agent")

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "product_inventory": {
                "total_products": len(products),
                "products": products,
                "gumroad_products": len(gumroad_data.get("products", [])) if isinstance(gumroad_data, dict) else 0,
            },
            "product_quality": {
                "avg_product_size_kb": round(sum(p["size_kb"] for p in products) / len(products), 1) if products else 0,
            },
            "builder_recommendations": self._recommendations(len(products)),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(count: int) -> list[dict]:
        recs = []
        if count < 15:
            recs.append({"priority": "high", "area": "catalog", "action": f"Only {count} products shipped. Run Product Factory to generate more."})
        recs.append({"priority": "low", "area": "optimization", "action": "Audit existing products for quality improvements and price optimization."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# 15. OPERATIONS REPORT (COO Detail)
# ══════════════════════════════════════════════════════════════════════════════════

class OperationsReport(BaseDepartmentReport):
    """Operations department — infrastructure, integrations, automation health."""

    department_name = "Operations"
    department_id = "operations"

    def generate(self) -> dict:
        live = self._read_live_metrics()
        ops_memory = _read_memory("Operations-Agent")
        kpis = self._collect_kpi_data(30)

        # MCP server health
        mcp = live.get("mcp", {}) if isinstance(live, dict) else {}
        mcp_health = {}
        if isinstance(mcp, dict):
            for name, info in mcp.items():
                if isinstance(info, dict):
                    mcp_health[name] = {
                        "status": info.get("status", "unknown"),
                        "last_checked": info.get("last_checked", ""),
                    }
                else:
                    mcp_health[name] = {"status": str(info), "last_checked": ""}

        days_run = sum(1 for k in kpis if k.get("orchestrator"))

        # Queue data
        queue = live.get("queue", {}) if isinstance(live, dict) else {}
        queue_total = queue.get("total", 0) if isinstance(queue, dict) else 0

        report = {
            "report_type": f"department_{self.department_id}",
            "department": self.department_name,
            "generated_at": self._now,
            "date": self._today,
            "infrastructure_health": {
                "mcp_servers": mcp_health,
                "automation_uptime_days": days_run,
                "queue_total": queue_total,
            },
            "system_status": {
                "orchestrator": live.get("orchestrator", {}).get("today_status", "unknown") if isinstance(live.get("orchestrator"), dict) else "unknown",
                "last_run": live.get("orchestrator", {}).get("last_run", "") if isinstance(live.get("orchestrator"), dict) else "",
            },
            "operations_recommendations": self._recommendations(mcp_health, days_run),
        }
        self._save(report)
        return report

    @staticmethod
    def _recommendations(mcp_health: dict, days_run: int) -> list[dict]:
        recs = []
        dead_servers = [name for name, info in mcp_health.items() if info.get("status") != "healthy"]
        if dead_servers:
            recs.append({"priority": "high", "area": "infrastructure", "action": f"MCP servers down: {', '.join(dead_servers)}. Restart required."})
        if days_run < 3:
            recs.append({"priority": "critical", "area": "automation", "action": "Automation barely running. Emergency intervention needed."})
        return recs


# ═══════════════════════════════════════════════════════════════════════════════════
# FACTORY
# ═══════════════════════════════════════════════════════════════════════════════════

DEPARTMENT_REGISTRY = {
    "ceo": CEOReport,
    "coo": COOReport,
    "cso": CSOReport,
    "marketing": CMOReport,
    "sales": SalesReport,
    "product": ProductReport,
    "revenue": RevenueReport,
    "finance": FinanceReport,
    "content_strategy": ContentStrategyReport,
    "content_writing": ContentWritingReport,
    "content_agent": ContentAgentReport,
    "publishing": PublishingReport,
    "daily_report": DailyReportReport,
    "product_builder": ProductBuilderReport,
    "operations": OperationsReport,
}

DEPARTMENT_NAMES = {
    "ceo": "CEO (Executive Intelligence)",
    "coo": "COO (Operations)",
    "cso": "CSO (Strategy)",
    "marketing": "CMO (Marketing)",
    "sales": "Sales",
    "product": "Product",
    "revenue": "Revenue",
    "finance": "Finance",
    "content_strategy": "Content-Strategy",
    "content_writing": "Content-Writing",
    "content_agent": "Content-Agent",
    "publishing": "Multi-Platform Publishing",
    "daily_report": "Daily-Report",
    "product_builder": "Product-Builder",
    "operations": "Operations",
}


class DepartmentReportFactory:
    """Factory that generates reports for all 15 departments."""

    def __init__(self):
        self._today = _today()

    def generate(self, dept_id: str) -> dict:
        """Generate a report for one department by ID."""
        cls = DEPARTMENT_REGISTRY.get(dept_id)
        if not cls:
            return {"status": "error", "error": f"Unknown department: {dept_id}"}
        reporter = cls()
        return reporter.generate()

    def generate_all(self) -> dict:
        """Generate reports for all 15 departments."""
        results = {}
        for dept_id in DEPARTMENT_REGISTRY:
            try:
                results[dept_id] = self.generate(dept_id)
            except Exception as exc:
                logger.error(f"Failed to generate {dept_id} report: {exc}")
                results[dept_id] = {"status": "error", "error": str(exc)}
        return results

    def summary(self) -> str:
        """Return a human-readable summary of all department reports."""
        lines = ["=== Department Reports — Summary ==="]
        lines.append(f"Date: {self._today}")
        lines.append(f"Total Departments: {len(DEPARTMENT_REGISTRY)}")
        lines.append("")

        for dept_id, name in DEPARTMENT_NAMES.items():
            report_path = DEPT_REPORTS_DIR / dept_id / f"latest-{dept_id}.json"
            report = _read_json(report_path)
            if report:
                # Extract a key metric from each department
                status = "generated"
                lines.append(f"  [{status.upper():>12s}] {name}")
            else:
                lines.append(f"  [{'PENDING':>12s}] {name}")

        lines.append("")
        lines.append(f"Reports directory: {DEPT_REPORTS_DIR}")
        return "\n".join(lines)

    @staticmethod
    def list_departments() -> list[dict]:
        """Return the list of all departments."""
        return [
            {"id": dept_id, "name": name}
            for dept_id, name in DEPARTMENT_NAMES.items()
        ]


# ═══════════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════════

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Department Reports — 15 Department-Specific Report Generators")
    parser.add_argument("command", nargs="?", default="all",
                        choices=["all", "list", "summary"] + list(DEPARTMENT_REGISTRY.keys()))
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()
    factory = DepartmentReportFactory()

    if args.command == "list":
        depts = factory.list_departments()
        if args.json:
            print(json.dumps(depts, indent=2))
        else:
            print(f"\n  15 Departments Available:")
            print(f"  {'=' * 50}")
            for d in depts:
                print(f"    {d['id']:20s} — {d['name']}")
            print()
        return 0

    elif args.command == "summary":
        summary = factory.summary()
        if args.json:
            print(json.dumps({"summary": summary}))
        else:
            print(summary)
        return 0

    elif args.command == "all":
        results = factory.generate_all()
        if args.json:
            print(json.dumps(results, indent=2, default=str))
        else:
            success = sum(1 for r in results.values() if r.get("status") != "error")
            failed = sum(1 for r in results.values() if r.get("status") == "error")
            print(f"\n  Department Reports Generated — {_today()}")
            print(f"  {'=' * 50}")
            print(f"  Successful: {success}/15")
            print(f"  Failed:     {failed}/15")
            print(f"  Directory:  {DEPT_REPORTS_DIR}")
            print()
            for dept_id, name in DEPARTMENT_NAMES.items():
                r = results.get(dept_id, {})
                if r.get("status") == "error":
                    print(f"    [!] {name} — ERROR: {r.get('error', 'unknown')}")
                else:
                    print(f"    [OK] {name}")
            print()
        return 0

    elif args.command in DEPARTMENT_REGISTRY:
        result = factory.generate(args.command)
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            dept_name = DEPARTMENT_NAMES.get(args.command, args.command)
            print(f"\n  Department Report — {dept_name}")
            print(f"  {'=' * 50}")
            # Print key fields
            for key, val in result.items():
                if key in ("report_type", "department", "generated_at", "date"):
                    print(f"  {key.replace('_', ' ').title():30s} {val}")
                elif isinstance(val, dict):
                    for sub_key, sub_val in val.items():
                        if not isinstance(sub_val, (dict, list)):
                            print(f"  {sub_key.replace('_', ' ').title():30s} {sub_val}")
            print()
        return 0

    else:
        print(f"  Unknown command: {args.command}")
        return 1


if __name__ == "__main__":
    main()
