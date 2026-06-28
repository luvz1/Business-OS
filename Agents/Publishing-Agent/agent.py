#!/usr/bin/env python3
"""
Publishing Agent — CLI entry point for platform-ready content publishing.

Actions:
  cycle    Execute a publishing cycle (1-4) for a given business day
  publish  Publish a single bundle with optional media IDs
  status   Show publishing status for a given business day
  validate Dry-run a cycle to check bundle availability and config

Usage:
  python agent.py --action cycle --cycle 1 --day 13
  python agent.py --action publish --bundle <path> --media-ids <path>
  python agent.py --action status --day 13
  python agent.py --action validate --cycle 1 --day 13 --dry-run
"""

import argparse
import json
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

from modules.cycle_manager import CycleManager, CYCLES
from modules.dispatcher import dispatch, get_publisher_type

# Ensure the state directory exists
STATE_DIR = Path(__file__).parent / "state"
PUBLISH_LOG = STATE_DIR / "publish-log.jsonl"
CYCLES_LOG = STATE_DIR / "cycles.jsonl"

# Mirror path for Analytics Agent
MIRROR_DIR = Path(__file__).resolve().parents[2] / "Analytics" / "posting-logs"
MIRROR_PUBLISH_LOG = MIRROR_DIR / "publish-log.jsonl"


