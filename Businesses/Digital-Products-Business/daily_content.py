#!/usr/bin/env python3
"""
daily_content.py — Content Pipeline Orchestrator

Usage:
    # Generate content for today using editorial calendar (default)
    python daily_content.py --generate

    # Generate for a specific topic
    python daily_content.py --topic "Box Breathing" --core "4-second breathing pattern"

    # Dry run (print what would be created, don't write)
    python daily_content.py --topic "Physiological Sigh" --dry-run

    # Generate for specific platforms only
    python daily_content.py --topic "Grounding" --platforms tiktok,instagram,pinterest

    # List available default topics
    python daily_content.py --list-topics

    # Editorial calendar management
    python daily_content.py --calendar-status   # Show calendar state

    # Override generation mode for testing
    python daily_content.py --topic "Box Breathing" --mode new --dry-run

Flow (LEGACY path, USE_PLATFORM_GENERATORS=false):
    Topic -> ContentGenerator.generate() -> ContentEngine.derive_all()
    -> Queue/DAY-NNN/manifest.json + per-platform files

Flow (NEW path, USE_PLATFORM_GENERATORS=true):
    Topic -> GeneratorRegistry.generate_all() -> Queue/DAY-NNN/manifest.json
    + per-platform files (no MasterContent, no ContentEngine)

Feature flag:
    USE_PLATFORM_GENERATORS = False  <- current default
    Set to True after all generators pass verification.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# --- Feature Flag ----------------------------------------------------------

# When False:  Legacy ContentGenerator + ContentEngine.derive_all()
# When True:   GeneratorRegistry.generate_all() (11 platform-specific generators)
# Switch to True only after all generators pass verification.
USE_PLATFORM_GENERATORS = False

# --- Insure imports are available ------------------------------------------

_THIS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_THIS_DIR))


def _get_legacy_generator():
    from content_package import ContentGenerator
    return ContentGenerator()


def _get_engine():
    from content_package import ContentEngine
    return ContentEngine("brand_style.json")


# --- Editorial Calendar ----------------------------------------------------

CALENDAR_PATH = _THIS_DIR / "Content" / "Editorial-Calendar" / "topics.json"


def _load_calendar() -> list[dict]:
    """Load topics from editorial calendar. Returns empty list if not found."""
    if not CALENDAR_PATH.exists():
        return []
    try:
        data = json.loads(CALENDAR_PATH.read_text(encoding="utf-8"))
        return data.get("topics", [])
    except (json.JSONDecodeError, KeyError):
        return []


def _get_next_pending_topic() -> Optional[dict]:
    """Find the first topic in the calendar that hasn't been generated yet."""
    topics = _load_calendar()
    for t in topics:
        if not t.get("generated", False):
            return t
    return None


def _mark_topic_generated(topic_id: int) -> None:
    """Mark a topic as generated in the editorial calendar."""
    if not CALENDAR_PATH.exists():
        return
    try:
        data = json.loads(CALENDAR_PATH.read_text(encoding="utf-8"))
        for t in data.get("topics", []):
            if t.get("id") == topic_id:
                t["generated"] = True
                t["date_generated"] = datetime.now(timezone.utc).strftime("%Y-%m-%d")
                break
        CALENDAR_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except (json.JSONDecodeError, KeyError):
        pass


def _calendar_status() -> str:
    """Return a human-readable summary of the editorial calendar."""
    topics = _load_calendar()
    if not topics:
        return "No editorial calendar found."
    total = len(topics)
    pending = sum(1 for t in topics if not t.get("generated", False))
    generated = total - pending
    lines = [
        f"Editorial Calendar Status",
        f"{'='*40}",
        f"Total topics: {total}",
        f"Generated:   {generated}",
        f"Pending:     {pending}",
        f"",
        f"Topics:",
    ]
    for t in topics:
        status = "DONE" if t.get("generated") else "...."
        lines.append(f"  {status} #{t.get('id', '?'):2d} {t.get('topic', '?')}")
    return "\n".join(lines)


# --- Default Topic Rotation (fallback) ------------------------------------

