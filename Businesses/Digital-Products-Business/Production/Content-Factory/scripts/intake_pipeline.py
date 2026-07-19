"""Intake Pipeline — Bridges Research intel into the Publishing pipeline.

Processes pending research dispatches from Department-Communication inboxes
and converts them into publish-ready content that flows through the standard
publishing pipeline (Decision Gate -> Playwright Posters -> Scheduler).

Step 0 in the daily_publish.py orchestration. Runs BEFORE the Decision Gate
to ensure there's content to approve and publish.

Connects:
  Research (sends intel -> Department-Communication/Inboxes/)
  -> Content Factory (processes intel -> generates posts)
  -> output/merged/ (consumed by daily_publish)
  -> output/pending-publishes/{platform}/pending/ (consumed by Decision Gate)
  -> Department-Communication/Inboxes/Publishing/ (notifies Publishing dept)

Usage:
    python scripts/intake_pipeline.py                    # Process all pending
    python scripts/intake_pipeline.py --list              # List pending dispatches
    python scripts/intake_pipeline.py --dry-run           # Preview only
    python scripts/intake_pipeline.py --dispatch-only     # Skip LLM, just route
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, call_llm, call_llm_json, now_iso, short_id, safe


# ── Constants ─────────────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent
BUSINESS_DIR = FACTORY_DIR.parent.parent.parent
REPO_DIR = FACTORY_DIR.parent.parent.parent.parent.parent

INBOX_DIR = BUSINESS_DIR / "Department-Communication" / "Inboxes"
CONTENT_FACTORY_INBOX = INBOX_DIR / "Content-Factory"
PUBLISHING_INBOX = INBOX_DIR / "Publishing"
MERGED_DIR = OUTPUT_DIR / "merged"
PENDING_BASE = OUTPUT_DIR / "pending-publishes"

# Topics we redirect to Publishing as well
PUBLISHING_ROUTABLE_TYPES = {
    "daily-trend-report",
    "pinterest-trend",
    "tiktok-trend",
    "reddit-insight",
    "youtube-trend",
    "market-report",
    "opportunity-report",
}

TARGET_PLATFORMS = ["reddit", "quora", "medium", "tiktok", "instagram", "pinterest"]


# ── Helpers ──────────────────────────────────────────────────────────────────────


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _ensure_dirs():
    """Ensure all output directories exist."""
    MERGED_DIR.mkdir(parents=True, exist_ok=True)
    for plat in TARGET_PLATFORMS:
        (PENDING_BASE / plat / "pending").mkdir(parents=True, exist_ok=True)


# ── Research Dispatch Processing ─────────────────────────────────────────────────


def list_pending_dispatches(inbox: Path) -> list[dict]:
    """List all unprocessed research dispatches in an inbox.

    A dispatch is considered "pending" if it has NOT been acknowledged
    (no acknowledged/ subdirectory entry for it).

    Returns:
        List of dispatch dicts, each with an added "file_path" key.
    """
    pending = []
    if not inbox.exists():
        return pending

    ack_dir = inbox / "acknowledged"
    processed_ids = set()
    if ack_dir.exists():
        for ack_file in ack_dir.glob("*.json"):
            try:
                data = json.loads(ack_file.read_text(encoding="utf-8"))
                pid = data.get("id") or data.get("dispatch_id", "")
                if pid:
                    processed_ids.add(pid)
            except (json.JSONDecodeError, OSError):
                continue

    for f in sorted(inbox.glob("research-*.json")):
        if not f.is_file():
            continue
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            data["file_path"] = str(f)
            dispatch_id = data.get("id", "")
            if dispatch_id and dispatch_id not in processed_ids:
                pending.append(data)
        except (json.JSONDecodeError, OSError):
            continue

    return pending


def acknowledge_dispatch(file_path: str, inbox: Path) -> bool:
    """Mark a dispatch as processed by moving it to the acknowledged/ subdir."""
    src = Path(file_path)
    if not src.exists():
        return False
    ack_dir = inbox / "acknowledged"
    ack_dir.mkdir(parents=True, exist_ok=True)
    dst = ack_dir / src.name
    try:
        src.rename(dst)
        print(f"  [ACK] Moved to acknowledged/: {src.name}")
        return True
    except OSError as exc:
        print(f"  [ACK] Failed to move {src.name}: {exc}")
        return False


def generate_social_posts_from_dispatch(dispatch: dict) -> list[dict]:
    """Use LLM to generate social media posts from a research dispatch.

    Each post dict matches the format expected by daily_publish's merged content:
        {
            "platform": str,
            "title": str,
            "hook": str,
            "caption": str,
            "hashtags": list[str],
            "topic": str,
            "source": str,
        }

    Returns:
        List of post dicts, one per platform that had content generated.
    """
    report_type = dispatch.get("report_type", "unknown")
    summary = dispatch.get("summary", "")
    title = dispatch.get("title", "")
    body_raw = dispatch.get("body", "")

    # Parse body if it's a JSON string
    body = body_raw
    if isinstance(body_raw, str):
        try:
            body = json.loads(body_raw)
        except (json.JSONDecodeError, TypeError):
            body = {"raw": body_raw}

    findings = body.get("findings", []) if isinstance(body, dict) else []
    topic = body.get("topic", "mental wellness") if isinstance(body, dict) else "mental wellness"

    print(f"\n  [INTEL] {title}")
    print(f"  [INTEL] Report type: {report_type}, Topic: {topic}")
    print(f"  [INTEL] Findings: {len(findings)} observations")

    # Build a condensed context from findings
    findings_context = ""
    for i, f in enumerate(findings[:5]):  # Top 5 findings
        desc = f.get("description", "")
        velocity = f.get("velocity", "")
        findings_context += f"\n    {i+1}. [{velocity}] {f.get('topic', '')}: {desc[:200]}"

    prompt = f"""You are the social content strategist for Blueprint Studios (mental wellness brand).
