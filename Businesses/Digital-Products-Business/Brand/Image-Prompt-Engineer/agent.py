"""Image Prompt Engineer Agent for Pollinations.ai

Generates structured, brand-aligned image prompts for AI image generation.
Loads brand identity from the Calm Mind Blueprint brand_style.json and applies
brand-appropriate defaults (photography, natural lighting, calm mood, teal/sage palette).

Usage:
    python agent.py --prompt "woman meditating in a sunlit room"
    python agent.py --prompt "zen garden" --platform instagram --style illustration --mood serene
    python agent.py --prompt "anxiety relief infographic" --platform pinterest --json

CLI:
    --generate          Default action; produces a structured prompt
    --prompt  TEXT      What to generate (required)
    --platform STR      Target: tiktok, instagram, pinterest, youtube, facebook
    --style    STR      Visual style: photo, illustration, 3d
    --mood     STR      Mood: calm, warm, energetic, serene
    --json              Output as JSON instead of formatted block
    --help              Show this help
"""

from __future__ import annotations

import json
import logging
import os
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv

# ── Logging Setup ──────────────────────────────────────────────────────────────

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("image-prompt-engineer")

# ── Paths ──────────────────────────────────────────────────────────────────────

_SCRIPT_DIR = Path(__file__).resolve().parent
_DPB_ROOT = _SCRIPT_DIR.parent.parent  # Businesses/Digital-Products-Business
_DEFAULT_BRAND_STYLE_PATH = _DPB_ROOT / "Design" / "brand_style.json"

load_dotenv(_DPB_ROOT / ".env")

# ── Brand Defaults ─────────────────────────────────────────────────────────────

DEFAULT_STYLE = "photo"
DEFAULT_MOOD = "calm"
DEFAULT_LIGHTING = "natural soft lighting"

# ── Platform Dimensions (from brand_style.json aspect_ratios) ──────────────────

PLATFORM_DIMENSIONS: dict[str, dict[str, int]] = {
    "tiktok": {"width": 1080, "height": 1920, "label": "9:16 Vertical"},
    "instagram": {"width": 1080, "height": 1080, "label": "1:1 Square"},
    "pinterest": {"width": 1000, "height": 1500, "label": "2:3 Vertical Pin"},
    "youtube": {"width": 1280, "height": 720, "label": "16:9 Thumbnail"},
    "facebook": {"width": 1200, "height": 630, "label": "1.91:1 Post"},
}

# ── Mood-to-Lighting/Atmosphere Mapping ────────────────────────────────────────

MOOD_SPECS: dict[str, dict[str, str]] = {
    "calm": {
        "lighting": "natural soft lighting",
        "atmosphere": "peaceful, serene, tranquil, gentle",
    },
    "warm": {
        "lighting": "warm golden hour lighting",
        "atmosphere": "cozy, inviting, comforting, nurturing",
    },
    "energetic": {
        "lighting": "bright crisp lighting",
        "atmosphere": "dynamic, vibrant, uplifting, motivating",
    },
    "serene": {
        "lighting": "diffused soft lighting",
        "atmosphere": "serene, meditative, zen-like, harmonious",
    },
}

# ── Style Suffixes ─────────────────────────────────────────────────────────────

STYLE_SUFFIXES: dict[str, str] = {
    "photo": "photorealistic, high detail, natural textures, shallow depth of field",
    "illustration": "soft watercolor style, minimalist line art, gentle edges, not cartoonish",
    "3d": "soft 3D render, gentle isometric, warm materials, ambient occlusion",
}

# ── Brand Negative Prompt (from brand_style.json media_prompt_guidelines) ──────

BRAND_NEGATIVE_PROMPT = (
    "aggressive, dark, scary, clinical white, stock photography look, "
    "cartoonish, busy composition, cluttered, harsh shadows, oversaturated, "
    "low resolution, blurry, distorted faces, unnatural colors"
)

# ── Data Structures ────────────────────────────────────────────────────────────


@dataclass
class ColorPalette:
    """Brand color palette extracted from brand_style.json."""

    primary: list[str] = field(default_factory=lambda: ["#4A9E8E", "#8CBEB2"])
    accent: list[str] = field(default_factory=lambda: ["#E8A87C"])
    background: list[str] = field(default_factory=lambda: ["#F7F5F0", "#2D2A26"])

    def to_dict(self) -> dict[str, list[str]]:
        return asdict(self)