DEFAULT_TOPICS = [
    {
        "topic": "Physiological Sigh",
        "core_message": "A double inhale followed by a long exhale -- the fastest known way to reset your nervous system in 10 seconds.",
    },
    {
        "topic": "Box Breathing",
        "core_message": "Breathe in for 4 counts, hold for 4, out for 4, hold for 4. Used by Navy SEALs to stay calm under pressure.",
    },
    {
        "topic": "5-4-3-2-1 Grounding",
        "core_message": "Name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste. This pulls you out of your head and into the present moment.",
    },
    {
        "topic": "Cognitive Defusion",
        "core_message": "Instead of fighting anxious thoughts, observe them as passing mental events. Thoughts are not commands -- you don't have to obey them.",
    },
    {
        "topic": "The Worry Window",
        "core_message": "Set aside a specific 15-minute window each day for worrying. When anxious thoughts show up outside that window, tell them 'I'll meet you at my worry window.'",
    },
    {
        "topic": "Progressive Muscle Relaxation",
        "core_message": "Tense each muscle group for 5 seconds, then release. The contrast between tension and relaxation trains your body to recognize calm.",
    },
    {
        "topic": "STOP Technique",
        "core_message": "Stop. Take a breath. Observe your thoughts. Proceed with intention. A 4-second intervention that interrupts the anxiety spiral before it takes hold.",
    },
]

QUEUE_ROOT = _THIS_DIR / "Queue"

# --- Day Number Tracking ---------------------------------------------------


def _next_day_number() -> int:
    """Determine the next available day number from existing queue directories."""
    if not QUEUE_ROOT.exists():
        return 1
    max_day = 0
    for d in QUEUE_ROOT.iterdir():
        if d.is_dir() and d.name.startswith("DAY-"):
            try:
                day_num = int(d.name.split("-")[1])
                if day_num > max_day:
                    max_day = day_num
            except (IndexError, ValueError):
                continue
    return max_day + 1


def _get_topic_index() -> int:
    """Get the current topic rotation index from a state file."""
    state_file = _THIS_DIR / ".content_state.json"
    if state_file.exists():
        try:
            data = json.loads(state_file.read_text(encoding="utf-8"))
            return data.get("topic_index", 0)
        except (json.JSONDecodeError, KeyError):
            return 0
    return 0


def _save_topic_index(index: int) -> None:
    """Save the current topic rotation index."""
    state_file = _THIS_DIR / ".content_state.json"
    state_file.write_text(
        json.dumps({
            "topic_index": index,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }),
        encoding="utf-8",
    )


# --- Queue Output ---------------------------------------------------------


