"""Forecasting Engine — trend forecasting for publishing KPIs.

Uses simple moving averages and linear trend projection
to forecast future publishing volume and success rates.

Usage:
    from forecasting.core import ForecastEngine
    fe = ForecastEngine()
    forecast = fe.forecast(days_ahead=7)
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
ANALYTICS_DIR = ROOT / "Analytics"
FORECAST_DIR = ROOT / "Analytics" / "forecasting"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


class ForecastEngine:
    """Generate forecasts from KPI history trends."""

    def __init__(self, history_path: Path | None = None):
        self.history_path = history_path or ANALYTICS_DIR / "kpi-history.json"

    def forecast(self, days_ahead: int = 7) -> dict[str, Any]:
        """Generate a forecast for the next N days.

        Uses:
          - Simple moving average for volume
          - Linear trend for growth estimation

        Args:
            days_ahead: Number of days to forecast (default 7)

        Returns:
            Forecast dict with predictions and confidence.
        """
        history = load_json(self.history_path) or []
        if len(history) < 3:
            return {
                "status": "insufficient_data",
                "message": "Need at least 3 days of history for forecasting",
                "days_available": len(history),
            }

        # Extract daily post counts
        daily_posts = [h.get("posts_today", 0) for h in history if h.get("posts_today") is not None]

        if len(daily_posts) < 3:
            return {
                "status": "insufficient_data",
                "message": "Not enough non-zero data points",
                "days_available": len(daily_posts),
            }

        # Simple moving average (7-day or fallback to available)
        window = min(7, len(daily_posts))
        recent = daily_posts[-window:]
        avg_posts = sum(recent) / len(recent)

        # Trend: compare first half vs second half of window
        if window >= 4:
            mid = window // 2
            first_half = sum(daily_posts[-window:-mid]) / (window - mid)
            second_half = sum(daily_posts[-mid:]) / mid
            trend_factor = (second_half - first_half) / max(first_half, 1)
        else:
            trend_factor = 0.0

        # Generate forecast
        predictions = []
        for day in range(1, days_ahead + 1):
            estimated = avg_posts * (1 + trend_factor * (day / 7))
            predictions.append({
                "day": day,
                "estimated_posts": round(estimated, 1),
            })

        # Confidence based on data stability
        variance = sum((p - avg_posts) ** 2 for p in recent) / len(recent)
        std_dev = variance ** 0.5
        cv = std_dev / max(avg_posts, 1)  # Coefficient of variation
        confidence = "high" if cv < 0.3 else ("medium" if cv < 0.6 else "low")

        forecast = {
            "generated_at": now_iso(),
            "status": "ok",
            "data_points_used": len(daily_posts),
            "window_days": window,
            "current_daily_avg": round(avg_posts, 1),
            "trend_factor": round(trend_factor, 3),
            "confidence": confidence,
            "coefficient_of_variation": round(cv, 2),
            "predictions": predictions,
            "total_forecast_posts": round(sum(p["estimated_posts"] for p in predictions), 1),
        }
        return forecast

    def save_forecast(self, forecast: dict[str, Any] | None = None, days_ahead: int = 7) -> Path:
        """Save forecast to disk."""
        if forecast is None:
            forecast = self.forecast(days_ahead=days_ahead)

        FORECAST_DIR.mkdir(parents=True, exist_ok=True)
        path = FORECAST_DIR / f"forecast-{datetime.now().strftime('%Y-%m-%d')}.json"
        path.write_text(json.dumps(forecast, indent=2), encoding="utf-8")
        return path


if __name__ == "__main__":
    fe = ForecastEngine()
    forecast = fe.forecast(days_ahead=7)
    fe.save_forecast(forecast)
    if forecast.get("status") == "ok":
        print(f"Forecast ({forecast['confidence']} confidence):")
        print(f"  Daily avg: {forecast['current_daily_avg']} posts")
        print(f"  Trend factor: {forecast['trend_factor']}")
        print(f"  Next 7 days: {forecast['total_forecast_posts']} total")
        for p in forecast["predictions"]:
            print(f"    Day {p['day']}: ~{p['estimated_posts']} posts")
    else:
        print(f"Forecast unavailable: {forecast.get('message', 'unknown')}")
