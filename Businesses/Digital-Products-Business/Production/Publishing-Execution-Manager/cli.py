#!/usr/bin/env python3
"""Publishing Execution Manager — CLI.

Usage:
    python cli.py publish --video renders/video.mp4 --platform tiktok --caption "Hello"
    python cli.py batch --videos "vid1.mp4,vid2.mp4" --platforms "tiktok,instagram"
    python cli.py schedule --video vid.mp4 --platform tiktok --at "2026-07-07T14:00:00Z"
    python cli.py schedule-list
    python cli.py schedule-ready --execute
    python cli.py schedule-slot 2 --videos "vid1.mp4,vid2.mp4"
    python cli.py history --days 7
    python cli.py stats --days 7
    python cli.py export
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from publishing_executor import PublishingExecutor
from publishing_scheduler import PublishingScheduler
from publishing_log import PublishingLog


def _load_captions(caption_file: Optional[str]) -> str:
    """Load caption from a text file, or return empty string."""
    if not caption_file:
        return ""
    path = Path(caption_file)
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    print(f"  [WARN] Caption file not found: {caption_file}", file=sys.stderr)
    return ""


def _json_or_print(data: dict | list, json_output: bool):
    """Print data as JSON or formatted text."""
    if json_output:
        print(json.dumps(data, indent=2, default=str))
    else:
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, dict):
                    print(f"  {key}:")
                    for k, v in value.items():
                        print(f"    {k}: {v}")
                elif isinstance(value, list):
                    print(f"  {key}: [{len(value)} items]")
                else:
                    print(f"  {key}: {value}")
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    print(json.dumps(item, default=str))
                else:
                    print(item)


# ── Subcommands ─────────────────────────────────────────────────────────────────

def cmd_publish(args: argparse.Namespace) -> dict:
    """Publish a single video/image to one platform."""
    content = {
        "caption": args.caption or "",
        "hook": args.hook or "",
        "hashtags": args.hashtags.split(",") if args.hashtags else [],
        "title": args.title or "",
    }

    if args.caption_file:
        content["caption"] = _load_captions(args.caption_file)

    executor = PublishingExecutor()

    batch_id = executor.submit_batch([{
        "video_path": args.video,
        "image_path": args.image,
        "content": content,
        "platform": args.platform,
        "schedule": args.schedule,
    }])

    if args.dry_run:
        print(f"[DRY RUN] Batch {batch_id} created — not executing")
        return {"batch_id": batch_id, "dry_run": True}

    results = executor.execute_batch(batch_id=batch_id)
    return {"batch_id": batch_id, "results": results}


def cmd_batch(args: argparse.Namespace) -> dict:
    """Publish multiple videos to multiple platforms."""
    topics = args.topics.split(",") if args.topics else []
    videos = args.videos.split(",") if args.videos else []
    platforms = args.platforms.split(",") if args.platforms else ["tiktok"]

    content = {
        "caption": args.caption or "",
        "hook": args.hook or "",
        "hashtags": args.hashtags.split(",") if args.hashtags else [],
        "title": args.title or "",
    }

    if args.caption_file:
        content["caption"] = _load_captions(args.caption_file)

    jobs = []
    for platform in platforms:
        plat = platform.strip()
        # If we have videos, pair them with platforms
        if videos:
            for i, video in enumerate(videos):
                video = video.strip()
                job_content = dict(content)
                if topics and i < len(topics):
                    job_content["topic"] = topics[i].strip()
                jobs.append({
                    "video_path": video,
                    "content": job_content,
                    "platform": plat,
                })
        else:
            job_content = dict(content)
            job_content["topic"] = topics[0].strip() if topics else ""
            jobs.append({
                "video_path": None,
                "content": job_content,
                "platform": plat,
            })

    executor = PublishingExecutor()
    result = executor.submit_and_publish(jobs, webhook_url=args.webhook)
    return result


def cmd_schedule(args: argparse.Namespace) -> dict:
    """Schedule a single publish for a future time."""
    content = {
        "caption": args.caption or "",
        "hook": args.hook or "",
        "hashtags": args.hashtags.split(",") if args.hashtags else [],
        "title": args.title or "",
    }

    if args.caption_file:
        content["caption"] = _load_captions(args.caption_file)

    scheduler = PublishingScheduler()
    entry = scheduler.schedule_publish(
        video_path=args.video,
        image_path=args.image,
        content=content,
        platform=args.platform,
        target_time=args.at,
        label=args.label or "",
        max_retries=args.retries or 1,
    )
    return entry


def cmd_schedule_list(args: argparse.Namespace) -> list[dict]:
    """List upcoming scheduled publishes."""
    scheduler = PublishingScheduler()
    if args.summary:
        print(scheduler.get_schedule_summary())
        return []
    return scheduler.list_upcoming(limit=args.limit or 20)


def cmd_schedule_ready(args: argparse.Namespace) -> dict:
    """List and optionally execute ready-to-publish scheduled jobs."""
    scheduler = PublishingScheduler()
    ready = scheduler.get_ready_jobs()

    if not ready:
        print("[SCHEDULE] No ready jobs")
        return {"ready_count": 0, "executed": False}

    print(f"[SCHEDULE] {len(ready)} ready job(s):")
    for entry in ready:
        plat = entry.get("platform", "?")
        label = entry.get("label", entry.get("id", "?"))
        target = entry.get("target_time", "ASAP")[:16]
        print(f"  {target} [{label}] -> {plat}")

    if not args.execute:
        print("\nUse --execute to publish these jobs")
        return {"ready_count": len(ready), "executed": False}

    # Execute each ready job through the executor
    executor = PublishingExecutor()
    results = []
    for entry in ready:
        scheduler.mark_publishing(entry["id"])

        content = entry.get("content", {})
        job_result = executor.submit_and_publish([{
            "video_path": entry.get("video_path"),
            "image_path": entry.get("image_path"),
            "content": content,
            "platform": entry.get("platform", "tiktok"),
        }])

        published = job_result.get("published", 0) > 0
        if published:
            scheduler.mark_published(entry["id"], job_result)
            results.append({"id": entry["id"], "status": "published",
                           "platform": entry.get("platform")})
        else:
            error = job_result.get("jobs", [{}])[0].get("error", "Unknown error")
            scheduler.mark_failed(entry["id"], error)
            results.append({"id": entry["id"], "status": "failed",
                           "platform": entry.get("platform"), "error": error})

    return {"ready_count": len(ready), "executed": True, "results": results}


def cmd_schedule_slot(args: argparse.Namespace) -> list[dict]:
    """Schedule a 12-slot publishing wave (USA Eastern Time)."""
    scheduler = PublishingScheduler()

    # Build platform packages from args
    platform_packages = {}
    for platform in ["tiktok", "instagram", "pinterest", "youtube", "bluesky"]:
        video = getattr(args, f"{platform}_video", None)
        if video:
            platform_packages[platform] = {
                "video_path": video,
                "content": {
                    "caption": args.caption or "",
                    "hook": args.hook or "",
                    "hashtags": args.hashtags.split(",") if args.hashtags else [],
                    "title": args.title or "",
                },
            }

    if not platform_packages:
        # Use generic videos list
        videos = args.videos.split(",") if args.videos else []
        platforms = args.platforms.split(",") if args.platforms else ["tiktok", "instagram"]
        for plat in platforms:
            plat = plat.strip()
            platform_packages[plat] = {
                "video_path": videos[0].strip() if videos else None,
                "content": {
                    "caption": args.caption or "",
                    "hook": args.hook or "",
                    "hashtags": args.hashtags.split(",") if args.hashtags else [],
                    "title": args.title or "",
                },
            }

    return scheduler.schedule_12slot(platform_packages, slot=args.slot)


def cmd_buffer_outbox(args: argparse.Namespace) -> dict:
    """List pending Buffer MCP publish items from the outbox."""
    from pathlib import Path

    # Resolve buffer-outbox directory via Content Factory
    cf_dir = Path(__file__).resolve().parent.parent / "Content-Factory" / "output" / "buffer-outbox"
    if not cf_dir.exists():
        print("[BUFFER] No buffer-outbox directory found")
        return {"count": 0, "items": []}

    items = []
    for f in sorted(cf_dir.glob("*.json")):
        platform = f.stem.split("_")[0]
        if args.platform and platform != args.platform:
            continue
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            items.append({
                "file": str(f),
                "platform": data.get("platform", platform),
                "timestamp": data.get("timestamp", ""),
                "has_media": bool(data.get("media", {}).get("video_path")
                                  or data.get("media", {}).get("image_path")),
                "text_preview": data.get("content", {}).get("text", "")[:80],
                "buffer_mcp": data.get("buffer_mcp", {}),
            })
        except (json.JSONDecodeError, OSError):
            continue

    if args.count:
        print(f"[BUFFER] {len(items)} pending item(s)")
        return {"count": len(items)}

    if not items:
        print("[BUFFER] No pending Buffer MCP items")
        return {"count": 0, "items": []}

    if args.json:
        _json_or_print(items, json_output=True)
    else:
        print(f"\n  Buffer MCP Outbox ({len(items)} pending)")
        print(f"  {'=' * 50}")
        for item in items:
            plat = item["platform"].upper()
            ts = item["timestamp"][:16]
            preview = item["text_preview"][:60]
            media = " [MEDIA]" if item["has_media"] else ""
            print(f"  [{plat}] {ts}{media}")
            print(f"    {preview}")
            print(f"    {item['file']}")
            print()

    return {"count": len(items), "items": items}


def cmd_history(args: argparse.Namespace) -> list[dict]:
    """View recent publish history."""
    log = PublishingLog()
    return log.get_history(
        limit=args.limit or 50,
        platform=args.platform,
        success_only=args.success_only,
        since=args.since,
    )


def cmd_stats(args: argparse.Namespace) -> dict:
    """View aggregated publishing statistics."""
    log = PublishingLog()
    stats = log.get_stats(days=args.days or 7)

    if not args.json:
        print(f"Publishing Stats (last {stats['period_days']} days)")
        print(f"  Total:     {stats['total']}")
        print(f"  Published: {stats['published']}")
        print(f"  Failed:    {stats['failed']}")
        print(f"  Success:   {stats['success_rate']}%")
        print(f"  Avg time:  {stats['avg_duration_s']}s")
        print(f"\n  By Platform:")
        for plat, count in sorted(stats.get("by_platform", {}).items()):
            print(f"    {plat}: {count}")
        if stats.get("error_breakdown"):
            print(f"\n  Errors:")
            for cat, count in sorted(stats["error_breakdown"].items()):
                print(f"    {cat}: {count}")

    return stats


def cmd_export(args: argparse.Namespace) -> dict:
    """Export publishing stats to analytics."""
    log = PublishingLog()
    return log.export_to_analytics()


# ── Main ────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Publishing Execution Manager — CLI",
    )
    parser.add_argument("--json", action="store_true",
                        help="Output in JSON format for machine parsing")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # ── publish ──────────────────────────────────────────────────────────────
    p = subparsers.add_parser("publish", help="Publish a single video/image")
    p.add_argument("--video", help="Path to video file")
    p.add_argument("--image", help="Path to image file")
    p.add_argument("--platform", default="tiktok",
                   choices=["tiktok", "instagram", "pinterest", "youtube", "bluesky"],
                   help="Target platform")
    p.add_argument("--caption", help="Post caption text")
    p.add_argument("--caption-file", help="Read caption from a text file")
    p.add_argument("--hook", help="Hook/intro text")
    p.add_argument("--hashtags", help="Comma-separated hashtags")
    p.add_argument("--title", help="Post title (for Pinterest)")
    p.add_argument("--schedule", help="ISO 8601 schedule time")
    p.add_argument("--dry-run", action="store_true",
                   help="Validate without publishing")
    p.set_defaults(func=cmd_publish)

    # ── batch ────────────────────────────────────────────────────────────────
    p = subparsers.add_parser("batch", help="Batch publish to multiple platforms")
    p.add_argument("--videos", help="Comma-separated video paths")
    p.add_argument("--topics", help="Comma-separated topics")
    p.add_argument("--platforms", default="tiktok",
                   help="Comma-separated platforms")
    p.add_argument("--caption", help="Post caption text")
    p.add_argument("--caption-file", help="Read caption from a text file")
    p.add_argument("--hook", help="Hook/intro text")
    p.add_argument("--hashtags", help="Comma-separated hashtags")
    p.add_argument("--title", help="Post title (for Pinterest)")
    p.add_argument("--webhook", help="Webhook URL for completion notification")
    p.set_defaults(func=cmd_batch)

    # ── schedule ─────────────────────────────────────────────────────────────
    p = subparsers.add_parser("schedule", help="Schedule a future publish")
    p.add_argument("--video", help="Path to video file")
    p.add_argument("--image", help="Path to image file")
    p.add_argument("--platform", default="tiktok",
                   choices=["tiktok", "instagram", "pinterest", "youtube", "bluesky"],
                   help="Target platform")
    p.add_argument("--at", required=True,
                   help="ISO 8601 schedule time (e.g. 2026-07-07T14:00:00Z)")
    p.add_argument("--caption", help="Post caption text")
    p.add_argument("--caption-file", help="Read caption from a text file")
    p.add_argument("--hook", help="Hook/intro text")
    p.add_argument("--hashtags", help="Comma-separated hashtags")
    p.add_argument("--title", help="Post title (for Pinterest)")
    p.add_argument("--label", help="Human-readable label for tracking")
    p.add_argument("--retries", type=int, default=1,
                   help="Max retry attempts on failure")
    p.set_defaults(func=cmd_schedule)

    # ── schedule-list ────────────────────────────────────────────────────────
    p = subparsers.add_parser("schedule-list",
                              help="List upcoming scheduled publishes")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--summary", action="store_true",
                   help="Show summary instead of full list")
    p.set_defaults(func=cmd_schedule_list)

    # ── schedule-ready ───────────────────────────────────────────────────────
    p = subparsers.add_parser("schedule-ready",
                              help="List and execute ready-to-publish jobs")
    p.add_argument("--execute", action="store_true",
                   help="Execute ready jobs")
    p.set_defaults(func=cmd_schedule_ready)

    # ── buffer-outbox ──────────────────────────────────────────────────────────
    p = subparsers.add_parser("buffer-outbox",
                              help="List pending Buffer MCP publish items")
    p.add_argument("--platform",
                   choices=["youtube", "bluesky"],
                   help="Filter by platform")
    p.add_argument("--count", action="store_true",
                   help="Show count only")
    p.add_argument("--json", action="store_true",
                   help="Output raw JSON for MCP processing")
    p.set_defaults(func=cmd_buffer_outbox)

    # ── schedule-slot (12-slot USA ET) ──────────────────────────────────────
    p = subparsers.add_parser("schedule-slot",
                              help="Schedule a 12-slot publishing wave (USA Eastern Time)")
    p.add_argument("slot", type=int, choices=list(range(1, 13)),
                   help="Slot number (1-12) — see DAILY_SCHEDULE for slot times")
    p.add_argument("--videos", help="Comma-separated video paths")
    p.add_argument("--platforms",
                   help="Comma-separated platforms (default from slot config)")
    p.add_argument("--tiktok-video", help="Video for TikTok")
    p.add_argument("--instagram-video", help="Video for Instagram")
    p.add_argument("--pinterest-video", help="Video for Pinterest")
    p.add_argument("--youtube-video", help="Video for YouTube (via Buffer)")
    p.add_argument("--bluesky-image", help="Image for Bluesky (via Buffer)")
    p.add_argument("--caption", help="Post caption text")
    p.add_argument("--hook", help="Hook/intro text")
    p.add_argument("--hashtags", help="Comma-separated hashtags")
    p.add_argument("--title", help="Post title (for Pinterest)")
    p.set_defaults(func=cmd_schedule_slot)

    # ── history ──────────────────────────────────────────────────────────────
    p = subparsers.add_parser("history", help="View publish history")
    p.add_argument("--limit", type=int, default=50)
    p.add_argument("--platform", help="Filter by platform")
    p.add_argument("--success-only", action="store_true",
                   help="Only show successful publishes")
    p.add_argument("--since", help="Filter from ISO date (YYYY-MM-DD)")
    p.set_defaults(func=cmd_history)

    # ── stats ────────────────────────────────────────────────────────────────
    p = subparsers.add_parser("stats", help="View publishing statistics")
    p.add_argument("--days", type=int, default=7,
                   help="Number of days to aggregate")
    p.set_defaults(func=cmd_stats)

    # ── export ───────────────────────────────────────────────────────────────
    p = subparsers.add_parser("export", help="Export stats to analytics")
    p.set_defaults(func=cmd_export)

    # ── Parse and dispatch ─────────────────────────────────────────────────
    args = parser.parse_args()

    if not hasattr(args, "func"):
        parser.print_help()
        sys.exit(1)

    result = args.func(args)
    if result:
        _json_or_print(result, args.json)


if __name__ == "__main__":
    main()
