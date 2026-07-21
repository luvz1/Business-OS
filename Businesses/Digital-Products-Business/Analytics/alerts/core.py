"""Analytics Alerts — fires alerts based on anomaly detections.

Routes anomalies to:
  - Console log (always)
  - Analytics events (always)
  - Alerts store (persistent record)
  - Future: email, Slack, notifications

Usage:
    from alerts.core import Alerter
    alerter = Alerter()
    alerter.process_anomalies(anomaly_report)
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ALERTS_DIR = Path(__file__).resolve().parent
ALERTS_STORE = ALERTS_DIR / "alerts-store.json"

# Import events
import sys
sys.path.insert(0, str(ALERTS_DIR.parent))
from events.core import emit as emit_event  # noqa: E402


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Alerter:
    """Manages alert lifecycle — create, acknowledge, resolve, list."""

    def __init__(self, store_path: Path | None = None):
        self.store_path = store_path or ALERTS_STORE
        self._alerts: list[dict] = self._load()

    # ── Lifecycle ──

    def process_anomalies(self, anomaly_report: dict[str, Any]) -> list[dict[str, Any]]:
        """Take an anomaly detection report and create an alert for each anomaly.

        Returns list of created alerts.
        """
        created: list[dict[str, Any]] = []
        for anomaly in anomaly_report.get("anomalies", []):
            alert = self.create(
                alert_type=anomaly["type"],
                severity=anomaly["severity"],
                platform=anomaly.get("platform", "all"),
                detail=anomaly.get("detail", ""),
                value=anomaly.get("value"),
                threshold=anomaly.get("threshold"),
                metadata=anomaly,
            )
            created.append(alert)
        self._save()
        return created

    def create(
        self,
        alert_type: str,
        severity: str,
        platform: str,
        detail: str,
        value: float | int | None = None,
        threshold: float | int | None = None,
        metadata: dict | None = None,
    ) -> dict[str, Any]:
        """Create a new alert."""
        alert = {
            "alert_id": f"alert_{len(self._alerts) + 1}_{now_iso()[:10]}",
            "type": alert_type,
            "severity": severity,
            "platform": platform,
            "detail": detail,
            "value": value,
            "threshold": threshold,
            "status": "open",
            "created_at": now_iso(),
            "acknowledged_at": None,
            "resolved_at": None,
            "metadata": metadata or {},
        }
        self._alerts.append(alert)
        self._save()

        # Also emit as event
        emit_event(
            source="alerter",
            event_type=f"alert.{alert_type}",
            data=alert,
            severity=severity,
        )

        # Console log
        icon = {"info": "[i]", "warn": "[!]", "critical": "[!!]"}.get(severity, "[i]")
        print(f"  {icon} ALERT [{severity.upper()}] {alert_type} - {detail}")

        return alert

    def acknowledge(self, alert_id: str) -> bool:
        """Mark an alert as acknowledged (being worked on)."""
        for alert in self._alerts:
            if alert["alert_id"] == alert_id and alert["status"] == "open":
                alert["status"] = "acknowledged"
                alert["acknowledged_at"] = now_iso()
                self._save()
                return True
        return False

    def resolve(self, alert_id: str) -> bool:
        """Mark an alert as resolved."""
        for alert in self._alerts:
            if alert["alert_id"] == alert_id and alert["status"] != "resolved":
                alert["status"] = "resolved"
                alert["resolved_at"] = now_iso()
                self._save()
                return True
        return False

    # ── Queries ──

    def list(
        self,
        status: str | None = None,
        severity: str | None = None,
        alert_type: str | None = None,
        limit: int = 50,
    ) -> list[dict]:
        """List alerts with optional filters."""
        results = list(self._alerts)
        if status:
            results = [a for a in results if a["status"] == status]
        if severity:
            results = [a for a in results if a["severity"] == severity]
        if alert_type:
            results = [a for a in results if a["type"] == alert_type]
        results.sort(key=lambda a: a.get("created_at", ""), reverse=True)
        return results[:limit]

    def get_stats(self) -> dict[str, Any]:
        """Get alert statistics."""
        total = len(self._alerts)
        by_status: dict[str, int] = {}
        by_severity: dict[str, int] = {}
        by_type: dict[str, int] = {}
        for a in self._alerts:
            by_status[a["status"]] = by_status.get(a["status"], 0) + 1
            by_severity[a["severity"]] = by_severity.get(a["severity"], 0) + 1
            by_type[a["type"]] = by_type.get(a["type"], 0) + 1
        return {
            "total": total,
            "open": by_status.get("open", 0),
            "acknowledged": by_status.get("acknowledged", 0),
            "resolved": by_status.get("resolved", 0),
            "by_severity": by_severity,
            "by_type": by_type,
        }

    def clear_all(self) -> int:
        """Delete all alerts. Returns count of cleared alerts."""
        n = len(self._alerts)
        self._alerts = []
        self._save()
        return n

    # ── Persistence ──

    def _load(self) -> list[dict]:
        if self.store_path.exists():
            try:
                return json.loads(self.store_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
        return []

    def _save(self) -> None:
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.store_path.write_text(json.dumps(self._alerts, indent=2), encoding="utf-8")
        except OSError:
            pass


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Analytics Alerts")
    parser.add_argument("--list", action="store_true", help="List alerts")
    parser.add_argument("--stats", action="store_true", help="Show alert stats")
    parser.add_argument("--status", help="Filter by status (open/acknowledged/resolved)")
    parser.add_argument("--severity", help="Filter by severity")
    parser.add_argument("--acknowledge", help="Acknowledge alert by ID")
    parser.add_argument("--resolve", help="Resolve alert by ID")
    parser.add_argument("--clear", action="store_true", help="Clear all alerts")
    parser.add_argument("--scan", action="store_true", help="Run anomaly scan and create alerts")

    args = parser.parse_args()
    alerter = Alerter()

    if args.scan:
        from anomalies.core import detect_anomalies
        result = detect_anomalies()
        created = alerter.process_anomalies(result)
        print(f"Scan complete: {result['total_anomalies']} anomalies → {len(created)} alerts")
        if created:
            for a in created:
                print(f"  {a['alert_id']}: [{a['severity']}] {a['type']} — {a['detail']}")
    elif args.acknowledge:
        ok = alerter.acknowledge(args.acknowledge)
        print(f"Acknowledged: {ok}")
    elif args.resolve:
        ok = alerter.resolve(args.resolve)
        print(f"Resolved: {ok}")
    elif args.list:
        alerts = alerter.list(args.status, args.severity, limit=50)
        print(f"Alerts ({len(alerts)}):")
        for a in alerts:
            print(f"  [{a['status']:12}] {a['created_at'][:19]} {a['severity']:8} {a['type']:25} {a['detail'][:60]}")
    elif args.stats:
        stats = alerter.get_stats()
        print(json.dumps(stats, indent=2))
    elif args.clear:
        n = alerter.clear_all()
        print(f"Cleared {n} alerts")
    else:
        parser.print_help()
