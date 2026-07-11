"""Design Pipeline — Automated Design Brief Engine.

Receives product design directives via the dispatch engine, generates
Canva-ready design briefs with exact specifications, and dispatches
completed work to downstream departments.

Covers:
  - Product covers (ebook covers, workbook covers, toolkit covers)
  - Social graphics (Instagram posts, Pinterest pins, TikTok thumbnails)
  - Brand assets (logos, icons, templates, landing pages, email headers)

Usage:
    from design_pipeline import DesignPipeline

    pipeline = DesignPipeline()

    # Generate a cover design brief
    brief = pipeline.generate_cover_brief(
        title="The CBT Anxiety Relief Workbook",
        subtitle="Evidence-based techniques for daily calm",
        product_type="workbook",
        format="PDF",
    )

    # Process inbox directives
    results = pipeline.process_inbox()
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# Lazy import for Pollinations image generation (only when image generation is enabled)
_image_gen: Optional[Any] = None

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent
DESIGN_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = DESIGN_DIR / "output"
BRIEFS_DIR = OUTPUT_DIR / "briefs"
SOCIAL_DIR = OUTPUT_DIR / "social"
ASSETS_DIR = OUTPUT_DIR / "assets"

for d in [OUTPUT_DIR, BRIEFS_DIR, SOCIAL_DIR, ASSETS_DIR]:
    d.mkdir(parents=True, exist_ok=True)


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:8]


# ═══════════════════════════════════════════════════════════════════════════════
# BRAND VISUAL IDENTITY
# ═══════════════════════════════════════════════════════════════════════════════

BRAND_VISUALS = {
    "colors": {
        "primary": {
            "calm_teal": "#4A9E8E",
            "soft_sage": "#8CBEB2",
        },
        "accent": {
            "warm_amber": "#E8A87C",
            "gentle_coral": "#D98A7A",
        },
        "neutral": {
            "off_white": "#F7F5F0",
            "warm_gray": "#8C8A86",
            "deep_charcoal": "#2D2A26",
        },
        "functional": {
            "success": "#5CB87A",
            "info": "#6B9FD2",
            "warning": "#E8A87C",
            "error": "#C96B6B",
        },
        "overlay": {
            "teal_overlay_40": "rgba(74, 158, 142, 0.4)",
            "charcoal_overlay_60": "rgba(45, 42, 38, 0.6)",
            "amber_overlay_20": "rgba(232, 168, 124, 0.2)",
        },
        "gradients": {
            "primary_hero": "linear-gradient(135deg, #4A9E8E 0%, #2D2A26 100%)",
            "accent_glow": "linear-gradient(135deg, #E8A87C 0%, #D98A7A 100%)",
            "card_light": "linear-gradient(135deg, #F7F5F0 0%, #FFFFFF 100%)",
            "sage_to_teal": "linear-gradient(135deg, #8CBEB2 0%, #4A9E8E 100%)",
        },
    },
    "typography": {
        "headings": {"family": "Playfair Display", "fallback": "Georgia, serif", "weight": 700},
        "body": {"family": "Inter", "fallback": "-apple-system, sans-serif", "weight": 400},
        "weights": [100, 200, 300, 400, 500, 600, 700, 800, 900],
        "scale": {
            "h1": "clamp(32px, 5vw, 52px)",
            "h2": "clamp(26px, 3.5vw, 36px)",
            "h3": "clamp(17px, 2vw, 20px)",
            "body": "15-17px",
            "small": "13-14px",
            "caption": "11-12px",
        },
    },
    "spacing": {"grid": 8, "scale": [4, 8, 12, 16, 24, 32, 48, 64]},
    "border_radius": {"small": 8, "medium": 12, "large": 16, "pill": 999},
    "shadows": {
        "card": "0 2px 8px rgba(45, 42, 38, 0.08)",
        "elevated": "0 4px 16px rgba(45, 42, 38, 0.12)",
        "modal": "0 8px 32px rgba(45, 42, 38, 0.16)",
    },
}

# ── Platform-specific dimensions (Canva-ready) ────────────────────────────

PLATFORM_DIMENSIONS = {
    "product_cover": {
        "ebook_cover": {"width": 1200, "height": 1800, "ratio": "2:3", "dpi": 300, "safe_zone": 60},
        "workbook_cover": {"width": 850, "height": 1100, "ratio": "8.5:11", "dpi": 300, "safe_zone": 40},
        "social_square_cover": {"width": 1080, "height": 1080, "ratio": "1:1", "dpi": 72, "safe_zone": 50},
        "gumroad_thumbnail": {"width": 1280, "height": 720, "ratio": "16:9", "dpi": 72, "safe_zone": 60},
    },
    "social": {
        "instagram_post": {"width": 1080, "height": 1080, "ratio": "1:1", "dpi": 72, "safe_zone": 50},
        "instagram_story": {"width": 1080, "height": 1920, "ratio": "9:16", "dpi": 72, "safe_zone": 80},
        "instagram_reel": {"width": 1080, "height": 1920, "ratio": "9:16", "dpi": 72, "safe_zone": 100},
        "pinterest_pin": {"width": 1000, "height": 1500, "ratio": "2:3", "dpi": 72, "safe_zone": 60},
        "pinterest_idea": {"width": 1000, "height": 1000, "ratio": "1:1", "dpi": 72, "safe_zone": 50},
        "tiktok_video": {"width": 1080, "height": 1920, "ratio": "9:16", "dpi": 72, "safe_zone": 120},
        "tiktok_thumbnail": {"width": 1080, "height": 1920, "ratio": "9:16", "dpi": 72, "safe_zone": 100},
        "facebook_post": {"width": 1200, "height": 630, "ratio": "1.9:1", "dpi": 72, "safe_zone": 40},
        "linkedin_post": {"width": 1200, "height": 627, "ratio": "1.91:1", "dpi": 72, "safe_zone": 40},
        "twitter_post": {"width": 1600, "height": 900, "ratio": "16:9", "dpi": 72, "safe_zone": 60},
        "bluesky_post": {"width": 1600, "height": 900, "ratio": "16:9", "dpi": 72, "safe_zone": 60},
        "youtube_thumbnail": {"width": 1280, "height": 720, "ratio": "16:9", "dpi": 72, "safe_zone": 50},
    },
    "brand_asset": {
        "logo_horizontal": {"width": 1200, "height": 300, "ratio": "4:1", "dpi": 300, "safe_zone": 20},
        "logo_icon": {"width": 512, "height": 512, "ratio": "1:1", "dpi": 300, "safe_zone": 40},
        "favicon": {"width": 32, "height": 32, "ratio": "1:1", "dpi": 72, "safe_zone": 4},
        "email_header": {"width": 600, "height": 200, "ratio": "3:1", "dpi": 72, "safe_zone": 20},
        "landing_page_banner": {"width": 1440, "height": 600, "ratio": "2.4:1", "dpi": 72, "safe_zone": 80},
        "banner": {"width": 1500, "height": 500, "ratio": "3:1", "dpi": 72, "safe_zone": 60},
    },
}


LAYOUT_TEMPLATES = {
    "product_cover": {
        "heading_position": "center-upper-third",
        "subtitle_position": "center-middle",
        "cta_position": "center-lower-third",
        "background_style": "gradient_hero or solid_off_white",
        "accent_element": "bottom-decorative-bar or circle-ornament",
        "text_alignment": "center",
        "max_text_width_pct": 80,
    },
    "social_quote": {
        "heading_position": "center-middle",
        "subtitle_position": "center-lower",
        "background_style": "gradient_accent or solid",
        "accent_element": "thin-line-separator",
        "text_alignment": "center",
        "max_text_width_pct": 85,
    },
    "social_tip": {
        "heading_position": "upper-center",
        "body_position": "center",
        "icon_position": "upper-left-corner",
        "background_style": "solid_neutral",
        "accent_element": "color-accent-border-left",
        "text_alignment": "left",
        "max_text_width_pct": 80,
    },
    "brand_asset": {
        "logo_position": "center",
        "tagline_position": "below-logo-center",
        "background_style": "transparent or solid_off_white",
        "spacing_scale": "8px grid",
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
# DESIGN PIPELINE
# ═══════════════════════════════════════════════════════════════════════════════


class DesignPipeline:
    """Automated Design Brief Engine.

    Generates Canva-ready design specifications for product covers,
    social graphics, and brand assets. Can process directive inbox
    items from the dispatch engine.

    Usage:
        pipeline = DesignPipeline()

        # Generate cover brief
        brief = pipeline.generate_cover_brief(
            title="My Workbook",
            subtitle="Practical guide",
            product_type="workbook",
        )

        # Process inbox
        results = pipeline.process_inbox()
    """

    def __init__(self, auto_generate_images: bool = False):
        """Initialize the Design Pipeline.

        Args:
            auto_generate_images: If True, automatically generates actual
                images (via Pollinations AI) alongside each design brief.
                Can be enabled globally here or passed per-method.
        """
        self.generated: list[dict] = []
        self.auto_generate_images = auto_generate_images

    # ── Public API ──────────────────────────────────────────────────────────

    def generate_cover_brief(
        self,
        title: str,
        subtitle: str = "",
        product_type: str = "ebook",
        format: str = "PDF",
        brand: Optional[dict] = None,
        generate: Optional[bool] = None,
    ) -> dict:
        """Generate a Canva-ready design brief for a product cover.

        Args:
            title: Product title.
            subtitle: Optional subtitle or tagline.
            product_type: 'ebook', 'workbook', 'toolkit', 'planner', etc.
            format: Output format.
            brand: Optional brand override (uses default if omitted).
            generate: Override auto_generate_images for this call.
                None = use instance default.

        Returns:
            Design brief dict with all specifications.
        """
        # Map product type to dimension preset
        dim_key = self._map_cover_type(product_type)
        dims = PLATFORM_DIMENSIONS["product_cover"].get(
            dim_key, PLATFORM_DIMENSIONS["product_cover"]["ebook_cover"]
        )

        # Select color scheme
        colors = self._select_color_scheme(product_type)

        brief_id = f"COVER-{_today_str()}-{_short_id().upper()}"
        brief = {
            "brief_id": brief_id,
            "brief_type": "product_cover",
            "created_at": _now_iso(),
            "title": title,
            "subtitle": subtitle,
            "product_type": product_type,
            "format": format,
            "dimensions": dims,
            "colors": colors,
            "typography": {
                "headings": BRAND_VISUALS["typography"]["headings"],
                "body": BRAND_VISUALS["typography"]["body"],
                "scale": BRAND_VISUALS["typography"]["scale"],
            },
            "layout": LAYOUT_TEMPLATES["product_cover"],
            "brand_guidelines": {
                "spacing": BRAND_VISUALS["spacing"],
                "border_radius": BRAND_VISUALS["border_radius"],
                "shadows": BRAND_VISUALS["shadows"],
                "voice_personality": "Warm, science-literate, direct",
            },
            "canva_instructions": self._build_canva_instructions(
                "product_cover", title, dims, colors
            ),
            "status": "brief_generated",
        }

        # Auto-generate image via Pollinations if requested
        do_generate = self.auto_generate_images if generate is None else generate
        if do_generate:
            img_result = self.generate_cover_image(brief, generate=True)
            if img_result:
                brief["generated_image"] = {
                    "path": img_result["path"],
                    "filename": img_result["filename"],
                    "width": img_result["width"],
                    "height": img_result["height"],
                    "size_bytes": img_result["size_bytes"],
                    "size_formatted": img_result["size_formatted"],
                }
                brief["status"] = "brief_and_image_generated"

        self._save_brief(brief)
        self.generated.append(brief)
        return brief

    def generate_social_brief(
        self,
        topic: str,
        platform: str = "instagram",
        post_type: str = "feed",
        headline: str = "",
        body_text: str = "",
        cta: str = "",
        generate: Optional[bool] = None,
    ) -> dict:
        """Generate a design brief for a social media graphic.

        Args:
            topic: Content topic.
            platform: Target platform (instagram, pinterest, tiktok, etc.).
            post_type: 'feed', 'story', 'reel', 'pin', 'video'.
            headline: Primary text.
            body_text: Supporting text.
            cta: Call-to-action text.
            generate: Override auto_generate_images for this call.

        Returns:
            Design brief dict.
        """
        # Map to dimension key
        dim_key = self._map_social_type(platform, post_type)
        dims = PLATFORM_DIMENSIONS["social"].get(
            dim_key, PLATFORM_DIMENSIONS["social"]["instagram_post"]
        )

        brief_id = f"SOCIAL-{_today_str()}-{_short_id().upper()}"
        brief = {
            "brief_id": brief_id,
            "brief_type": "social_graphic",
            "created_at": _now_iso(),
            "topic": topic,
            "platform": platform,
            "post_type": post_type,
            "headline": headline,
            "body_text": body_text,
            "cta": cta,
            "dimensions": dims,
            "colors": {
                "background": BRAND_VISUALS["colors"]["neutral"]["off_white"],
                "primary_text": BRAND_VISUALS["colors"]["neutral"]["deep_charcoal"],
                "accent": BRAND_VISUALS["colors"]["primary"]["calm_teal"],
                "cta_highlight": BRAND_VISUALS["colors"]["accent"]["warm_amber"],
                "gradient": BRAND_VISUALS["colors"]["gradients"]["primary_hero"],
            },
            "typography": {
                "headings": {"family": "Playfair Display", "weight": 700, "size": "h2"},
                "body": {"family": "Inter", "weight": 400, "size": "body"},
                "cta": {"family": "Inter", "weight": 600, "size": "body"},
            },
            "layout": LAYOUT_TEMPLATES.get(
                "social_tip" if body_text else "social_quote",
                LAYOUT_TEMPLATES["social_quote"],
            ),
            "canva_instructions": self._build_canva_instructions(
                "social", topic, dims, None
            ),
            "status": "brief_generated",
        }

        # Auto-generate image via Pollinations if requested
        do_generate = self.auto_generate_images if generate is None else generate
        if do_generate:
            img_result = self.generate_social_image(brief, generate=True)
            if img_result:
                brief["generated_image"] = {
                    "path": img_result["path"],
                    "filename": img_result["filename"],
                    "width": img_result["width"],
                    "height": img_result["height"],
                    "size_bytes": img_result["size_bytes"],
                    "size_formatted": img_result["size_formatted"],
                }
                brief["status"] = "brief_and_image_generated"

        self._save_social_brief(brief)
        self.generated.append(brief)
        return brief

    def generate_asset_brief(
        self, asset_type: str, name: str, description: str = "",
        generate: Optional[bool] = None,
    ) -> dict:
        """Generate a design brief for a brand asset.

        Args:
            asset_type: Type of asset (logo, email_header, banner, etc.).
            name: Asset name.
            description: Asset purpose description.
            generate: Override auto_generate_images for this call.

        Returns:
            Design brief dict.
        """
        dims = PLATFORM_DIMENSIONS["brand_asset"].get(
            asset_type, PLATFORM_DIMENSIONS["brand_asset"]["logo_horizontal"]
        )

        brief_id = f"ASSET-{_today_str()}-{_short_id().upper()}"
        brief = {
            "brief_id": brief_id,
            "brief_type": "brand_asset",
            "created_at": _now_iso(),
            "asset_type": asset_type,
            "name": name,
            "description": description,
            "dimensions": dims,
            "colors": {
                "primary": BRAND_VISUALS["colors"]["primary"]["calm_teal"],
                "secondary": BRAND_VISUALS["colors"]["primary"]["soft_sage"],
                "bg": BRAND_VISUALS["colors"]["neutral"]["off_white"],
                "text": BRAND_VISUALS["colors"]["neutral"]["deep_charcoal"],
            },
            "typography": {
                "family": "Playfair Display",
                "weight": 700,
                "fallback": "Georgia, serif",
            },
            "layout": LAYOUT_TEMPLATES["brand_asset"],
            "brand_visuals": {
                "gradients": BRAND_VISUALS["colors"]["gradients"],
                "spacing": BRAND_VISUALS["spacing"],
                "border_radius": BRAND_VISUALS["border_radius"],
            },
            "canva_instructions": self._build_canva_instructions(
                "brand_asset", name, dims, None
            ),
            "status": "brief_generated",
        }

        # Auto-generate image via Pollinations if requested
        do_generate = self.auto_generate_images if generate is None else generate
        if do_generate:
            img_result = self.generate_asset_image(brief, generate=True)
            if img_result:
                brief["generated_image"] = {
                    "path": img_result["path"],
                    "filename": img_result["filename"],
                    "width": img_result["width"],
                    "height": img_result["height"],
                    "size_bytes": img_result["size_bytes"],
                    "size_formatted": img_result["size_formatted"],
                }
                brief["status"] = "brief_and_image_generated"

        self._save_asset_brief(brief)
        self.generated.append(brief)
        return brief

    # ── Inbox Processing ────────────────────────────────────────────────────

    def process_inbox(self) -> list[dict]:
        """Process pending directives in the Design department inbox.

        Reads design requests from Department-Communication/inbox/Design/
        and generates the appropriate design briefs.

        Returns:
            List of processing results.
        """
        results = []

        # Use the department receiver (import via module path due to hyphen)
        try:
            import importlib.util
            _spec = importlib.util.spec_from_file_location(
                "department_receiver",
                str(BUSINESS_DIR / "Department-Communication" / "department_receiver.py"),
            )
            _mod = importlib.util.module_from_spec(_spec)
            _spec.loader.exec_module(_mod)
            DepartmentReceiver = _mod.DepartmentReceiver
        except Exception:
            return [{"error": "DepartmentReceiver not available"}]

        receiver = DepartmentReceiver("Design")
        pending = receiver.list_pending()

        if not pending:
            return [{"message": "No pending directives in Design inbox"}]

        for item in pending:
            result = self._process_directive(item)
            results.append(result)

        return results

    def _process_directive(self, item: dict) -> dict:
        """Process a single design directive from the inbox.

        Handles dispatch engine directives by parsing the action text
        to determine what type of design work is needed:
            - 'cover_art' → generate_cover_brief
            - 'social_graphic' → generate_social_brief
            - 'brand_asset' → generate_asset_brief
        """
        try:
            path = Path(item["path"])
            directive = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            return {"error": f"Cannot read directive: {exc}"}

        # Extract product title from the source_decision_id (format: PROD-YYYY-MM-DD-HHHHHHHH-DESIGN)
        source_id = directive.get("source_decision_id", "")
        action_text = directive.get("action", "")

        # Derive product title from the action text
        product_title = "Unknown Product"
        import re
        qmatch = re.search(r'"([^"]+)"', action_text)
        if qmatch:
            product_title = qmatch.group(1)
        else:
            # Look for "product: <name>." or "for <name>." patterns
            cmatch = re.search(r'product:\s+([^\.]+)\.', action_text, re.IGNORECASE)
            if cmatch:
                product_title = cmatch.group(1).strip()
            else:
                cmatch2 = re.search(r'for\s+([^\.\:]+?)(?:\s*\.|\s*$)', action_text)
                if cmatch2:
                    product_title = cmatch2.group(1).strip()
                else:
                    product_title = source_id.replace("-DESIGN", "").split("-", 1)[-1] if "-DESIGN" in source_id else product_title

        # Determine design task from action text keywords
        # Priority: cover > social > brand_asset
        action_lower = action_text.lower()
        if any(w in action_lower for w in ("cover", "cover art", "book cover", "thumbnail")):
            design_task = "cover_art"
        elif any(w in action_lower for w in ("graphic", "social", "instagram", "pinterest", "tiktok")):
            design_task = "social_graphic"
        elif any(w in action_lower for w in ("logo", "icon", "banner", "header", "email")):
            design_task = "brand_asset"
        else:
            design_task = "cover_art"

        try:
            if design_task == "cover_art":
                brief = self.generate_cover_brief(
                    title=product_title,
                    product_type="ebook",
                    generate=self.auto_generate_images,
                )
                has_img = "generated_image" in brief
                return {
                    "directive_id": directive.get("directive_id", ""),
                    "status": "completed",
                    "brief_id": brief["brief_id"],
                    "brief_type": "product_cover",
                    "message": f"Cover brief generated for '{product_title}'"
                               + (" + image rendered" if has_img else ""),
                    "image_path": brief.get("generated_image", {}).get("path", "") if has_img else "",
                }

            elif design_task == "social_graphic":
                topic = product_title
                brief = self.generate_social_brief(topic=topic, platform="instagram",
                                                   generate=self.auto_generate_images)
                has_img = "generated_image" in brief
                return {
                    "directive_id": directive.get("directive_id", ""),
                    "status": "completed",
                    "brief_id": brief["brief_id"],
                    "brief_type": "social_graphic",
                    "message": f"Social brief generated for '{topic}'"
                               + (" + image rendered" if has_img else ""),
                    "image_path": brief.get("generated_image", {}).get("path", "") if has_img else "",
                }

            elif design_task == "brand_asset":
                brief = self.generate_asset_brief(
                    asset_type="logo_horizontal",
                    name=product_title,
                    description=action_text,
                    generate=self.auto_generate_images,
                )
                has_img = "generated_image" in brief
                return {
                    "directive_id": directive.get("directive_id", ""),
                    "status": "completed",
                    "brief_id": brief["brief_id"],
                    "brief_type": "brand_asset",
                    "message": f"Asset brief generated for '{product_title}'"
                               + (" + image rendered" if has_img else ""),
                    "image_path": brief.get("generated_image", {}).get("path", "") if has_img else "",
                }

            else:
                brief = self.generate_cover_brief(title=product_title,
                                                   generate=self.auto_generate_images)
                has_img = "generated_image" in brief
                return {
                    "directive_id": directive.get("directive_id", ""),
                    "status": "completed",
                    "brief_id": brief["brief_id"],
                    "brief_type": "product_cover",
                    "message": f"Default cover brief generated for '{product_title}'"
                               + (" + image rendered" if has_img else ""),
                    "image_path": brief.get("generated_image", {}).get("path", "") if has_img else "",
                }

        except Exception as exc:
            return {
                "directive_id": directive.get("directive_id", ""),
                "status": "failed",
                "error": str(exc),
            }

    # ── Mapping Helpers ────────────────────────────────────────────────────

    @staticmethod
    def _map_cover_type(product_type: str) -> str:
        """Map product type to the appropriate cover dimension preset."""
        mapping = {
            "ebook": "ebook_cover",
            "workbook": "workbook_cover",
            "toolkit": "workbook_cover",
            "planner": "workbook_cover",
            "journal": "ebook_cover",
            "guide": "ebook_cover",
            "mini_guide": "ebook_cover",
            "checklist": "social_square_cover",
            "printable": "social_square_cover",
            "cheat_sheet": "social_square_cover",
            "tracker": "workbook_cover",
        }
        return mapping.get(product_type.lower(), "ebook_cover")

    @staticmethod
    def _map_social_type(platform: str, post_type: str) -> str:
        """Map platform + post type to the appropriate dimension preset."""
        if platform == "instagram":
            if post_type in ("story", "reel"):
                return "instagram_story"
            return "instagram_post"
        if platform == "pinterest":
            if post_type == "pin":
                return "pinterest_pin"
            return "pinterest_idea"
        if platform == "tiktok":
            return "tiktok_video"
        if platform == "facebook":
            return "facebook_post"
        if platform == "linkedin":
            return "linkedin_post"
        if platform == "twitter" or platform == "x":
            return "twitter_post"
        if platform == "bluesky":
            return "bluesky_post"
        if platform == "youtube":
            return "youtube_thumbnail"
        return "instagram_post"

    @staticmethod
    def _select_color_scheme(product_type: str) -> dict:
        """Select an appropriate color scheme based on product type."""
        base = {
            "background": BRAND_VISUALS["colors"]["neutral"]["off_white"],
            "primary_text": BRAND_VISUALS["colors"]["neutral"]["deep_charcoal"],
            "secondary_text": BRAND_VISUALS["colors"]["neutral"]["warm_gray"],
            "cta": BRAND_VISUALS["colors"]["primary"]["calm_teal"],
        }
        # Energetic products get warmer colors
        if product_type in ("checklist", "tracker", "planner"):
            base["cta"] = BRAND_VISUALS["colors"]["accent"]["warm_amber"]
            base["accent"] = BRAND_VISUALS["colors"]["accent"]["gentle_coral"]
            base["background_gradient"] = BRAND_VISUALS["colors"]["gradients"]["card_light"]
        # Deep products get teal-dominant
        elif product_type in ("journal", "workbook", "guide"):
            base["cta"] = BRAND_VISUALS["colors"]["primary"]["calm_teal"]
            base["accent"] = BRAND_VISUALS["colors"]["primary"]["soft_sage"]
            base["background_gradient"] = BRAND_VISUALS["colors"]["gradients"]["primary_hero"]
        else:
            base["accent"] = BRAND_VISUALS["colors"]["primary"]["calm_teal"]
            base["background_gradient"] = BRAND_VISUALS["colors"]["gradients"]["card_light"]
        return base

    @staticmethod
    def _build_canva_instructions(
        brief_type: str, title: str, dims: dict, colors: Optional[dict]
    ) -> str:
        """Generate Canva-specific instruction text."""
        w, h = dims["width"], dims["height"]
        safe = dims.get("safe_zone", 40)
        return (
            f"Canva Design Brief — {title}\n"
            f"  Canvas: {w}×{h}px (ratio {dims.get('ratio', 'auto')})\n"
            f"  Safe Zone: {safe}px from all edges\n"
            f"  DPI: {dims.get('dpi', 72)} (print) / 72 (digital)\n"
            f"  Keep all critical content within the {safe}px safe zone.\n"
            f"  Export as PNG at full resolution."
        )

    # ── Pollinations AI Image Generation ────────────────────────────────────

    @staticmethod
    def _ensure_image_gen():
        """Lazy-import and return the ImageGenerator.

        Only loads when image generation is actually requested, so the
        pipeline works without Pollinations dependencies when not needed.
        """
        global _image_gen
        if _image_gen is None:
            try:
                from image_generator import ImageGenerator
                _image_gen = ImageGenerator()
            except ImportError as exc:
                logger = logging.getLogger(__name__)
                logger.warning("ImageGenerator not available: %s. Install requests or check path.", exc)
                return None
        return _image_gen

    def generate_cover_image(
        self,
        brief: dict,
        generate: bool = True,
    ) -> Optional[dict]:
        """Generate an actual cover image from a design brief via Pollinations.

        Args:
            brief: Design brief dict (from generate_cover_brief).
            generate: If False, skip generation (return None).

        Returns:
            Image generation result dict, or None if skipped/failed.
        """
        if not generate and not self.auto_generate_images:
            return None

        gen = self._ensure_image_gen()
        if gen is None:
            return None

        title = brief.get("title", "Product")
        product_type = brief.get("product_type", "ebook")
        dims = brief.get("dimensions", {})
        w = dims.get("width", 850)
        h = dims.get("height", 1100)

        desc = brief.get("subtitle", "")
        if not desc and brief.get("canva_instructions"):
            desc = brief["canva_instructions"][:120]

        safe_filename = "".join(
            c if c.isalnum() or c in " _-" else "" for c in title
        ).strip().replace(" ", "_")[:40]

        try:
            result = gen.generate_cover(
                cover_type=product_type if product_type in (
                    "workbook", "planner", "checklist", "journal",
                    "prompt_pack", "printable", "guide", "tracker",
                    "cheat_sheet", "toolkit", "lead_magnet",
                ) else "ebook",
                title=title,
                description=desc,
                width=w,
                height=h,
                filename=f"cover_{product_type}_{safe_filename}.jpg",
            )
            return result
        except Exception as exc:
            logger = logging.getLogger(__name__)
            logger.warning("Cover image generation failed for '%s': %s", title, exc)
            return None

    def generate_social_image(
        self,
        brief: dict,
        generate: bool = True,
    ) -> Optional[dict]:
        """Generate an actual social media image from a design brief.

        Args:
            brief: Design brief dict (from generate_social_brief).
            generate: If False, skip generation.

        Returns:
            Image generation result dict, or None.
        """
        if not generate and not self.auto_generate_images:
            return None

        gen = self._ensure_image_gen()
        if gen is None:
            return None

        topic = brief.get("topic", "Wellness")
        platform = brief.get("platform", "instagram")
        headline = brief.get("headline", "")
        body = brief.get("body_text", "")
        text = headline or body or topic

        # Map platform to dimension key
        post_type = brief.get("post_type", "feed")
        dim_key = f"{platform}_{post_type}" if post_type in ("story", "reel") else f"{platform}_post"

        safe_text = "".join(
            c if c.isalnum() or c in " _-" else "" for c in text[:30]
        ).strip().replace(" ", "_")[:30]

        try:
            result = gen.generate_social(
                platform_key=dim_key,
                content_text=text,
                style="quote",
                filename=f"social_{platform}_{safe_text}.jpg",
            )
            return result
        except Exception as exc:
            logger = logging.getLogger(__name__)
            logger.warning("Social image generation failed for '%s': %s", topic, exc)
            return None

    def generate_asset_image(
        self,
        brief: dict,
        generate: bool = True,
    ) -> Optional[dict]:
        """Generate an actual brand asset image from a design brief.

        Args:
            brief: Design brief dict (from generate_asset_brief).
            generate: If False, skip generation.

        Returns:
            Image generation result dict, or None.
        """
        if not generate and not self.auto_generate_images:
            return None

        gen = self._ensure_image_gen()
        if gen is None:
            return None

        name = brief.get("name", "Brand Asset")
        asset_type = brief.get("asset_type", "logo_horizontal")
        dims = brief.get("dimensions", {})
        w = dims.get("width", 1200)
        h = dims.get("height", 300)

        safe_name = "".join(
            c if c.isalnum() or c in " _-" else "" for c in name[:30]
        ).strip().replace(" ", "_")[:30]

        try:
            result = gen.generate_asset(
                asset_type=asset_type,
                subject=name,
                width=w, height=h,
                filename=f"asset_{asset_type}_{safe_name}.jpg",
            )
            return result
        except Exception as exc:
            logger = logging.getLogger(__name__)
            logger.warning("Asset image generation failed for '%s': %s", name, exc)
            return None

    # ── Persistence ─────────────────────────────────────────────────────────

    def _save_brief(self, brief: dict):
        path = BRIEFS_DIR / f"{brief['brief_id']}.json"
        path.write_text(
            json.dumps(brief, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )

    def _save_social_brief(self, brief: dict):
        path = SOCIAL_DIR / f"{brief['brief_id']}.json"
        path.write_text(
            json.dumps(brief, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )

    def _save_asset_brief(self, brief: dict):
        path = ASSETS_DIR / f"{brief['brief_id']}.json"
        path.write_text(
            json.dumps(brief, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )

    def list_briefs(self, brief_type: str = "") -> list[dict]:
        """List all generated design briefs."""
        briefs = []
        for directory in [BRIEFS_DIR, SOCIAL_DIR, ASSETS_DIR]:
            if brief_type == "cover" and directory != BRIEFS_DIR:
                continue
            if brief_type == "social" and directory != SOCIAL_DIR:
                continue
            if brief_type == "asset" and directory != ASSETS_DIR:
                continue
            for f in sorted(directory.glob("*.json")):
                try:
                    data = json.loads(f.read_text(encoding="utf-8"))
                    briefs.append({
                        "file": f.name,
                        "brief_id": data.get("brief_id", ""),
                        "brief_type": data.get("brief_type", ""),
                        "title": data.get("title") or data.get("name") or data.get("topic", ""),
                        "status": data.get("status", ""),
                        "created_at": data.get("created_at", ""),
                    })
                except Exception:
                    continue
        return briefs

    def get_stats(self) -> dict:
        """Return pipeline statistics."""
        all_briefs = self.list_briefs()
        return {
            "total_briefs_generated": len(all_briefs),
            "briefs_this_session": len(self.generated),
            "by_type": {
                "cover": len(self.list_briefs("cover")),
                "social": len(self.list_briefs("social")),
                "asset": len(self.list_briefs("asset")),
            },
            "recent": [
                {
                    "brief_id": b["brief_id"],
                    "type": b["brief_type"],
                    "title": b["title"][:40],
                }
                for b in all_briefs[-5:]
            ],
        }

    # ── Dispatch ────────────────────────────────────────────────────────────

    def dispatch_brief(self, brief: dict) -> dict:
        """Dispatch a completed design brief to downstream departments.

        Writes completion notifications directly to department inboxes:
          - Product (cover/asset specs ready)
          - Content-Factory (visual assets available for branding)

        Args:
            brief: Completed design brief dict.

        Returns:
            Dispatch result dict.
        """
        result = {
            "brief_id": brief["brief_id"],
            "brief_type": brief["brief_type"],
            "dispatched_to": [],
            "errors": [],
        }

        title = brief.get("title") or brief.get("name") or brief.get("topic", "Design Asset")
        dims = brief.get("dimensions", {})
        brief_type = brief.get("brief_type", "unknown")
        generated_image = brief.get("generated_image", {})

        # Include image info in dispatch metadata
        img_info = ""
        if generated_image:
            img_info = (
                f"Image generated: {generated_image.get('filename', '')} "
                f"({generated_image.get('width', '?')}x{generated_image.get('height', '?')}px, "
                f"{generated_image.get('size_formatted', '')})"
            )

        # Paths
        inbox_base = BUSINESS_DIR / "Department-Communication" / "inbox"

        # Build and write directive to a department's inbox
        def _write_directive(department: str, decision_id: str, decision_type: str, action: str):
            directive = {
                "directive_id": f"DIR-{decision_id}-{department[:8].upper()}",
                "issued_at": _now_iso(),
                "priority": "normal",
                "action": action,
                "recipient_department": department,
                "department_label": department.replace("-", " "),
                "reasoning": f"Design pipeline completed brief '{brief['brief_id']}' for '{title}'",
                "evidence_sources": [],
                "source_decision_id": decision_id,
                "dispatch_id": f"DSN-{_short_id().upper()}",
                "due_by": "",
                "metadata": {
                    "brief_id": brief["brief_id"],
                    "brief_type": brief_type,
                    "product_title": title,
                    "dimensions": f"{dims.get('width', '?')}x{dims.get('height', '?')}px",
                    "image_path": generated_image.get("path", "") if generated_image else "",
                },
            }
            dept_inbox = inbox_base / department
            dept_inbox.mkdir(parents=True, exist_ok=True)
            filepath = dept_inbox / f"{directive['directive_id']}.json"
            filepath.write_text(
                json.dumps(directive, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            return str(filepath)

        try:
            _write_directive(
                "Product",
                brief["brief_id"],
                "design_complete",
                f"Design brief '{brief['brief_id']}' for '{title}' is complete. "
                f"Specifications: {dims.get('width', '?')}x{dims.get('height', '?')}px, "
                f"ratio {dims.get('ratio', 'auto')}, safe zone {dims.get('safe_zone', 'N/A')}px. "
                f"Ready for product integration.",
            )
            result["dispatched_to"].append("Product")
        except Exception as exc:
            result["errors"].append(f"Product notification failed: {exc}")

        try:
            _write_directive(
                "Content-Factory",
                f"{brief['brief_id']}-CF",
                "brief_ready",
                f"Design assets available for '{title}'. "
                f"Canvas: {dims.get('width', '?')}x{dims.get('height', '?')}px "
                f"({dims.get('ratio', 'auto')}), brand colors applied per Calm Mind Blueprint. "
                f"Use these specs for marketing creatives and social graphics.",
            )
            result["dispatched_to"].append("Content-Factory")
        except Exception as exc:
            result["errors"].append(f"Content-Factory notification failed: {exc}")

        return result


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Design Pipeline — Automated Design Brief Engine"
    )
    parser.add_argument("--mode", choices=["cover", "social", "asset", "inbox", "list", "stats", "dispatch"],
                        default="cover", help="Operation mode")
    parser.add_argument("--title", type=str, default="",
                        help="Product title (for cover briefs)")
    parser.add_argument("--subtitle", type=str, default="",
                        help="Subtitle (for cover briefs)")
    parser.add_argument("--product-type", type=str, default="ebook",
                        help="Product type (ebook, workbook, etc.)")
    parser.add_argument("--topic", type=str, default="",
                        help="Content topic (for social briefs)")
    parser.add_argument("--platform", type=str, default="instagram",
                        help="Social platform (instagram, pinterest, tiktok, etc.)")
    parser.add_argument("--asset-type", type=str, default="logo_horizontal",
                        help="Asset type (logo_horizontal, email_header, banner, etc.)")
    parser.add_argument("--brief-id", type=str, default="",
                        help="Brief ID to dispatch (for --mode dispatch)")
    parser.add_argument("--generate-images", action="store_true",
                        help="Also generate actual images via Pollinations AI alongside briefs")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()
    pipeline = DesignPipeline(auto_generate_images=args.generate_images)

    if args.mode == "list":
        briefs = pipeline.list_briefs()
        if args.json:
            print(json.dumps(briefs, indent=2))
        else:
            print(f"\nDesign Briefs ({len(briefs)}):")
            for b in briefs:
                print(f"  [{b['brief_type'].upper()}] {b['title'][:50]:<50} [{b['status']}]")
            if not briefs:
                print("  (no briefs generated yet)")
        sys.exit(0)

    if args.mode == "stats":
        stats = pipeline.get_stats()
        if args.json:
            print(json.dumps(stats, indent=2))
        else:
            print(f"\n[STATS] Design Pipeline Statistics")
            print(f"  Total briefs: {stats['total_briefs_generated']}")
            print(f"  This session: {stats['briefs_this_session']}")
            print(f"  By type: covers={stats['by_type']['cover']}, "
                  f"social={stats['by_type']['social']}, "
                  f"assets={stats['by_type']['asset']}")
        sys.exit(0)

    if args.mode == "inbox":
        results = pipeline.process_inbox()
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            print(f"\nProcessed {len(results)} directive(s) from Design inbox:")
            for r in results:
                status = r.get("status", r.get("error", "unknown"))
                brief_id = r.get("brief_id", "")
                print(f"  [{status.upper()}] {brief_id} — {r.get('message', '')}")
        sys.exit(0)

    if args.mode == "dispatch":
        if not args.brief_id:
            print("[WARN] --brief-id is required for dispatch mode")
            sys.exit(1)
        brief = None
        for directory in [BRIEFS_DIR, SOCIAL_DIR, ASSETS_DIR]:
            candidate = directory / f"{args.brief_id}.json"
            if candidate.exists():
                brief = json.loads(candidate.read_text(encoding="utf-8"))
                break
        if not brief:
            print(f"[WARN] Brief '{args.brief_id}' not found")
            sys.exit(1)
        result = pipeline.dispatch_brief(brief)
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(f"\n[OK] Dispatched brief '{result['brief_id']}' to:")
            for dep in result["dispatched_to"]:
                print(f"  -> {dep}")
            for err in result["errors"]:
                print(f"  [ERR] {err}")
        sys.exit(0)

    if args.mode == "cover":
        if not args.title:
            args.title = "Untitled Product"
        result = pipeline.generate_cover_brief(
            title=args.title,
            subtitle=args.subtitle,
            product_type=args.product_type,
        )

    elif args.mode == "social":
        if not args.topic:
            args.topic = args.title or "Wellness Tip"
        result = pipeline.generate_social_brief(
            topic=args.topic,
            platform=args.platform,
        )

    elif args.mode == "asset":
        result = pipeline.generate_asset_brief(
            asset_type=args.asset_type,
            name=args.title or "Brand Asset",
            description=args.topic or args.subtitle,
        )

    else:
        parser.print_help()
        sys.exit(0)

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        dims = result["dimensions"]
        img_info = result.get("generated_image", {})
        print(f"\n[OK] {result['brief_type'].replace('_', ' ').title()} Brief Generated")
        print(f"  ID: {result['brief_id']}")
        print(f"  Title: {result.get('title', result.get('name', result.get('topic', '')))}")
        print(f"  Canvas: {dims['width']}×{dims['height']}px ({dims['ratio']})")
        print(f"  Safe Zone: {dims.get('safe_zone', 'N/A')}px")
        print(f"  Status: {result['status']}")
        if img_info:
            print(f"  Image: {img_info['filename']} ({img_info['width']}x{img_info['height']}, {img_info['size_formatted']})")
            print(f"  Path:  {img_info['path']}")
        print()
