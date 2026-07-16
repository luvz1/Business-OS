"""UI Designer Agent --Component Design Specification Generator

Generates structured, brand-aligned UI component design specs from The Calm Mind
Blueprint brand_style.json. Each spec includes dimensions, colors, typography,
spacing, interactive states, layout rules, and brand guidelines references —
everything needed for implementation.

Usage:
    python agent.py --component button --variant primary --platform web
    python agent.py --component card --variant secondary --platform email --json
    python agent.py --component modal --platform web --json
    python agent.py --list-components
    python agent.py --help

CLI:
    --generate           Default action; produces a design spec
    --component  TYPE    Component type (button/card/modal/nav/form/hero/section)
    --platform   STR     Target: web, email, social
    --variant    STR     Component variant: primary, secondary, ghost
    --json               Output as JSON instead of formatted block
    --list-components    List available component types
    --help               Show this help
"""

from __future__ import annotations

import json
import logging
import os
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Optional

# -- Logging Setup --------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("ui-designer")

# -- Paths ----------------------------------------------------------------------

_SCRIPT_DIR = Path(__file__).resolve().parent
_DPB_ROOT = _SCRIPT_DIR.parent.parent  # Businesses/Digital-Products-Business
_DEFAULT_BRAND_STYLE_PATH = _DPB_ROOT / "Design" / "brand_style.json"

# -- Brand Hex → Name Mapping (for reference output) --------------------------─

HEX_TO_NAME: dict[str, str] = {
    "#4A9E8E": "Calm Teal",
    "#8CBEB2": "Soft Sage",
    "#E8A87C": "Warm Amber",
    "#D98A7A": "Gentle Coral",
    "#F7F5F0": "Off White",
    "#8C8A86": "Warm Gray",
    "#2D2A26": "Deep Charcoal",
    "#5CB87A": "Success Green",
    "#6B9FD2": "Info Blue",
    "#C96B6B": "Error Red",
}

# -- Spacing & Sizing Scale (atomic --every spec derives from this) ----------─

SPACING_SCALE: dict[str, int] = {
    "xxs": 2,
    "xs": 4,
    "sm": 8,
    "md": 12,
    "lg": 16,
    "xl": 24,
    "2xl": 32,
    "3xl": 48,
    "4xl": 64,
}

TYPOGRAPHY_SCALE: dict[str, dict[str, Any]] = {
    "xs": {"size": 12, "line_height": 1.4, "weight": 400},
    "sm": {"size": 14, "line_height": 1.4, "weight": 400},
    "base": {"size": 16, "line_height": 1.5, "weight": 400},
    "lg": {"size": 18, "line_height": 1.5, "weight": 600},
    "xl": {"size": 20, "line_height": 1.4, "weight": 600},
    "2xl": {"size": 24, "line_height": 1.3, "weight": 700},
    "3xl": {"size": 32, "line_height": 1.25, "weight": 700},
    "4xl": {"size": 40, "line_height": 1.2, "weight": 700},
}

# -- Border Radius Tokens ------------------------------------------------------─

RADIUS_SCALE: dict[str, int] = {
    "none": 0,
    "sm": 4,
    "md": 6,
    "lg": 8,
    "xl": 12,
    "full": 9999,
}

# -- Shadow Scale --------------------------------------------------------------─

SHADOW_SCALE: dict[str, str] = {
    "none": "none",
    "sm": "0 1px 2px rgba(45, 42, 38, 0.06)",
    "md": "0 2px 4px rgba(45, 42, 38, 0.08)",
    "lg": "0 4px 12px rgba(45, 42, 38, 0.1)",
    "xl": "0 8px 24px rgba(45, 42, 38, 0.12)",
}

# -- Component Type Registry ----------------------------------------------------

COMPONENT_TYPES: list[str] = ["button", "card", "modal", "nav", "form", "hero", "section"]
VALID_VARIANTS: list[str] = ["primary", "secondary", "ghost"]
VALID_PLATFORMS: list[str] = ["web", "email", "social"]

# -- Component State Descriptors ------------------------------------------------

STATE_NAMES: list[str] = ["default", "hover", "active", "focus", "disabled"]

# -- Brand Style Loader --------------------------------------------------------─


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
        logger.warning("Brand style file not found at %s --using fallback defaults", target)
        return {}

    try:
        with open(target, encoding="utf-8") as fh:
            data: dict[str, Any] = json.load(fh)
        logger.info("Loaded brand style from %s", target)
        return data
    except (json.JSONDecodeError, OSError) as exc:
        logger.error("Failed to load brand style file: %s", exc)
        return {}


def extract_brand_colors(brand_data: dict[str, Any]) -> dict[str, str]:
    """Extract flat hex-to-name color map from brand_style.json.

    Args:
        brand_data: Parsed brand_style.json.

    Returns:
        Dict mapping hex codes to human-readable names.
    """
    if not brand_data:
        return dict(HEX_TO_NAME)

    palette = brand_data.get("visual_identity", {}).get("color_palette", {})
    result: dict[str, str] = {}
    color_sections = ["primary", "accent", "neutral", "functional"]

    for section in color_sections:
        section_data = palette.get(section, {})
        for key, value in section_data.items():
            if isinstance(value, str) and value.startswith("#"):
                # Capitalise and clean key name for display
                label = key.replace("_", " ").title()
                result[value.upper()] = label

    # Fall back to static map for any missing codes
    for hex_val, name in HEX_TO_NAME.items():
        if hex_val.upper() not in result:
            result[hex_val.upper()] = name

    return result


def extract_brand_typography(brand_data: dict[str, Any]) -> dict[str, Any]:
    """Extract typography defaults from brand_style.json.

    Args:
        brand_data: Parsed brand_style.json.

    Returns:
        Typography config dict.
    """
    if not brand_data:
        return {
            "heading_family": "System serif or Playfair Display",
            "heading_weight": "700",
            "body_family": "System sans-serif or Inter",
            "body_weight": "400",
        }

    typography = brand_data.get("visual_identity", {}).get("typography", {})
    headings = typography.get("headings", {})
    body = typography.get("body", {})

    return {
        "heading_family": headings.get("family", "System serif or Playfair Display"),
        "heading_weight": headings.get("weight", "700"),
        "body_family": body.get("family", "System sans-serif or Inter"),
        "body_weight": body.get("weight", "400"),
    }


