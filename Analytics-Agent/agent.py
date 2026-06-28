#!/usr/bin/env python3
"""
Analytics-Agent — performance analysis, scoring, insight generation,
feedback loop, and dashboard builder for the Business-OS Engine.

Usage:
    python agent.py --action daily --day 1 --date 2026-06-25
    python agent.py --action weekly --day 7 --date 2026-06-29
    python agent.py --action report --day 1 --date 2026-06-25
    python agent.py --action feedback --day 1 --date 2026-06-25
    python agent.py --action overview
    python agent.py --action all --day 1 --date 2026-06-25
"""

import argparse
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

# ── Path setup ──────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
AGENT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(AGENT_DIR))

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from modules import (
    performance_tracker,
    content_scorer,
    insight_generator,
    feedback_loop,
    dashboard_builder,
)

# ── Logging ─────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("Analytics-Agent")


# ── Action Handlers ─────────────────────────────────────────────────

def run_daily(day: int, date_str: str) -> dict[str, Path]:
    """Run the full daily analytics pipeline: track, score, insight, feedback, dashboard."""
    logger.info(f"=== Daily Analytics Run: day {day}, date {date_str} ===")
    paths: dict[str, Path] = {}

    # 1. Performance tracking
    logger.info("Building performance report...")
    perf_report = performance_tracker.build_performance_report(day, date_str)
    perf_path = performance_tracker.save_report(perf_report, day, date_str)
    paths["performance_report"] = perf_path
    logger.info(f"Performance report saved: {perf_path}")

    # 2. Content scoring
    logger.info("Building content score...")
    score_report = content_scorer.build_content_score(day, date_str, perf_report)
    score_path = content_scorer.save_content_score(score_report, day, date_str)
    paths["content_score"] = score_path
    logger.info(f"Content score saved: {score_path}")

    # 3. Insight generation
    logger.info("Generating insights...")
    insight_report = insight_generator.build_insight_report(
        day, date_str, perf_report=perf_report, score_report=score_report
    )
    insight_path = insight_generator.save_insight_report(insight_report, day, date_str)
    paths["insight_report"] = insight_path
    logger.info(f"Insight report saved: {insight_path}")

    # 4. Feedback loop (contract for Engine + upstream agents)
    logger.info("Building feedback contract...")
    feedback_report = feedback_loop.build_feedback_report(
        day=day,
        date_str=date_str,
        cycle="daily",
        target_agent="Content-Agent",
        insight_report=insight_report,
        score_report=score_report,
        perf_report=perf_report,
    )
    feedback_path = feedback_loop.save_feedback_contract(feedback_report, day, date_str)
    paths["feedback_contract"] = feedback_path
    logger.info(f"Feedback contract saved: {feedback_path}")

    # 5. Dashboard summaries
    logger.info("Building dashboard summaries...")
    daily_md = dashboard_builder.build_daily_summary(
        day, date_str, perf_report=perf_report, score_report=score_report,
        insight_report=insight_report,
    )
    ds_path = dashboard_builder.save_daily_summary(daily_md, date_str)
    paths["daily_summary"] = ds_path

    platform_md = dashboard_builder.build_platform_report(perf_report)
    pr_path = dashboard_builder.save_platform_report(platform_md, date_str)
    paths["platform_report"] = pr_path

    revenue_md = dashboard_builder.build_revenue_summary()
    rev_path = dashboard_builder.save_revenue_summary(revenue_md, date_str)
    paths["revenue_summary"] = rev_path

    overview = dashboard_builder.build_system_overview()
    ov_path = dashboard_builder.save_overview_dashboard(overview)
    paths["system_overview"] = ov_path

    logger.info(f"=== Daily run complete: day {day} ===")
    return paths