@dataclass
class TechnicalSpecs:
    """Technical parameters for the generated image."""

    model: str = "flux"
    width: int = 1024
    height: int = 1024
    quality: str = "high"
    platform_label: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class StructuredPrompt:
    """Full structured prompt breakdown for AI image generation."""

    subject: str
    environment: str
    lighting: str
    style: str
    technical_specs: TechnicalSpecs
    color_palette: ColorPalette
    negative_prompt: str = BRAND_NEGATIVE_PROMPT
    full_prompt: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "subject": self.subject,
            "environment": self.environment,
            "lighting": self.lighting,
            "style": self.style,
            "technical_specs": self.technical_specs.to_dict(),
            "color_palette": self.color_palette.to_dict(),
            "negative_prompt": self.negative_prompt,
            "full_prompt": self.full_prompt,
        }


# ── Brand Style Loader ─────────────────────────────────────────────────────────


def load_brand_style(path: Optional[Path] = None) -> dict[str, Any]:
    """Load brand identity from brand_style.json.

    Args:
        path: Path to brand_style.json. Defaults to
              ``DPB_ROOT / Design / brand_style.json``.

    Returns:
        Parsed brand style dictionary, or empty dict on failure.
    """
    target = path or _DEFAULT_BRAND_STYLE_PATH

    if not target.exists():
        logger.warning("Brand style file not found at %s — using fallback defaults", target)
        return {}

    try:
        with open(target, encoding="utf-8") as fh:
            data: dict[str, Any] = json.load(fh)
        logger.info("Loaded brand style from %s", target)
        return data
    except (json.JSONDecodeError, OSError) as exc:
        logger.error("Failed to load brand style file: %s", exc)
        return {}


def extract_color_palette(brand_data: dict[str, Any]) -> ColorPalette:
    """Extract the brand color palette from loaded brand data.

    Args:
        brand_data: The parsed brand_style.json dict.

    Returns:
        ColorPalette with primary, accent, and background hex values.
    """
    if not brand_data:
        return ColorPalette()

    visual = brand_data.get("visual_identity", {})
    palette = visual.get("color_palette", {})

    primary_raw = palette.get("primary", {})
    accent_raw = palette.get("accent", {})
    neutral_raw = palette.get("neutral", {})

    primary = [v for v in primary_raw.values() if isinstance(v, str) and v.startswith("#")]
    accent = [v for v in accent_raw.values() if isinstance(v, str) and v.startswith("#")]
    background = [v for v in neutral_raw.values() if isinstance(v, str) and v.startswith("#")]

    return ColorPalette(
        primary=primary or ["#4A9E8E", "#8CBEB2"],
        accent=accent or ["#E8A87C"],
        background=background or ["#F7F5F0", "#2D2A26"],
    )


def get_avoid_list(brand_data: dict[str, Any]) -> list[str]:
    """Extract the 'avoid' list from brand imagery style guidelines.

    Args:
        brand_data: The parsed brand_style.json dict.

    Returns:
        List of things to avoid in prompts.
    """
    if not brand_data:
        return []

    patterns = brand_data.get("media_prompt_guidelines", {})
    return patterns.get("image_prompt_patterns", {}).get("avoid_in_prompts", [])


# ── Prompt Construction ────────────────────────────────────────────────────────


def resolve_lighting(mood: str, lighting_override: str = "") -> str:
    """Resolve the lighting description from mood or an explicit override.

    Args:
        mood: Mood key (calm, warm, energetic, serene).
        lighting_override: Optional explicit lighting string.

    Returns:
        Lighting description string.
    """
    if lighting_override:
        return lighting_override
    spec = MOOD_SPECS.get(mood, MOOD_SPECS[DEFAULT_MOOD])
    return spec["lighting"]


def resolve_atmosphere(mood: str) -> str:
    """Resolve the atmosphere keywords from the mood.

    Args:
        mood: Mood key.

    Returns:
        Atmosphere keyword string.
    """
    spec = MOOD_SPECS.get(mood, MOOD_SPECS[DEFAULT_MOOD])
    return spec["atmosphere"]


def resolve_style_suffix(style: str) -> str:
    """Resolve the style suffix for the given style key.

    Args:
        style: Style key (photo, illustration, 3d).

    Returns:
        Style suffix string, or empty string if unknown.
    """
    return STYLE_SUFFIXES.get(style, "")


def resolve_dimensions(platform: str) -> dict[str, int]:
    """Resolve image dimensions for a given platform.

    Args:
        platform: Platform key (tiktok, instagram, pinterest, youtube, facebook).

    Returns:
        Dict with width, height, and label keys, or 1024x1024 defaults.
    """
    return PLATFORM_DIMENSIONS.get(platform, {"width": 1024, "height": 1024, "label": "1:1 Square"})


