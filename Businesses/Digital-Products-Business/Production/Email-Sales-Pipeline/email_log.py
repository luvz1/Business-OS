"""Email & Sales Log — Tracking, aggregation, and analytics export.

Provides structured logging for all email sends and sales events,
with daily aggregation and analytics export to the Analytics directory.

Usage:
    from email_log import EmailSalesLog

    log = EmailSalesLog()
    stats = log.get_email_stats(days=7)
    export = log.export_to_analytics()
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
PM_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PM_DIR.parent.parent.parent.parent.parent / "output" / "email-sales"
LOGS_DIR = OUTPUT_DIR / "logs"
DAILY_DIR = LOGS_DIR / "daily"
ANALYTICS_DIR = PM_DIR.parent.parent.parent.parent.parent / "Analytics" / "revenue"

EMAIL_LOG_FILE = LOGS_DIR / "emails.jsonl"
SALES_LOG_FILE = LOGS_DIR / "sales.jsonl"
ERROR_LOG_FILE = LOGS_DIR / "errors.jsonl"

for d in [LOGS_DIR, DAILY_DIR, ANALYTICS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Email & Sales Log ──────────────────────────────────────────────────────────

class EmailSalesLog:
    """Central logging and analytics for email and sales operations.

    Provides:
      - Append-only JSONL logging for email sends and sales events
      - Error event logging with categorisation
      - Daily aggregation files
      - Stats queries (by day, template, product)
      - Analytics export to Analytics/revenue/
    """

    # ── Logging ─────────────────────────────────────────────────────────────

    def log_email_send(self, result: dict) -> None:
        """Log an email send event to the JSONL log.

        Args:
            result: Result dict from EmailClient.send().
        """
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": "email_send",
            **{k: v for k, v in result.items() if k != "event"},
        }
        EMAIL_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(EMAIL_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, default=str) + "\n")

        self._update_daily_email(record)

        if result.get("status") == "failed":
            with open(ERROR_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, default=str) + "\n")

    def log_sale_event(self, event: str, data: dict) -> None:
        """Log a sales event (purchase, refund, etc.) to the JSONL log.

        Args:
            event: Event type (purchase, refund, subscription).
            data: Event data dict.
        """
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": f"sale_{event}",
            **data,
        }
        SALES_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(SALES_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, default=str) + "\n")

        self._update_daily_sale(record)

    def log_error(self, source: str, error: str, context: Optional[dict] = None) -> None:
        """Log an error event.

        Args:
            source: Error source component (email_client, sales_tracker, etc.).
            error: Error message.
            context: Optional context dict.
        """
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": "error",
            "source": source,
            "error": str(error)[:500],
            "context": context or {},
        }
        with open(ERROR_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, default=str) + "\n")

    # ── Daily Aggregation ───────────────────────────────────────────────────

    def _update_daily_email(self, record: dict) -> None:
        """Update the daily email aggregation file."""
        day = record["timestamp"][:10]
        daily_file = DAILY_DIR / f"{day}.json"

        if daily_file.exists():
            try:
                daily = json.loads(daily_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                daily = self._empty_daily_email(day)
        else:
            daily = self._empty_daily_email(day)

        status = record.get("status", "unknown")
        daily["emails"][status] = daily["emails"].get(status, 0) + 1
        daily["total"] += 1

        template = record.get("template", "unknown")
        daily["by_template"][template] = daily["by_template"].get(template, 0) + 1

        daily_file.parent.mkdir(parents=True, exist_ok=True)
        with open(daily_file, "w", encoding="utf-8") as f:
            json.dump(daily, f, indent=2)

    def _update_daily_sale(self, record: dict) -> None:
        """Update the daily sales aggregation file."""
        day = record["timestamp"][:10]
        daily_file = DAILY_DIR / f"{day}.json"

        if daily_file.exists():
            try:
                daily = json.loads(daily_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                daily = self._empty_daily_sale(day)
        else:
            daily = self._empty_daily_sale(day)

        event = record.get("event", "sale_unknown")
        daily["sales"]["total"] += 1
        if "purchase" in event:
            price = float(record.get("price", 0))
            daily["sales"]["revenue"] += price
            daily["sales"]["count"] += 1
        elif "refund" in event:
            daily["sales"]["refunds"] += 1

        daily_file.parent.mkdir(parents=True, exist_ok=True)
        with open(daily_file, "w", encoding="utf-8") as f:
            json.dump(daily, f, indent=2)

    @staticmethod
    def _empty_daily_email(day: str) -> dict:
        return {
            "date": day,
            "type": "email",
            "total": 0,
            "emails": {},
            "by_template": {},
        }

    @staticmethod
    def _empty_daily_sale(day: str) -> dict:
        return {
            "date": day,
            "type": "sale",
            "sales": {"total": 0, "count": 0, "revenue": 0.0, "refunds": 0},
        }

    # ── Stats ───────────────────────────────────────────────────────────────

    def get_email_stats(self, days: int = 30) -> dict:
        """Get aggregated email statistics for the last N days.

        Args:
            days: Number of days to look back.

        Returns:
            Dict with total, sent, failed, by_template, daily breakdown.
        """
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")

        totals = {"total": 0, "sent": 0, "failed": 0, "skipped": 0}
        by_template: dict[str, int] = defaultdict(int)
        daily: list[dict] = []

        # Read daily aggregation files
        for daily_file in sorted(DAILY_DIR.glob("*.json"), reverse=True):
            day = daily_file.stem
            if day < cutoff:
                break
            try:
                data = json.loads(daily_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue

            if data.get("type") != "email":
                continue

            totals["total"] += data.get("total", 0)
            totals["sent"] += data.get("emails", {}).get("sent", 0)
            totals["failed"] += data.get("emails", {}).get("failed", 0)
            totals["skipped"] += data.get("emails", {}).get("skipped", 0)

            for tmpl, count in data.get("by_template", {}).items():
                by_template[tmpl] += count

            daily.append({
                "date": day,
                "total": data.get("total", 0),
                "sent": data.get("emails", {}).get("sent", 0),
                "failed": data.get("emails", {}).get("failed", 0),
            })

        success_rate = round(
            (totals["sent"] / totals["total"] * 100) if totals["total"] else 0, 1
        )

        return {
            "period_days": days,
            "total_emails": totals["total"],
            "sent": totals["sent"],
            "failed": totals["failed"],
            "skipped": totals["skipped"],
            "success_rate": success_rate,
            "by_template": dict(by_template),
            "daily": daily,
        }

    def get_sales_stats(self, days: int = 30) -> dict:
        """Get aggregated sales statistics for the last N days.

        Args:
            days: Number of days to look back.

        Returns:
            Dict with total_sales, total_revenue, refunds, daily breakdown.
        """
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")

        totals = {"total_sales": 0, "total_revenue": 0.0, "refunds": 0}
        daily: list[dict] = []

        for daily_file in sorted(DAILY_DIR.glob("*.json"), reverse=True):
            day = daily_file.stem
            if day < cutoff:
                break
            try:
                data = json.loads(daily_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue

            if data.get("type") != "sale":
                continue

            s = data.get("sales", {})
            totals["total_sales"] += s.get("count", 0)
            totals["total_revenue"] += s.get("revenue", 0.0)
            totals["refunds"] += s.get("refunds", 0)

            daily.append({
                "date": day,
                "sales": s.get("count", 0),
                "revenue": s.get("revenue", 0.0),
                "refunds": s.get("refunds", 0),
            })

        totals["total_revenue"] = round(totals["total_revenue"], 2)

        return {
            "period_days": days,
            **totals,
            "daily": daily,
        }

    def get_error_report(self, days: int = 7) -> list[dict]:
        """Get recent error events.

        Args:
            days: Number of days to look back.

        Returns:
            List of error records.
        """
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        errors = []

        if ERROR_LOG_FILE.exists():
            with open(ERROR_LOG_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if record.get("timestamp", "") >= cutoff:
                        errors.append(record)

        return errors

    # ── Analytics Export ────────────────────────────────────────────────────

    def export_to_analytics(self, days: int = 30) -> dict:
        """Export aggregated stats to Analytics/revenue/ for dashboard use.

        Args:
            days: Number of days to aggregate.

        Returns:
            Export summary with file paths.
        """
        email_stats = self.get_email_stats(days=days)
        sales_stats = self.get_sales_stats(days=days)

        export = {
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "period_days": days,
            "source": "email-sales-pipeline",
            "emails": email_stats,
            "sales": sales_stats,
            "combined": {
                "total_sent": email_stats.get("sent", 0),
                "total_sales": sales_stats.get("total_sales", 0),
                "total_revenue": sales_stats.get("total_revenue", 0.0),
                "refund_rate": round(
                    (sales_stats.get("refunds", 0) / max(sales_stats.get("total_sales", 1), 1)) * 100,
                    1,
                ),
            },
        }

        export_path = ANALYTICS_DIR / "email-sales-stats.json"
        export_path.parent.mkdir(parents=True, exist_ok=True)
        with open(export_path, "w", encoding="utf-8") as f:
            json.dump(export, f, indent=2)

        return {
            "path": str(export_path),
            "emails_exported": email_stats.get("total_emails", 0),
            "sales_exported": sales_stats.get("total_sales", 0),
            "success": True,
        }