Generate publishable social media posts from this research intelligence report.

RESEARCH REPORT:
Title: {title}
Type: {report_type}
Topic: {topic}
Summary: {summary}
Key Findings:{findings_context}

For each platform below, generate ONE post. Return a JSON object with platform keys.

Platforms: reddit (educational text post), quora (helpful answer-style), medium (mini-article), tiktok (short caption), instagram (visual caption), pinterest (pin title+desc)

Format:
{{
  "reddit": {{
    "title": "Compelling question or insight-driven title (max 300 chars)",
    "hook": "Opening sentence that hooks (max 200 chars)",
    "caption": "Full post body with value, 2-4 paragraphs (max 2000 chars)",
    "hashtags": []
  }},
  "quora": {{
    "title": "",
    "hook": "",
    "caption": "Answer-style content (max 1500 chars)",
    "hashtags": []
  }},
  "medium": {{
    "title": "Article title (max 100 chars)",
    "hook": "Subtitle or lede (max 200 chars)",
    "caption": "Article excerpt / body (max 2500 chars)",
    "hashtags": ["#hashtag1", "#hashtag2", "#hashtag3"]
  }},
  "tiktok": {{
    "title": "",
    "hook": "Scroll-stopping opening line (max 150 chars)",
    "caption": "Caption with CTA (max 400 chars)",
    "hashtags": ["#hashtag1", "#hashtag2", "#hashtag3"]
  }},
  "instagram": {{
    "title": "",
    "hook": "First line of caption (max 150 chars)",
    "caption": "Full caption with emojis and CTA (max 500 chars)",
    "hashtags": ["#hashtag1", "#hashtag2", "#hashtag3"]
  }},
  "pinterest": {{
    "title": "Pin title (max 100 chars)",
    "hook": "",
    "caption": "Pin description with keywords (max 500 chars)",
    "hashtags": ["#hashtag1", "#hashtag2", "#hashtag3"]
  }}
}}

