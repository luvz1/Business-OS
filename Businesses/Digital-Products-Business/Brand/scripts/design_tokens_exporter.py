#!/usr/bin/env python3
"""Design tokens exporter — outputs brand tokens as CSS custom properties.

Usage:
    python design_tokens_exporter.py                       # Full CSS output
    python design_tokens_exporter.py --format json          # JSON tokens
    python design_tokens_exporter.py --format css           # CSS custom properties
    python design_tokens_exporter.py --prefix bp            # Custom prefix: --bp-*
    python design_tokens_exporter.py --include colors typography spacing motion
    python design_tokens_exporter.py --help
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
logger = logging.getLogger("tokens-exporter")

BASE_DIR = Path(__file__).resolve().parents[2]
BRAND_STYLE_PATH = BASE_DIR / "Design" / "brand_style.json"


def load_brand_style() -> dict[str, Any]:
    """Load brand_style.json."""
    if not BRAND_STYLE_PATH.exists():
        logger.error("brand_style.json not found at %s", BRAND_STYLE_PATH)
        return {}
    try:
        with open(BRAND_STYLE_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        logger.error("Failed to load brand_style.json: %s", e)
        return {}


def hex_to_rgb(hex_color: str) -> str:
    """Convert hex color to rgb() string."""
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return hex_color
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"{r} {g} {b}"


def generate_color_vars(data: dict[str, Any], prefix: str) -> list[str]:
    """Generate CSS custom properties for colors."""
    vars_list = []
    cp = data.get("visual_identity", {}).get("color_palette", {})

    for category, shades in cp.items():
        if isinstance(shades, dict):
            for name, val in shades.items():
                if name == "description":
                    continue
                if isinstance(val, dict):
                    hex_val = val.get("hex", val.get("value", ""))
                elif isinstance(val, str) and val.startswith("#"):
                    hex_val = val
                else:
                    continue
                if hex_val:
                    var_name = f"--{prefix}-color-{category}-{name}"
                    vars_list.append(f"  {var_name}: {hex_val};")
                    rgb_name = f"--{prefix}-color-{category}-{name}-rgb"
                    vars_list.append(f"  {rgb_name}: {hex_to_rgb(hex_val)};")
    return vars_list


def generate_typography_vars(data: dict[str, Any], prefix: str) -> list[str]:
    """Generate CSS custom properties for typography."""
    vars_list = []
    typography = data.get("visual_identity", {}).get("typography", {})

    for family_name, details in typography.items():
        if isinstance(details, dict):
            font_family = details.get("font_family", details.get("font", ""))
            weights = details.get("font_weight", details.get("weights", ""))
            if font_family:
                var_name = f"--{prefix}-font-{family_name}"
                vars_list.append(f"  {var_name}: '{font_family}', sans-serif;")
            if weights:
                lookup = {"heading": "600", "body": "400", "accent": "500"}
                for role, default_weight in lookup.items():
                    var_name = f"--{prefix}-font-weight-{role}"
                    if isinstance(weights, dict):
                        w = weights.get(role, default_weight)
                    else:
                        w = default_weight
                    vars_list.append(f"  {var_name}: {w};")
    return vars_list


def generate_spacing_vars(prefix: str) -> list[str]:
    """Generate spacing tokens based on 8px grid."""
    spacings = {2: 2, 4: 4, 8: 8, 12: 12, 16: 16, 24: 24, 32: 32, 48: 48, 64: 64, 96: 96}
    return [f"  --{prefix}-space-{name}: {val}px;" for name, val in spacings.items()]


def generate_motion_vars(prefix: str) -> list[str]:
    """Generate motion/animation tokens."""
    durations = {
        "instant": "100ms",
        "fast": "150ms",
        "normal": "200ms",
        "slow": "300ms",
        "reveal": "400ms",
        "scroll": "600ms",
        "page": "800ms",
    }
    easings = {
        "ease-out": "cubic-bezier(0.16, 1, 0.3, 1)",
        "ease-in": "cubic-bezier(0.4, 0, 0.68, 0.06)",
        "ease-in-out": "cubic-bezier(0.4, 0, 0.2, 1)",
    }
    vars_list = []
    for name, val in durations.items():
        vars_list.append(f"  --{prefix}-motion-duration-{name}: {val};")
    for name, val in easings.items():
        vars_list.append(f"  --{prefix}-motion-easing-{name}: {val};")
    return vars_list


def format_css(data: dict[str, Any], prefix: str, include: list[str]) -> str:
    """Generate full CSS output from tokens."""
    sections = []
    sections.append(f":root {{")
    if "colors" in include:
        sections.append("")
        sections.append(f"  /* ── Brand Colors ── */")
        sections.extend(generate_color_vars(data, prefix))
    if "typography" in include:
        sections.append("")
        sections.append(f"  /* ── Typography ── */")
        sections.extend(generate_typography_vars(data, prefix))
    if "spacing" in include:
        sections.append("")
        sections.append(f"  /* ── Spacing (8px grid) ── */")
        sections.extend(generate_spacing_vars(prefix))
    if "motion" in include:
        sections.append("")
        sections.append(f"  /* ── Motion ── */")
        sections.extend(generate_motion_vars(prefix))
    sections.append("")
    sections.append("}")
    return "\n".join(sections)


def format_json_tokens(data: dict[str, Any], prefix: str, include: list[str]) -> dict[str, Any]:
    """Generate JSON token object."""
    tokens: dict[str, Any] = {"prefix": prefix}
    if "colors" in include:
        tokens["colors"] = data.get("visual_identity", {}).get("color_palette", {})
    if "typography" in include:
        tokens["typography"] = data.get("visual_identity", {}).get("typography", {})
    if "spacing" in include:
        tokens["spacing"] = {"grid": "8px", "values": {2: 2, 4: 4, 8: 8, 12: 12, 16: 16, 24: 24, 32: 32, 48: 48, 64: 64, 96: 96}}
    if "motion" in include:
        tokens["motion"] = {
            "durations": {"instant": "100ms", "fast": "150ms", "normal": "200ms", "slow": "300ms", "reveal": "400ms"},
            "easings": {"ease-out": "cubic-bezier(0.16, 1, 0.3, 1)"},
        }
    return tokens


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export brand design tokens as CSS custom properties or JSON."
    )
    parser.add_argument(
        "--format", choices=["css", "json"], default="css",
        help="Output format (default: css)"
    )
    parser.add_argument(
        "--prefix", default="bp",
        help="CSS custom property prefix (default: bp)"
    )
    parser.add_argument(
        "--include", nargs="+",
        choices=["colors", "typography", "spacing", "motion"],
        default=["colors", "typography", "spacing", "motion"],
        help="Token categories to include (default: all)"
    )
    args = parser.parse_args()

    data = load_brand_style()
    if not data:
        sys.exit(1)

    if args.format == "css":
        print(format_css(data, args.prefix, args.include))
    elif args.format == "json":
        tokens = format_json_tokens(data, args.prefix, args.include)
        print(json.dumps(tokens, indent=2))


if __name__ == "__main__":
    main()
