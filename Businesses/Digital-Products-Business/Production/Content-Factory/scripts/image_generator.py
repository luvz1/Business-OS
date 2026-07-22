"""Pollinations Image Generator — Brand-Enforced Content Production Pipeline.

Phase 4: Generates platform-optimized images using the Pollinations.ai API
with automatic brand enforcement from Design/brand_style.json.

Daily production quotas per platform (Phase 4a — BOS enforced):
  - Instagram:  1 carousel (3-5 images) + 2 single images (max 6 total images)
  - TikTok:     3 image posts
  - Pinterest:  4 pins (with brand CTA + Gumroad link)
  - Medium:     1 feature image
  - Bluesky:    1 optional image
  - YouTube:    1 thumbnail

Quota enforcement:
  Each platform has a daily cap. Once reached, generation is skipped with
  a warning. Quotas auto-reset daily. Use --force to override.

Usage:
    python scripts/image_generator.py --all                  # Full daily batch
    python scripts/image_generator.py --platform instagram   # Instagram only
    python scripts/image_generator.py --platform pinterest --count 4
    python scripts/image_generator.py --force                # Override quotas
    python scripts/image_generator.py --quota-status         # Show today's counts
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import requests

# ── Paths ──────────────────────────────────────────────────────────────────────
SCRIPTS_DIR = Path(__file__).resolve().parent
FACTORY_DIR = SCRIPTS_DIR.parent
PRODUCTION_DIR = FACTORY_DIR.parent
BUSINESS_DIR = PRODUCTION_DIR.parent
ROOT_DIR = BUSINESS_DIR.parent.parent

DESIGN_DIR = BUSINESS_DIR / "Design"
BRAND_STYLE_FILE = DESIGN_DIR / "brand_style.json"
BUSINESS_CONFIG_FILE = ROOT_DIR / "config.py"

OUTPUT_DIR = FACTORY_DIR / "output" / "images"
IMAGES_DIR = OUTPUT_DIR / "generated"
MANIFEST_DIR = OUTPUT_DIR / "manifests"

for d in [OUTPUT_DIR, IMAGES_DIR, MANIFEST_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Logging ────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="[IMAGE-GEN] %(asctime)s %(levelname)s %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("image_generator")


# ── Daily Quota Config (BOS Phase 4a) ──────────────────────────────────────────

DAILY_QUOTAS = {
    "instagram": {"carousel": 1, "single_images": 2, "max_total": 6},
    "tiktok": {"image_posts": 3, "max_total": 3},
    "pinterest": {"pins": 4, "max_total": 4},
    "medium": {"feature_images": 1, "max_total": 1},
    "bluesky": {"post_images": 1, "max_total": 1},
    "youtube": {"thumbnails": 1, "max_total": 1},
}

QUOTA_FILE = OUTPUT_DIR / ".quota_state.json"


class QuotaTracker:
    """Tracks daily image generation counts per platform.

    Persists to .quota_state.json. Auto-resets when the date changes.
    """

    def __init__(self, quotas: dict = None, quota_file: Path = QUOTA_FILE):
        self.quotas = quotas or DAILY_QUOTAS
        self.quota_file = quota_file
        self._state = self._load()

    # ── Public API ─────────────────────────────────────────────────────────

    def check(self, platform: str, count: int = 1) -> tuple[bool, str]:
        """Check if adding `count` images to `platform` stays within quota.

        Returns:
            (allowed, message) tuple.
        """
        if platform not in self.quotas:
            return True, ""

        platform_quota = self.quotas[platform]
        max_total = platform_quota.get("max_total", float("inf"))
        current_total = self._state["counts"].get(platform, 0)

        if current_total >= max_total:
            return False, (
                f"Quota reached for {platform}: {current_total}/{max_total} "
                f"images generated today. Use --force to override."
            )

        if current_total + count > max_total:
            actual = max_total - current_total
            return True, (
                f"Quota partial: only {actual}/{count} slots remaining for {platform}"
            )

        return True, ""

    def increment(self, platform: str, count: int = 1) -> dict:
        """Record `count` images generated for `platform` today.

        Returns current state dict for the platform.
        """
        today = self._today()
        self._state["date"] = today
        self._state["counts"][platform] = self._state["counts"].get(platform, 0) + count
        self._save()
        return {"platform": platform, "today_count": self._state["counts"][platform]}

    def status(self) -> dict:
        """Return today's quota status for all platforms."""
        today = self._today()
        if self._state["date"] != today:
            self._reset()
        return {
            "date": today,
            "counts": dict(self._state["counts"]),
            "quotas": self.quotas,
        }

    def reset(self) -> None:
        """Force reset today's counters."""
        self._reset()
        self._save()

    # ── Internal ──────────────────────────────────────────────────────────

    def _today(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def _load(self) -> dict:
        try:
            if self.quota_file.exists():
                data = json.loads(self.quota_file.read_text(encoding="utf-8"))
                if data.get("date") == self._today():
                    return data
        except (json.JSONDecodeError, OSError):
            pass
        return {"date": self._today(), "counts": {}}

    def _reset(self) -> None:
        self._state = {"date": self._today(), "counts": {}}

    def _save(self) -> None:
        self.quota_file.parent.mkdir(parents=True, exist_ok=True)
        self.quota_file.write_text(
            json.dumps(self._state, indent=2), encoding="utf-8",
        )


# ── Brand Enforcer ─────────────────────────────────────────────────────────────

class BrandEnforcer:
    """Loads Design/brand_style.json and enforces brand on every prompt.

    Every generated prompt is augmented with:
      - Brand color palette description (calm teal, soft sage, warm amber)
      - Imagery style keywords (warm lighting, calm atmosphere, minimal layout)
      - Negative prompts to avoid (clinical, dark, stock photo look)
      - Tone guidance aligned with brand voice
    """

    def __init__(self, brand_file: Path = BRAND_STYLE_FILE):
        self.brand_data = self._load_brand(brand_file)
        self._log_brand_state()

    # ── Public API ─────────────────────────────────────────────────────────

    def enforce(self, prompt: str, platform: str = "",
                tone: str = "educational") -> str:
        """Wrap a raw prompt with full brand enforcement.

        Appends style keywords, color palette, and avoid terms.  The result
        is a brand-compliant prompt ready for Pollinations.
        """
        palette = self._palette_description()
        style_keywords = self._style_keywords()
        avoid = self._avoid_terms()
        tone_desc = self._tone_guidance(tone)

        enriched = (
            f"{prompt}. "
            f"Style: {style_keywords}. "
            f"Color palette: {palette}. "
            f"{tone_desc} "
            f"Avoid: {avoid}. "
            f"Clean, professional composition."
        )
        return enriched.strip()

    def get_instagram_carousel_prompt(self, topic: str, slide_index: int,
                                       total_slides: int) -> str:
        """Generate a brand-enforced prompt for one carousel slide."""
        base = self._slide_base_prompt(topic, slide_index, total_slides)
        return self.enforce(base, platform="instagram", tone="educational")

    def get_pinterest_prompt(self, topic: str, pin_type: str = "product") -> str:
        """Generate a Pinterest pin prompt with text overlay guidance."""
        base = self._pin_base_prompt(topic, pin_type)
        return self.enforce(base, platform="pinterest", tone="aspirational")

    def get_single_image_prompt(self, topic: str, platform: str = "instagram",
                                 style: str = "educational") -> str:
        """Generate a brand-enforced prompt for a single image post."""
        return self.enforce(
            f"Calm, warm illustration about {topic}. "
            f"Soft natural lighting, serene atmosphere, minimalist composition.",
            platform=platform,
            tone=style,
        )

    def get_medium_feature_prompt(self, topic: str) -> str:
        """Generate a brand-enforced prompt for a Medium article feature image."""
        return self.enforce(
            f"Warm, editorial illustration about {topic}. "
            f"Clean composition with soft teal and warm neutral tones. "
            f"Professional, blog-worthy aesthetic, peaceful atmosphere.",
            platform="medium",
            tone="educational",
        )

    def get_youtube_thumbnail_prompt(self, topic: str, video_type: str = "short") -> str:
        """Generate a YouTube thumbnail prompt."""
        base = (
            f"Engaging, clickable YouTube thumbnail about {topic}. "
            f"Bold composition, warm amber accent, clean typography overlay. "
            f"Professional, curiosity-driven, high contrast but not aggressive."
        )
        return self.enforce(base, platform="youtube", tone="authority")

    # ── Internal Helpers ───────────────────────────────────────────────────

    def _load_brand(self, brand_file: Path) -> dict:
        """Load brand_style.json, returning defaults on failure."""
        try:
            if brand_file.exists():
                raw = brand_file.read_text(encoding="utf-8")
                data = json.loads(raw)
                logger.info("Brand style loaded from %s", brand_file)
                return data
            else:
                logger.warning("Brand style file not found at %s — using defaults", brand_file)
                return {}
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Failed to load brand style: %s — using defaults", exc)
            return {}

    def _log_brand_state(self) -> None:
        brand_name = self.brand_data.get("brand", {}).get("name", "defaults")
        logger.info("Brand enforcer active — brand: %s", brand_name)

    def _palette_description(self) -> str:
        vi = self.brand_data.get("visual_identity", {})
        cp = vi.get("color_palette", {})
        primary = cp.get("primary", {})
        accent = cp.get("accent", {})
        neutral = cp.get("neutral", {})

        parts = []
        if primary:
            parts.append(f"primary {primary.get('calm_teal', '#4A9E8E')} teal")
            parts.append(f"{primary.get('soft_sage', '#8CBEB2')} sage green")
        if accent:
            parts.append(f"accent {accent.get('warm_amber', '#E8A87C')} warm amber")
        if neutral:
            parts.append(f"background {neutral.get('off_white', '#F7F5F0')} warm off-white")
        return ", ".join(parts) if parts else "calm teal and warm neutral palette"

    def _style_keywords(self) -> str:
        vi = self.brand_data.get("visual_identity", {})
        guidelines = self.brand_data.get("media_prompt_guidelines", {})
        image_patterns = guidelines.get("image_prompt_patterns", {})
        style_kw = image_patterns.get("style_keywords", [])
        fallback = ["warm lighting", "calm atmosphere", "soft teal tones",
                     "clean minimal layout", "warm neutrals background"]
        return ", ".join(style_kw) if style_kw else ", ".join(fallback)

    def _avoid_terms(self) -> str:
        vi = self.brand_data.get("visual_identity", {})
        imagery = vi.get("imagery_style", {})
        avoid = imagery.get("avoid", [])
        guidelines = self.brand_data.get("media_prompt_guidelines", {})
        image_patterns = guidelines.get("image_prompt_patterns", {})
        avoid_prompts = image_patterns.get("avoid_in_prompts", [])

        all_avoid = list(avoid) + list(avoid_prompts)
        deduped = list(dict.fromkeys(all_avoid))
        return "; ".join(deduped) if deduped else (
            "stock photography look, aggressive, dark, clinical white, "
            "cartoonish, fake smiling"
        )

    def _tone_guidance(self, tone: str) -> str:
        tone_matrix = self.brand_data.get("content_style", {}).get("tone_matrix", {})
        entry = tone_matrix.get(tone, {})
        example = entry.get("voice_example", "")
        if example:
            return f"Tone: {entry.get('tone', tone)}. {example}"
        return ""

    def _slide_base_prompt(self, topic: str, slide_index: int,
                           total_slides: int) -> str:
        """Build the base prompt for a carousel slide."""
        slide_labels = [
            "opening hook",
            "problem explanation",
            "science/evidence",
            "practical technique",
            "takeaway and CTA",
        ]
        label = slide_labels[slide_index] if slide_index < len(slide_labels) else f"slide {slide_index + 1}"
        return (
            f"Instagram carousel slide {slide_index + 1} of {total_slides}: {label} about {topic}. "
            f"Minimal text layout with ample negative space, single focal point."
        )

    def _pin_base_prompt(self, topic: str, pin_type: str) -> str:
        """Build the base prompt for a Pinterest pin."""
        pin_descriptions = {
            "product": f"Product showcase pin about {topic}. Marketable, clean product presentation. "
                       f"Include visual space for title text overlay.",
            "education": f"Educational infographic pin about {topic}. Clean information layout, "
                         f"numbered steps or key points visual.",
            "discovery": f"Discovery pin about {topic}. Eye-catching visual, curiosity-driven "
                         f"composition, warm atmospheric lighting.",
            "trust": f"Trust-building pin about {topic}. Warm, reassuring visual, "
                     f"authoritative yet approachable composition.",
        }
        return pin_descriptions.get(pin_type, pin_descriptions["discovery"])


# ── Pollinations Client ───────────────────────────────────────────────────────

class PollinationsClient:
    """HTTP client for the Pollinations.ai image generation API.

    Calls the public Pollinations API directly (no MCP dependency) so this
    script can run in any Python environment.
    """

    BASE_URL = "https://image.pollinations.ai/prompt"

    def __init__(self, output_dir: Path = IMAGES_DIR,
                 retry_count: int = 3, retry_delay_s: float = 2.0):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.retry_count = retry_count
        self.retry_delay_s = retry_delay_s
        self._session = requests.Session()
        self._session.headers.update({
            "User-Agent": "CalmMind-ImageGenerator/1.0",
        })

    def generate(self, prompt: str, width: int = 1024, height: int = 1024,
                 seed: Optional[int] = None, filename: Optional[str] = None,
                 quality: str = "medium") -> Optional[Path]:
        """Generate an image and save it locally.

        Args:
            prompt: The text prompt for image generation.
            width: Image width in pixels (default 1024).
            height: Image height in pixels (default 1024).
            seed: Random seed for reproducibility (optional).
            filename: Custom filename (without extension). Auto-generated if omitted.
            quality: Image quality ("low", "medium", "high", "hd").

        Returns:
            Path to the saved image file, or None on failure.
        """
        params = {
            "width": width,
            "height": height,
            "quality": quality,
        }
        if seed is not None:
            params["seed"] = seed

        url = f"{self.BASE_URL}/{requests.utils.quote(prompt)}"

        for attempt in range(1, self.retry_count + 1):
            try:
                logger.info("Generating image [%dx%d] attempt %d/%d: %s...",
                            width, height, attempt, self.retry_count, prompt[:60])
                resp = self._session.get(url, params=params, timeout=120)
                resp.raise_for_status()

                # Determine content type and extension
                content_type = resp.headers.get("Content-Type", "image/jpeg")
                ext = ".png" if "png" in content_type else ".jpg"

                fname = filename or f"img_{uuid.uuid4().hex[:12]}"
                file_path = self.output_dir / f"{fname}{ext}"
                file_path.write_bytes(resp.content)

                logger.info("Saved: %s (%d bytes)", file_path, len(resp.content))
                return file_path

            except requests.RequestException as exc:
                logger.warning("Attempt %d failed: %s", attempt, exc)
                if attempt < self.retry_count:
                    time.sleep(self.retry_delay_s * attempt)

        logger.error("All %d attempts failed for prompt: %s", self.retry_count, prompt[:80])
        return None

    def generate_batch(self, prompts: list[tuple[str, int, int]],
                       base_filename: str = "batch") -> list[dict]:
        """Generate multiple images in sequence.

        Args:
            prompts: List of (prompt, width, height) tuples.
            base_filename: Base name for generated files.

        Returns:
            List of result dicts: {prompt, path, success, width, height}
        """
        results = []
        for i, (prompt, w, h) in enumerate(prompts):
            fname = f"{base_filename}_{i + 1:02d}"
            path = self.generate(prompt, width=w, height=h, filename=fname)
            results.append({
                "prompt": prompt,
                "width": w,
                "height": h,
                "path": str(path) if path else None,
                "success": path is not None,
            })
            # Small delay between requests to respect rate limits
            if i < len(prompts) - 1:
                time.sleep(0.5)
        return results


# ── Image Generator ────────────────────────────────────────────────────────────

class ImageGenerator:
    """Orchestrates daily image production across all platforms.

    Coordinates BrandEnforcer + PollinationsClient to produce the full set
    of brand-compliant images needed for one day of operation.

    Quota enforcement: each platform has a daily cap (BOS Phase 4a).
    Use force=True to override quotas.
    """

    def __init__(self, brand_enforcer: Optional[BrandEnforcer] = None,
                 client: Optional[PollinationsClient] = None,
                 output_dir: Path = IMAGES_DIR,
                 quota_tracker: Optional[QuotaTracker] = None,
                 force: bool = False):
        self.brand = brand_enforcer or BrandEnforcer()
        self.client = client or PollinationsClient(output_dir=output_dir)
        self.output_dir = output_dir
        self.last_manifest: list[dict] = []
        self.quota = quota_tracker or QuotaTracker()
        self.force = force

    # ── Quota Enforcement ────────────────────────────────────────────────

    def _quota_allowed(self, platform: str, count: int = 1) -> tuple[bool, str]:
        """Check if generation is allowed for platform under daily quota.

        Args:
            platform: Platform key.
            count: Number of images to generate.

        Returns:
            (allowed, message) tuple.
        """
        if self.force:
            return True, "force override"
        return self.quota.check(platform, count)

    def _quota_increment(self, platform: str, count: int = 1) -> None:
        """Record generated images against daily quota."""
        self.quota.increment(platform, count)

    def _today(self) -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # ── Instagram ─────────────────────────────────────────────────────────

    def generate_instagram_carousel(self, topic: str,
                                    slide_count: int = 4) -> list[dict]:
        """Generate an Instagram carousel (3-5 slides).

        Each slide gets a unique prompt (hook → problem → solution → CTA).
        Size: 1080×1080 (square) or 1080×1350 (portrait).
        Daily quota: 1 carousel per day.
        """
        allowed, msg = self._quota_allowed("instagram", slide_count)
        if not allowed:
            logger.warning("Skipping IG carousel: %s", msg)
            print(f"  [QUOTA] Skip Instagram carousel: {msg}")
            return []

        slide_count = max(3, min(slide_count, 5))
        results = []
        for i in range(slide_count):
            prompt = self.brand.get_instagram_carousel_prompt(topic, i, slide_count)
            path = self.client.generate(
                prompt, width=1080, height=1350,
                filename=f"instagram_carousel_{i + 1:02d}",
            )
            results.append({
                "platform": "instagram",
                "type": "carousel",
                "slide_index": i + 1,
                "slide_total": slide_count,
                "prompt": prompt,
                "path": str(path) if path else None,
                "width": 1080,
                "height": 1350,
                "success": path is not None,
            })
        if results:
            self._quota_increment("instagram", slide_count)
            self.last_manifest.extend(results)
        return results

    def generate_instagram_single(self, topic: str, count: int = 2) -> list[dict]:
        """Generate single Instagram image posts.

        Daily quota: 2 single images per day.
        """
        allowed, msg = self._quota_allowed("instagram", count)
        if not allowed:
            logger.warning("Skipping IG single images: %s", msg)
            print(f"  [QUOTA] Skip Instagram singles: {msg}")
            return []

        results = []
        styles = ["educational", "empathy", "conversational"]
        for i in range(count):
            style = styles[i % len(styles)]
            prompt = self.brand.get_single_image_prompt(
                topic, platform="instagram", style=style,
            )
            path = self.client.generate(
                prompt, width=1080, height=1350,
                filename=f"instagram_single_{i + 1:02d}",
            )
            results.append({
                "platform": "instagram",
                "type": "single",
                "index": i + 1,
                "prompt": prompt,
                "path": str(path) if path else None,
                "width": 1080,
                "height": 1350,
                "success": path is not None,
            })
        if results:
            self._quota_increment("instagram", len([r for r in results if r.get("success")]))
            self.last_manifest.extend(results)
        return results

    # ── TikTok ───────────────────────────────────────────────────────────

    def generate_tiktok_images(self, topic: str, count: int = 3) -> list[dict]:
        """Generate TikTok image posts (1080×1920 vertical).

        Daily quota: 3 image posts per day.
        """
        allowed, msg = self._quota_allowed("tiktok", count)
        if not allowed:
            logger.warning("Skipping TikTok images: %s", msg)
            print(f"  [QUOTA] Skip TikTok images: {msg}")
            return []

        results = []
        tones = ["educational", "urgent", "conversational"]
        for i in range(count):
            tone = tones[i % len(tones)]
            prompt = self.brand.enforce(
                f"Vertical TikTok image about {topic}. "
                f"Bold text-friendly composition, high visual impact, "
                f"warm atmosphere, calm aesthetic.",
                platform="tiktok",
                tone=tone,
            )
            path = self.client.generate(
                prompt, width=1080, height=1920,
                filename=f"tiktok_image_{i + 1:02d}",
            )
            results.append({
                "platform": "tiktok",
                "type": "image_post",
                "index": i + 1,
                "prompt": prompt,
                "path": str(path) if path else None,
                "width": 1080,
                "height": 1920,
                "success": path is not None,
            })
        if results:
            self._quota_increment("tiktok", len([r for r in results if r.get("success")]))
            self.last_manifest.extend(results)
        return results

    # ── Pinterest ─────────────────────────────────────────────────────────

    def generate_pinterest_pins(self, topic: str, count: int = 4) -> list[dict]:
        """Generate Pinterest pins with brand + CTA + product framing.

        Every pin includes:
          - Brand-enforced visual (colors, style, avoid terms)
          - Visual space for text overlay (product CTA, Gumroad link)
          - Keywords embedded in the prompt

        Size: 1000×1500 (2:3 portrait, Pinterest standard).
        Daily quota: 4 pins per day.
        """
        allowed, msg = self._quota_allowed("pinterest", count)
        if not allowed:
            logger.warning("Skipping Pinterest pins: %s", msg)
            print(f"  [QUOTA] Skip Pinterest pins: {msg}")
            return []

        pin_types = ["product", "education", "discovery", "trust"]
        gumroad_url = self._gumroad_url()

        results = []
        for i in range(count):
            pin_type = pin_types[i % len(pin_types)]
            prompt = self.brand.get_pinterest_prompt(topic, pin_type)
            path = self.client.generate(
                prompt, width=1000, height=1500,
                filename=f"pinterest_pin_{pin_type}_{i + 1:02d}",
            )
            results.append({
                "platform": "pinterest",
                "type": "pin",
                "pin_type": pin_type,
                "index": i + 1,
                "prompt": prompt,
                "path": str(path) if path else None,
                "width": 1000,
                "height": 1500,
                "success": path is not None,
                "metadata": {
                    "brand": self._brand_name(),
                    "cta": "Link in bio for the full blueprint",
                    "gumroad_url": gumroad_url,
                    "keywords": [topic, "digital products", "productivity",
                                 "business tools", "actionable guide"],
                },
            })
        if results:
            self._quota_increment("pinterest", len([r for r in results if r.get("success")]))
            self.last_manifest.extend(results)
        return results

    # ── Medium ────────────────────────────────────────────────────────────

    def generate_medium_feature(self, topic: str) -> list[dict]:
        """Generate a Medium article feature image (1200×630, 1.91:1).

        Daily quota: 1 feature image per day.
        """
        allowed, msg = self._quota_allowed("medium", 1)
        if not allowed:
            logger.warning("Skipping Medium feature image: %s", msg)
            print(f"  [QUOTA] Skip Medium feature image: {msg}")
            return []

        prompt = self.brand.get_medium_feature_prompt(topic)
        path = self.client.generate(
            prompt, width=1200, height=630,
            filename="medium_feature",
        )
        result = [{
            "platform": "medium",
            "type": "feature_image",
            "prompt": prompt,
            "path": str(path) if path else None,
            "width": 1200,
            "height": 630,
            "success": path is not None,
        }]
        if result[0]["success"]:
            self._quota_increment("medium", 1)
        self.last_manifest.extend(result)
        return result

    # ── Bluesky ───────────────────────────────────────────────────────────

    def generate_bluesky_image(self, topic: str) -> list[dict]:
        """Generate an optional Bluesky post image (1080×1080 square).

        Daily quota: 1 post image per day.
        """
        allowed, msg = self._quota_allowed("bluesky", 1)
        if not allowed:
            logger.warning("Skipping Bluesky image: %s", msg)
            print(f"  [QUOTA] Skip Bluesky image: {msg}")
            return []

        prompt = self.brand.enforce(
            f"Thought-provoking square image about {topic}. "
            f"Minimal composition, strong central focal point, "
            f"warm and calm atmosphere, quotable layout.",
            platform="bluesky",
            tone="conversational",
        )
        path = self.client.generate(
            prompt, width=1080, height=1080,
            filename="bluesky_image",
        )
        result = [{
            "platform": "bluesky",
            "type": "post_image",
            "prompt": prompt,
            "path": str(path) if path else None,
            "width": 1080,
            "height": 1080,
            "success": path is not None,
        }]
        if result[0]["success"]:
            self._quota_increment("bluesky", 1)
        self.last_manifest.extend(result)
        return result

    # ── YouTube Thumbnail ─────────────────────────────────────────────────

    def generate_youtube_thumbnail(self, topic: str,
                                    video_type: str = "short") -> list[dict]:
        """Generate a YouTube thumbnail (1280×720, 16:9).

        Daily quota: 1 thumbnail per day.
        """
        allowed, msg = self._quota_allowed("youtube", 1)
        if not allowed:
            logger.warning("Skipping YouTube thumbnail: %s", msg)
            print(f"  [QUOTA] Skip YouTube thumbnail: {msg}")
            return []

        prompt = self.brand.get_youtube_thumbnail_prompt(topic, video_type)
        path = self.client.generate(
            prompt, width=1280, height=720,
            filename=f"youtube_{video_type}_thumbnail",
        )
        result = [{
            "platform": "youtube",
            "type": "thumbnail",
            "video_type": video_type,
            "prompt": prompt,
            "path": str(path) if path else None,
            "width": 1280,
            "height": 720,
            "success": path is not None,
        }]
        if result[0]["success"]:
            self._quota_increment("youtube", 1)
        self.last_manifest.extend(result)
        return result

    # ── Full Daily Batch ──────────────────────────────────────────────────

    def generate_all(self, topic: str = "digital products and tools") -> list[dict]:
        """Generate the full daily image production batch.

        Per Phase 4a specs:
          - Instagram: 1 carousel (4 slides) + 2 single images = 6 images
          - TikTok:    3 image posts
          - Pinterest: 4 pins
          - Medium:    1 feature image
          - Bluesky:   1 optional image
          - YouTube:   1 thumbnail
          - Total:     16 images
        """
        all_results: list[dict] = []
        logger.info("=" * 60)
        logger.info("DAILY IMAGE PRODUCTION BATCH STARTING")
        logger.info("Topic: %s", topic)
        logger.info("=" * 60)

        # Instagram
        logger.info("\n--- Instagram Carousel ---")
        all_results.extend(self.generate_instagram_carousel(topic, slide_count=4))
        logger.info("\n--- Instagram Single Images ---")
        all_results.extend(self.generate_instagram_single(topic, count=2))

        # TikTok
        logger.info("\n--- TikTok Image Posts ---")
        all_results.extend(self.generate_tiktok_images(topic, count=3))

        # Pinterest
        logger.info("\n--- Pinterest Pins ---")
        all_results.extend(self.generate_pinterest_pins(topic, count=4))

        # Medium feature image
        logger.info("\n--- Medium Feature Image ---")
        all_results.extend(self.generate_medium_feature(topic))

        # Bluesky
        logger.info("\n--- Bluesky Image ---")
        all_results.extend(self.generate_bluesky_image(topic))

        # YouTube thumbnail
        logger.info("\n--- YouTube Thumbnail ---")
        all_results.extend(self.generate_youtube_thumbnail(topic, video_type="short"))

        # Summary
        success_count = sum(1 for r in all_results if r.get("success"))
        total_count = len(all_results)
        logger.info("\n" + "=" * 60)
        logger.info("DAILY BATCH COMPLETE: %d/%d images generated successfully",
                     success_count, total_count)
        logger.info("=" * 60)

        # Save manifest
        self._save_manifest(all_results, topic)

        return all_results

    # ── Manifest ──────────────────────────────────────────────────────────

    def _save_manifest(self, results: list[dict], topic: str) -> None:
        """Save the generation manifest to disk for downstream consumers."""
        date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        manifest = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "topic": topic,
            "date": date_str,
            "total_images": len(results),
            "successful": sum(1 for r in results if r.get("success")),
            "failed": sum(1 for r in results if not r.get("success")),
            "images": results,
        }
        manifest_path = MANIFEST_DIR / f"daily-manifest-{date_str}.json"
        manifest_path.write_text(
            json.dumps(manifest, indent=2, default=str),
            encoding="utf-8",
        )
        logger.info("Manifest saved: %s", manifest_path)

        # Also save a flat list for easy programmatic consumption
        flat_path = MANIFEST_DIR / f"daily-images-{date_str}.json"
        flat = [
            {
                "platform": r.get("platform"),
                "type": r.get("type"),
                "path": r.get("path"),
                "width": r.get("width"),
                "height": r.get("height"),
            }
            for r in results if r.get("success")
        ]
        flat_path.write_text(
            json.dumps(flat, indent=2, default=str),
            encoding="utf-8",
        )
        logger.info("Flat image list saved: %s", flat_path)

    # ── Helpers ───────────────────────────────────────────────────────────

    @staticmethod
    def _brand_name() -> str:
        try:
            data = json.loads(BRAND_STYLE_FILE.read_text(encoding="utf-8"))
            return data.get("brand", {}).get("name", "Brand Blueprint")
        except Exception:
            return "Brand Blueprint"

    @staticmethod
    def _gumroad_url() -> str:
        """Return the main Gumroad product URL from brand config."""
        try:
            data = json.loads(BRAND_STYLE_FILE.read_text(encoding="utf-8"))
            return data.get("brand", {}).get("urls", {}).get(
                "product", "https://blueprintstudios.gumroad.com/"
            )
        except Exception:
            return "https://blueprintstudios.gumroad.com/"