Brand voice: warm, authoritative, science-backed, compassionate.
Always include a gentle CTA (newsletter, free toolkit, or course).
Use research findings to support claims with credibility."""

    result = call_llm_json(prompt, task="social", temperature=0.7, max_tokens=4096)
    if not result:
        print("  [INTEL] LLM returned no content — falling back to generic post")
        result = {}

    # Normalize into our standard format
    posts = []
    for platform in TARGET_PLATFORMS:
        plat_data = result.get(platform, {})
        if not plat_data or not plat_data.get("caption"):
            # Generate a minimal fallback post
            plat_data = {
                "title": f"Insights from our latest {report_type.replace('-', ' ')}",
                "hook": summary[:150] if summary else f"New findings on {topic}",
                "caption": f"Based on our latest research into {topic}, here's what you need to know.\n\n{findings_context[:500]}",
                "hashtags": ["#mentalhealth", "#wellness", f"#{topic.replace(' ', '')}"],
            }

        post = {
            "platform": platform,
            "title": safe(plat_data.get("title", "")),
            "hook": safe(plat_data.get("hook", plat_data.get("caption", "")[:150])),
            "caption": safe(plat_data.get("caption", "")),
            "hashtags": plat_data.get("hashtags", []),
            "topic": topic,
            "source": dispatch.get("id", "research"),
            "report_type": report_type,
            "generated_at": now_iso(),
        }
        posts.append(post)

    return posts


def write_merged_content(posts: list[dict], dispatch_id: str):
    """Write generated posts to output/merged/ for daily_publish consumption.

    Writes one merged file per dispatch that aggregates all platform posts.
    daily_publish.py reads from this directory (line 288 of daily_publish.py).
    """
    merged = {
        "source": f"intake-pipeline-{dispatch_id}",
        "generated_at": now_iso(),
        "report_type": posts[0].get("report_type", "unknown") if posts else "unknown",
        "topic": posts[0].get("topic", "") if posts else "",
        # Fields daily_publish reads (lines 317-324):
        "title": posts[0].get("title", "") if posts else "",
        "hook": posts[0].get("hook", "") if posts else "",
        "caption": posts[0].get("caption", "") if posts else "",
        "hashtags": posts[0].get("hashtags", []) if posts else [],
        # Per-platform overrides
        "platforms": {p["platform"]: {
            "title": p["title"],
            "hook": p["hook"],
            "caption": p["caption"],
            "hashtags": p["hashtags"],
        } for p in posts},
    }

    filename = f"merged-{dispatch_id}-{short_id()}.json"
    filepath = MERGED_DIR / filename
    filepath.write_text(json.dumps(merged, indent=2), encoding="utf-8")
    print(f"  [MERGED] Wrote {filepath.name} ({len(merged['platforms'])} platforms)")
    return filepath


def write_pending_publishes(posts: list[dict]):
    """Write pending-publish entries for Playwright platforms (reddit, quora, medium).

    These land in pending-publishes/{platform}/pending/ and must pass through
    the Decision Gate before poster scripts pick them up.
    """
    count = 0
    for post in posts:
        platform = post["platform"]

        if platform not in ("reddit", "quora", "medium"):
            continue  # WoopSocial/Buffer platforms are handled via merged content

        publish_data = {
            "platform": platform,
            "timestamp": now_iso().replace(":", "-"),
            "bridger_id": f"intake-{short_id()}",
            "content": {
                "caption": post["caption"],
                "hook": post["hook"],
                "title": post["title"],
                "hashtags": post["hashtags"],
                "topic": post["topic"],
            },
            "file_path": "",
            "dry_run": False,
            "decision_gate": {
                "status": "pending",
                "decision_id": None,
            },
        }

        pending_dir = PENDING_BASE / platform / "pending"
        pending_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{platform}_{short_id()}_{now_iso().replace(':', '-')}.json"
        filepath = pending_dir / filename
        filepath.write_text(json.dumps(publish_data, indent=2), encoding="utf-8")
        count += 1
        print(f"  [PENDING] {platform}: {filepath.name}")

    return count


def route_to_publishing_inbox(dispatch: dict):
    """Route a research dispatch to the Publishing department inbox.

    This lets daily_publish.py's decision_gate step (which reads Publishing
    inbox directives) know there's fresh content to process.
    """
    report_type = dispatch.get("report_type", "")
    if report_type not in PUBLISHING_ROUTABLE_TYPES:
        print(f"  [ROUTE] Skipping Publishing route for {report_type} (not in routable types)")
        return False

    dispatch_id = dispatch.get("id", f"intake-{short_id()}")
    routing_entry = {
        "id": f"publishing-intake-{short_id()}",
        "type": "research_dispatch",
        "report_type": report_type,
        "title": dispatch.get("title", ""),
        "summary": f"Routed from Content-Factory intake pipeline: {dispatch.get('summary', '')}",
        "body": json.dumps({
            "source_dispatch_id": dispatch_id,
            "topic": dispatch.get("topic", ""),
            "routed_at": now_iso(),
        }),
        "priority": dispatch.get("priority", "NORMAL"),
        "source_department": "Content-Factory",
        "target_department": "Publishing",
        "status": "sent",
        "acknowledged": False,
        "sent_at": now_iso(),
    }

    PUBLISHING_INBOX.mkdir(parents=True, exist_ok=True)
    filename = f"research-intake-routed-{report_type}-{today_str()}-{routing_entry['id']}.json"
    filepath = PUBLISHING_INBOX / filename
    filepath.write_text(json.dumps(routing_entry, indent=2), encoding="utf-8")
    print(f"  [ROUTE] Routed to Publishing inbox: {filename}")
    return True


# ── Main Pipeline ────────────────────────────────────────────────────────────────


def run_intake(
    dry_run: bool = False,
    dispatch_only: bool = False,
    max_dispatches: Optional[int] = None,
) -> dict:
    """Run the intake pipeline — process research intel into publish ready content.

    Args:
        dry_run: If True, only list what would be processed.
        dispatch_only: If True, skip LLM content generation, just route dispatches.
        max_dispatches: Max dispatches to process (None = all).

    Returns:
        Dict with summary stats.
    """
    print(f"\n{'='*60}")
    print(f"INTAKE PIPELINE — Research -> Publishing Bridge")
    print(f"{'='*60}")
    print(f"  Mode: {'DRY RUN' if dry_run else 'LIVE'}")
    print(f"  Content Factory inbox: {CONTENT_FACTORY_INBOX}")
    print(f"  Publishing inbox: {PUBLISHING_INBOX}")
    print(f"  Merged output: {MERGED_DIR}")

    _ensure_dirs()

    # Step 1: Find pending dispatches
    pending = list_pending_dispatches(CONTENT_FACTORY_INBOX)

    if not pending:
        print(f"\n  No pending research dispatches in Content-Factory inbox.")
        return {"dispatches_found": 0, "posts_generated": 0, "pending_written": 0, "routed": 0}

    print(f"\n  Found {len(pending)} pending research dispatches:\n")
    for p in pending:
        print(f"    [{p.get('priority', 'NORMAL')}] {p.get('title', '?')} ({p.get('report_type', '?')})")

    if max_dispatches:
        pending = pending[:max_dispatches]
        print(f"\n  Processing first {max_dispatches} dispatches")

    # Step 2: Process each dispatch
    total_posts = 0
    total_pending = 0
    total_routed = 0
    processed = 0
    errors = 0

    for dispatch in pending:
        print(f"\n  {'─'*50}")
        print(f"  Processing: {dispatch.get('title', '?')}")
        print(f"  {'─'*50}")

        if dry_run:
            print(f"  [DRY RUN] Would process this dispatch")
            processed += 1
            continue

        try:
            if not dispatch_only:
                # Generate social posts via LLM
                posts = generate_social_posts_from_dispatch(dispatch)
                total_posts += len(posts)

                # Write merged content
                dispatch_id = dispatch.get("id", short_id())
                merged_path = write_merged_content(posts, dispatch_id)

                # Write pending-publish entries for Playwright platforms
                pending_count = write_pending_publishes(posts)
                total_pending += pending_count

            # Route to Publishing inbox (if applicable)
            if route_to_publishing_inbox(dispatch):
                total_routed += 1

            # Acknowledge the dispatch (move to acknowledged/)
            file_path = dispatch.get("file_path", "")
            if file_path:
                acknowledge_dispatch(file_path, CONTENT_FACTORY_INBOX)

            processed += 1

        except Exception as exc:
            import traceback
            print(f"  [ERROR] Failed to process dispatch: {exc}")
            traceback.print_exc()
            errors += 1

    # Summary
    print(f"\n{'='*60}")
    print(f"INTAKE PIPELINE COMPLETE")
    print(f"{'='*60}")
    print(f"  Dispatches processed: {processed}")
    print(f"  Errors: {errors}")
    print(f"  Posts generated: {total_posts}")
    print(f"  Pending-publishes written: {total_pending}")
    print(f"  Routed to Publishing inbox: {total_routed}")
    print(f"  Merged content files in: {MERGED_DIR}")
    print(f"  Pending content ready for Decision Gate\n")

    return {
        "dispatches_found": len(pending),
        "dispatches_processed": processed,
        "errors": errors,
        "posts_generated": total_posts,
        "pending_written": total_pending,
        "routed_to_publishing": total_routed,
        "dry_run": dry_run,
        "dispatch_only": dispatch_only,
    }


# ── CLI ──────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Intake Pipeline — Research -> Publishing Bridge"
    )
    parser.add_argument("--list", action="store_true",
                        help="List pending dispatches without processing")
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview what would be processed")
    parser.add_argument("--dispatch-only", action="store_true",
                        help="Skip LLM content gen, just route dispatches")
    parser.add_argument("--max", type=int, default=None,
                        help="Max dispatches to process")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()

    if args.list:
        pending = list_pending_dispatches(CONTENT_FACTORY_INBOX)
        if args.json:
            print(json.dumps(pending, indent=2, default=str))
        else:
            print(f"\nPending Content-Factory intel dispatches: {len(pending)}")
            for p in pending:
                print(f"\n  [{p.get('priority', 'NORMAL')}] {p.get('title', '?')}")
                print(f"    Type: {p.get('report_type', '?')}")
                print(f"    Sent: {p.get('sent_at', '?')}")
                print(f"    Summary: {p.get('summary', '?')[:120]}")
            if not pending:
                print("  (none — inbox is empty)")
        sys.exit(0)

    results = run_intake(
        dry_run=args.dry_run,
        dispatch_only=args.dispatch_only,
        max_dispatches=args.max,
    )

    if args.json:
        print(json.dumps(results, indent=2, default=str))
