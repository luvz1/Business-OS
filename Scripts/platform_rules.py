"""
Scripts — Platform Rules

Purpose:
    Centralized platform-specific validation rules, constraint checking,
    and formatting helpers. Consumes the platform config JSON files from
    Marketing/platform_configs/ (now at Businesses/Digital-Products-Business/Marketing/platform_configs/) and provides deterministic validation
    functions importable by division agents, writers, and Content-Agent.

    Replaces hardcoded constraint dicts previously scattered across writers.

Owner:
    Marketing Architecture

Dependencies:
    - Python 3.11+
    - stdlib only (json, os, re)

Usage:
    from Scripts.platform_rules import get_max_length, validate_length, check_constraints
"""

import json
import os
import re
from typing import Any

_CONFIG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Marketing", "platform_configs")

# ──────────────────────────────────────────────
# Internal Cache
# ──────────────────────────────────────────────

_config_cache: dict[str, dict] = {}


def _load_config(platform: str) -> dict | None:
    """Load and cache a platform config. Returns None if not found."""
    platform = platform.lower().strip()
    if platform in _config_cache:
        return _config_cache[platform]

    path = os.path.join(_CONFIG_DIR, f"{platform}.json")
    if not os.path.isfile(path):
        return None

    try:
        with open(path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        _config_cache[platform] = cfg
        return cfg
    except (json.JSONDecodeError, IOError):
        return None


def reload_cache() -> int:
    """Clear and re-load all platform configs into cache. Returns count loaded."""
    _config_cache.clear()
    count = 0
    if not os.path.isdir(_CONFIG_DIR):
        return 0
    for fname in os.listdir(_CONFIG_DIR):
        if fname.endswith(".json"):
            platform = fname[:-5]
            if _load_config(platform) is not None:
                count += 1
    return count


# ──────────────────────────────────────────────
# Constraint Helpers
# ──────────────────────────────────────────────


def get_max_length(platform: str, format_name: str | None = None) -> int | None:
    """
    Return the maximum character length for a given platform and optional format.

    Resolves the correct constraint key automatically:
      - x / bluesky → post_max_length
      - reddit → title_max_length (body uses body_max_length)
      - instagram / tiktok → caption_max_length
      - pinterest → description_max_length
      - quora → body_max_length
      - medium → recommended_min_words
      - youtube → description_max_length
    """
    cfg = _load_config(platform)
    if cfg is None:
        return None

    constraints = cfg.get("constraints", {})

    # Format-specific overrides
    format_keys = {
        "reddit_post": "body_max_length",
        "x_post": "post_max_length",
        "bluesky_text": "post_max_length",
        "medium_article": "recommended_min_words",
        "quora_answer": "body_max_length",
        "pinterest_pin": "description_max_length",
        "instagram_reel": "caption_max_length",
        "instagram_carousel": "caption_max_length",
        "instagram_post": "caption_max_length",
        "tiktok_reel": "caption_max_length",
        "youtube_video": "description_max_length",
        "youtube_short": "description_max_length",
    }

    key = format_keys.get(format_name or "") if format_name else None
    if key and key in constraints:
        return constraints[key]

    # Generic fallback order
    for candidate in ("post_max_length", "caption_max_length", "description_max_length", "body_max_length", "title_max_length", "recommended_min_words"):
        if candidate in constraints:
            return constraints[candidate]

    return None


def get_title_max_length(platform: str) -> int | None:
    """Return max title length for platforms that support titles."""
    cfg = _load_config(platform)
    if cfg is None:
        return None
    return cfg.get("constraints", {}).get("title_max_length")


def get_max_hashtags(platform: str) -> int | None:
    """Return max allowed hashtags for a platform."""
    cfg = _load_config(platform)
    if cfg is None:
        return None
    return cfg.get("constraints", {}).get("hashtag_max_count")


def supports_media(platform: str, media_type: str | None = None) -> bool:
    """Check if a platform supports media, and optionally a specific media type."""
    cfg = _load_config(platform)
    if cfg is None:
        return False

    publishing = cfg.get("publishing", {})
    if not publishing.get("supports_media", False):
        return False

    if media_type:
        allowed = publishing.get("media_types", [])
        return media_type in allowed

    return True


def allows_links(platform: str) -> bool:
    """Check if a platform allows clickable links in posts."""
    cfg = _load_config(platform)
    if cfg is None:
        return False
    return cfg.get("publishing", {}).get("allows_links", False)


def requires_title(platform: str, format_name: str | None = None) -> bool:
    """Check if a platform format requires a title."""
    cfg = _load_config(platform)
    if cfg is None:
        return False
    return cfg.get("publishing", {}).get("requires_title", False)


def get_allowed_formats(platform: str) -> list[str]:
    """Return list of format types supported by a platform."""
    cfg = _load_config(platform)
    if cfg is None:
        return []
    return cfg.get("formats", [])


# ──────────────────────────────────────────────
# Validation Functions
# ──────────────────────────────────────────────


def validate_length(text: str, platform: str, format_name: str | None = None, max_length: int | None = None) -> tuple[bool, int, int]:
    """
    Validate that text fits within platform length constraints.

    Args:
        text: The text content to validate.
        platform: Target platform name (lowercase).
        format_name: Optional format name for precise limit lookup.
        max_length: Optional explicit max length (bypasses config lookup).

    Returns:
        (is_valid: bool, length: int, limit: int)
    """
    length = len(text)

    if max_length is None:
        limit = get_max_length(platform, format_name)
        if limit is None:
            # No constraint found — assume valid
            return True, length, 0
    else:
        limit = max_length

    return length <= limit, length, limit


def validate_hashtags(text: str, platform: str) -> tuple[bool, int, int | None]:
    """
    Validate hashtag count in text against platform limits.

    Returns:
        (is_valid: bool, count: int, max_count: int | None)
    """
    max_count = get_max_hashtags(platform)
    if max_count is None:
        return True, 0, None

    # Count unique hashtags (case-insensitive dedup)
    hashtags = set(re.findall(r"#(\w+)", text))
    count = len(hashtags)

    return count <= max_count, count, max_count


def validate_links(text: str, platform: str) -> tuple[bool, int, str]:
    """
    Validate links in text against platform rules.

    Returns:
        (is_valid: bool, link_count: int, message: str)
    """
    # Count URLs
    urls = re.findall(r"https?://[^\s\)\]\}'\"]+", text)
    link_count = len(urls)

    if not allows_links(platform):
        return link_count == 0, link_count, f"Platform '{platform}' does not allow links"

    return True, link_count, ""


def validate_title(title: str, platform: str) -> tuple[bool, int, int | None]:
    """
    Validate a title against platform title length constraints.

    Returns:
        (is_valid: bool, length: int, limit: int | None)
    """
    if not requires_title(platform):
        return True, len(title), None

    limit = get_title_max_length(platform)
    if limit is None:
        return True, len(title), None

    return len(title) <= limit, len(title), limit


def check_constraints(text: str, platform: str, format_name: str | None = None, title: str | None = None, include_hashtags: bool = True) -> list[dict]:
    """
    Run all applicable constraint checks for a platform against the given text.

    Args:
        text: The primary content text.
        platform: Target platform (lowercase).
        format_name: Optional specific format name.
        title: Optional title text (checked if platform requires titles).
        include_hashtags: Whether to run hashtag validation.

    Returns:
        List of check result dicts: each has 'check', 'valid', 'detail'
    """
    results: list[dict] = []

    # 1. Length
    is_valid, length, limit = validate_length(text, platform, format_name)
    limit_str = str(limit) if limit else "N/A"
    results.append({
        "check": "length",
        "valid": is_valid,
        "detail": f"{length}/{limit_str} characters" if limit else f"{length} characters (unconstrained)",
    })

    # 2. Links
    link_valid, link_count, link_msg = validate_links(text, platform)
    results.append({
        "check": "links",
        "valid": link_valid,
        "detail": link_msg or f"{link_count} link(s) — allowed",
    })

    # 3. Title (if applicable)
    if title is not None:
        title_valid, title_len, title_limit = validate_title(title, platform)
        title_limit_str = str(title_limit) if title_limit else "N/A"
        results.append({
            "check": "title",
            "valid": title_valid,
            "detail": f"Title {title_len}/{title_limit_str}" if title_limit else f"Title {title_len} chars (unconstrained)",
        })

    # 4. Hashtags
    if include_hashtags:
        h_valid, h_count, h_max = validate_hashtags(text, platform)
        h_detail = f"{h_count}/{h_max} hashtags" if h_max is not None else "0 hashtags"
        results.append({
            "check": "hashtags",
            "valid": h_valid,
            "detail": h_detail,
        })

    # 5. Platform existence
    config = _load_config(platform)
    if config is None:
        results.append({
            "check": "platform_exists",
            "valid": False,
            "detail": f"Unknown platform '{platform}' — no config found",
        })

    return results


def format_supports_media_type(platform: str, format_name: str, media_type: str) -> bool:
    """
    Check whether a specific format on a platform supports a specific media type.

    Args:
        platform: Target platform (lowercase).
        format_name: Format name (e.g. 'instagram_reel', 'x_post').
        media_type: Media type string (e.g. 'image', 'video', 'link', 'poll').

    Returns:
        True if supported.
    """
    cfg = _load_config(platform)
    if cfg is None:
        return False

    allowed = cfg.get("publishing", {}).get("media_types", [])
    return media_type in allowed


# ──────────────────────────────────────────────
# Formatting Helpers
# ──────────────────────────────────────────────


def get_formatting_guidelines(platform: str) -> str:
    """Return the formatting guidelines string for a platform."""
    cfg = _load_config(platform)
    if cfg is None:
        return ""
    return cfg.get("content_guidelines", {}).get("formatting", "")


def get_tone_guidance(platform: str) -> tuple[str, str]:
    """
    Return (tone, voice) guidance strings for a platform.

    Args:
        platform: Target platform (lowercase).

    Returns:
        (tone: str, voice: str)
    """
    cfg = _load_config(platform)
    if cfg is None:
        return "", ""
    guidelines = cfg.get("content_guidelines", {})
    return guidelines.get("tone", ""), guidelines.get("voice", "")


def get_key_principles(platform: str) -> list[str]:
    """Return the key content principles for a platform."""
    cfg = _load_config(platform)
    if cfg is None:
        return []
    return cfg.get("content_guidelines", {}).get("key_principles", [])


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────


def main():
    """CLI entry point — validate a text string against a platform."""
    import argparse

    parser = argparse.ArgumentParser(description="Platform Rules — validate content constraints")
    parser.add_argument("text", help="Text content to validate")
    parser.add_argument("--platform", required=True, help="Target platform")
    parser.add_argument("--format", dest="format_name", help="Format name (optional)")
    parser.add_argument("--title", help="Title text (optional)")
    args = parser.parse_args()

    results = check_constraints(args.text, args.platform, args.format_name, args.title)
    print(f"Constraint checks for platform '{args.platform}':")
    print()

    all_valid = True
    for r in results:
        status = "✓" if r["valid"] else "✗"
        print(f"  {status} {r['check']}: {r['detail']}")
        if not r["valid"]:
            all_valid = False

    print()
    print(f"Result: {'ALL PASS' if all_valid else 'SOME CHECKS FAILED'}")
    return 0 if all_valid else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