def _write_queue(
    packages: list,
    master_topic: str,
    day_number: int,
    topic: str,
    platforms_filter: set[str] | None = None,
) -> Path:
    """Write platform packages to Queue/DAY-NNN-YYYY-MM-DD/.

    Creates the queue directory with:
      - manifest.json (for daily_poster.py compatibility)
      - per-platform .md files with **Hook:**, **Caption:**, **Body:**, **CTA:** sections
      - _packages/_bundle.json (content_package format)

    Same output structure for both legacy (ContentEngine-derived) and
    new (GeneratorRegistry) packages. No change to existing publishers.
    """
    today_str = datetime.now().strftime("%Y-%m-%d")
    queue_dir = QUEUE_ROOT / f"DAY-{day_number:03d}-{today_str}"
    queue_dir.mkdir(parents=True, exist_ok=True)

    manifest_platforms = {}
    for pkg in packages:
        platform_key = pkg.platform.replace("_", "-")  # normalize for dir names
        if platforms_filter and platform_key not in platforms_filter and pkg.platform not in platforms_filter:
            continue

        platform_dir = queue_dir / platform_key
        platform_dir.mkdir(parents=True, exist_ok=True)

        # Write the JSON package (canonical format)
        pkg_path = platform_dir / f"content-{datetime.now().strftime('%H%M%S')}.json"
        pkg.save(pkg_path)

        # ALSO write a .md file for daily_poster.py compatibility
        md_path = platform_dir / f"content-{datetime.now().strftime('%H%M%S')}.md"
        md_content = (
            f"**Hook:** {pkg.hook}\n\n"
            f"**Caption:** {pkg.body[:500]}\n\n"
            f"**Body:** {pkg.body}\n\n"
            f"**CTA:** {pkg.cta}\n\n"
        )
        if pkg.hashtags:
            md_content += f"**Hashtags:** {' '.join(pkg.hashtags)}\n\n"
        md_path.write_text(md_content, encoding="utf-8")

        # Track in manifest
        if platform_key not in manifest_platforms:
            manifest_platforms[platform_key] = []
        manifest_platforms[platform_key].append({
            "file": f"{platform_key}/{md_path.name}",
            "category": pkg.content_type if hasattr(pkg, 'content_type') else "post",
        })

    # Write manifest.json (daily_poster.py compatible format)
    manifest = {
        "day": day_number,
        "date": today_str,
        "total_items": sum(len(v) for v in manifest_platforms.values()),
        "steps_covered": [topic],
        "platforms": manifest_platforms,
        "generation_mode": "platform_generators" if USE_PLATFORM_GENERATORS else "legacy_generator",
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    (queue_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Write _packages/_bundle.json (content_package format)
    from content_package import SerializedPlatformPackage
    bundle = SerializedPlatformPackage(
        packages=packages,
        master_topic=topic,
    )
    bundle.save_batch(queue_dir / "_packages")

    return queue_dir


# --- Generation Paths ------------------------------------------------------


def _generate_legacy(topic: str, core_message: str) -> tuple[list, object]:
    """LEGACY path: ContentGenerator -> ContentEngine.derive_all()."""
    gen = _get_legacy_generator()
    engine = _get_engine()
    master = gen.generate(topic=topic, core_message=core_message)
    packages = engine.derive_all(master)
    return packages, master


def _generate_new(topic: str, core_message: str) -> tuple[list, dict]:
    """NEW path: GeneratorRegistry.generate_all() -> direct PlatformPackages."""
    from content_package.generators import GeneratorRegistry
    packages = GeneratorRegistry.generate_all(topic=topic, core_message=core_message)
    master_info = {
        "topic": topic,
        "core_message": core_message,
        "hooks": {p.platform: p.hook for p in packages if p.hook},
        "cta": {p.platform: p.cta for p in packages if p.cta},
    }
    return packages, master_info


# --- CLI -------------------------------------------------------------------


def _sanitize(text: str) -> str:
    """Remove characters that can't be encoded in the current console encoding."""
    if not text:
        return text
    try:
        text.encode('utf-8')
        return text
    except UnicodeEncodeError:
        return text.encode('ascii', 'xmlcharrefreplace').decode('ascii')


def _sanitize_print(text: str) -> None:
    """Print text safely, handling Unicode encoding errors."""
    if not text:
        print(text)
        return
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('cp1252', 'replace').decode('cp1252'))


def main():
    parser = argparse.ArgumentParser(description="Generate platform-native content from a topic idea.")
    parser.add_argument("--generate", action="store_true", help="Generate using editorial calendar or default rotation")
    parser.add_argument("--topic", type=str, help="Content topic (e.g., 'Box Breathing')")
    parser.add_argument("--core", type=str, default="", help="Core message / value proposition")
    parser.add_argument("--platforms", type=str, help="Comma-separated platforms (tiktok,instagram,pinterest)")
    parser.add_argument("--dry-run", action="store_true", help="Print output without writing any files")
    parser.add_argument("--list-topics", action="store_true", help="List available default topics")
    parser.add_argument("--calendar-status", action="store_true", help="Show editorial calendar status")
    parser.add_argument("--mode", type=str, choices=["legacy", "new"], default=None,
                        help="Override generation mode for testing (overrides USE_PLATFORM_GENERATORS)")

    args = parser.parse_args()

    # Determine generation mode (allow command-line override for testing)
    global USE_PLATFORM_GENERATORS
    if args.mode == "new":
        USE_PLATFORM_GENERATORS = True
    elif args.mode == "legacy":
        USE_PLATFORM_GENERATORS = False

    if args.list_topics:
        print("=== Default Topics ===")
        for i, t in enumerate(DEFAULT_TOPICS):
            print(f"  {i+1}. {t['topic']} -- {t['core_message'][:80]}")
        return

    if args.calendar_status:
        print(_calendar_status())
        return

    # Determine topic
    topic = ""
    core_message = ""
    calendar_topic_id = None

    if args.topic:
        topic = args.topic
        core_message = args.core or f"A simple technique to help with {topic.lower()}."
    elif args.generate:
        # Try editorial calendar first
        pending = _get_next_pending_topic()
        if pending:
            topic = pending["topic"]
            core_message = pending["core_message"]
            calendar_topic_id = pending["id"]
            print(f"[daily_content] Editorial calendar: #{calendar_topic_id} -- {topic}")
        else:
            # Fallback to default topic rotation
            idx = _get_topic_index()
            entry = DEFAULT_TOPICS[idx % len(DEFAULT_TOPICS)]
            topic = entry["topic"]
            core_message = entry["core_message"]
            _save_topic_index(idx + 1)
            print(f"[daily_content] Topic rotation: {idx+1}/{len(DEFAULT_TOPICS)} -- {topic}")
    else:
        parser.print_help()
        print("\nProvide --topic or --generate to produce content.")
        return

    # Determine platform filter
    platform_filter = None
    if args.platforms:
        platform_filter = {p.strip() for p in args.platforms.split(",")}

    mode_label = "PLATFORM GENERATORS (NEW)" if USE_PLATFORM_GENERATORS else "CONTENT GENERATOR (LEGACY)"
    print(f"[daily_content] Mode: {mode_label}")
    print(f"[daily_content] Generating content for: {topic}")

    # --- Step 1: Generate -----------------------------------------------
    if USE_PLATFORM_GENERATORS:
        packages, master = _generate_new(topic, core_message)
    else:
        packages, master = _generate_legacy(topic, core_message)

    if not packages:
        print("[daily_content] ERROR: No platform packages generated.")
        return

    print(f"[daily_content] Derived {len(packages)} platform packages")

    # --- Step 2: Show per-platform hooks (dry-run or always show) -------
    if hasattr(master, "hooks"):
        hook_source = master.hooks
        cta_source = master.cta
    else:
        hook_source = master.get("hooks", {})
        cta_source = master.get("cta", {})

    if args.dry_run:
        print(f"\n  Per-platform hooks:")
        for k, v in hook_source.items():
            if platform_filter and k not in platform_filter:
                continue
            display_k = k.replace("_", "-")[:25]
            _sanitize_print(f"    [{display_k:25s}] {str(v)[:70]}...")
        print(f"\n  Per-platform CTAs:")
        for k, v in cta_source.items():
            if platform_filter and k not in platform_filter:
                continue
            c = str(v)[:50] if v else "(no CTA)"
            display_k = k.replace("_", "-")[:25]
            _sanitize_print(f"    [{display_k:25s}] {c}")

    # --- Step 3: Write to queue (or dry run) ---------------------------
    if args.dry_run:
        print(f"\n[daily_content] DRY RUN -- no files written")
        print(f"  Would create: Queue/DAY-NNN-{datetime.now().strftime('%Y-%m-%d')}/")
        for pkg in packages:
            platform_key = pkg.platform.replace("_", "-")
            print(f"    {platform_key}/content-*.md + content-*.json")

        unique_hooks = len(set(p.hook for p in packages if p.hook))
        print(f"\n  Differentiation:")
        print(f"    Unique hooks: {unique_hooks}/{len(packages)}")
        if unique_hooks < len(packages):
            print(f"    !! {len(packages) - unique_hooks} platforms share hooks")
        return

    day_number = _next_day_number()
    queue_dir = _write_queue(packages, master if hasattr(master, 'topic') else topic, day_number, topic, platform_filter)
    print(f"[daily_content] Queue written to: {queue_dir}")
    print(f"[daily_content] Ready for: python daily_poster.py --day {day_number}")

    # Mark topic as generated in editorial calendar
    if calendar_topic_id is not None:
        _mark_topic_generated(calendar_topic_id)
        print(f"[daily_content] Editorial calendar topic #{calendar_topic_id} marked as generated.")

    unique_hooks = len(set(p.hook for p in packages if p.hook))
    print(f"\n  Summary:")
    print(f"    Platforms: {len(packages)}")
    print(f"    Unique hooks: {unique_hooks}/{len(packages)}")
    print(f"    Media prompts: {sum(len(p.media_requirements) for p in packages)}")
    if unique_hooks < len(packages) and USE_PLATFORM_GENERATORS:
        print(f"    !! {len(packages) - unique_hooks} platforms share hooks")


if __name__ == "__main__":
    main()
