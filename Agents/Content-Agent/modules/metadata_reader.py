"""
metadata_reader.py — Read and parse content-metadata.json

Reads the content strategy metadata file per day/topic, converting it
into structured objects the strategy builder and prompt assembler can use.

**Contracts consumed:** content-metadata.json (Queue/<day>/content-metadata.json)
**Contracts produced:** List[ContentMetadataItem]
"""

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class ContentMetadataItem:
    """Single content item's strategic metadata."""

    topic: str
    platform: str
    content_type: str
    count: int
    goal: str
    pain: str
    desired_outcome: str
    objection: str
    cta: str
    technique: str = ""
    category: str = "education"
    format: str = ""
    notes: str = ""
    hooks: list[str] = field(default_factory=list)


@dataclass
class ContentMetadataSet:
    """Collection of content items for one day."""

    day: int
    date: str
    items: list[ContentMetadataItem]

    def by_platform(self, platform: str) -> list[ContentMetadataItem]:
        return [i for i in self.items if i.platform == platform]

    def by_category(self, category: str) -> list[ContentMetadataItem]:
        return [i for i in self.items if i.category == category]

    def by_topic(self, topic: str) -> list[ContentMetadataItem]:
        return [i for i in self.items if i.topic == topic]

    def topics(self) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []
        for item in self.items:
            if item.topic not in seen:
                seen.add(item.topic)
                result.append(item.topic)
        return result

    def platforms(self) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []
        for item in self.items:
            if item.platform not in seen:
                seen.add(item.platform)
                result.append(item.platform)
        return result


def read_metadata(path: Path) -> ContentMetadataSet:
    """Read and parse a content-metadata.json file.

    Args:
        path: Path to the JSON file or a queue day directory.

    Returns:
        ContentMetadataSet with all parsed items.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the JSON structure is invalid.
    """
    file_path = path if path.suffix == ".json" else path / "content-metadata.json"

    if not file_path.exists():
        raise FileNotFoundError(
            f"content-metadata.json not found at: {file_path}"
        )

    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    day = data.get("day", 0)
    date = data.get("date", "")

    raw_items = data.get("items", [])

    # Handle both list format (legacy) and dict format (current — keyed by path strings)
    if isinstance(raw_items, dict):
        item_iter: list = list(raw_items.items())
    else:
        item_iter: list = list(enumerate(raw_items))

    if not item_iter:
        raise ValueError("content-metadata.json has no 'items' entries")

    items: list[ContentMetadataItem] = []
    for key_or_idx, raw in item_iter:
        try:
            # Dict keys encode the platform in the first path segment (e.g. "tiktok/...")
            path_key = str(key_or_idx) if isinstance(key_or_idx, str) else ""
            item = _parse_item(raw, path_key=path_key)
            items.append(item)
        except (KeyError, TypeError) as exc:
            logger.warning("Skipping item %s: %s", key_or_idx, exc)
            continue

    return ContentMetadataSet(day=day, date=date, items=items)


def _parse_item(raw: dict, path_key: str = "") -> ContentMetadataItem:
    """Parse a single raw metadata dict into a ContentMetadataItem.

    When the metadata dict does not contain ``topic`` or ``platform``,
    they are extracted from the ``path_key`` (e.g. ``"tiktok/tiktok-grounding-1.md"``).
    """
    # Extract platform from path_key first segment if not in metadata
    platform = _get(raw, "platform", "")
    if not platform and path_key and "/" in path_key:
        platform = path_key.split("/")[0]

    # Derive topic: metadata field > technique > path slug
    topic = _get(raw, "topic", "")
    if not topic:
        topic = _get(raw, "technique", "")
    if not topic and path_key:
        # Extract slug from path: "tiktok/tiktok-grounding-1.md" -> "grounding"
        stem = path_key.rsplit("/", 1)[-1]  # "tiktok-grounding-1.md"
        stem = stem.rsplit(".", 1)[0]       # "tiktok-grounding-1"
        stem = stem.split("/")[-1]
        # Remove leading format prefix (e.g. "post-", "reel-", "carousel-", "stories-")
        for prefix in ("reel-", "carousel-", "stories-", "post-", "comments-",
                       "answer-", "article-", "pins-", "posts-", "stories"):
            if stem.startswith(prefix):
                stem = stem[len(prefix):]
                break
        # Remove trailing number: "grounding-1" -> "grounding"
        import re
        stem = re.sub(r"-\d+$", "", stem)
        # Remove platform prefix: "tiktok-grounding" -> "grounding"
        if platform and stem.startswith(platform + "-"):
            stem = stem[len(platform) + 1:]
        topic = stem.replace("-", " ").title()

    return ContentMetadataItem(
        topic=topic,
        platform=platform or "tiktok",
        content_type=_get(raw, "content_type", "educational"),
        count=int(_get(raw, "count", 1)),
        goal=_get(raw, "goal", ""),
        pain=_get(raw, "pain", ""),
        desired_outcome=_get(raw, "desired_outcome", ""),
        objection=_get(raw, "objection", ""),
        cta=_get(raw, "cta", ""),
        technique=_get(raw, "technique", ""),
        category=_get(raw, "category", "education"),
        format=_get(raw, "format", ""),
        notes=_get(raw, "notes", ""),
        hooks=_get(raw, "hooks", []),
    )


def _get(d: dict, key: str, default):
    """Safely get a key from a dict, returning default if missing."""
    return d[key] if key in d else default


def read_global_metadata(path: Path) -> dict:
    """Read content-metadata.json and return the raw dict for general use.

    Useful for callers that want to inspect the metadata without parsing
    into the dataclass (e.g., orchestration scripts).
    """
    file_path = path if path.suffix == ".json" else path / "content-metadata.json"
    if not file_path.exists():
        return {}
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)