# ── CLI ────────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Pollinations Image Generator — Brand-Enforced Content Pipeline",
    )
    parser.add_argument(
        "--all", action="store_true",
        help="Generate full daily batch (Instagram, TikTok, Pinterest, Medium, Bluesky, YouTube)",
    )
    parser.add_argument(
        "--platform", choices=["instagram", "tiktok", "pinterest", "medium",
                                "bluesky", "youtube"],
        help="Target platform for image generation",
    )
    parser.add_argument(
        "--count", type=int, default=None,
        help="Number of images to generate (platform-specific default applied)",
    )
    parser.add_argument(
        "--topic", default="digital products and tools",
        help="Content topic for image prompts (default: digital products and tools)",
    )
    parser.add_argument(
        "--output", type=Path, default=IMAGES_DIR,
        help=f"Output directory (default: {IMAGES_DIR})",
    )
    parser.add_argument(
        "--manifest-only", action="store_true",
        help="Print the last manifest JSON and exit",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Show what would be generated without making API calls",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Bypass daily quota limits",
    )
    parser.add_argument(
        "--quota-status", action="store_true",
        help="Show today's generation quota counts and exit",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.manifest_only:
        date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        manifest_path = MANIFEST_DIR / f"daily-manifest-{date_str}.json"
        if manifest_path.exists():
            print(manifest_path.read_text(encoding="utf-8"))
        else:
            print(f"[]  # No manifest for today ({date_str})")
        return

    # Handle --quota-status first, before any generation
    if args.quota_status:
        quota = QuotaTracker()
        status = quota.status()
        print(f"Quota Status for {status['date']}:")
        print(f"{'Platform':<15} {'Today':>6} / {'Max':>6}")
        print("-" * 30)
        for platform, q in status["quotas"].items():
            current = status["counts"].get(platform, 0)
            max_total = q.get("max_total", "∞")
            bar = "█" * min(current, 20) + "░" * max(0, 20 - min(current, 20))
            print(f"{platform:<15} {current:>6} / {str(max_total):>6}  {bar}")
        return

    generator = ImageGenerator(output_dir=args.output, force=args.force)

    if args.dry_run:
        print(f"[DRY RUN] Would generate images for topic: '{args.topic}'")
        if args.all:
            print("  - Instagram: 1 carousel (4 slides) + 2 single images")
            print("  - TikTok: 3 image posts")
            print("  - Pinterest: 4 pins")
            print("  - Medium: 1 feature image")
            print("  - Bluesky: 1 image")
            print("  - YouTube: 1 thumbnail")
            print("  Total: 16 images")
        elif args.platform:
            counts = {"instagram": 6, "tiktok": 3, "pinterest": 4,
                       "medium": 1, "bluesky": 1, "youtube": 1}
            c = args.count or counts.get(args.platform, 1)
            print(f"  - {args.platform}: {c} images")
        else:
            print("  No platform specified. Use --all or --platform.")
        return

    if args.all:
        generator.generate_all(topic=args.topic)
    elif args.platform:
        platform_map = {
            "instagram": (generator.generate_instagram_carousel,
                          generator.generate_instagram_single),
            "tiktok": (generator.generate_tiktok_images,),
            "pinterest": (generator.generate_pinterest_pins,),
            "medium": (generator.generate_medium_feature,),
            "bluesky": (generator.generate_bluesky_image,),
            "youtube": (generator.generate_youtube_thumbnail,),
        }
        funcs = platform_map.get(args.platform, ())
        for func in funcs:
            if args.count and "count" in func.__code__.co_varnames:
                func(topic=args.topic, count=args.count)
            else:
                func(topic=args.topic)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
