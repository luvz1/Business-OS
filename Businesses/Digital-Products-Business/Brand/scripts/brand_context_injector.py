#!/usr/bin/env python3
"""Brand context injector — outputs brand identity as structured data for use in prompts.

Usage:
    python brand_context_injector.py                    # Full brand context
    python brand_context_injector.py --format colors     # Just color palette
    python brand_context_injector.py --format typography # Just typography
    python brand_context_injector.py --format voice      # Just voice/tone
    python brand_context_injector.py --json              # JSON output
    python brand_context_injector.py --help
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("brand-context")

BASE_DIR = Path(__file__).resolve().parents[2]  # up to Businesses/Digital-Products-Business
BRAND_STYLE_PATH = BASE_DIR / "Design" / "brand_style.json"


def load_brand_style() -> dict[str, Any]:
    """Load brand_style.json and return its contents."""
    if not BRAND_STYLE_PATH.exists():
        logger.error("brand_style.json not found at %s", BRAND_STYLE_PATH)
        return {}
    try:
        with open(BRAND_STYLE_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        logger.error("Failed to load brand_style.json: %s", e)
        return {}


def extract_colors(data: dict[str, Any]) -> dict[str, Any]:
    """Extract the color palette from brand data."""
    vi = data.get("visual_identity", {})
    cp = vi.get("color_palette", {})
    result: dict[str, Any] = {
        "primary": cp.get("primary", {}),
        "accent": cp.get("accent", {}),
        "neutral": cp.get("neutral", {}),
        "functional": cp.get("functional", {}),
    }
    return result


def extract_typography(data: dict[str, Any]) -> dict[str, Any]:
    """Extract typography tokens from brand data."""
    vi = data.get("visual_identity", {})
    return vi.get("typography", {})


def extract_voice(data: dict[str, Any]) -> dict[str, Any]:
    """Extract voice/tone guidance from brand data."""
    return {
        "personality": data.get("voice", {}).get("personality", []),
        "qualities": data.get("voice", {}).get("qualities", []),
        "core_values": data.get("voice", {}).get("core_values", []),
        "do": data.get("voice", {}).get("do", []),
        "dont": data.get("voice", {}).get("dont", []),
    }


def format_markdown(context: dict[str, Any], section: str | None) -> str:
    """Format brand context as markdown."""
    lines = ["# Brand Context — Blueprint Studios", ""]

    if section is None or section == "colors":
        colors = context.get("colors", {})
        lines.append("## Color Palette")
        for role, details in colors.items():
            if isinstance(details, dict):
                for name, val in details.items():
                    if name == "description":
                        continue
                    if isinstance(val, dict):
                        hex_val = val.get("hex", val.get("value", "—"))
                        label = val.get("label", name.replace("_", " ").title())
                    else:
                        hex_val = val
                        label = name.replace("_", " ").title()
                    lines.append(f"- **{label}** (`{hex_val}`)")
        lines.append("")

    if section is None or section == "typography":
        typography = context.get("typography", {})
        lines.append("## Typography")
        for family, details in typography.items():
            if isinstance(details, dict):
                font = details.get("font_family", details.get("font", "—"))
                weights = details.get("font_weight", details.get("weights", "—"))
                sizes = details.get("font_size", details.get("sizes", "—"))
                lines.append(f"- **{family.title()}**: {font} (weights: {weights}, sizes: {sizes})")
        lines.append("")

    if section is None or section == "voice":
        voice = context.get("voice", {})
        lines.append("## Voice & Tone")
        for key, val in voice.items():
            if isinstance(val, list):
                lines.append(f"- **{key.replace('_', ' ').title()}**: {', '.join(val)}")
            elif isinstance(val, str):
                lines.append(f"- **{key.replace('_', ' ').title()}**: {val}")
        lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inject brand context into prompts and workflows."
    )
    parser.add_argument(
        "--format",
        choices=["colors", "typography", "voice", "all"],
        default="all",
        help="Which brand dimension to output (default: all)",
    )
    parser.add_argument("--json", action="store_true", help="Output as JSON instead of markdown")
    args = parser.parse_args()

    brand_data = load_brand_style()
    if not brand_data:
        sys.exit(1)

    context: dict[str, Any] = {
        "colors": extract_colors(brand_data),
        "typography": extract_typography(brand_data),
        "voice": extract_voice(brand_data),
    }

    section = None if args.format == "all" else args.format

    if args.json:
        print(json.dumps(context if args.format == "all" else {args.format: context.get(args.format, {})}, indent=2))
    else:
        print(format_markdown(context, section))


if __name__ == "__main__":
    main()
