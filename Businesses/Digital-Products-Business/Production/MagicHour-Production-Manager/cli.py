"""MagicHour Execution System — Command-Line Interface.

Integrated CLI for the entire MagicHour execution stack:
  - Batch rendering
  - Scheduling
  - Credit management
  - Execution history and logs
  - Analytics export

Usage:
    python cli.py render --topic "Nervous System" --platform tiktok
    python cli.py batch --topics "Topic1,Topic2" --platforms tiktok,instagram_reel
    python cli.py schedule --topic "Nervous System" --platform tiktok --at "2026-07-07T14:00:00Z"
    python cli.py budget --check --platform tiktok
    python cli.py history --days 7
    python cli.py stats
    python cli.py export-analytics
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import now_iso, safe


def cmd_render(args: argparse.Namespace) -> None:
    """Execute a single render via the Executor."""
    from .executor import MagicHourExecutor

    scene_plan = {"topic": args.topic}
    if args.scene_plan_file:
        try:
            scene_plan = json.loads(Path(args.scene_plan_file).read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            print(f"[CLI] Could not load scene plan: {exc}")
            sys.exit(1)

    executor = MagicHourExecutor()
    result = executor.submit_and_execute(
        jobs=[{
            "scene_plan": scene_plan,
            "topic": args.topic,
            "platform": args.platform,
            "duration_s": args.duration,
            "label": args.label or f"cli-{args.platform}",
        }],
        block=True,
        timeout_s=args.timeout,
    )

    _print_result(result, args.json)

    if not result.get("error") and result.get("status") == "completed":
        jobs = result.get("jobs", [])
        if jobs and jobs[0].get("result", {}).get("video_path"):
            print(f"\n📹 Video: {jobs[0]['result']['video_path']}")


def cmd_batch(args: argparse.Namespace) -> None:
    """Execute a batch render across multiple topics and platforms."""
    from .executor import MagicHourExecutor

    topics = [t.strip() for t in args.topics.split(",") if t.strip()]
    platforms = [p.strip() for p in args.platforms.split(",") if p.strip()]

    if not topics or not platforms:
        print("[CLI] Need at least one topic and one platform")
        sys.exit(1)

    jobs = []
    for topic in topics:
        for platform in platforms:
            jobs.append({
                "scene_plan": {"topic": topic},
                "topic": topic,
                "platform": platform,
                "label": f"batch-{topic[:20]}-{platform}",
            })

    print(f"[CLI] Batch rendering {len(jobs)} combinations...")
    executor = MagicHourExecutor(max_workers=args.max_workers)
    result = executor.submit_and_execute(
        jobs=jobs,
        block=True,
        timeout_s=args.timeout,
        metadata={"source": "cli-batch", "topics": topics, "platforms": platforms},
    )

    _print_result(result, args.json)

    # Print summary
    jobs_result = result.get("jobs", [])
    completed = sum(1 for j in jobs_result if j.get("status") == "completed")
    failed = sum(1 for j in jobs_result if j.get("status") == "failed")
    print(f"\n📊 Batch summary: {completed}/{len(jobs_result)} completed, {failed} failed")


def cmd_schedule(args: argparse.Namespace) -> None:
    """Schedule a render for a specific time."""
    from .scheduler import MagicHourScheduler

    scene_plan = {"topic": args.topic}
    scheduler = MagicHourScheduler()

    entry = scheduler.schedule_render(
        scene_plan=scene_plan,
        topic=args.topic,
        platform=args.platform,
        target_time=args.at if args.at else None,
        priority=args.priority,
        label=args.label,
    )

    if args.json:
        print(json.dumps(entry, indent=2, default=str))
    else:
        print(f"✅ Scheduled: {entry['schedule_id']}")
        print(f"   Label:    {entry['label']}")
        print(f"   Platform: {entry['platform']}")
        print(f"   At:       {entry['target_time']}")


def cmd_schedule_list(args: argparse.Namespace) -> None:
    """List upcoming scheduled jobs."""
    from .scheduler import MagicHourScheduler

    scheduler = MagicHourScheduler()
    upcoming = scheduler.list_upcoming(limit=args.limit)

    if args.json:
        print(json.dumps(upcoming, indent=2, default=str))
        return

    if not upcoming:
        print("No upcoming scheduled jobs.")
        return

    print(f"\n📅 Upcoming ({len(upcoming)}):")
    print(f"{'ID':<24} {'Label':<20} {'Platform':<16} {'Time':<24} {'Priority':<8}")
    print("-" * 92)
    for entry in upcoming:
        print(f"{entry['schedule_id']:<24} "
              f"{entry.get('label', '?'):<20} "
              f"{entry.get('platform', '?'):<16} "
              f"{entry.get('target_time', '?'):<24} "
              f"{entry.get('priority', 50):<8}")


def cmd_schedule_ready(args: argparse.Namespace) -> None:
    """List and optionally execute ready jobs."""
    from .scheduler import MagicHourScheduler
    from .executor import MagicHourExecutor

    scheduler = MagicHourScheduler()
    ready = scheduler.get_ready_jobs()

    if args.json:
        print(json.dumps(ready, indent=2, default=str))
        return

    if not ready:
        print("No ready jobs.")
        return

    print(f"\n⏰ Ready jobs ({len(ready)}):")
    for entry in ready:
        print(f"  {entry['schedule_id']} — {entry['label']} [{entry['platform']}]")

    if args.execute:
        print(f"\nExecuting {len(ready)} ready jobs...")
        for entry in ready:
            scheduler.mark_running(entry["schedule_id"])
            executor = MagicHourExecutor()
            result = executor.submit_and_execute(
                jobs=[{
                    "scene_plan": entry.get("scene_plan", {}),
                    "topic": entry.get("topic", ""),
                    "platform": entry.get("platform", "tiktok"),
                    "duration_s": entry.get("duration_s"),
                }],
                block=True,
            )
            jobs_list = result.get("jobs", [])
            job_result = jobs_list[0] if jobs_list else {}

            if job_result.get("status") == "completed":
                scheduler.mark_completed(entry["schedule_id"], result=job_result.get("result"))
                print(f"  ✅ {entry['label']} completed")
            else:
                err = job_result.get("error", "execution_failed")
                scheduler.mark_failed(entry["schedule_id"], error=err, schedule_retry=args.retry)
                print(f"  ❌ {entry['label']} failed: {err}")


def cmd_budget(args: argparse.Namespace) -> None:
    """Check and manage credit budgets."""
    from .credit_manager import CreditManager, PLATFORM_CREDITS

    cm = CreditManager()

    if args.check and args.platform:
        ok, msg = cm.check_budget(platform=args.platform)
        credits = PLATFORM_CREDITS.get(args.platform, 96)
        print(f"Budget check for {args.platform} (~{credits} credits):")
        print(f"  {'✅' if ok else '❌'} {msg}")
    elif args.set and args.platform:
        cm.set_budget(
            account_id=args.account or "1",
            daily=args.daily,
            weekly=args.weekly,
        )
    elif args.account:
        summary = cm.get_account_summary(args.account)
        if args.json:
            print(json.dumps(summary, indent=2, default=str))
        else:
            _print_account_summary(summary)
    else:
        summaries = cm.get_all_summaries()
        if not summaries:
            print("No account credit data yet.")
            return

        if args.json:
            print(json.dumps(summaries, indent=2, default=str))
        else:
            for s in summaries:
                _print_account_summary(s)
                print()


def cmd_history(args: argparse.Namespace) -> None:
    """Query render history."""
    from .execution_log import ExecutionLog

    log = ExecutionLog()
    records = log.get_history(
        limit=args.limit,
        platform=args.platform,
        success_only=True if args.success_only else None,
        since=args.since,
    )

    if args.json:
        print(json.dumps(records, indent=2, default=str))
        return

    if not records:
        print("No render history found.")
        return

    print(f"\n📜 Render History ({len(records)} records):")
    for r in records:
        icon = "✅" if r.get("success") else "❌"
        platform = r.get("platform", "?")
        topic = safe(r.get("topic", "")[:40])
        ts = r.get("timestamp", "?")[:19]
        vid = r.get("video_path", "")[:40]
        print(f"  {icon} [{ts}] {platform:15s} {topic:40s} {vid}")

    # Stats
    print(f"\n📊 Stats (last {args.days} days):")
    stats = log.get_stats(days=args.days)
    print(f"  Success rate: {stats['success_rate']}% ({stats['successful']}/{stats['total_renders']})")
    print(f"  Avg render time: {stats['avg_render_time_s']}s")


def cmd_stats(args: argparse.Namespace) -> None:
    """Show aggregated render statistics."""
    from .execution_log import ExecutionLog

    log = ExecutionLog()
    stats = log.get_stats(days=args.days)

    if args.json:
        print(json.dumps(stats, indent=2, default=str))
        return

    print(f"\n📊 MagicHour Stats (last {stats['period_days']} days):")
    print(f"  Total renders:   {stats['total_renders']}")
    print(f"  Successful:      {stats['successful']} ({stats['success_rate']}%)")
    print(f"  Failed:          {stats['failed']}")
    print(f"  Avg render time: {stats['avg_render_time_s']}s")
    print()
    print("  By platform:")
    for plat, pstats in sorted(stats.get("by_platform", {}).items()):
        rate = round(pstats["successful"] / max(pstats["total"], 1) * 100, 1)
        print(f"    {plat:18s}  {pstats['total']:4d} renders  ({rate:.0f}% success)")
    print()
    print("  Error breakdown:")
    for cat, count in sorted(stats.get("error_breakdown", {}).items(), key=lambda x: -x[1]):
        print(f"    {cat:25s}  {count}")


def cmd_export(args: argparse.Namespace) -> None:
    """Export stats to Analytics directory."""
    from .execution_log import ExecutionLog

    log = ExecutionLog()
    stats = log.export_to_analytics()

    if args.json:
        print(json.dumps(stats, indent=2, default=str))
        return

    print(f"✅ Stats exported to Analytics/revenue/magichour-stats.json")
    print(f"   Period: {stats['period_days']} days, {stats['total_renders']} renders")


def cmd_queue(args: argparse.Namespace) -> None:
    """Show execution queue status."""
    from .executor import MagicHourExecutor

    executor = MagicHourExecutor()
    summary = executor.get_queue_summary()

    if args.json:
        print(json.dumps(summary, indent=2, default=str))
        return

    if summary["queued_batches"] == 0:
        print("Queue is empty.")
        return

    print(f"\n📋 Execution Queue:")
    print(f"  Batches:   {summary['queued_batches']}")
    print(f"  Total jobs: {summary['total_jobs']}")
    print(f"  By status:  {summary['by_batch_status']}")
    print(f"  By platform: {summary['by_platform']}")


# ── Helpers ────────────────────────────────────────────────────────────────────

def _print_result(result: dict, json_output: bool = False) -> None:
    """Print a batch result."""
    if json_output:
        print(json.dumps(result, indent=2, default=str))
        return

    status = result.get("status", "?")
    jobs = result.get("jobs", [])
    completed = sum(1 for j in jobs if j.get("status") == "completed")
    failed = sum(1 for j in jobs if j.get("status") == "failed")

    print(f"\n{'='*50}")
    print(f"  Status: {status}")
    print(f"  Jobs:   {completed} completed, {failed} failed")
    print(f"{'='*50}")


def _print_account_summary(s: dict) -> None:
    """Print a single account credit summary."""
    status = "❌ EXHAUSTED" if s.get("exhausted") else "✅ Active"
    print(f"  Account {s['account_id']} ({status})")
    print(f"    Today:     {s['today']} / {s['daily_limit']} credits "
          f"({s['daily_remaining']} remaining)")
    print(f"    This week: {s['this_week']} / {s['weekly_limit']} credits "
          f"({s['weekly_remaining']} remaining)")
    print(f"    All time:  {s['total_all_time']} credits")


# ── CLI Entry Point ────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="MagicHour Execution System",
    )
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    sub = parser.add_subparsers(dest="command", required=True)

    # render
    p_render = sub.add_parser("render", help="Render a single video")
    p_render.add_argument("--topic", required=True)
    p_render.add_argument("--platform", default="tiktok",
                          choices=["tiktok", "instagram_reel", "youtube_short", "pinterest"])
    p_render.add_argument("--duration", type=int, default=None)
    p_render.add_argument("--scene-plan-file", type=str, default=None)
    p_render.add_argument("--label", type=str, default=None)
    p_render.add_argument("--timeout", type=int, default=600)
    p_render.set_defaults(func=cmd_render)

    # batch
    p_batch = sub.add_parser("batch", help="Render batch across topics/platforms")
    p_batch.add_argument("--topics", required=True, help="Comma-separated topics")
    p_batch.add_argument("--platforms", required=True, help="Comma-separated platforms")
    p_batch.add_argument("--max-workers", type=int, default=4)
    p_batch.add_argument("--timeout", type=int, default=900)
    p_batch.set_defaults(func=cmd_batch)

    # schedule
    p_sched = sub.add_parser("schedule", help="Schedule a render")
    p_sched.add_argument("--topic", required=True)
    p_sched.add_argument("--platform", default="tiktok")
    p_sched.add_argument("--at", type=str, default=None,
                         help="ISO 8601 target time (default: now)")
    p_sched.add_argument("--priority", type=int, default=50)
    p_sched.add_argument("--label", type=str, default=None)
    p_sched.set_defaults(func=cmd_schedule)

    # schedule-list
    p_sl = sub.add_parser("schedule-list", help="List scheduled jobs")
    p_sl.add_argument("--limit", type=int, default=20)
    p_sl.set_defaults(func=cmd_schedule_list)

    # schedule-ready
    p_sr = sub.add_parser("schedule-ready", help="List and optionally execute ready jobs")
    p_sr.add_argument("--execute", action="store_true", help="Execute ready jobs")
    p_sr.add_argument("--retry", action="store_true", default=True, help="Auto-retry on failure")
    p_sr.set_defaults(func=cmd_schedule_ready)

    # budget
    p_budget = sub.add_parser("budget", help="Manage credit budgets")
    p_budget.add_argument("--check", action="store_true", help="Check budget")
    p_budget.add_argument("--set", action="store_true", help="Set budget limits")
    p_budget.add_argument("--platform", type=str, default=None)
    p_budget.add_argument("--account", type=str, default=None)
    p_budget.add_argument("--daily", type=int, default=None)
    p_budget.add_argument("--weekly", type=int, default=None)
    p_budget.set_defaults(func=cmd_budget)

    # history
    p_history = sub.add_parser("history", help="Query render history")
    p_history.add_argument("--limit", type=int, default=50)
    p_history.add_argument("--platform", type=str, default=None)
    p_history.add_argument("--success-only", action="store_true")
    p_history.add_argument("--since", type=str, default=None)
    p_history.add_argument("--days", type=int, default=7)
    p_history.set_defaults(func=cmd_history)

    # stats
    p_stats = sub.add_parser("stats", help="Show render statistics")
    p_stats.add_argument("--days", type=int, default=7)
    p_stats.set_defaults(func=cmd_stats)

    # export
    p_export = sub.add_parser("export-analytics", help="Export stats to Analytics/")
    p_export.set_defaults(func=cmd_export)

    # queue
    p_queue = sub.add_parser("queue", help="Show execution queue")
    p_queue.set_defaults(func=cmd_queue)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
