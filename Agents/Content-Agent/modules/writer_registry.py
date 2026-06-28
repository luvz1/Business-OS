"""
Writer Registry — Capability declaration, format matching, brief routing, script collection.

Writers declare their capabilities (formats they handle, schemas they produce).
Content-Agent uses the registry to match PDE format to the correct writer,
route briefs to the writer's intake directory, and collect completed scripts.
"""

import json
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

WRITER_BASE = Path(__file__).resolve().parent.parent.parent  # Agents/


@dataclass
class WriterCapability:
    """A writer's declared capability for a single format."""
    format_name: str         # e.g. tiktok_reel
    schema_version: str      # e.g. 1.0
    accept_retries: bool = True
    max_retries: int = 2
    avg_cycle_hours: float = 2.0


@dataclass
class Writer:
    """A specialist writer agent."""
    name: str                           # e.g. Short-Form-Video-Writer
    capabilities: dict[str, WriterCapability]  # format -> capability
    intake_dir: Path
    output_dir: Path
    status: str = "active"              # active, busy, offline


# --- Built-in writer definitions ---

WRITERS: dict[str, Writer] = {
    "Short-Form-Video-Writer": Writer(
        name="Short-Form-Video-Writer",
        capabilities={
            "tiktok_reel": WriterCapability("tiktok_reel", "1.0", avg_cycle_hours=1.5),
            "instagram_reel": WriterCapability("instagram_reel", "1.0", avg_cycle_hours=1.5),
            "youtube_short": WriterCapability("youtube_short", "1.0", avg_cycle_hours=1.5),
            "bluesky_video": WriterCapability("bluesky_video", "1.0", avg_cycle_hours=2.0),
        },
        intake_dir=WRITER_BASE / "Short-Form-Video-Writer" / "intake",
        output_dir=WRITER_BASE / "Short-Form-Video-Writer" / "output",
    ),
    "Long-Form-Video-Writer": Writer(
        name="Long-Form-Video-Writer",
        capabilities={
            "youtube_video": WriterCapability("youtube_video", "1.0", avg_cycle_hours=3.0),
            "webinar": WriterCapability("webinar", "1.0", avg_cycle_hours=4.0),
            "podcast_script": WriterCapability("podcast_script", "1.0", avg_cycle_hours=2.5),
        },
        intake_dir=WRITER_BASE / "Long-Form-Video-Writer" / "intake",
        output_dir=WRITER_BASE / "Long-Form-Video-Writer" / "output",
    ),
    "Carousel-Copy-Writer": Writer(
        name="Carousel-Copy-Writer",
        capabilities={
            "instagram_carousel": WriterCapability("instagram_carousel", "1.0", avg_cycle_hours=1.5),
            "linkedin_carousel": WriterCapability("linkedin_carousel", "1.0", avg_cycle_hours=1.5),
        },
        intake_dir=WRITER_BASE / "Carousel-Copy-Writer" / "intake",
        output_dir=WRITER_BASE / "Carousel-Copy-Writer" / "output",
    ),
    "Social-Copy-Writer": Writer(
        name="Social-Copy-Writer",
        capabilities={
            "reddit_post": WriterCapability("reddit_post", "1.0", avg_cycle_hours=0.5),
            "x_post": WriterCapability("x_post", "1.0", avg_cycle_hours=0.3),
            "bluesky_text": WriterCapability("bluesky_text", "1.0", avg_cycle_hours=0.3),
            "threads_post": WriterCapability("threads_post", "1.0", avg_cycle_hours=0.3),
            "linkedin_post": WriterCapability("linkedin_post", "1.0", avg_cycle_hours=0.5),
            "pinterest_pin": WriterCapability("pinterest_pin", "1.0", avg_cycle_hours=0.5),
        },
        intake_dir=WRITER_BASE / "Social-Copy-Writer" / "intake",
        output_dir=WRITER_BASE / "Social-Copy-Writer" / "output",
    ),
    "Article-Writer": Writer(
        name="Article-Writer",
        capabilities={
            "medium_article": WriterCapability("medium_article", "1.0", avg_cycle_hours=2.0),
            "blog_post": WriterCapability("blog_post", "1.0", avg_cycle_hours=2.0),
            "quora_answer": WriterCapability("quora_answer", "1.0", avg_cycle_hours=0.5),
        },
        intake_dir=WRITER_BASE / "Article-Writer" / "intake",
        output_dir=WRITER_BASE / "Article-Writer" / "output",
    ),
    "Hook-CTA-Specialist": Writer(
        name="Hook-CTA-Specialist",
        capabilities={
            "hook_cta_any": WriterCapability("hook_cta_any", "1.0", avg_cycle_hours=0.5),
        },
        intake_dir=WRITER_BASE / "Hook-CTA-Specialist" / "intake",
        output_dir=WRITER_BASE / "Hook-CTA-Specialist" / "output",
    ),
}


def find_writers_by_format(format_name: str) -> list[Writer]:
    """Find all writers that can handle a given format."""
    matches = []
    for writer in WRITERS.values():
        if format_name in writer.capabilities and writer.status == "active":
            matches.append(writer)
    # Sort by most specific format match (capability score) then by cycle speed
    matches.sort(key=lambda w: (1.0 if format_name in w.capabilities else 0.0,
                                 w.capabilities[format_name].avg_cycle_hours))
    return matches


def route_brief_to_writer(brief: dict, writer_name: str) -> Optional[str]:
    """Copy content_brief.json to the writer's intake directory. Returns intake path or None."""
    writer = WRITERS.get(writer_name)
    if not writer:
        logger.error("Writer %s not found in registry", writer_name)
        return None

    writer.intake_dir.mkdir(parents=True, exist_ok=True)
    intake_path = writer.intake_dir / f"{brief.get('brief_id', 'brief')}.json"
    with open(intake_path, "w") as f:
        json.dump(brief, f, indent=2)
    logger.info("Routed brief %s to %s -> %s", brief.get("brief_id"), writer_name, intake_path)
    return str(intake_path)


def collect_script(writer_name: str, brief_id: str, timeout_hours: int = 4) -> Optional[dict]:
    """Poll the writer's output directory for a completed script. Returns script dict or None."""
    writer = WRITERS.get(writer_name)
    if not writer:
        return None

    script_path = writer.output_dir / f"{brief_id}.json"
    deadline = time.time() + timeout_hours * 3600

    while time.time() < deadline:
        if script_path.exists():
            with open(script_path) as f:
                script = json.load(f)
            logger.info("Collected script %s from %s", brief_id, writer_name)
            return script
        time.sleep(30)  # poll every 30 seconds

    logger.warning("Timeout collecting script %s from %s", brief_id, writer_name)
    return None


def register_writer(name: str, capabilities: dict, intake_dir: str, output_dir: str) -> bool:
    """Register a new writer or update an existing one."""
    writer = Writer(
        name=name,
        capabilities={fmt: WriterCapability(**cap) for fmt, cap in capabilities.items()},
        intake_dir=Path(intake_dir),
        output_dir=Path(output_dir),
    )
    WRITERS[name] = writer
    logger.info("Registered writer: %s", name)
    return True


def get_writer_status() -> dict:
    """Return status summary for all registered writers."""
    return {
        name: {
            "formats": list(w.capabilities.keys()),
            "status": w.status,
            "intake": str(w.intake_dir),
            "output": str(w.output_dir),
        }
        for name, w in WRITERS.items()
    }
