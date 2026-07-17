"""Shared Brand Style Loader — single source of truth for brand identity.

Loads colors, typography, and brand metadata from the canonical
Design/brand_style.json.  Every engine that needs brand values
should import from here rather than hardcoding.

Usage:
    from brand import brand_colors, brand_style

    colors = brand_colors()
    print(colors["TEAL"])    → "#4A9E8E"

    style = brand_style()
    print(style["voice"]["personality"])
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

BRAND_STYLE_PATH = Path(__file__).resolve().parent / "brand_style.json"

_cache: dict[str, Any] | None = None


def _ensure_loaded() -> dict:
    global _cache
    if _cache is None:
        raw = BRAND_STYLE_PATH.read_text(encoding="utf-8")
        _cache = json.loads(raw)
    return _cache


def brand_style() -> dict:
    """Return the full brand_style.json contents."""
    return _ensure_loaded()


def brand_colors() -> dict[str, str]:
    """Return a flat dict of named color hex strings.

    Keys match the existing hardcoded constants used across engines:
    TEAL, SAGE, AMBER, CORAL, OFF_WHITE, GRAY, CHARCOAL
    """
    palette = _ensure_loaded()["visual_identity"]["color_palette"]
    return {
        "TEAL": palette["primary"]["calm_teal"],
        "SAGE": palette["primary"]["soft_sage"],
        "AMBER": palette["accent"]["warm_amber"],
        "CORAL": palette["accent"]["gentle_coral"],
        "OFF_WHITE": palette["neutral"]["off_white"],
        "GRAY": palette["neutral"]["warm_gray"],
        "CHARCOAL": palette["neutral"]["deep_charcoal"],
    }


def brand_colors_rgb() -> dict[str, tuple[int, int, int]]:
    """Return a flat dict of named brand colors as (R, G, B) tuples."""
    hex_colors = brand_colors()
    out: dict[str, tuple[int, int, int]] = {}
    for name, hex_val in hex_colors.items():
        h = hex_val.lstrip("#")
        out[name] = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    return out