# -- Colour Derivation Helpers ------------------------------------------------─


def _derive_color(
    hex_map: dict[str, str],
    base_hex: str,
    overrides: Optional[dict[str, str]] = None,
) -> dict[str, dict[str, str]]:
    """Derive colour specs for all interactive states from a base hex.

    Applies a lighten/darken transformation per state to produce a
    consistent interaction model. Focus and disabled are derived
    algorithmically from the base colour.

    Args:
        hex_map: Flat hex-to-name mapping.
        base_hex: The default-state hex colour.
        overrides: Optional per-state hex overrides.

    Returns:
        Dict mapping each state name to a ``{hex, name}`` dict.
    """
    states: dict[str, str] = {}

    if overrides:
        for state in STATE_NAMES:
            states[state] = overrides.get(state, base_hex)
    else:
        states["default"] = base_hex
        states["hover"] = _shift_hex(base_hex, -12)
        states["active"] = _shift_hex(base_hex, -22)
        states["focus"] = base_hex
        states["disabled"] = _shift_hex(base_hex, 35, desaturate=True)

    result: dict[str, dict[str, str]] = {}
    for state, hex_val in states.items():
        upper = hex_val.upper()
        name = hex_map.get(upper, hex_val)
        result[state] = {"hex": hex_val, "name": name}

    return result


def _shift_hex(hex_color: str, amount: int, desaturate: bool = False) -> str:
    """Lighten (positive) or darken (negative) a hex colour by an amount.

    Optionally desaturates by averaging RGB channels toward gray when
    ``desaturate`` is True.

    Args:
        hex_color: Six-character hex string with leading ``#``.
        amount: Brightness shift (-255 to 255).
        desaturate: If True, mix each channel toward the midpoint.

    Returns:
        Shifted hex string.
    """
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return f"#{hex_color}"

    try:
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    except ValueError:
        return f"#{hex_color}"

    if desaturate:
        # Blend toward rgb(128,128,128)
        factor = min(abs(amount) / 100.0, 0.7)
        r = int(r + (128 - r) * factor)
        g = int(g + (128 - g) * factor)
        b = int(b + (128 - b) * factor)
    else:
        r = max(0, min(255, r + amount))
        g = max(0, min(255, g + amount))
        b = max(0, min(255, b + amount))

    return f"#{r:02x}{g:02x}{b:02x}"


def _outline_color_from(base_hex: str) -> str:
    """Derive a subtle outline/border colour from a base.

    Lightens significantly to create a border that is visible but
    not competing with the fill.

    Args:
        base_hex: Base hex to derive from.

    Returns:
        Lightened hex string.
    """
    return _shift_hex(base_hex, 30)


# -- Data Classes --------------------------------------------------------------─


@dataclass
class ColorSpec:
    """Colour specification for a component with per-state values."""

    primary: dict[str, dict[str, str]] = field(default_factory=dict)
    background: str = ""
    border: dict[str, str] = field(default_factory=dict)
    text: dict[str, dict[str, str]] = field(default_factory=dict)
    functional: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class TypographySpec:
    """Typography specification for a component."""

    family: str = ""
    weight: int = 400
    size_px: int = 16
    line_height: float = 1.5
    letter_spacing_px: float = 0.0
    text_transform: str = "none"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class DimensionSpec:
    """Dimension and spacing specification for a component."""

    width: str = "auto"
    height: str = "auto"
    min_width: str = ""
    min_height: str = ""
    padding: str = ""
    gap: str = ""
    border_radius: str = ""
    border_width: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v}


@dataclass
class StateSpec:
    """Visual rules for a single interactive state."""

    background: str = ""
    border_color: str = ""
    text_color: str = ""
    shadow: str = ""
    opacity: float = 1.0
    transform: str = ""
    transition: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class LayoutSpec:
    """Layout rules for the component."""

    display: str = ""
    flex_direction: str = ""
    align_items: str = ""
    justify_content: str = ""
    flex_wrap: str = ""
    position: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in asdict(self).items() if v}


@dataclass
class BrandReference:
    """Cross-reference to brand guidelines for the generated spec."""

    color_sources: list[str] = field(default_factory=list)
    typography_source: str = ""
    spacing_source: str = ""
    guidelines_file: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ComponentSpec:
    """Complete UI component design spec."""

    component_type: str = ""
    variant: str = ""
    platform: str = "web"
    description: str = ""
    dimensions: DimensionSpec = field(default_factory=DimensionSpec)
    colors: ColorSpec = field(default_factory=ColorSpec)
    typography: dict[str, TypographySpec] = field(default_factory=dict)
    states: dict[str, StateSpec] = field(default_factory=dict)
    layout: LayoutSpec = field(default_factory=LayoutSpec)
    brand_reference: BrandReference = field(default_factory=BrandReference)

    def to_dict(self) -> dict[str, Any]:
        return {
            "component_type": self.component_type,
            "variant": self.variant,
            "platform": self.platform,
            "description": self.description,
            "dimensions": self.dimensions.to_dict(),
            "colors": self.colors.to_dict(),
            "typography": {k: v.to_dict() for k, v in self.typography.items()},
            "states": {k: v.to_dict() for k, v in self.states.items()},
            "layout": self.layout.to_dict(),
            "brand_reference": self.brand_reference.to_dict(),
        }


# -- Spec Generators ------------------------------------------------------------


