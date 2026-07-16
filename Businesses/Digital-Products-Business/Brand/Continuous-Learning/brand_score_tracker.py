#!/usr/bin/env python3
"""Brand Score Tracker — Continuous Learning System.

Tracks brand score over time, stores history, and surfaces trends.
Part of CRIT-008 remediation.

Usage:
    python brand_score_tracker.py --record           # Run quality gates and record score
    python brand_score_tracker.py --history           # Show historical scores
    python brand_score_tracker.py --trend             # Show trend analysis
    python brand_score_tracker.py --report            # Generate full report
"""

from __future__ import annotations

import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger("brand-score-tracker")

# ── Paths ─────────────────────────────────────────────────────────────────────

BASE = Path(__file__).resolve().parent.parent.parent  # Digital-Products-Business
HISTORY_FILE = BASE.parent.parent / "Analytics" / "brand-score-history.json"

QUALITY_GATES_DIR = BASE / "Brand" / "Quality-Gates"
COLOR_VALIDATOR = QUALITY_GATES_DIR / "color_validator.py"
BRAND_COMPLIANCE = QUALITY_GATES_DIR / "brand_compliance.py"


def run_quality_gates() -> dict[str, Any]:
    """Run both quality gates and collect scores."""
    result: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "color_validator": {"score": 0, "violations": 0, "files_scanned": 0},
        "brand_compliance": {"score": 0, "errors": 0, "warnings": 0},
        "overall_score": 0,
    }

    # Run color validator
    try:
        import subprocess

        cv_out = subprocess.run(
            [sys.executable, str(COLOR_VALIDATOR), "--json"],
            capture_output=True, text=True, timeout=120,
        )
        if cv_out.returncode in (0, 1):
            cv_data = json.loads(cv_out.stdout)
            result["color_validator"]["score"] = cv_data.get("score", 0)
            result["color_validator"]["violations"] = cv_data.get("violations", 0)
            result["color_validator"]["files_scanned"] = cv_data.get("files_scanned", 0)
    except Exception as exc:
        logger.error("Color validator failed: %s", exc)

    # Run brand compliance
    try:
        bc_out = subprocess.run(
            [sys.executable, str(BRAND_COMPLIANCE), "--json"],
            capture_output=True, text=True, timeout=120,
        )
        if bc_out.returncode in (0, 1, 2):
            # Try to find JSON in stderr (our exit codes confuse subprocess)
            bc_data = None
            try:
                bc_data = json.loads(bc_out.stdout)
            except json.JSONDecodeError:
                try:
                    # May have printed on stderr
                    bc_data = json.loads(bc_out.stderr)
                except json.JSONDecodeError:
                    pass

            if not bc_data and bc_out.stdout:
                # Try extracting JSON from stdout
                for line in bc_out.stdout.split("\n"):
                    try:
                        bc_data = json.loads(line)
                        break
                    except json.JSONDecodeError:
                        continue

            if bc_data:
                result["brand_compliance"]["score"] = bc_data.get("overall_score", 0)
                result["brand_compliance"]["errors"] = bc_data.get("errors", 0)
                result["brand_compliance"]["warnings"] = bc_data.get("warnings", 0)

    except Exception as exc:
        logger.error("Brand compliance checker failed: %s", exc)

    # Calculate overall score
    cv = result["color_validator"]["score"]
    bc = result["brand_compliance"]["score"]
    result["overall_score"] = round((cv + bc) / 2) if cv > 0 or bc > 0 else 0

    return result


