#!/usr/bin/env python3
"""Design toolkit — unified interface for brand identity, UI tokens, and design pipeline.

Integrates with brand_style.json, design_pipeline.py, and design tokens
to provide a single entry point for design operations.

Usage:
    python design_toolkit.py                                 # Show available tools
    python design_toolkit.py --brand                         # Export brand context
    python design_toolkit.py --tokens                        # Export CSS tokens
    python design_toolkit.py --pipeline --brief cover        # Generate a cover brief
    python design_toolkit.py --info                          # Design system summary
    python design_toolkit.py --help
"""

from __future__ import annotations

import argparse
import json
import logging
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("design-toolkit")

BASE_DIR = Path(__file__).resolve().parents[2]
BRAND_STYLE_PATH = BASE_DIR / "Design" / "brand_style.json"
SCRIPTS_DIR = BASE_DIR / "Brand" / "scripts"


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


def run_script(script_name: str, args: list[str] | None = None) -> str | None:
    """Run a companion script and return its stdout."""
    script_path = SCRIPTS_DIR / script_name
    if not script_path.exists():
        logger.error("Script not found: %s", script_path)
        return None
    try:
        cmd = [sys.executable, str(script_path)] + (args or [])
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            logger.error("Script %s failed: %s", script_name, result.stderr)
            return None
        return result.stdout
    except subprocess.TimeoutExpired:
        logger.error("Script %s timed out", script_name)
        return None


def show_design_system_summary() -> str:
    """Show summary of the design system."""
    data = load_brand_style()
    if not data:
        return "Cannot load brand_style.json"

    vi = data.get("visual_identity", {})
    cp = vi.get("color_palette", {})

    lines = ["# Design System Summary — Blueprint Studios", ""]

    # Colors
    lines.append("## Color Palette")
    for category, shades in cp.items():
        if isinstance(shades, dict):
            for name, val in shades.items():
                if name == "description":
                    continue
                if isinstance(val, dict):
                    hex_val = val.get("hex", val.get("value", ""))
                    label = val.get("label", name.replace("_", " ").title())
                elif isinstance(val, str) and val.startswith("#"):
                    hex_val = val
                    label = name.replace("_", " ").title()
                else:
                    continue
                lines.append(f"  {label:30s}  {hex_val}")
    lines.append("")

    # Typography
    typography = vi.get("typography", {})
    lines.append("## Typography")
    for family, details in typography.items():
        if isinstance(details, dict):
            font = details.get("font_family", details.get("font", details.get("family", "—")))
            weights = details.get("font_weight", details.get("weights", details.get("weight", "—")))
            lines.append(f"  {family.title():15s}  {font}  (weight: {weights})")
    lines.append("")

    # Platform adaptations
    pa = data.get("platform_adaptations", {})
    lines.append("## Platform Adaptations")
    for platform, adaptation in pa.items():
        if isinstance(adaptation, dict):
            tone = adaptation.get("tone", adaptation.get("voice_tone", "—"))
            lines.append(f"  {platform:15s}  Tone: {tone}")
    lines.append("")

    # Available tools
    lines.append("## Available Tools")
    lines.append("  --brand       Export brand context (brand_context_injector.py)")
    lines.append("  --tokens      Export CSS tokens (design_tokens_exporter.py)")
    lines.append("  --pipeline    Run design pipeline (design_pipeline.py)")
    lines.append("  --banners     Generate banner specs (banner_generator.py)")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Design toolkit — unified design operations interface."
    )
    parser.add_argument("--brand", action="store_true", help="Export brand context")
    parser.add_argument(
        "--brand-format", choices=["colors", "typography", "voice", "all"],
        default="all",
    )
    parser.add_argument("--tokens", action="store_true", help="Export CSS design tokens")
    parser.add_argument(
        "--token-format", choices=["css", "json"], default="css",
    )
    parser.add_argument("--pipeline", action="store_true", help="Run design pipeline")
    parser.add_argument("--brief", choices=["cover", "social", "asset"], help="Brief type for pipeline")
    parser.add_argument("--banners", action="store_true", help="List banner platform specs")
    parser.add_argument("--info", action="store_true", help="Show design system summary")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    if args.brand:
        script_args = ["--format", args.brand_format]
        if args.json:
            script_args.append("--json")
        output = run_script("brand_context_injector.py", script_args)
        print(output if output else "Brand context injection failed")
        return

    if args.tokens:
        script_args = ["--format", args.token_format]
        output = run_script("design_tokens_exporter.py", script_args)
        print(output if output else "Token export failed")
        return

    if args.pipeline:
        pipeline_path = BASE_DIR / "Design" / "design_pipeline.py"
        if not pipeline_path.exists():
            print("Design pipeline not found at Design/design_pipeline.py")
            sys.exit(1)
        if args.brief:
            pipeline_args = ["--brief-type", args.brief, "--generate"]
            if args.json:
                pipeline_args.append("--json")
            result = subprocess.run(
                [sys.executable, str(pipeline_path)] + pipeline_args,
                capture_output=True, text=True, timeout=30,
            )
            print(result.stdout if result.returncode == 0 else result.stderr)
        else:
            result = subprocess.run(
                [sys.executable, str(pipeline_path), "--help"],
                capture_output=True, text=True, timeout=15,
            )
            print(result.stdout)
        return

    if args.banners:
        output = run_script("banner_generator.py", ["--platform", "list"])
        print(output if output else "Banner listing failed")
        return

    if args.info:
        print(show_design_system_summary())
        return

    # Default: show all available options
    parser.print_help()


if __name__ == "__main__":
    main()