def _build_button_spec(
    colors: dict[str, str],
    typography: dict[str, Any],
    hex_map: dict[str, str],
    variant: str,
    platform: str,
) -> ComponentSpec:
    """Build a button component spec.

    Args:
        colors: Flat hex colour map from brand_style.json.
        typography: Extracted typography config.
        hex_map: Hex-to-name mapping.
        variant: primary, secondary, or ghost.
        platform: web, email, or social.

    Returns:
        Populated ComponentSpec.
    """
    calm_teal = "#4A9E8E"
    deep_charcoal = "#2D2A26"
    off_white = "#F7F5F0"

    # Resolve palette direction per variant
    if variant == "primary":
        bg_base = calm_teal
        text_base = "#FFFFFF"
        border_base = calm_teal
        description = "Primary call-to-action button. Use for main actions, purchase CTA, sign-up."
    elif variant == "secondary":
        bg_base = "transparent"
        text_base = calm_teal
        border_base = calm_teal
        description = "Secondary outline button. Use for alternative actions, learn-more links."
    else:  # ghost
        bg_base = "transparent"
        text_base = deep_charcoal
        border_base = "transparent"
        description = "Ghost/text button. Use for tertiary actions, dismiss, cancel."

    bg_colors = _derive_color(hex_map, bg_base)
    text_colors = _derive_color(hex_map if variant == "primary" else hex_map, text_base)
    border_colors = _derive_color(hex_map, border_base)

    # Size depends on platform
    if platform == "email":
        height = "auto"
        padding = f"{SPACING_SCALE['sm']}px {SPACING_SCALE['lg']}px"
        font_size = "sm"
        radius = RADIUS_SCALE["md"]
    elif platform == "social":
        height = "auto"
        padding = f"{SPACING_SCALE['md']}px {SPACING_SCALE['xl']}px"
        font_size = "base"
        radius = RADIUS_SCALE["lg"]
    else:
        height = "auto"
        padding = f"{SPACING_SCALE['md']}px {SPACING_SCALE['xl']}px"
        font_size = "base"
        radius = RADIUS_SCALE["md"]

    fs = TYPOGRAPHY_SCALE[font_size]
    body_family = typography.get("body_family", "System sans-serif or Inter")

    return ComponentSpec(
        component_type="button",
        variant=variant,
        platform=platform,
        description=description,
        dimensions=DimensionSpec(
            width="auto",
            height=height,
            min_width="120px" if platform == "web" else "",
            padding=padding,
            gap=f"{SPACING_SCALE['sm']}px",
            border_radius=f"{radius}px",
            border_width="2px" if variant == "secondary" else "1px",
        ),
        colors=ColorSpec(
            primary=bg_colors,
            background=bg_colors["default"]["hex"],
            border=border_colors,
            text=text_colors,
        ),
        typography={
            "label": TypographySpec(
                family=body_family,
                weight=600,
                size_px=fs["size"],
                line_height=fs["line_height"],
                letter_spacing_px=0.3,
            ),
        },
        states={
            "default": StateSpec(
                background=bg_colors["default"]["hex"],
                border_color=border_colors["default"]["hex"],
                text_color=text_colors["default"]["hex"],
                shadow="none",
            ),
            "hover": StateSpec(
                background=bg_colors["hover"]["hex"],
                border_color=border_colors["hover"]["hex"],
                text_color=text_colors["hover"]["hex"],
                shadow="0 1px 3px rgba(45, 42, 38, 0.12)",
                transition="all 0.2s ease",
            ),
            "active": StateSpec(
                background=bg_colors["active"]["hex"],
                border_color=border_colors["active"]["hex"],
                text_color=text_colors["active"]["hex"],
                shadow="inset 0 1px 2px rgba(0, 0, 0, 0.1)",
                transform="translateY(1px)",
            ),
            "focus": StateSpec(
                background=bg_colors.get("focus", bg_colors["default"])["hex"],
                border_color="#6B9FD2",
                text_color=text_colors.get("focus", text_colors["default"])["hex"],
                shadow="0 0 0 3px rgba(107, 159, 210, 0.35)",
            ),
            "disabled": StateSpec(
                background=bg_colors["disabled"]["hex"],
                border_color=border_colors["disabled"]["hex"],
                text_color=text_colors["disabled"]["hex"],
                opacity=0.5,
                shadow="none",
            ),
        },
        layout=LayoutSpec(
            display="inline-flex",
            flex_direction="row",
            align_items="center",
            justify_content="center",
        ),
        brand_reference=BrandReference(
            color_sources=["color_palette.primary.calm_teal", "color_palette.neutral.deep_charcoal"],
            typography_source="typography.body.family --System sans-serif or Inter, weight 600",
            spacing_source="internal spacing/atomic scale",
            guidelines_file="Design/brand_style.json",
        ),
    )


def _build_card_spec(
    colors: dict[str, str],
    typography: dict[str, Any],
    hex_map: dict[str, str],
    variant: str,
    platform: str,
) -> ComponentSpec:
    """Build a card component spec.

    Args:
        colors: Flat hex colour map from brand_style.json.
        typography: Extracted typography config.
        hex_map: Hex-to-name mapping.
        variant: primary, secondary, or ghost.
        platform: web, email, or social.

    Returns:
        Populated ComponentSpec.
    """
    off_white = "#F7F5F0"
    deep_charcoal = "#2D2A26"
    warm_gray = "#8C8A86"
    calm_teal = "#4A9E8E"

    if variant == "primary":
        bg = off_white
        border = "#E0DDD6"
        shadow_tier = "md"
        radius = RADIUS_SCALE["lg"]
        description = "Elevated content card. Use for featured items, pricing tiers, product cards."
    elif variant == "secondary":
        bg = "#FFFFFF"
        border = "#E0DDD6"
        shadow_tier = "sm"
        radius = RADIUS_SCALE["lg"]
        description = "Outlined content card. Use for secondary content, lists, grid items."
    else:  # ghost
        bg = "transparent"
        border = "transparent"
        shadow_tier = "none"
        radius = RADIUS_SCALE["md"]
        description = "Borderless content card. Use for subtle groupings, dashboard widgets."

    return ComponentSpec(
        component_type="card",
        variant=variant,
        platform=platform,
        description=description,
        dimensions=DimensionSpec(
            width="100%",
            height="auto",
            padding=f"{SPACING_SCALE['xl']}px",
            gap=f"{SPACING_SCALE['lg']}px",
            border_radius=f"{radius}px",
            border_width="1px",
        ),
        colors=ColorSpec(
            primary={"default": {"hex": calm_teal, "name": "Calm Teal"}},
            background=bg,
            border={"default": {"hex": border, "name": "Card Border"}},
            text={"body": {"hex": deep_charcoal, "name": "Deep Charcoal"}},
        ),
        typography={
            "title": TypographySpec(
                family=typography.get("heading_family", "System serif or Playfair Display"),
                weight=700,
                size_px=TYPOGRAPHY_SCALE["xl"]["size"],
                line_height=TYPOGRAPHY_SCALE["xl"]["line_height"],
                letter_spacing_px=-0.3,
            ),
            "body": TypographySpec(
                family=typography.get("body_family", "System sans-serif or Inter"),
                weight=400,
                size_px=TYPOGRAPHY_SCALE["base"]["size"],
                line_height=TYPOGRAPHY_SCALE["base"]["line_height"],
            ),
            "meta": TypographySpec(
                family=typography.get("body_family", "System sans-serif or Inter"),
                weight=400,
                size_px=TYPOGRAPHY_SCALE["sm"]["size"],
                line_height=TYPOGRAPHY_SCALE["sm"]["line_height"],
                text_transform="uppercase" if platform == "web" else "none",
            ),
        },
        states={
            "default": StateSpec(
                background=bg,
                border_color=border,
                shadow=SHADOW_SCALE[shadow_tier],
            ),
            "hover": StateSpec(
                background=_shift_hex(bg, -3),
                border_color=calm_teal if variant != "ghost" else calm_teal,
                shadow=SHADOW_SCALE["lg"],
                transition="all 0.25s ease",
            ),
            "focus": StateSpec(
                border_color=calm_teal,
                shadow="0 0 0 3px rgba(74, 158, 142, 0.2)",
            ),
            "disabled": StateSpec(opacity=0.45),
        },
        layout=LayoutSpec(
            display="flex",
            flex_direction="column",
        ),
        brand_reference=BrandReference(
            color_sources=["color_palette.neutral.off_white", "color_palette.neutral.deep_charcoal"],
            typography_source="typography.headings.family --System serif or Playfair Display",
            spacing_source="internal spacing/atomic scale --24px padding, 16px internal gap",
            guidelines_file="Design/brand_style.json",
        ),
    )