def setup_logging(verbose: bool = False):
    """Configure logging for the agent."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def ensure_dirs():
    """Ensure required directories exist."""
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    MIRROR_DIR.mkdir(parents=True, exist_ok=True)


def mirror_publish_log():
    """Mirror publish-log.jsonl to Analytics/posting-logs/."""
    if PUBLISH_LOG.exists():
        try:
            MIRROR_DIR.mkdir(parents=True, exist_ok=True)
            content = PUBLISH_LOG.read_text()
            MIRROR_PUBLISH_LOG.write_text(content)
        except OSError as e:
            logging.getLogger(__name__).warning("Failed to mirror publish log: %s", e)


# --- CLI Actions ---


def action_cycle(args: argparse.Namespace):
    """Execute a publishing cycle."""
    cycle_num = args.cycle
    day = args.day
    dry_run = args.dry_run or False

    if cycle_num not in CYCLES:
        print(f"Error: Invalid cycle number {cycle_num}. Valid: {list(CYCLES.keys())}")
        sys.exit(1)

    if day < 1:
        print(f"Error: Invalid day number {day}. Must be >= 1.")
        sys.exit(1)

    cycle_config = CYCLES[cycle_num]
    print(f"{'[DRY-RUN] ' if dry_run else ''}Executing Cycle {cycle_num}: {cycle_config.name}")
    print(f"  Day: {day}")
    print(f"  Platforms: {', '.join(cycle_config.platforms)}")
    print()

    manager = CycleManager(
        cycles_log_path=str(CYCLES_LOG),
        publish_log_path=str(PUBLISH_LOG),
    )

    results = manager.execute_cycle(cycle_num, day, dry_run=dry_run)

    # Print summary
    print(f"\nResults ({len(results)} platforms):")
    for r in results:
        status_icon = {
            "success": "✅",
            "failed": "❌",
            "skipped_dedup": "⏭️",
            "skipped_no_media": "📭",
            "skipped_circuit_breaker": "🔴",
            "not_implemented": "🔧",
            "skipped": "⏭️",
        }.get(r.get("status", ""), "❓")

        print(f"  {status_icon} {r['platform']:12s} → {r['status']}")
        if r.get("error"):
            print(f"           Error: {r['error']}")

    successes = sum(1 for r in results if r.get("status") == "success")
    failures = sum(1 for r in results if r.get("status") == "failed")
    print(f"\n  Total: {len(results)}  |  ✅ {successes}  |  ❌ {failures}")

    if not dry_run:
        mirror_publish_log()


def action_publish(args: argparse.Namespace):
    """Publish a single bundle."""
    bundle_path = Path(args.bundle)
    media_ids_path = args.media_ids
    dry_run = args.dry_run or False

    if not bundle_path.exists():
        print(f"Error: Bundle not found: {bundle_path}")
        sys.exit(1)

    # Load bundle
    with open(bundle_path, "r") as f:
        bundle = json.load(f)

    platform = bundle.get("platform", "")
    if not platform:
        print("Error: Bundle missing 'platform' field")
        sys.exit(1)

    # Determine day from path
    day = 0
    try:
        # Parse from path like .../DAY-013-2026-06-25/bundles/...
        day_str = bundle_path.parent.parent.name.split("-")[1]
        day = int(day_str)
    except (IndexError, ValueError):
        pass

    # Load media IDs if provided
    media_ids = []
    if media_ids_path:
        media_path = Path(media_ids_path)
        if media_path.exists():
            with open(media_path, "r") as f:
                media_data = json.load(f)
            entries = media_data.get(platform, [])
            if isinstance(entries, list):
                media_ids = [
                    m.get("media_id", "") for m in entries if isinstance(m, dict)
                ]
        else:
            print(f"Warning: Media IDs file not found: {media_path}")

    bundle["_source_file"] = bundle_path.name

    print(f"{'[DRY-RUN] ' if dry_run else ''}Publishing to {platform}")
    print(f"  Topic: {bundle.get('topic', 'N/A')}")
    print(f"  Media IDs: {media_ids or 'none'}")

    result = dispatch(platform, bundle, media_ids, dry_run=dry_run)

    status_icon = "✅" if result.get("status") == "success" else "❌"
    print(f"\n{status_icon} Status: {result['status']}")
    if result.get("error"):
        print(f"  Error: {result['error']}")

    if not dry_run and day > 0:
        result["day"] = day
        result["file"] = bundle_path.name

        PUBLISH_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(PUBLISH_LOG, "a") as f:
            f.write(json.dumps(result, default=str) + "\n")
        mirror_publish_log()


def action_status(args: argparse.Namespace):
    """Show publishing status for a day."""
    day = args.day

    if not PUBLISH_LOG.exists():
        print(f"No publish log found for day {day}")
        return

    # Aggregate results
    platforms = {}
    cycles_run = set()

    with open(PUBLISH_LOG, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue

            if record.get("day") != day:
                continue

            plat = record.get("platform", "unknown")
            if plat not in platforms:
                platforms[plat] = {"success": 0, "failed": 0, "skipped": 0}
            status = record.get("status", "unknown")
            if status == "success":
                platforms[plat]["success"] += 1
            elif status == "failed":
                platforms[plat]["failed"] += 1
            else:
                platforms[plat]["skipped"] += 1

    # Load cycle completions
    if CYCLES_LOG.exists():
        with open(CYCLES_LOG, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if record.get("day") == day:
                    cycles_run.add(record.get("cycle"))

    print(f"Publishing Status — Day {day}")
    print(f"  Cycles completed: {', '.join(f'#{c}' for c in sorted(cycles_run)) or 'none'}")
    print()
    print("  Platform Status:")
    for platform, counts in sorted(platforms.items()):
        total = sum(counts.values())
        print(
            f"    {platform:12s}  ✅ {counts['success']}  "
            f"❌ {counts['failed']}  ⏭️ {counts['skipped']}  (total: {total})"
        )

    if not platforms:
        print("    (no publishing activity)")


def action_validate(args: argparse.Namespace):
    """Validate a cycle without publishing (dry-run)."""
    action_cycle(args)


def main():
    """CLI entry point."""
    load_dotenv()
    setup_logging()

    parser = argparse.ArgumentParser(
        description="Publishing Agent — platform-ready content publishing",
    )
    parser.add_argument(
        "--action",
        required=True,
        choices=["cycle", "publish", "status", "validate"],
        help="Action to perform",
    )
    parser.add_argument("--cycle", type=int, choices=[1, 2, 3, 4], help="Cycle number")
    parser.add_argument("--day", type=int, help="Business day number")
    parser.add_argument("--bundle", type=str, help="Path to platform bundle JSON")
    parser.add_argument(
        "--media-ids", type=str, help="Path to media-ids.json (optional)"
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate without publishing")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")

    args = parser.parse_args()
    ensure_dirs()

    actions = {
        "cycle": action_cycle,
        "publish": action_publish,
        "status": action_status,
        "validate": action_validate,
    }

    action_fn = actions.get(args.action)
    if action_fn:
        action_fn(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