def build_structured_prompt(
    user_description: str,
    platform: str = "",
    style: str = DEFAULT_STYLE,
    mood: str = DEFAULT_MOOD,
    brand_data: Optional[dict[str, Any]] = None,
) -> StructuredPrompt:
    """Build a full StructuredPrompt from user input and brand context.

    Decomposes the user's free-form description into structured fields
    (subject, environment, lighting, style, specs, palette, negative) and
    assembles the final ``full_prompt`` string suitable for Pollinations.ai.

    Args:
        user_description: Free-form text describing the desired image.
        platform: Target platform key (tiktok, instagram, pinterest, youtube, facebook).
        style: Visual style key (photo, illustration, 3d).
        mood: Mood key (calm, warm, energetic, serene).
        brand_data: Parsed brand_style.json dict (loaded if not provided).

    Returns:
        Fully populated StructuredPrompt dataclass.
    """
    brand = brand_data or load_brand_style()
    palette = extract_color_palette(brand)
    avoid_items = get_avoid_list(brand)
    dims = resolve_dimensions(platform)
    lighting = resolve_lighting(mood)
    atmosphere = resolve_atmosphere(mood)
    style_sfx = resolve_style_suffix(style)

    # ── Decompose the user description ──────────────────────────────────────
    # A simple heuristic: treat the first ~10 words as the subject core,
    # the remainder as environment context. Users can override with explicit
    # formatting in their description.
    words = user_description.strip().split()
    if len(words) <= 6:
        subject = user_description.strip()
        environment = ""
    else:
        split_at = max(4, len(words) // 2)
        subject = " ".join(words[:split_at])
        environment = " ".join(words[split_at:])

    # ── Build the full prompt ───────────────────────────────────────────────
    parts: list[str] = [subject]

    if environment:
        parts.append(f"in {environment}")

    # Inject palette description
    palette_desc = _palette_to_text(palette)
    if palette_desc:
        parts.append(palette_desc)

    parts.append(atmosphere)
    parts.append(lighting)

    if style_sfx:
        parts.append(style_sfx)

    # Append brand-specific guidance from media_prompt_guidelines
    pattern_style = _get_pattern_style_keywords(brand)
    parts.extend(pattern_style)

    full_prompt = ", ".join(parts)

    # ── Build negative prompt ───────────────────────────────────────────────
    negative_parts = [BRAND_NEGATIVE_PROMPT]
    for item in avoid_items:
        if item not in negative_parts[0]:
            negative_parts.append(item)
    negative_prompt = ", ".join(negative_parts)

    return StructuredPrompt(
        subject=subject,
        environment=environment,
        lighting=lighting,
        style=style,
        technical_specs=TechnicalSpecs(
            width=dims["width"],
            height=dims["height"],
            platform_label=dims["label"],
        ),
        color_palette=palette,
        negative_prompt=negative_prompt,
        full_prompt=full_prompt,
    )


def _palette_to_text(palette: ColorPalette) -> str:
    """Convert a ColorPalette to a natural-language description for prompt injection.

    Args:
        palette: The brand ColorPalette.

    Returns:
        Short natural-language phrase, e.g. "soft teal and sage tones".
    """
    color_names = {
        "#4A9E8E": "soft teal",
        "#8CBEB2": "sage green",
        "#E8A87C": "warm amber",
        "#D98A7A": "gentle coral",
        "#F7F5F0": "warm off-white",
        "#8C8A86": "warm gray",
        "#2D2A26": "deep charcoal",
        "#5CB87A": "soft green",
        "#6B9FD2": "calm blue",
        "#C96B6B": "muted red",
    }

    seen: list[str] = []
    for hex_val in palette.primary:
        name = color_names.get(hex_val.upper(), hex_val)
        seen.append(str(name))

    # Add first accent if present
    if palette.accent:
        name = color_names.get(palette.accent[0].upper(), palette.accent[0])
        seen.append(str(name))

    if not seen:
        return ""

    if len(seen) == 1:
        return f"{seen[0]} color palette"
    return f"{' and '.join([', '.join(seen[:-1]), seen[-1]]) if len(seen) > 2 else ' and '.join(seen)} color palette"


def _get_pattern_style_keywords(brand_data: dict[str, Any]) -> list[str]:
    """Extract style keywords from media_prompt_guidelines.image_prompt_patterns.

    Args:
        brand_data: Parsed brand_style.json.

    Returns:
        List of keyword strings to append to the prompt.
    """
    if not brand_data:
        return []
    media = brand_data.get("media_prompt_guidelines", {})
    patterns = media.get("image_prompt_patterns", {})
    return patterns.get("style_keywords", [])


# ── Output Formatting ──────────────────────────────────────────────────────────


def format_output(structured: StructuredPrompt, as_json: bool = False) -> str:
    """Render the structured prompt for display.

    Args:
        structured: The populated StructuredPrompt.
        as_json: If True, output as JSON. Otherwise a formatted text block.

    Returns:
        Formatted output string.
    """
    if as_json:
        return json.dumps(structured.to_dict(), indent=2)

    dims = structured.technical_specs
    palette = structured.color_palette

    sep = "=" * 54
    lines = [
        sep,
        "  Image Prompt -- Generated by Prompt Engineer",
        sep,
        "",
        "  [FULL PROMPT]  (send this to Pollinations.ai):",
        f"    {structured.full_prompt}",
        "",
        "  -- Breakdown --",
        f"  Subject:       {structured.subject}",
        f"  Environment:   {structured.environment or '(inferred from subject)'}",
        f"  Lighting:      {structured.lighting}",
        f"  Style:         {structured.style}",
        "",
        "  -- Technical --",
        f"  Dimensions:    {dims.width} x {dims.height}  ({dims.platform_label})",
        f"  Model:         {dims.model}",
        f"  Quality:       {dims.quality}",
        "",
        "  -- Color Palette (brand) --",
        f"  Primary:       {', '.join(palette.primary)}",
        f"  Accent:        {', '.join(palette.accent)}",
        f"  Background:    {', '.join(palette.background)}",
        "",
        "  -- Negative Prompt --",
        f"  {structured.negative_prompt}",
    ]
    return "\n".join(lines)


# ── CLI ────────────────────────────────────────────────────────────────────────


def build_arg_parser() -> Any:
    """Build and return the argument parser.

    Returns:
        Configured argparse.ArgumentParser.
    """
    import argparse

    parser = argparse.ArgumentParser(
        prog="image-prompt-engineer",
        description="Generate structured, brand-aligned image prompts for Pollinations.ai.",
        epilog="Example: python agent.py --prompt 'woman meditating' --platform instagram --mood serene",
    )

    parser.add_argument(
        "--generate",
        action="store_true",
        default=True,
        help="Generate a structured prompt (default action)",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default="",
        required=False,
        help="Description of the image to generate",
    )
    parser.add_argument(
        "--platform",
        type=str,
        default="",
        choices=list(PLATFORM_DIMENSIONS.keys()),
        help="Target platform for dimension-aware output",
    )
    parser.add_argument(
        "--style",
        type=str,
        default=DEFAULT_STYLE,
        choices=list(STYLE_SUFFIXES.keys()),
        help=f"Visual style (default: {DEFAULT_STYLE})",
    )
    parser.add_argument(
        "--mood",
        type=str,
        default=DEFAULT_MOOD,
        choices=list(MOOD_SPECS.keys()),
        help=f"Image mood / atmosphere (default: {DEFAULT_MOOD})",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output the structured prompt as JSON",
    )
    parser.add_argument(
        "--list-platforms",
        action="store_true",
        help="List available platforms and their dimensions",
    )
    parser.add_argument(
        "--list-styles",
        action="store_true",
        help="List available visual styles",
    )
    parser.add_argument(
        "--list-moods",
        action="store_true",
        help="List available moods and their lighting defaults",
    )

    return parser


def list_platforms() -> None:
    """Print available platforms with dimensions."""
    print("\nAvailable Platforms:\n")
    for key, dims in PLATFORM_DIMENSIONS.items():
        print(f"  {key:<12} {dims['width']}x{dims['height']:<6} {dims['label']}")
    print()


def list_styles() -> None:
    """Print available visual styles with descriptions."""
    print("\nAvailable Styles:\n")
    for key, desc in STYLE_SUFFIXES.items():
        print(f"  {key:<14} {desc}")
    print()


def list_moods() -> None:
    """Print available moods with their lighting defaults."""
    print("\nAvailable Moods:\n")
    for key, spec in MOOD_SPECS.items():
        print(f"  {key:<12} lighting: {spec['lighting']}")
        print(f"  {'':12} atmosphere: {spec['atmosphere']}")
        print()
    print()


def main() -> None:
    """Entry point for the Image Prompt Engineer CLI agent.

    Parses arguments, loads brand context, builds a structured prompt, and
    writes the result to stdout.
    """
    parser = build_arg_parser()
    args = parser.parse_args()

    # ── Listing commands ────────────────────────────────────────────────
    if args.list_platforms:
        list_platforms()
        return

    if args.list_styles:
        list_styles()
        return

    if args.list_moods:
        list_moods()
        return

    # ── Validate required input ─────────────────────────────────────────
    if not args.prompt:
        logger.error("No --prompt provided. Describe the image you want to generate.")
        parser.print_help()
        sys.exit(1)

    # ── Load brand style ────────────────────────────────────────────────
    brand_data = load_brand_style()

    # ── Build the structured prompt ─────────────────────────────────────
    try:
        structured = build_structured_prompt(
            user_description=args.prompt,
            platform=args.platform,
            style=args.style,
            mood=args.mood,
            brand_data=brand_data,
        )
    except Exception as exc:
        logger.error("Failed to build prompt: %s", exc)
        sys.exit(1)

    # ── Output ──────────────────────────────────────────────────────────
    output = format_output(structured, as_json=args.json)
    print(output)


if __name__ == "__main__":
    main()