def _build_modal_spec(
    colors: dict[str, str],
    typography: dict[str, Any],
    hex_map: dict[str, str],
    variant: str,
    platform: str,
) -> ComponentSpec:
    """Build a modal/dialog component spec.

    Args:
        colors: Flat hex colour map from brand_style.json.
        typography: Extracted typography config.
        hex_map: Hex-to-name mapping.
        variant: primary, secondary, or ghost.
        platform: web, email, or social.

    Returns:
        Populated ComponentSpec.
    """
    off_white = "#F7F5F0"
    deep_charcoal = "#2D2A26"
    calm_teal = "#4A9E8E"
    warm_gray = "#8C8A86"
    error_red = "#C96B6B"

    overlay = "rgba(45, 42, 38, 0.55)"

    if variant == "primary":
        heading_desc = "Standard modal with header, body, and footer sections."
    elif variant == "secondary":
        heading_desc = "Compact alert/confirmation modal. Minimal chrome, centred layout."
    else:
        heading_desc = "Full-screen takeover modal for complex workflows."

    body_family = typography.get("body_family", "System sans-serif or Inter")
    heading_family = typography.get("heading_family", "System serif or Playfair Display")

    return ComponentSpec(
        component_type="modal",
        variant=variant,
        platform=platform,
        description=heading_desc,
        dimensions=DimensionSpec(
            width="min(480px, 90vw)" if variant != "ghost" else "100vw",
            height="auto" if variant != "ghost" else "100vh",
            min_width="320px",
            max_width="720px" if variant != "ghost" else "100vw",
            padding=f"{SPACING_SCALE['2xl']}px",
            gap=f"{SPACING_SCALE['xl']}px",
            border_radius=f"{RADIUS_SCALE['xl']}px" if variant != "ghost" else "0",
        ),
        colors=ColorSpec(
            background=off_white,
            border={"default": {"hex": "#E0DDD6", "name": "Border"}},
            text={"heading": {"hex": deep_charcoal, "name": "Deep Charcoal"}, "body": {"hex": warm_gray, "name": "Warm Gray"}},
            primary={"default": {"hex": calm_teal, "name": "Calm Teal"}},
            functional={"overlay": overlay, "error": error_red},
        ),
        typography={
            "heading": TypographySpec(
                family=heading_family,
                weight=700,
                size_px=TYPOGRAPHY_SCALE["2xl"]["size"],
                line_height=TYPOGRAPHY_SCALE["2xl"]["line_height"],
            ),
            "body": TypographySpec(
                family=body_family,
                weight=400,
                size_px=TYPOGRAPHY_SCALE["base"]["size"],
                line_height=TYPOGRAPHY_SCALE["base"]["line_height"],
            ),
            "footer": TypographySpec(
                family=body_family,
                weight=400,
                size_px=TYPOGRAPHY_SCALE["sm"]["size"],
                line_height=TYPOGRAPHY_SCALE["sm"]["line_height"],
            ),
        },
        layout=LayoutSpec(
            display="flex",
            flex_direction="column",
            position="fixed",
        ),
        brand_reference=BrandReference(
            color_sources=["color_palette.neutral.off_white", "color_palette.neutral.deep_charcoal"],
            typography_source="typography.headings.family (serif) + typography.body.family (sans)",
            spacing_source="internal spacing/atomic scale --32px padding",
            guidelines_file="Design/brand_style.json",
        ),
    )