def run_weekly(day: int, date_str: str) -> dict[str, Path]:
    """Run a weekly consolidated analysis."""
    logger.info(f"=== Weekly Analytics Run: day {day}, date {date_str} ===")
    paths: dict[str, Path] = {}

    perf_report = performance_tracker.build_performance_report(day, date_str)
    perf_path = performance_tracker.save_report(perf_report, day, date_str)
    paths["performance_report"] = perf_path

    score_report = content_scorer.build_content_score(day, date_str, perf_report)
    score_path = content_scorer.save_content_score(score_report, day, date_str)
    paths["content_score"] = score_path

    insight_report = insight_generator.build_insight_report(
        day, date_str, perf_report=perf_report, score_report=score_report
    )
    insight_path = insight_generator.save_insight_report(insight_report, day, date_str)
    paths["insight_report"] = insight_path

    # Weekly feedback targets all upstream agents
    for target in ["Research-Agent", "Content-Agent", "Media-Agent", "Publishing-Agent"]:
        fb = feedback_loop.build_feedback_report(
            day=day, date_str=date_str, cycle="weekly",
            target_agent=target, insight_report=insight_report,
            score_report=score_report, perf_report=perf_report,
        )
        fp = feedback_loop.save_feedback_contract(fb, day, date_str)
        paths[f"feedback_{target}"] = fp

    daily_md = dashboard_builder.build_daily_summary(
        day, date_str, perf_report=perf_report, score_report=score_report,
        insight_report=insight_report,
    )
    ds_path = dashboard_builder.save_daily_summary(daily_md, date_str)
    paths["daily_summary"] = ds_path

    overview = dashboard_builder.build_system_overview()
    ov_path = dashboard_builder.save_overview_dashboard(overview)
    paths["system_overview"] = ov_path

    logger.info(f"=== Weekly run complete: day {day} ===")
    return paths


def run_feedback(day: int, date_str: str) -> dict[str, Path]:
    """Generate feedback contract only (no full pipeline)."""
    logger.info(f"=== Feedback Run: day {day}, date {date_str} ===")
    paths: dict[str, Path] = {}

    perf_report = performance_tracker.build_performance_report(day, date_str)
    score_report = content_scorer.build_content_score(day, date_str, perf_report)
    insight_report = insight_generator.build_insight_report(
        day, date_str, perf_report=perf_report, score_report=score_report
    )

    feedback_report = feedback_loop.build_feedback_report(
        day=day, date_str=date_str, cycle="ad_hoc",
        target_agent="Content-Agent", insight_report=insight_report,
        score_report=score_report, perf_report=perf_report,
    )
    fb_path = feedback_loop.save_feedback_contract(feedback_report, day, date_str)
    paths["feedback_contract"] = fb_path

    logger.info(f"=== Feedback run complete: day {day} ===")
    return paths


def run_report(day: int, date_str: str) -> dict[str, Path]:
    """Generate and save a performance report only."""
    logger.info(f"=== Report Run: day {day}, date {date_str} ===")
    perf_report = performance_tracker.build_performance_report(day, date_str)
    perf_path = performance_tracker.save_report(perf_report, day, date_str)
    logger.info(f"Performance report saved: {perf_path}")
    return {"performance_report": perf_path}


def run_overview() -> dict[str, Path]:
    """Generate system overview only."""
    logger.info("=== Overview Run ===")
    overview = dashboard_builder.build_system_overview()
    ov_path = dashboard_builder.save_overview_dashboard(overview)
    logger.info(f"System overview saved: {ov_path}")
    return {"system_overview": ov_path}


# ── Argument Parser ─────────────────────────────────────────────────

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analytics-Agent — performance analysis and dashboard builder",
    )
    parser.add_argument(
        "--action", "-a",
        choices=["daily", "weekly", "report", "feedback", "overview", "all"],
        default="daily",
        help="Analysis action to perform (default: daily)",
    )
    parser.add_argument(
        "--day", "-d",
        type=int,
        default=1,
        help="Business day number (default: 1)",
    )
    parser.add_argument(
        "--date", "-dt",
        type=str,
        default=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        help="ISO date string YYYY-MM-DD (default: today)",
    )
    return parser.parse_args(argv)


# ── Main Entry Point ────────────────────────────────────────────────

def main() -> None:
    args = parse_args()
    logger.info(
        f"Analytics-Agent starting — action={args.action}, "
        f"day={args.day}, date={args.date}"
    )

    action_map = {
        "daily": run_daily,
        "weekly": run_weekly,
        "report": run_report,
        "feedback": run_feedback,
        "overview": run_overview,
        "all": run_daily,
    }

    try:
        if args.action == "overview":
            result = run_overview()
        else:
            result = action_map[args.action](args.day, args.date)

        print(f"\nAnalytics-Agent completed successfully.")
        print(f"Action: {args.action}")
        for key, path in result.items():
            print(f"  {key}: {path}")

    except Exception as e:
        logger.exception(f"Analytics-Agent failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
