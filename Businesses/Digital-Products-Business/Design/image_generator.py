"""Brand-Aware Image Generator — generates actual images from design briefs.

Wraps PollinationsClient with brand knowledge, platform-specific sizing,
and prompt engineering for the Blueprint Studios / calm wellness brand.

This is the integration layer between Design Pipeline design briefs (JSON)
and the Pollinations image generation API. Every method produces real
image files that can be used for product covers, social media, and assets.

Usage:
    from image_generator import ImageGenerator

    gen = ImageGenerator()

    # Product cover
    result = gen.generate_cover("Workbook", "Nervous System Regulation",
                                "Calming nature elements with teal tones")

    # Social media image
    result = gen.generate_social("instagram_post",
        "Quote: Your nervous system is not broken, it's protecting you")

    # Batch from design briefs
    results = gen.generate_from_briefs([brief_json, ...])
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Any, Optional

from pollinations_client import PollinationsClient

# ── Logging ─────────────────────────────────────────────────────────────────
logger = logging.getLogger("image_generator")


# ── Brand Visual Identity ───────────────────────────────────────────────────

BRAND_CONTEXT = (
    "calm, wellness, minimalist, teal and sage green color palette, "
    "soft natural lighting, clean design, premium feel, "
    "serene atmosphere, nature-inspired"
)

BRAND_COLORS = {
    "calm_teal": "#4A9E8E",
    "soft_sage": "#8CBEB2",
    "warm_amber": "#E8A87C",
    "soft_cream": "#F5F0E8",
    "deep_teal": "#2D6B5E",
    "dark_slate": "#2C3E50",
    "warm_white": "#FAF8F4",
}

# Platform-specific dimensions from design_pipeline.py
PLATFORM_DIMENSIONS: dict[str, tuple[int, int]] = {
    "instagram_post": (1080, 1080),
    "instagram_story": (1080, 1920),
    "pinterest_pin": (1000, 1500),
    "pinterest_idea": (1000, 1500),
    "facebook_post": (1200, 630),
    "linkedin_post": (1200, 627),
    "twitter_post": (1200, 675),
    "tiktok_video": (1080, 1920),
    "youtube_thumbnail": (1280, 720),
    "youtube_short": (1080, 1920),
    "email_header": (600, 200),
    "blog_header": (1200, 630),
    "product_cover": (850, 1100),
    "ebook_cover": (1200, 1800),
    "worksheet_page": (850, 1100),
}

# ── Cover Type ──────────────────────────────────────────────────────────────

COVER_STYLE_PROMPTS = {
    "workbook": (
        "Professional workbook cover design with clean layout, "
        "soft botanical or geometric pattern background, "
        "space for title text overlay, premium educational feel"
    ),
    "planner": (
        "Elegant planner cover with subtle grid or dot pattern, "
        "minimalist design with soft organic accents, "
        "clean spacious layout, lifestyle organization aesthetic"
    ),
    "checklist": (
        "Clean checklist cover design with simple icons, "
        "minimalist layout with checkmark motif, "
        "light airy background, practical actionable feel"
    ),
    "journal": (
        "Beautiful journal cover with gentle nature elements, "
        "soft watercolor or line art botanical accents, "
        "warm inviting design, reflective personal growth aesthetic"
    ),
    "prompt_pack": (
        "Creative prompt pack cover with inspiring visual elements, "
        "spark/lightbulb motif or abstract creative symbols, "
        "engaging design that suggests imagination and exploration"
    ),
    "printable": (
        "Clean printable design with organized layout, "
        "minimalist aesthetic with subtle decorative borders, "
        "functional yet beautiful design, easy-to-print feel"
    ),
    "canva_template": (
        "Modern Canva template showcase with clean grid layout, "
        "mockup-style presentation showing template variety, "
        "professional design tool aesthetic"
    ),
    "notion_template": (
        "Clean Notion template cover with organized database aesthetic, "
        "minimalist dashboard-style layout suggestion, "
        "productivity tool feel with structured elements"
    ),
    "digital_toolkit": (
        "Comprehensive toolkit cover with organized resource layout, "
        "collection-style presentation showing variety of tools, "
        "professional resource bundle aesthetic"
    ),
    "lead_magnet": (
        "Enticing lead magnet cover with promise-driven design, "
        "clean layout with value proposition focus, "
        "opt-in worthy design, professional freebie aesthetic"
    ),
    "course_outline": (
        "Professional course cover with structured learning aesthetic, "
        "educational design with progression elements, "
        "premium online course feel with clean typography layout"
    ),
    "guide": (
        "Beautiful guide cover with step-by-step implication, "
        "informative yet inviting design, "
        "educational aesthetic with clear visual hierarchy"
    ),
    "tracker": (
        "Clean tracker cover with simple metric visualization, "
        "progress-bar or chart motif, minimalist dashboard aesthetic, "
        "habit-tracking or goal-monitoring visual language"
    ),
    "cheat_sheet": (
        "Quick-reference cheat sheet cover with organized information layout, "
        "clean card-style design with icon accents, "
        "easy-to-scan visual hierarchy, reference tool aesthetic"
    ),
    "swipe_file": (
        "Professional swipe file cover with collection aesthetic, "
        "curated resource feel with varied content preview elements, "
        "valuable examples compilation visual language"
    ),
    "mini_guide": (
        "Concise mini-guide cover with focused educational design, "
        "quick-learning aesthetic with key insight preview, "
        "compact yet premium informational feel"
    ),
    "business_template": (
        "Professional business template cover with corporate aesthetic, "
        "clean structured layout with data visualization hints, "
        "executive-grade design, business tool feel"
    ),
}

# ── Generator ───────────────────────────────────────────────────────────────


class ImageGenerator:
    """Generates brand-aligned images using the Pollinations API.

    Wraps PollinationsClient with:
    - Brand colour context injection
    - Platform-specific sizing
    - Cover-type-specific prompt engineering
    - Design brief parsing and batch generation

    Args:
        client: Optional pre-configured PollinationsClient.
            Creates a default one if omitted.
        brand_context: Brand visual description for prompt enhancement.
    """

    def __init__(
        self,
        client: Optional[PollinationsClient] = None,
        brand_context: str = BRAND_CONTEXT,
    ):
        self.client = client or PollinationsClient()
        self.brand_context = brand_context

    # ── High-Level Generation ───────────────────────────────────────────────

    def generate_cover(
        self,
        cover_type: str,
        title: str,
        description: str = "",
        width: int = 850,
        height: int = 1100,
        model: Optional[str] = None,
        seed: Optional[int] = None,
        filename: Optional[str] = None,
    ) -> dict[str, Any]:
        """Generate a product cover image.

        Uses cover-type-specific style prompts and brand context to
        produce on-brand product imagery.

        Args:
            cover_type: One of the COVER_STYLE_PROMPTS keys
                (workbook, planner, checklist, journal, etc.)
            title: The product title (influences the prompt)
            description: Optional product description for detail
            width: Image width (default: 850 for product covers)
            height: Image height (default: 1100 for product covers)
            model: Pollinations model override
            seed: Random seed for reproducibility
            filename: Custom output filename

        Returns:
            Generation result dict with path, dimensions, size, etc.
        """
        prompt = self._build_cover_prompt(cover_type, title, description)
        if not filename:
            safe_title = "".join(
                c if c.isalnum() or c in " _-" else ""
                for c in title
            ).strip().replace(" ", "_")[:40]
            filename = f"cover_{cover_type}_{safe_title}.jpg"

        return self.client.generate_with_brand(
            prompt=prompt,
            brand_context=self.brand_context,
            width=width,
            height=height,
            model=model,
            seed=seed,
            filename=filename,
            subdir="covers",
        )

    def generate_social(
        self,
        platform_key: str,
        content_text: str,
        style: str = "quote",
        model: Optional[str] = None,
        seed: Optional[int] = None,
        filename: Optional[str] = None,
    ) -> dict[str, Any]:
        """Generate a social media image for a specific platform.

        Args:
            platform_key: One of PLATFORM_DIMENSIONS keys
                (instagram_post, pinterest_pin, tiktok_video, etc.)
            content_text: The post text or quote to visualise
            style: Visual style hint (quote, tip, fact, question, promo)
            model: Pollinations model override
            seed: Random seed for reproducibility
            filename: Custom output filename

        Returns:
            Generation result dict.
        """
        dims = PLATFORM_DIMENSIONS.get(platform_key, (1080, 1080))
        prompt = self._build_social_prompt(content_text, style, platform_key)
        if not filename:
            safe_text = "".join(
                c if c.isalnum() or c in " _-" else ""
                for c in content_text[:30]
            ).strip().replace(" ", "_")[:30]
            filename = f"social_{platform_key}_{safe_text}.jpg"

        return self.client.generate_with_brand(
            prompt=prompt,
            brand_context=self.brand_context,
            width=dims[0],
            height=dims[1],
            model=model,
            seed=seed,
            filename=filename,
            subdir=platform_key,
        )

    def generate_asset(
        self,
        asset_type: str,
        subject: str,
        width: int = 1200,
        height: int = 630,
        model: Optional[str] = None,
        seed: Optional[int] = None,
        filename: Optional[str] = None,
    ) -> dict[str, Any]:
        """Generate a brand asset image (background, icon, banner, etc.).

        Args:
            asset_type: Type of asset (background, banner, icon, pattern, texture)
            subject: Main subject description
            width: Image width
            height: Image height
            model: Pollinations model override
            seed: Random seed
            filename: Custom output filename

        Returns:
            Generation result dict.
        """
        prompt = self._build_asset_prompt(asset_type, subject)
        if not filename:
            safe_subject = "".join(
                c if c.isalnum() or c in " _-" else ""
                for c in subject[:30]
            ).strip().replace(" ", "_")[:30]
            filename = f"asset_{asset_type}_{safe_subject}.jpg"

        return self.client.generate_with_brand(
            prompt=prompt,
            brand_context=self.brand_context,
            width=width,
            height=height,
            model=model,
            seed=seed,
            filename=filename,
            subdir="assets",
        )

    # ── Design Brief Integration ─────────────────────────────────────────────

    def generate_from_brief(self, brief: dict) -> Optional[dict[str, Any]]:
        """Generate an image from a single design pipeline brief.

        Parses the brief structure produced by DesignPipeline and
        dispatches to the appropriate generation method.

        Args:
            brief: Design brief dict from design_pipeline.py output.
                Expected to have keys: type, title, description, platform, etc.

        Returns:
            Generation result dict, or None if brief type is unknown.
        """
        brief_type = brief.get("type", brief.get("brief_type", ""))
        title = brief.get("title", brief.get("name", ""))
        description = brief.get("description", brief.get("prompt", ""))

        if brief_type in COVER_STYLE_PROMPTS:
            return self.generate_cover(
                cover_type=brief_type,
                title=title,
                description=description,
                width=brief.get("width", 850),
                height=brief.get("height", 1100),
            )
        elif brief_type in PLATFORM_DIMENSIONS:
            return self.generate_social(
                platform_key=brief_type,
                content_text=description or title,
                style=brief.get("style", "quote"),
            )
        elif brief_type in ("asset", "background", "banner", "icon"):
            return self.generate_asset(
                asset_type=brief_type,
                subject=title,
                width=brief.get("width", 1200),
                height=brief.get("height", 630),
            )

        logger.warning("Unknown brief type: %s — falling back to direct generation", brief_type)
        if title or description:
            return self.client.generate_with_brand(
                prompt=description or title,
                brand_context=self.brand_context,
                width=brief.get("width", 1024),
                height=brief.get("height", 1024),
            )
        return None

    def generate_from_briefs(
        self, briefs: list[dict]
    ) -> list[dict[str, Any]]:
        """Generate images from multiple design briefs.

        Args:
            briefs: List of design brief dicts.

        Returns:
            List of generation result dicts (None entries filtered out).
        """
        results = []
        for brief in briefs:
            result = self.generate_from_brief(brief)
            if result:
                results.append(result)
                logger.info("Generated from brief: %s", result["filename"])
        return results

    # ── Batch Image Generation ──────────────────────────────────────────────

    def generate_batch(
        self,
        specs: list[dict],
    ) -> list[dict[str, Any]]:
        """Generate multiple images with varied parameters.

        Each spec can contain: type, title, description, platform,
        width, height, model, seed. Supports cover, social, and asset types.

        Args:
            specs: List of generation parameter dicts.

        Returns:
            List of generation result dicts.
        """
        results = []
        for spec in specs:
            spec_type = spec.get("type", "cover")
            try:
                if spec_type in COVER_STYLE_PROMPTS:
                    result = self.generate_cover(
                        cover_type=spec_type,
                        title=spec.get("title", ""),
                        description=spec.get("description", ""),
                        width=spec.get("width", 850),
                        height=spec.get("height", 1100),
                        model=spec.get("model"),
                        seed=spec.get("seed"),
                        filename=spec.get("filename"),
                    )
                elif spec_type in PLATFORM_DIMENSIONS or spec_type == "social":
                    platform = spec.get(
                        "platform", spec_type if spec_type in PLATFORM_DIMENSIONS else "instagram_post"
                    )
                    result = self.generate_social(
                        platform_key=platform,
                        content_text=spec.get("text", spec.get("description", "")),
                        style=spec.get("style", "quote"),
                        model=spec.get("model"),
                        seed=spec.get("seed"),
                        filename=spec.get("filename"),
                    )
                else:
                    result = self.generate_asset(
                        asset_type=spec_type,
                        subject=spec.get("title", spec.get("description", "")),
                        width=spec.get("width", 1200),
                        height=spec.get("height", 630),
                        model=spec.get("model"),
                        seed=spec.get("seed"),
                        filename=spec.get("filename"),
                    )
                results.append(result)
            except Exception as exc:
                results.append({
                    "error": str(exc),
                    "spec": spec.get("title", spec.get("type", "unknown")),
                })
                logger.error("Batch generation failed for %s: %s", spec.get("title", "unknown"), exc)

        return results

    # ── Prompt Construction ─────────────────────────────────────────────────

    def _build_cover_prompt(self, cover_type: str, title: str, description: str) -> str:
        """Build a detailed prompt for product cover generation."""
        style = COVER_STYLE_PROMPTS.get(
            cover_type,
            "Clean professional cover design, minimalist, elegant"
        )
        prompt = style
        if title:
            prompt += f", for a product titled '{title}'"
        if description:
            prompt += f", {description[:200]}"
        prompt += (
            ", book cover layout, vertical orientation, "
            "high resolution print quality, professional design"
        )
        return prompt

    def _build_social_prompt(self, content_text: str, style: str, platform: str) -> str:
        """Build a prompt for social media image generation."""
        # Style hints
        style_map = {
            "quote": (
                "elegant quote card design with beautiful typography space, "
                "soft gradient or textured background, inspirational aesthetic"
            ),
            "tip": (
                "useful tip card with clean icon or visual metaphor, "
                "easy-to-read layout, educational aesthetic"
            ),
            "fact": (
                "interesting fact card with data-inspired visual element, "
                "clean informative design, engaging layout"
            ),
            "question": (
                "curiosity-driven question card with thought-provoking visuals, "
                "engaging design with space for question text"
            ),
            "promo": (
                "clean promotional image with subtle call-to-action layout, "
                "professional marketing aesthetic, premium feel"
            ),
        }

        visual_style = style_map.get(style, style_map["quote"])
        platform_name = platform.replace("_", " ").title()
        prompt = (
            f"{visual_style}, for a {platform_name}, "
            f"suggested text overlay: '{content_text[:150]}'"
        )
        return prompt

    def _build_asset_prompt(self, asset_type: str, subject: str) -> str:
        """Build a prompt for brand asset generation."""
        asset_prompts = {
            "background": (
                f"Seamless pattern or gradient background, "
                f"{subject}, abstract or organic design, "
                f"light texture overlay, smooth soothing visual"
            ),
            "banner": (
                f"Wide banner design, {subject}, "
                f"clean professional layout, "
                f"space for text overlay on one side"
            ),
            "icon": (
                f"Clean simple icon design, {subject}, "
                f"flat vector style, transparent background feel, "
                f"minimalist symbol, single focal point"
            ),
            "pattern": (
                f"Seamless repeating pattern, {subject}, "
                f"subtle and elegant design, tileable texture, "
                f"light airy color palette"
            ),
            "texture": (
                f"Soft organic texture, {subject}, "
                f"subtle paper or fabric-like surface, "
                f"natural warm feel, gentle variegation"
            ),
        }

        return asset_prompts.get(
            asset_type,
            f"{subject}, clean professional design, brand-appropriate style"
        )

    # ── Status & Reporting ──────────────────────────────────────────────────

    def get_stats(self) -> dict[str, Any]:
        """Return generation statistics."""
        return self.client.get_stats()

    def list_images(self, subdir: str = "") -> list[dict[str, Any]]:
        """List all generated images."""
        return self.client.list_images(subdir)


# ── CLI ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Image Generator — Generate brand-aligned images"
    )
    parser.add_argument("--cover", type=str, default="",
                        help="Generate a product cover (workbook, planner, etc.)")
    parser.add_argument("--title", type=str, default="",
                        help="Product title for cover")
    parser.add_argument("--desc", type=str, default="",
                        help="Product description")
    parser.add_argument("--social", type=str, default="",
                        help="Platform key for social image")
    parser.add_argument("--text", type=str, default="",
                        help="Social post text or quote")
    parser.add_argument("--style", type=str, default="quote",
                        help="Social image style (quote, tip, fact, question, promo)")
    parser.add_argument("--width", type=int, default=0,
                        help="Image width (overrides default)")
    parser.add_argument("--height", type=int, default=0,
                        help="Image height (overrides default)")
    parser.add_argument("--model", type=str, default=None,
                        help="Model override")
    parser.add_argument("--seed", type=int, default=None,
                        help="Random seed")
    parser.add_argument("--from-brief", type=str, default="",
                        help="Path to a design brief JSON file")
    parser.add_argument("--batch", type=str, default="",
                        help="Path to batch JSON spec file")
    parser.add_argument("--stats", action="store_true",
                        help="Show generation statistics")
    parser.add_argument("--list", type=str, default="",
                        nargs="?", const="",
                        help="List generated images (optional subdir)")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()
    gen = ImageGenerator()

    if args.stats:
        stats = gen.get_stats()
        if args.json:
            print(json.dumps(stats, indent=2))
        else:
            print(f"\nImage Generator Statistics")
            print(f"  Total images:    {stats['total_images']}")
            print(f"  Total size:      {stats['total_size_formatted']}")
            print(f"  Models:          {', '.join(f'{m}={c}' for m, c in stats['models'].items())}")
            print(f"  Output dir:      {stats['output_dir']}")
        import sys
        sys.exit(0)

    if args.list is not None:
        subdir = args.list if args.list else ""
        images = gen.list_images(subdir)
        if args.json:
            print(json.dumps(images, indent=2))
        else:
            print(f"\nGenerated Images ({len(images)}):")
            for img in images:
                print(f"  {img['filename']:<50} {img['size_formatted']:>8}")
        import sys
        sys.exit(0)

    if args.from_brief:
        brief_path = Path(args.from_brief)
        if not brief_path.exists():
            print(f"[ERR] Brief file not found: {brief_path}")
            import sys
            sys.exit(1)
        brief = json.loads(brief_path.read_text(encoding="utf-8"))
        result = gen.generate_from_brief(brief)
        if result:
            if args.json:
                print(json.dumps(result, indent=2))
            else:
                print(f"\n[OK] Generated from brief: {result['filename']}")
                print(f"  Dimensions: {result['width']}x{result['height']}")
                print(f"  Size:       {result['size_formatted']}")
        else:
            print(f"[ERR] Could not generate from brief")
        import sys
        sys.exit(0)

    if args.batch:
        batch_path = Path(args.batch)
        if not batch_path.exists():
            print(f"[ERR] Batch file not found: {batch_path}")
            import sys
            sys.exit(1)
        specs = json.loads(batch_path.read_text(encoding="utf-8"))
        results = gen.generate_batch(specs)
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            success = sum(1 for r in results if "error" not in r)
            failed = sum(1 for r in results if "error" in r)
            print(f"\nBatch complete: {success} succeeded, {failed} failed")
            for r in results:
                if "error" in r:
                    print(f"  [ERR] {r['error']}")
                else:
                    print(f"  [OK]  {r['filename']:<50} {r['width']}x{r['height']}  {r['size_formatted']}")
        import sys
        sys.exit(0)

    if args.cover:
        w = args.width or 850
        h = args.height or 1100
        result = gen.generate_cover(
            cover_type=args.cover,
            title=args.title,
            description=args.desc,
            width=w, height=h,
            model=args.model, seed=args.seed,
        )
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"\n[OK] {args.cover.title()} cover generated: {result['filename']}")
            print(f"  Dimensions: {result['width']}x{result['height']}")
            print(f"  Size:       {result['size_formatted']}")
            print(f"  Path:       {result['path']}")
        import sys
        sys.exit(0)

    if args.social:
        w = args.width or 0
        h = args.height or 0
        result = gen.generate_social(
            platform_key=args.social,
            content_text=args.text,
            style=args.style,
            model=args.model, seed=args.seed,
        )
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"\n[OK] {args.social} image generated: {result['filename']}")
            print(f"  Dimensions: {result['width']}x{result['height']}")
            print(f"  Size:       {result['size_formatted']}")
            print(f"  Path:       {result['path']}")
        import sys
        sys.exit(0)

    parser.print_help()