def _build_nav_spec(
    colors: dict[str, str],
    typography: dict[str, Any],
    hex_map: dict[str, str],
    variant: str,
    platform: str,
) -> ComponentSpec:
    """Build a navigation component spec.

    Args:
        colors: Flat hex colour map from brand_style.json.
        typography: Extracted typography config.
        hex_map: Hex-to-name mapping.
        variant: primary, secondary, or ghost.
        platform: web, email, or social.

    Returns:
        Populated ComponentSpec.
    """
    deep_charcoal = "#2D2A26"
    off_white = "#F7F5F0"
    calm_teal = "#4A9E8E"
    warm_gray = "#8C8A86"

    if variant == "primary":
        bg = deep_charcoal
        text_default = off_white
        text_hover = calm_teal
        active_indicator = calm_teal
        description = "Primary top/side navigation bar. Dark background, brand accent for active items."
    elif variant == "secondary":
        bg = off_white
        text_default = deep_charcoal
        text_hover = calm_teal
        active_indicator = calm_teal
        description = "Secondary navigation. Light background with subtle border bottom."
    else:
        bg = "transparent"
        text_default = deep_charcoal
        text_hover = calm_teal
        active_indicator = calm_teal
        description = "Ghost/inline navigation. No background, minimal footprint."

    return ComponentSpec(
        component_type="nav",
        variant=variant,
        platform=platform,
        description=description,
        dimensions=DimensionSpec(
            width="100%",
            height="auto",
            padding=f"{SPACING_SCALE['md']}px {SPACING_SCALE['xl']}px",
            gap=f"{SPACING_SCALE['xl']}px",
        ),
        colors=ColorSpec(
            background=bg,
            text={
                "default": {"hex": text_default, "name": "Nav Text"},
                "hover": {"hex": text_hover, "name": "Nav Hover"},
            },
            primary={"default": {"hex": calm_teal, "name": "Calm Teal"}},
            border={"default": {"hex": "#E0DDD6", "name": "Border"}},
        ),
        typography={
            "nav_item": TypographySpec(
                family=typography.get("body_family", "System sans-serif or Inter"),
                weight=500,
                size_px=TYPOGRAPHY_SCALE["base"]["size"],
                line_height=TYPOGRAPHY_SCALE["base"]["line_height"],
                letter_spacing_px=0.5,
                text_transform="none",
            ),
            "nav_brand": TypographySpec(
                family=typography.get("heading_family", "System serif or Playfair Display"),
                weight=700,
                size_px=TYPOGRAPHY_SCALE["xl"]["size"],
                line_height=TYPOGRAPHY_SCALE["xl"]["line_height"],
            ),
        },
        states={
            "default": StateSpec(
                background="transparent",
                text_color=text_default,
                border_color="transparent",
            ),
            "hover": StateSpec(
                background=_shift_hex(bg, -8) if variant != "ghost" else "rgba(74, 158, 142, 0.08)",
                text_color=text_hover,
                transition="color 0.2s ease",
            ),
            "active": StateSpec(
                text_color=calm_teal,
                border_color=active_indicator,
                shadow="inset 0 -2px 0 0 " + active_indicator if variant == "secondary" else "none",
            ),
            "focus": StateSpec(
                shadow="0 0 0 2px rgba(74, 158, 142, 0.3)",
                border_color=calm_teal,
            ),
            "disabled": StateSpec(opacity=0.35),
        },
        layout=LayoutSpec(
            display="flex",
            flex_direction="row",
            align_items="center",
        ),
        brand_reference=BrandReference(
            color_sources=["color_palette.neutral.deep_charcoal", "color_palette.primary.calm_teal"],
            typography_source="typography.body.family (nav items) + typography.headings.family (brand)",
            spacing_source="internal spacing/atomic scale",
            guidelines_file="Design/brand_style.json",
        ),
    )


def _build_form_spec(
    colors: dict[str, str],
    typography: dict[str, Any],
    hex_map: dict[str, str],
    variant: str,
    platform: str,
) -> ComponentSpec:
    """Build a form / input component spec.

    Args:
        colors: Flat hex colour map from brand_style.json.
        typography: Extracted typography config.
        hex_map: Hex-to-name mapping.
        variant: primary, secondary, or ghost.
        platform: web, email, or social.

    Returns:
        Populated ComponentSpec.
    """
    off_white = "#F7F5F0"
    deep_charcoal = "#2D2A26"
    calm_teal = "#4A9E8E"
    error_red = "#C96B6B"
    warm_gray = "#8C8A86"
    success_green = "#5CB87A"
    info_blue = "#6B9FD2"

    if variant == "primary":
        bg = "#FFFFFF"
        border_default = "#E0DDD6"
        description = "Standard form input. Clean white background with subtle border."
    elif variant == "secondary":
        bg = off_white
        border_default = "#D6D3CC"
        description = "Secondary form input. Warm off-white background for integrated layouts."
    else:
        bg = "transparent"
        border_default = "transparent"
        description = "Ghost/underlined input. Minimal style for compact or inline forms."

    body_family = typography.get("body_family", "System sans-serif or Inter")

    return ComponentSpec(
        component_type="form",
        variant=variant,
        platform=platform,
        description=description,
        dimensions=DimensionSpec(
            width="100%",
            height="auto",
            padding=f"{SPACING_SCALE['md']}px {SPACING_SCALE['lg']}px",
            gap=f"{SPACING_SCALE['md']}px",
            border_radius=f"{RADIUS_SCALE['md']}px",
            border_width="1px" if variant != "ghost" else "0 0 1px 0",
        ),
        colors=ColorSpec(
            background=bg,
            border={"default": {"hex": border_default, "name": "Border"}},
            text={"label": {"hex": deep_charcoal, "name": "Deep Charcoal"}, "value": {"hex": deep_charcoal, "name": "Deep Charcoal"}, "placeholder": {"hex": warm_gray, "name": "Warm Gray"}, "helper": {"hex": warm_gray, "name": "Warm Gray"}, "error": {"hex": error_red, "name": "Error Red"}},
            primary={"default": {"hex": calm_teal, "name": "Calm Teal"}},
            functional={
                "error": error_red,
                "success": success_green,
                "info": info_blue,
            },
        ),
        typography={
            "label": TypographySpec(
                family=body_family,
                weight=600,
                size_px=TYPOGRAPHY_SCALE["sm"]["size"],
                line_height=TYPOGRAPHY_SCALE["sm"]["line_height"],
                letter_spacing_px=0.3,
            ),
            "input": TypographySpec(
                family=body_family,
                weight=400,
                size_px=TYPOGRAPHY_SCALE["base"]["size"],
                line_height=TYPOGRAPHY_SCALE["base"]["line_height"],
            ),
            "helper": TypographySpec(
                family=body_family,
                weight=400,
                size_px=TYPOGRAPHY_SCALE["xs"]["size"],
                line_height=TYPOGRAPHY_SCALE["xs"]["line_height"],
            ),
            "error": TypographySpec(
                family=body_family,
                weight=400,
                size_px=TYPOGRAPHY_SCALE["xs"]["size"],
                line_height=TYPOGRAPHY_SCALE["xs"]["line_height"],
            ),
        },
        states={
            "default": StateSpec(
                background=bg,
                border_color=border_default,
            ),
            "hover": StateSpec(
                border_color=calm_teal,
                transition="border-color 0.2s ease",
            ),
            "active": StateSpec(
                border_color=calm_teal,
            ),
            "focus": StateSpec(
                border_color=calm_teal,
                shadow="0 0 0 3px rgba(74, 158, 142, 0.2)",
            ),
            "disabled": StateSpec(
                background=_shift_hex(bg, 8) if bg != "transparent" else "rgba(0,0,0,0.03)",
                opacity=0.5,
                border_color=_shift_hex(border_default, 15) if variant != "ghost" else "transparent",
            ),
        },
        layout=LayoutSpec(
            display="flex",
            flex_direction="column",
        ),
        brand_reference=BrandReference(
            color_sources=[
                "color_palette.neutral.off_white",
                "color_palette.neutral.deep_charcoal",
                "color_palette.primary.calm_teal",
                "color_palette.functional",
            ],
            typography_source="typography.body.family --System sans-serif or Inter (all form text)",
            spacing_source="internal spacing/atomic scale --8px input padding, 12px gap between fields",
            guidelines_file="Design/brand_style.json",
        ),
    )