def load_history() -> list[dict[str, Any]]:
    """Load existing score history from file."""
    if HISTORY_FILE.exists():
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_score(entry: dict[str, Any]) -> list[dict[str, Any]]:
    """Append a new score entry to history."""
    history = load_history()
    history.append(entry)

    # Keep only last 52 entries (1 year of weekly scores)
    if len(history) > 52:
        history = history[-52:]

    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_FILE.write_text(
        json.dumps(history, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return history


def analyze_trend(history: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze brand score trend."""
    if len(history) < 2:
        return {"trend": "insufficient_data", "description": "Need at least 2 data points"}

    scores = [h.get("overall_score", 0) for h in history]
    first = scores[0]
    last = scores[-1]
    change = last - first

    # Calculate moving average (last 4)
    recent = scores[-4:] if len(scores) >= 4 else scores
    avg_recent = sum(recent) / len(recent)

    # Calculate direction
    if change > 5:
        direction = "improving"
    elif change < -5:
        direction = "declining"
    else:
        direction = "stable"

    # Volatility
    if len(scores) >= 3:
        diffs = [abs(scores[i] - scores[i - 1]) for i in range(1, len(scores))]
        volatility = sum(diffs) / len(diffs)
    else:
        volatility = 0

    return {
        "trend": direction,
        "current_score": last,
        "first_score": first,
        "total_change": change,
        "average_recent": round(avg_recent, 1),
        "volatility": round(volatility, 1),
        "data_points": len(history),
        "description": (
            f"Brand score is {direction}. "
            f"Changed from {first} to {last} over {len(history)} measurements. "
            f"Recent avg: {avg_recent:.0f}, "
            f"Volatility: {volatility:.1f} pts/measurement."
        ),
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Brand Score Tracker — Continuous Learning System"
    )
    parser.add_argument("--record", action="store_true",
                        help="Run quality gates and record score")
    parser.add_argument("--history", action="store_true",
                        help="Show historical scores")
    parser.add_argument("--trend", action="store_true",
                        help="Show trend analysis")
    parser.add_argument("--report", action="store_true",
                        help="Generate full report")

    args = parser.parse_args()

    if args.record:
        print("Running quality gates...")
        result = run_quality_gates()
        history = save_score(result)

        print(f"\n  Color Validator:   {result['color_validator']['score']}/100 "
              f"({result['color_validator']['violations']} violations)")
        print(f"  Brand Compliance:  {result['brand_compliance']['score']}/100 "
              f"({result['brand_compliance']['errors']} errors, "
              f"{result['brand_compliance']['warnings']} warnings)")
        print(f"  Overall Score:     {result['overall_score']}/100")
        print(f"\n  Recorded to: {HISTORY_FILE}")

        if len(history) >= 2:
            trend = analyze_trend(history)
            print(f"\n  Trend: {trend['description']}")

        return

    if args.history or args.report:
        history = load_history()

        if not history:
            print("No score history found. Run --record first.")
            return

        print(f"\nBrand Score History ({len(history)} entries):")
        print(f"{'Date':<25} {'Score':<8} {'CV':<8} {'BC':<8}")
        print("-" * 50)
        for entry in history[-20:]:  # Show last 20
            dt = entry.get("timestamp", "")[:19]
            score = entry.get("overall_score", 0)
            cv = entry.get("color_validator", {}).get("score", 0)
            bc = entry.get("brand_compliance", {}).get("score", 0)
            print(f"{dt:<25} {score:<8} {cv:<8} {bc:<8}")

        if args.report:
            trend = analyze_trend(history)
            print(f"\n  Trend Analysis:")
            print(f"    Direction:   {trend['trend']}")
            print(f"    Change:      {trend['total_change']:+d} points")
            print(f"    Recent avg:  {trend['average_recent']}")
            print(f"    Volatility:  {trend['volatility']}")
            print(f"    Data points: {trend['data_points']}")

            # Recommendations
            if trend["trend"] == "declining":
                print(f"\n  [!] Score is declining. Recommended actions:")
                print(f"      - Review recent violations")
                print(f"      - Check quality gates for regressions")
                print(f"      - Run brand audit to identify root causes")
            elif trend["volatility"] > 10:
                print(f"\n  [!] High volatility detected. Recommended actions:")
                print(f"      - Stabilize brand compliance processes")
                print(f"      - Add pre-publish brand checks")
            else:
                print(f"\n  [OK] Trend and volatility within acceptable range.")

        return

    if args.trend:
        history = load_history()
        if not history:
            print("No score history found. Run --record first.")
            return
        trend = analyze_trend(history)
        print(f"\nTrend Analysis:")
        for k, v in trend.items():
            print(f"  {k}: {v}")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
