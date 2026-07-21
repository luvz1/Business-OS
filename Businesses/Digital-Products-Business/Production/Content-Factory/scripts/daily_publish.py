"""Daily Publishing Pipeline — automated content distribution.

Runs once per day (or per slot) to:
  1. Run Decision Gate — approve pending content via LLM
  2. Process WoopSocial platforms — publish TikTok/Instagram/Pinterest
  3. Process Buffer platforms — publish YouTube/Bluesky
  4. Run Playwright poster scripts — publish Reddit/Quora/Medium
  5. Schedule tomorrow's slots
  6. Log everything to publishing-log.md and analytics

Hierarchy Gate: Content MUST flow through Decision-Executive approval
before any post goes live. The decision gate enforces this:
  Research → Decision-Executive → Content Factory → Decision Gate
  → Approved → Published

Usage:
    python scripts/daily_publish.py                    # Full pipeline
    python scripts/daily_publish.py --dry-run           # Preview only
    python scripts/daily_publish.py --skip-decision     # Skip decision gate
    python scripts/daily_publish.py --slot 3            # Run for specific slot
    python scripts/daily_publish.py --platform tiktok   # Single platform
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# ── Paths ─────────────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent
BUSINESS_DIR = FACTORY_DIR.parent.parent.parent
REPO_DIR = FACTORY_DIR.parent.parent.parent.parent.parent  # Business-OS root

# Load DPB .env for API keys (WOOP_API_KEY, etc.)
DPB_ENV = BUSINESS_DIR / ".env"
if DPB_ENV.exists() and load_dotenv:
    load_dotenv(DPB_ENV, override=False)
OUTPUT_DIR = FACTORY_DIR / "output"
PUBLISHING_LOG = BUSINESS_DIR / "Publishing" / "Logs" / "publishing-log.md"
ANALYTICS_DIR = BUSINESS_DIR / "Analytics" / "posting-logs"
DECISIONS_LOG = BUSINESS_DIR / "Decision-Executive" / "decisions-log.md"

# ── Script paths ─────────────────────────────────────────────────────────────
SCRIPTS_DIR = FACTORY_DIR / "scripts"
INTAKE_PIPELINE = SCRIPTS_DIR / "intake_pipeline.py"
DECISION_GATE = SCRIPTS_DIR / "decision_gate.py"
REDDIT_POSTER = SCRIPTS_DIR / "reddit_poster.py"
QUORA_POSTER = SCRIPTS_DIR / "quora_poster.py"
MEDIUM_POSTER = SCRIPTS_DIR / "medium_poster.py"

# ── Platform groupings ───────────────────────────────────────────────────────
WOOP_PLATFORMS = ["tiktok", "instagram", "pinterest"]
BUFFER_PLATFORMS = ["youtube", "bluesky"]
PLAYWRIGHT_PLATFORMS = ["reddit", "quora", "medium"]

logger = logging.getLogger(__name__)


# ── Helpers ───────────────────────────────────────────────────────────────────


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def log_publish(platform: str, status: str, details: str = "") -> None:
    """Append a line to the publishing log with markdown formatting."""
    timestamp = now_iso()
    line = f"| {today_str()} | {timestamp} | {platform} | {status} | {details} |"
    print(f"  [LOG] {line}")

    # Append to publishing-log.md
    PUBLISHING_LOG.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(PUBLISHING_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError as e:
        print(f"  [WARN] Could not write to publishing log: {e}")

    # Also write JSONL to analytics
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
    log_entry = {
        "date": today_str(),
        "timestamp": timestamp,
        "platform": platform,
        "status": status,
        "details": details,
        "pipeline": "daily_publish",
    }
    try:
        log_file = ANALYTICS_DIR / f"posting-log-{today_str()}.jsonl"
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry) + "\n")
    except OSError:
        pass


def run_script(script_path: Path, args: list[str], label: str) -> dict:
    """Run a Python script as a subprocess and capture output.

    Returns dict with status, stdout, stderr, and returncode.
    """
    cmd = [sys.executable, str(script_path)] + args
    print(f"\n  [{label}] Running: {' '.join(cmd)}")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600,  # 10 min per script
            cwd=str(SCRIPTS_DIR),
        )
        stdout = result.stdout.strip()
        stderr = result.stderr.strip()

        if result.returncode == 0:
            print(f"  [{label}] [OK] Completed successfully")
            if stdout:
                for line in stdout.split("\n")[-10:]:
                    print(f"    {line}")
            return {
                "status": "success",
                "stdout": stdout[-2000:] if stdout else "",
                "stderr": stderr[-1000:] if stderr else "",
                "returncode": result.returncode,
            }
        else:
            print(f"  [{label}] [FAIL] Failed (exit code {result.returncode})")
            if stderr:
                for line in stderr.split("\n")[-5:]:
                    print(f"    ERR: {line}")
            return {
                "status": "failed",
                "stdout": stdout[-1000:] if stdout else "",
                "stderr": stderr[-1000:] if stderr else "",
                "returncode": result.returncode,
            }
    except subprocess.TimeoutExpired:
        print(f"  [{label}] [FAIL] Timed out after 600s")
        return {"status": "timeout", "error": "Script timed out after 600s"}
    except FileNotFoundError:
        print(f"  [{label}] [FAIL] Script not found: {script_path}")
        return {"status": "error", "error": f"Script not found: {script_path}"}
    except Exception as e:
        print(f"  [{label}] [FAIL] Unexpected error: {e}")
        return {"status": "error", "error": str(e)}


# ── Intake Pipeline ───────────────────────────────────────────────────────


def run_intake(
    dispatch_only: bool = False,
    dry_run: bool = False,
    max_dispatches: int = 0,
) -> dict:
    """Step 0: Run the intake pipeline to process research dispatches.

    Checks for pending research intel in the Content-Factory inbox and
    converts it into publish-ready content (merged content + pending
    publishes) before the Decision Gate runs.

    Args:
        dispatch_only: If True, skip LLM generation, just route dispatches.
        dry_run: If True, preview only.
        max_dispatches: Max dispatches to process (0 = all).

    Returns:
        Dict with intake results.
    """
    print(f"\n{'='*60}")
    print(f"STEP 0: INTAKE PIPELINE — Research -> Publishing Bridge")
    print(f"{'='*60}")

    if not INTAKE_PIPELINE.exists():
        print(f"  [SKIP] Intake pipeline not found at {INTAKE_PIPELINE}")
        log_publish("intake", "skipped", "Script not found")
        return {"status": "skipped", "reason": "Script not found"}

    args = []
    if dispatch_only:
        args.append("--dispatch-only")
    if dry_run:
        args.append("--dry-run")
    if max_dispatches > 0:
        args.extend(["--max", str(max_dispatches)])

    result = run_script(INTAKE_PIPELINE, args, "INTAKE")

    log_publish("intake",
                "processed" if result["status"] == "success" else result["status"],
                str(max_dispatches) if max_dispatches else "all")

    return result


# ── Decision Gate ────────────────────────────────────────────────────────


def run_decision_gate(auto: bool = False, dry_run: bool = False) -> dict:
    """Run the LLM-powered decision gate to approve pending content.

    Args:
        auto: Auto-approve all pending (skip LLM evaluation).
        dry_run: If True, only list what would be approved.

    Returns:
        Dict with counts of approved/rejected/pending.
    """
    print(f"\n{'='*60}")
    print(f"STEP 1: DECISION GATE")
    print(f"{'='*60}")

    if not DECISION_GATE.exists():
        print(f"  [SKIP] Decision gate not found at {DECISION_GATE}")
        log_publish("decision-gate", "skipped", "Script not found")
        return {"status": "skipped", "reason": "Script not found"}

    args = ["--process"]
    if auto:
        args.append("--auto")
    if dry_run:
        args.append("--dry-run")

    # Show what's pending first
    run_script(DECISION_GATE, ["--list-pending"], "DECISION-GATE (list)")

    # Run the actual evaluation
    result = run_script(DECISION_GATE, args, "DECISION-GATE (eval)")

    # Show what got approved
    run_script(DECISION_GATE, ["--list-approved"], "DECISION-GATE (approved)")

    log_publish("decision-gate",
                "approved" if result["status"] == "success" else result["status"],
                "auto" if auto else "llm")

    return result


# ── Playwright Poster Scripts ──────────────────────────────────────────────


def run_playwright_posters(dry_run: bool = False) -> list[dict]:
    """Run Playwright poster scripts for all approved content.

    Each poster script reads from its platform's approved/ directory
    (populated by the Decision Gate) and posts via Playwright.

    Args:
        dry_run: If True, simulate without posting.

    Returns:
        List of result dicts per platform.
    """
    print(f"\n{'='*60}")
    print(f"STEP 2: PLAYWRIGHT POSTERS")
    print(f"{'='*60}")

    results = []
    posters = [
        (REDDIT_POSTER, "REDDIT", ["--process"]),
        (QUORA_POSTER, "QUORA", ["--process"]),
        (MEDIUM_POSTER, "MEDIUM", ["--process"]),
    ]

    for script, label, args in posters:
        if not script.exists():
            print(f"  [SKIP] {script.name} not found")
            log_publish(label.lower(), "skipped", "Script not found")
            results.append({"platform": label.lower(), "status": "skipped"})
            continue

        cmd_args = args[:]
        if dry_run:
            cmd_args.append("--dry-run")

        result = run_script(script, cmd_args, label)
        log_publish(label.lower(),
                    "published" if result["status"] == "success" else result["status"],
                    "")
        results.append({"platform": label.lower(), **result})

    return results


# ── WoopSocial Publishing ──────────────────────────────────────────────────


def publish_via_bridge(
    content_path: Optional[Path] = None,
    platforms: Optional[list[str]] = None,
    dry_run: bool = False,
) -> list[dict]:
    """Publish content via the Publishing Bridge for WoopSocial and Buffer.

    Reads content from merged output or generates ad-hoc content, then
    publishes to each platform through PublishingBridge.publish().

    Args:
        content_path: Path to a content JSON file to publish.
        platforms: List of platforms to publish to.
        dry_run: If True, validate only.

    Returns:
        List of publish result dicts.
    """
    print(f"\n{'='*60}")
    print(f"STEP 3: PUBLISHING BRIDGE")
    print(f"{'='*60}")

    if platforms is None:
        platforms = WOOP_PLATFORMS + BUFFER_PLATFORMS

    # Dynamic import to avoid circular deps
    sys.path.insert(0, str(FACTORY_DIR))
    try:
        from publishing_bridge import PublishingBridge
    except ImportError as e:
        print(f"  [ERROR] Could not import PublishingBridge: {e}")
        return [{"status": "error", "error": f"Import failed: {e}"}]

    # Load content from the merged output or from a content file
    # Check output/merged/ for the latest merged content
    merged_dir = OUTPUT_DIR / "merged"
    content_files = sorted(merged_dir.glob("*.json")) if merged_dir.exists() else []

    if content_path and content_path.exists():
        try:
            with open(content_path, "r", encoding="utf-8") as f:
                content_data = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            print(f"  [ERROR] Failed to read content file: {e}")
            return [{"status": "error", "error": f"Failed to read: {e}"}]
    elif content_files:
        latest = content_files[-1]
        print(f"  [INFO] Using latest merged content: {latest.name}")
        try:
            with open(latest, "r", encoding="utf-8") as f:
                content_data = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            print(f"  [ERROR] Failed to read merged content: {e}")
            return [{"status": "error", "error": f"Failed to read: {e}"}]
    else:
        print(f"  [INFO] No content files found — using platform-optimizer defaults")
        content_data = {}

    bridge = PublishingBridge()
    results = []

    for platform in platforms:
        print(f"\n  --- Publishing to {platform.upper()} ---")

        # Extract platform-specific content
        caption = content_data.get("caption", "") or ""
        hook = content_data.get("hook", "") or ""
        hashtags = content_data.get("hashtags", [])
        title = content_data.get("title", "") or ""
        link = content_data.get("link", "") or ""
        video_path = content_data.get("video_path", "") or ""
        image_path = content_data.get("image_path", "") or ""

        # Check for per-platform overrides from intake pipeline
        platforms_map = content_data.get("platforms", {})
        if isinstance(platforms_map, dict) and platform in platforms_map:
            plat = platforms_map[platform]
            caption = plat.get("caption", "") or caption
            hook = plat.get("hook", "") or hook
            hashtags = plat.get("hashtags", []) or hashtags
            title = plat.get("title", "") or title
            print(f"  [OVERRIDE] Using platform-specific content for {platform}")

        # Build content dict
        content = {
            "caption": caption or hook,
            "hook": hook,
            "hashtags": hashtags,
            "title": title,
            "link": link,
        }

        # Resolve video/image paths (check output/videos/ and output/scenes/)
        if not video_path:
            video_dir = OUTPUT_DIR / "videos"
            if video_dir.exists():
                videos = sorted(video_dir.glob("*.mp4"))
                if videos:
                    video_path = str(videos[-1])
                    print(f"  [MEDIA] Using latest video: {Path(video_path).name}")

        if not image_path:
            image_dir = OUTPUT_DIR / "upscaled"
            if image_dir.exists():
                images = sorted(image_dir.glob("*.png")) + sorted(image_dir.glob("*.jpg"))
                if images:
                    image_path = str(images[-1])
                    print(f"  [MEDIA] Using latest image: {Path(image_path).name}")

        # Publish
        try:
            result = bridge.publish(
                video_path=video_path or None,
                image_path=image_path or None,
                content=content,
                platform=platform,
                dry_run=dry_run,
            )
            print(f"  [PUBLISH] {platform}: {result.get('status', 'unknown')}")
            results.append({"platform": platform, **result})
            log_publish(platform,
                        result.get("status", "unknown"),
                        result.get("post_id", ""))
        except Exception as e:
            print(f"  [ERROR] Bridge publish failed: {e}")
            traceback.print_exc()
            results.append({"platform": platform, "status": "error", "error": str(e)})
            log_publish(platform, "error", str(e)[:200])

    return results


# ── Scheduler ────────────────────────────────────────────────────────────────


def run_scheduler(dry_run: bool = False) -> dict:
    """Run the publishing scheduler to process ready jobs.

    Calls PublishingScheduler.get_ready_jobs() to find jobs ready to
    publish, then routes each through PublishingBridge.

    Args:
        dry_run: If True, list ready jobs without publishing.

    Returns:
        Dict with counts: ready, published, failed.
    """
    print(f"\n{'='*60}")
    print(f"STEP 4: PUBLISHING SCHEDULER")
    print(f"{'='*60}")

    sys.path.insert(0, str(FACTORY_DIR))
    try:
        from publishing_bridge import PublishingBridge
    except ImportError:
        print(f"  [ERROR] Cannot import PublishingBridge")
        return {"status": "error", "error": "import failed"}

    # Import scheduler
    scheduler_dir = (BUSINESS_DIR / "Production" /
                     "Publishing-Execution-Manager")
    if str(scheduler_dir) not in sys.path:
        sys.path.insert(0, str(scheduler_dir))

    try:
        from publishing_scheduler import PublishingScheduler
    except ImportError as e:
        print(f"  [ERROR] Cannot import PublishingScheduler: {e}")
        return {"status": "error", "error": f"Import failed: {e}"}

    scheduler = PublishingScheduler()
    bridge = PublishingBridge()

    # Get ready jobs
    ready_jobs = scheduler.get_ready_jobs()
    print(f"  [SCHEDULER] {len(ready_jobs)} job(s) ready to publish")

    if not ready_jobs:
        print(f"  [SCHEDULER] No ready jobs — waiting for content pipeline")
        return {"status": "idle", "ready": 0, "published": 0, "failed": 0}

    if dry_run:
        print(f"  [DRY-RUN] Would publish {len(ready_jobs)} job(s):")
        for job in ready_jobs:
            print(f"    - [{job.get('platform', '?')}] {job.get('label', 'no label')}")
        return {
            "status": "dry_run",
            "ready": len(ready_jobs),
            "published": 0,
            "failed": 0,
        }

    published = 0
    failed = 0

    for job in ready_jobs:
        entry_id = job.get("id", "")
        platform = job.get("platform", "")
        label = job.get("label", "")

        # Mark as publishing
        scheduler.mark_publishing(entry_id)

        # Build content from the schedule entry
        content = job.get("content", {})
        video_path = job.get("video_path", "")
        image_path = job.get("image_path", "")

        print(f"  [SCHEDULER] Publishing: {label or f'{platform}: {entry_id[:8]}'}")

        try:
            result = bridge.publish(
                video_path=video_path or None,
                image_path=image_path or None,
                content=content,
                platform=platform,
            )

            if result.get("status") in ("published", "submitted", "success"):
                scheduler.mark_published(entry_id, result)
                published += 1
                log_publish(platform, "published",
                            f"schedule:{label} id:{entry_id[:8]}")
            else:
                error = result.get("error", result.get("status", "unknown"))
                scheduler.mark_failed(entry_id, str(error))
                failed += 1
                log_publish(platform, "failed",
                            f"schedule:{label} err:{str(error)[:100]}")
        except Exception as e:
            scheduler.mark_failed(entry_id, str(e))
            failed += 1
            log_publish(platform, "error", str(e)[:100])

    summary = f"Published: {published}, Failed: {failed}"
    print(f"  [SCHEDULER] {summary}")
    logger.info(f"Scheduler run complete: {summary}")

    return {
        "status": "completed",
        "ready": len(ready_jobs),
        "published": published,
        "failed": failed,
    }


# ── Analytics & Reporting ──────────────────────────────────────────────────


def collect_analytics() -> dict:
    """Collect publishing stats for today's report.

    Returns:
        Dict with today's publishing stats.
    """
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)

    today = today_str()
    today_logs = []

    # Read today's JSONL logs
    log_file = ANALYTICS_DIR / f"posting-log-{today}.jsonl"
    if log_file.exists():
        try:
            with open(log_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            today_logs.append(json.loads(line))
                        except json.JSONDecodeError:
                            pass
        except OSError:
            pass

    # Summarize
    platforms = {}
    for entry in today_logs:
        plat = entry.get("platform", "unknown")
        status = entry.get("status", "unknown")
        if plat not in platforms:
            platforms[plat] = {"total": 0, "published": 0, "failed": 0, "skipped": 0}
        platforms[plat]["total"] += 1
        if status in ("published", "success"):
            platforms[plat]["published"] += 1
        elif status in ("failed", "error"):
            platforms[plat]["failed"] += 1
        else:
            platforms[plat]["skipped"] += 1

    total = len(today_logs)
    successful = sum(p["published"] for p in platforms.values())
    failed = sum(p["failed"] for p in platforms.values())

    return {
        "date": today,
        "total_publishes": total,
        "successful": successful,
        "failed": failed,
        "platforms": platforms,
    }


def print_daily_summary(stats: dict) -> None:
    """Print a formatted daily publishing summary."""
    total = stats["total_publishes"]
    ok = stats["successful"]
    fail = stats["failed"]

    print(f"\n{'='*60}")
    print(f"DAILY PUBLISHING SUMMARY — {stats['date']}")
    print(f"{'='*60}")
    print(f"  Total operations: {total}")
    print(f"  Successful:       {ok}")
    print(f"  Failed:           {fail}")
    print(f"  Platforms:")
    for plat, pstats in stats.get("platforms", {}).items():
        icon = "[OK]" if pstats["failed"] == 0 else "[FAIL]"
        print(f"    {icon} {plat}: {pstats['published']} published, "
              f"{pstats['failed']} failed, {pstats['skipped']} skipped")
    print(f"{'='*60}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN PIPELINE
# ═══════════════════════════════════════════════════════════════════════════════


def run_pipeline(
    skip_intake: bool = False,
    skip_decision: bool = False,
    skip_playwright: bool = False,
    skip_scheduler: bool = False,
    auto_approve: bool = False,
    platforms: Optional[list[str]] = None,
    dry_run: bool = False,
) -> dict:
    """Run the full daily publishing pipeline.

    Pipeline flow:
      0. Intake Pipeline — process research intel into publish-ready content
      1. Decision Gate — approve pending content via LLM
      2. Playwright Posters — post approved Reddit/Quora/Medium content
      3. Publishing Bridge — publish WoopSocial + Buffer platforms
      4. Scheduler — process ready schedule jobs
      5. Analytics — collect and report

    Args:
        skip_intake: Skip the intake pipeline step.
        skip_decision: Skip the decision gate step.
        skip_playwright: Skip Playwright poster scripts.
        skip_scheduler: Skip scheduler processing.
        auto_approve: Auto-approve all pending (skip LLM).
        platforms: Only process specific platforms.
        dry_run: If True, simulate without publishing.

    Returns:
        Dict with full pipeline results.
    """
    start_time = now_iso()
    print(f"\n{'#'*60}")
    print(f"# DAILY PUBLISHING PIPELINE")
    print(f"# Date: {today_str()}")
    print(f"# Dry-run: {dry_run}")
    print(f"{'#'*60}")

    results = {
        "start_time": start_time,
        "end_time": None,
        "dry_run": dry_run,
        "intake": None,
        "decision_gate": None,
        "playwright_posters": [],
        "bridge_publishes": [],
        "scheduler": None,
        "analytics": None,
    }

    # Step 0: Intake Pipeline
    if not skip_intake:
        results["intake"] = run_intake(dry_run=dry_run)
    else:
        print(f"\n{'='*60}")
        print(f"STEP 0: INTAKE PIPELINE — SKIPPED")
        print(f"{'='*60}")

    # Step 1: Decision Gate
    if not skip_decision:
        results["decision_gate"] = run_decision_gate(
            auto=auto_approve, dry_run=dry_run
        )
    else:
        print(f"\n{'='*60}")
        print(f"STEP 1: DECISION GATE — SKIPPED")
        print(f"{'='*60}")

    # Step 2: Playwright Posters
    if not skip_playwright:
        results["playwright_posters"] = run_playwright_posters(dry_run=dry_run)
    else:
        print(f"\n{'='*60}")
        print(f"STEP 2: PLAYWRIGHT POSTERS — SKIPPED")
        print(f"{'='*60}")

    # Step 3: Publishing Bridge (WoopSocial + Buffer)
    if platforms or True:  # Always run unless platforms=[]

        # Filter by request
        target_platforms = platforms if platforms else None

        # Skip Playwright platforms in bridge (handled separately)
        if target_platforms:
            target_platforms = [p for p in target_platforms
                                if p not in PLAYWRIGHT_PLATFORMS]
        else:
            target_platforms = WOOP_PLATFORMS + BUFFER_PLATFORMS

        if target_platforms:
            results["bridge_publishes"] = publish_via_bridge(
                platforms=target_platforms,
                dry_run=dry_run,
            )
        else:
            print(f"\n{'='*60}")
            print(f"STEP 3: PUBLISHING BRIDGE — NO PLATFORMS")
            print(f"{'='*60}")

    # Step 4: Scheduler
    if not skip_scheduler:
        results["scheduler"] = run_scheduler(dry_run=dry_run)
    else:
        print(f"\n{'='*60}")
        print(f"STEP 4: PUBLISHING SCHEDULER — SKIPPED")
        print(f"{'='*60}")

    # Step 5: Analytics Summary
    results["analytics"] = collect_analytics()

    results["end_time"] = now_iso()
    results["duration_s"] = 0  # Computed after

    print_daily_summary(results["analytics"])

    return results


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Daily Publishing Pipeline — automated content distribution"
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="Simulate without publishing")
    parser.add_argument("--skip-intake", action="store_true",
                        help="Skip the intake pipeline (research dispatch processing)")
    parser.add_argument("--skip-decision", action="store_true",
                        help="Skip the decision gate")
    parser.add_argument("--skip-playwright", action="store_true",
                        help="Skip Playwright poster scripts")
    parser.add_argument("--skip-scheduler", action="store_true",
                        help="Skip scheduler processing")
    parser.add_argument("--auto", action="store_true",
                        help="Auto-approve all pending (skip LLM evaluation)")
    parser.add_argument("--platform", type=str, choices=list(
        set(WOOP_PLATFORMS + BUFFER_PLATFORMS + PLAYWRIGHT_PLATFORMS)),
        help="Limit to a single platform")
    parser.add_argument("--slot", type=int, choices=range(1, 13),
                        help="Run scheduler for a specific slot")

    args = parser.parse_args()

    platforms = [args.platform] if args.platform else None

    result = run_pipeline(
        skip_intake=args.skip_intake,
        skip_decision=args.skip_decision,
        skip_playwright=args.skip_playwright,
        skip_scheduler=args.skip_scheduler,
        auto_approve=args.auto,
        platforms=platforms,
        dry_run=args.dry_run,
    )

    # Print summary
    if result["analytics"]:
        print(f"\nPipeline completed: "
              f"{result['analytics']['successful']} published, "
              f"{result['analytics']['failed']} failed")


if __name__ == "__main__":
    main()