def _build_hero_spec(
    colors: dict[str, str],
    typography: dict[str, Any],
    hex_map: dict[str, str],
    variant: str,
    platform: str,
) -> ComponentSpec:
    """Build a hero section component spec.

    Args:
        colors: Flat hex colour map from brand_style.json.
        typography: Extracted typography config.
        hex_map: Hex-to-name mapping.
        variant: primary, secondary, or ghost.
        platform: web, email, or social.

    Returns:
        Populated ComponentSpec.
    """
    deep_charcoal = "#2D2A26"
    calm_teal = "#4A9E8E"
    soft_sage = "#8CBEB2"
    off_white = "#F7F5F0"
    warm_gray = "#8C8A86"

    if variant == "primary":
        bg = f"linear-gradient(135deg, {deep_charcoal} 0%, {calm_teal} 100%)"
        text_heading = "#FFFFFF"
        text_body = off_white
        cta_base = calm_teal
        radius = RADIUS_SCALE["none"]
        description = "Full-width hero banner with gradient background. Use for landing pages, featured campaigns."
    elif variant == "secondary":
        bg = off_white
        text_heading = deep_charcoal
        text_body = warm_gray
        cta_base = calm_teal
        radius = RADIUS_SCALE["none"]
        description = "Light hero section. Off-white background for content-rich pages."
    else:
        bg = off_white
        text_heading = deep_charcoal
        text_body = warm_gray
        cta_base = calm_teal
        radius = RADIUS_SCALE["none"]
        description = "Split hero layout. Background visible behind content for image-with-text sections."

    heading_family = typography.get("heading_family", "System serif or Playfair Display")
    body_family = typography.get("body_family", "System sans-serif or Inter")

    return ComponentSpec(
        component_type="hero",
        variant=variant,
        platform=platform,
        description=description,
        dimensions=DimensionSpec(
            width="100%",
            height="auto",
            min_height="400px" if platform != "email" else "auto",
            padding=f"{SPACING_SCALE['4xl']}px {SPACING_SCALE['xl']}px",
            gap=f"{SPACING_SCALE['xl']}px",
            border_radius=f"{radius}px",
        ),
        colors=ColorSpec(
            background=bg,
            text={"heading": {"hex": text_heading, "name": "Hero Heading"}, "body": {"hex": text_body, "name": "Hero Body"}},
            primary={"default": {"hex": calm_teal, "name": "Calm Teal"}, "accent": {"hex": soft_sage, "name": "Soft Sage"}},
        ),
        typography={
            "heading": TypographySpec(
                family=heading_family,
                weight=700,
                size_px=TYPOGRAPHY_SCALE["4xl"]["size"],
                line_height=TYPOGRAPHY_SCALE["4xl"]["line_height"],
                letter_spacing_px=-0.8,
            ),
            "subtitle": TypographySpec(
                family=body_family,
                weight=400,
                size_px=TYPOGRAPHY_SCALE["xl"]["size"],
                line_height=TYPOGRAPHY_SCALE["xl"]["line_height"],
            ),
            "cta": TypographySpec(
                family=body_family,
                weight=600,
                size_px=TYPOGRAPHY_SCALE["base"]["size"],
                line_height=TYPOGRAPHY_SCALE["base"]["line_height"],
            ),
        },
        states={
            "default": StateSpec(
                background=bg,
                text_color=text_heading,
            ),
            "hover": StateSpec(transition="background 0.4s ease"),
        },
        layout=LayoutSpec(
            display="flex",
            flex_direction="column",
            align_items="center",
            justify_content="center",
            position="relative",
        ),
        brand_reference=BrandReference(
            color_sources=[
                "color_palette.neutral.deep_charcoal",
                "color_palette.primary.calm_teal",
                "color_palette.neutral.off_white",
            ],
            typography_source="typography.headings.family (hero heading) + typography.body.family (subtitle)",
            spacing_source="internal spacing/atomic scale --64px padding, 24px gap",
            guidelines_file="Design/brand_style.json",
        ),
    )


def _build_section_spec(
    colors: dict[str, str],
    typography: dict[str, Any],
    hex_map: dict[str, str],
    variant: str,
    platform: str,
) -> ComponentSpec:
    """Build a generic section container component spec.

    Args:
        colors: Flat hex colour map from brand_style.json.
        typography: Extracted typography config.
        hex_map: Hex-to-name mapping.
        variant: primary, secondary, or ghost.
        platform: web, email, or social.

    Returns:
        Populated ComponentSpec.
    """
    off_white = "#F7F5F0"
    deep_charcoal = "#2D2A26"
    warm_gray = "#8C8A86"

    if variant == "primary":
        bg = off_white
        padding_v = SPACING_SCALE["3xl"]
        radius = RADIUS_SCALE["none"]
        description = "Standard content section. Off-white background, generous padding."
    elif variant == "secondary":
        bg = "#F0EEE8"
        padding_v = SPACING_SCALE["3xl"]
        radius = RADIUS_SCALE["lg"]
        description = "Alternate content section. Slightly darker background for visual separation."
    else:
        bg = "transparent"
        padding_v = SPACING_SCALE["3xl"]
        radius = RADIUS_SCALE["none"]
        description = "Edge-to-edge section. No background, full-width content area."

    body_family = typography.get("body_family", "System sans-serif or Inter")
    heading_family = typography.get("heading_family", "System serif or Playfair Display")

    return ComponentSpec(
        component_type="section",
        variant=variant,
        platform=platform,
        description=description,
        dimensions=DimensionSpec(
            width="100%",
            height="auto",
            padding=f"{padding_v}px {SPACING_SCALE['xl']}px",
            gap=f"{SPACING_SCALE['xl']}px",
            border_radius=f"{radius}px",
        ),
        colors=ColorSpec(
            background=bg,
            text={"heading": {"hex": deep_charcoal, "name": "Deep Charcoal"}, "body": {"hex": warm_gray, "name": "Warm Gray"}},
        ),
        typography={
            "heading": TypographySpec(
                family=heading_family,
                weight=700,
                size_px=TYPOGRAPHY_SCALE["2xl"]["size"],
                line_height=TYPOGRAPHY_SCALE["2xl"]["line_height"],
                letter_spacing_px=-0.3,
            ),
            "body": TypographySpec(
                family=body_family,
                weight=400,
                size_px=TYPOGRAPHY_SCALE["base"]["size"],
                line_height=TYPOGRAPHY_SCALE["base"]["line_height"],
            ),
        },
        states={
            "default": StateSpec(background=bg),
            "hover": StateSpec(
                transition="background 0.3s ease",
            ),
        },
        layout=LayoutSpec(
            display="flex",
            flex_direction="column",
        ),
        brand_reference=BrandReference(
            color_sources=["color_palette.neutral.off_white", "color_palette.neutral.deep_charcoal"],
            typography_source="typography.headings.family (section title) + typography.body.family (content)",
            spacing_source="internal spacing/atomic scale --48px vertical padding, 24px gap",
            guidelines_file="Design/brand_style.json",
        ),
    )


# -- Spec Builder Router --------------------------------------------------------


def _build_empty_spec(component_type: str, variant: str, platform: str) -> ComponentSpec:
    """Return an empty spec indicating an unsupported component type.

    Args:
        component_type: The unrecognised component name.
        variant: Requested variant.
        platform: Requested platform.

    Returns:
        Minimal ComponentSpec with an error note in description.
    """
    return ComponentSpec(
        component_type=component_type,
        variant=variant,
        platform=platform,
        description=f"UNSUPPORTED COMPONENT: '{component_type}'. Valid types: {', '.join(COMPONENT_TYPES)}.",
    )


_COMPONENT_BUILDERS: dict[str, Any] = {
    "button": _build_button_spec,
    "card": _build_card_spec,
    "modal": _build_modal_spec,
    "nav": _build_nav_spec,
    "form": _build_form_spec,
    "hero": _build_hero_spec,
    "section": _build_section_spec,
}


def build_component_spec(
    component_type: str,
    variant: str = "primary",
    platform: str = "web",
    brand_data: Optional[dict[str, Any]] = None,
) -> ComponentSpec:
    """Build a complete UI component design spec from brand context.

    Loads brand data if not supplied, extracts colour and typography
    tokens, and routes to the appropriate per-component builder.

    Args:
        component_type: One of ``COMPONENT_TYPES``.
        variant: primary, secondary, or ghost.
        platform: web, email, or social.
        brand_data: Pre-loaded brand_style.json dict.

    Returns:
        Fully populated ComponentSpec dataclass.
    """
    brand = brand_data or load_brand_style()
    hex_map = extract_brand_colors(brand)
    brand_typo = extract_brand_typography(brand)

    builder = _COMPONENT_BUILDERS.get(component_type)
    if builder is None:
        logger.warning("Unknown component type '%s' --returning empty spec", component_type)
        return _build_empty_spec(component_type, variant, platform)

    return builder(hex_map, brand_typo, hex_map, variant, platform)


# -- Output Formatting ----------------------------------------------------------


def format_spec_output(spec: ComponentSpec, as_json: bool = False) -> str:
    """Render the component spec for display.

    Args:
        spec: The populated ComponentSpec.
        as_json: If True, output as minified JSON. Otherwise a formatted text block.

    Returns:
        Formatted output string.
    """
    if as_json:
        return json.dumps(spec.to_dict(), indent=2)

    d = spec.to_dict()
    lines: list[str] = [
        "+--------------------------------------------------------------------+",
        "|    UI Component Design Spec -- Generated by UI Designer           |",
        "+--------------------------------------------------------------------+",
        "",
        f"  Component:      {spec.component_type}",
        f"  Variant:        {spec.variant}",
        f"  Platform:       {spec.platform}",
        f"  Description:    {spec.description}",
        "",
        "  -- Dimensions & Spacing --",
    ]

    dims = d.get("dimensions", {})
    for key, val in dims.items():
        lines.append(f"  {key.replace('_', ' ').title():<20} {val}")

    lines.append("")
    lines.append("  -- Colors --")

    colors = d.get("colors", {})
    bg = colors.get("background", "")
    if bg:
        lines.append(f"  {'Background':<20} {bg}")
    for state_key, state_val in colors.get("primary", {}).items():
        if isinstance(state_val, dict):
            lines.append(f"  {'Primary ' + state_key:<20} {state_val.get('hex', '')}  ({state_val.get('name', '')})")

    lines.append("")
    lines.append("  -- Typography --")
    for role, tspec in d.get("typography", {}).items():
        lines.append(f"  {role:<12} {tspec['family']} | {tspec['weight']}w | {tspec['size_px']}px | lh {tspec['line_height']}")

    lines.append("")
    lines.append("  -- Interactive States --")
    for state_name, state_spec_dict in d.get("states", {}).items():
        parts = []
        if state_spec_dict.get("background"):
            parts.append(f"bg:{state_spec_dict['background']}")
        if state_spec_dict.get("border_color"):
            parts.append(f"border:{state_spec_dict['border_color']}")
        if state_spec_dict.get("text_color"):
            parts.append(f"text:{state_spec_dict['text_color']}")
        if state_spec_dict.get("shadow") and state_spec_dict["shadow"] != "none":
            parts.append(f"shadow:{state_spec_dict['shadow']}")
        if state_spec_dict.get("opacity", 1.0) < 1.0:
            parts.append(f"opacity:{state_spec_dict['opacity']}")
        if state_spec_dict.get("transition"):
            parts.append(f"transition:{state_spec_dict['transition']}")
        lines.append(f"  {state_name:<10} {' | '.join(parts) if parts else '(no changes)'}")

    lines.append("")
    lines.append("  -- Layout --")
    layout = d.get("layout", {})
    if layout:
        for key, val in layout.items():
            if val:
                lines.append(f"  {key.replace('_', ' ').title():<20} {val}")

    lines.append("")
    lines.append("  -- Brand Guidelines Reference --")
    ref = d.get("brand_reference", {})
    for source in ref.get("color_sources", []):
        lines.append(f"  Source: {source}")
    if ref.get("typography_source"):
        lines.append(f"  Typography: {ref['typography_source']}")
    if ref.get("spacing_source"):
        lines.append(f"  Spacing: {ref['spacing_source']}")
    if ref.get("guidelines_file"):
        lines.append(f"  File: {ref['guidelines_file']}")

    lines.append("")
    lines.append("+--------------------------------------------------------------------+")

    return "\n".join(lines)


# -- CLI ------------------------------------------------------------------------


def build_arg_parser() -> Any:
    """Build and return the argument parser.

    Returns:
        Configured argparse.ArgumentParser.
    """
    import argparse

    parser = argparse.ArgumentParser(
        prog="ui-designer-agent",
        description="Generate structured, brand-aligned UI component design specs.",
        epilog=(
            "Examples:\n"
            "  python agent.py --component button --variant primary --platform web\n"
            "  python agent.py --component card --variant secondary --platform email --json\n"
            "  python agent.py --component modal --platform web --json\n"
            "  python agent.py --list-components"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--generate",
        action="store_true",
        default=True,
        help="Generate a component design spec (default action)",
    )
    parser.add_argument(
        "--component",
        type=str,
        default="button",
        choices=COMPONENT_TYPES,
        help=f"Component type to generate (default: button). Choices: {', '.join(COMPONENT_TYPES)}",
    )
    parser.add_argument(
        "--platform",
        type=str,
        default="web",
        choices=VALID_PLATFORMS,
        help=f"Target platform (default: web). Choices: {', '.join(VALID_PLATFORMS)}",
    )
    parser.add_argument(
        "--variant",
        type=str,
        default="primary",
        choices=VALID_VARIANTS,
        help=f"Component variant (default: primary). Choices: {', '.join(VALID_VARIANTS)}",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output the component spec as JSON",
    )
    parser.add_argument(
        "--list-components",
        action="store_true",
        help="List available component types with descriptions",
    )
    parser.add_argument(
        "--list-platforms",
        action="store_true",
        help="List available platform targets",
    )
    parser.add_argument(
        "--list-variants",
        action="store_true",
        help="List available component variants",
    )

    return parser


def list_components() -> None:
    """Print available component types with brief descriptions."""
    descriptions = {
        "button": "Interactive clickable element --CTA, submit, action triggers",
        "card": "Content container --featured items, pricing, grid elements",
        "modal": "Overlay dialog --confirmations, forms, focused content",
        "nav": "Navigation bar --top nav, side nav, tab navigation",
        "form": "Input group --text fields, selects, checkboxes, error states",
        "hero": "Hero banner --full-width header, gradient backgrounds, CTAs",
        "section": "Content section --page segment with heading and body",
    }
    print("\nAvailable Components:\n")
    for comp in COMPONENT_TYPES:
        desc = descriptions.get(comp, "")
        print(f"  {comp:<10} {desc}")
    print()


def list_platforms() -> None:
    """Print available platform targets."""
    print("\nAvailable Platforms:\n")
    for p in VALID_PLATFORMS:
        desc = {
            "web": "Standard responsive web --full CSS, interactive states, breakpoints",
            "email": "Email-safe --inline styles, table-based layout, limited CSS",
            "social": "Social media --constrained dimensions, high contrast, mobile-first",
        }
        print(f"  {p:<10} {desc[p]}")
    print()


def list_variants() -> None:
    """Print available component variants."""
    print("\nAvailable Variants:\n")
    for v in VALID_VARIANTS:
        desc = {
            "primary": "Brand-dominant --highest visual weight, main actions",
            "secondary": "Subtle brand --outlines, light backgrounds, alternative actions",
            "ghost": "Minimal --transparent backgrounds, text-only, tertiary actions",
        }
        print(f"  {v:<10} {desc[v]}")
    print()


def main() -> None:
    """Entry point for the UI Designer Agent CLI.

    Parses arguments, loads brand context, builds a component design spec, and
    writes the result to stdout.
    """
    parser = build_arg_parser()
    args = parser.parse_args()

    # -- Listing commands ------------------------------------------------
    if args.list_components:
        list_components()
        return

    if args.list_platforms:
        list_platforms()
        return

    if args.list_variants:
        list_variants()
        return

    logger.info(
        "Generating spec --component=%s variant=%s platform=%s",
        args.component, args.variant, args.platform,
    )

    # -- Load brand style ------------------------------------------------
    brand_data = load_brand_style()

    # -- Build the spec --------------------------------------------------
    try:
        spec = build_component_spec(
            component_type=args.component,
            variant=args.variant,
            platform=args.platform,
            brand_data=brand_data,
        )
    except Exception as exc:
        logger.error("Failed to build component spec: %s", exc)
        sys.exit(1)

    # -- Output ----------------------------------------------------------
    output = format_spec_output(spec, as_json=args.json)
    print(output)


if __name__ == "__main__":
    main()
