"""Pollinations.ai Image Generation Client.

Free, open AI image generation via pollinations.ai.
No API key required — uses a simple GET request.

Usage:
    from pollinations_client import PollinationsClient

    client = PollinationsClient()
    path = client.generate("calm ocean waves at sunset", width=1024, height=1024)
    path = client.generate(
        "cozy living room with soft lighting",
        output_dir="output/social",
        model="flux",
        seed=42,
    )

    # Batch generate for social media
    paths = client.generate_batch([
        {"prompt": "zen garden", "width": 1080, "height": 1080},
        {"prompt": "meditation scene", "width": 1080, "height": 1920},
    ])

CLI:
    python pollinations_client.py --prompt "calm ocean" --width 1024 --height 1024
    python pollinations_client.py --batch '[...]'
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

logger = logging.getLogger("pollinations")

# ── Defaults ──────────────────────────────────────────────────────────────────

DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 1024
DEFAULT_MODEL = "pollinations"  # "pollinations" or "flux"

__file__ = Path(__file__).resolve()
DEFAULT_OUTPUT_DIR = __file__.parent / "output"

POLLINATIONS_BASE = "https://image.pollinations.ai/prompt"

# ── Platform Image Specs ──────────────────────────────────────────────────────

PLATFORM_IMAGE_SPECS = {
    "instagram_square": {
        "width": 1080,
        "height": 1080,
        "label": "Instagram Post",
    },
    "instagram_portrait": {
        "width": 1080,
        "height": 1350,
        "label": "Instagram Portrait",
    },
    "instagram_story": {
        "width": 1080,
        "height": 1920,
        "label": "Instagram Story",
    },
    "pinterest_pin": {
        "width": 1000,
        "height": 1500,
        "label": "Pinterest Pin",
    },
    "pinterest_standard": {
        "width": 236,
        "height": 354,
        "label": "Pinterest Standard",
    },
    "tiktok_thumbnail": {
        "width": 1080,
        "height": 1920,
        "label": "TikTok Thumbnail",
    },
    "youtube_thumbnail": {
        "width": 1280,
        "height": 720,
        "label": "YouTube Thumbnail",
    },
    "facebook_post": {
        "width": 1200,
        "height": 630,
        "label": "Facebook Post",
    },
    "twitter_card": {
        "width": 1200,
        "height": 675,
        "label": "Twitter/X Card",
    },
    "linkedin_post": {
        "width": 1200,
        "height": 627,
        "label": "LinkedIn Post",
    },
    "ebook_cover": {
        "width": 1200,
        "height": 1800,
        "label": "Ebook Cover",
    },
    "workbook_cover": {
        "width": 1200,
        "height": 1550,
        "label": "Workbook Cover",
    },
    "lead_magnet": {
        "width": 1200,
        "height": 1800,
        "label": "Lead Magnet Cover",
    },
    "blog_header": {
        "width": 1200,
        "height": 600,
        "label": "Blog Header",
    },
    "og_image": {
        "width": 1200,
        "height": 630,
        "label": "OG Image",
    },
    "email_header": {
        "width": 600,
        "height": 200,
        "label": "Email Header",
    },
    "banner": {
        "width": 1920,
        "height": 600,
        "label": "Banner",
    },
    "square": {
        "width": 1024,
        "height": 1024,
        "label": "Square",
    },
    "landscape": {
        "width": 1920,
        "height": 1080,
        "label": "Landscape",
    },
    "portrait": {
        "width": 1080,
        "height": 1920,
        "label": "Portrait",
    },
}

# ── Brand Style Prefixes ──────────────────────────────────────────────────────
# These are injected before the user prompt to guide the AI toward Calm Mind
# Blueprint brand aesthetics.

BRAND_STYLE_PREFIXES = {
    "calm": "Calm, serene, soft lighting, pastel colors, minimalist, peaceful, ",
    "nature": "Nature-inspired, organic, earthy tones, soft greens and blues, gentle, ",
    "modern": "Clean, modern, minimalist, elegant, professional, warm, ",
    "luxury": "Elegant, refined, premium quality, sophisticated, warm tones, soft contrast, ",
    "meditation": "Meditative, zen-like, balanced, harmonious, soft gradients, centered, ",
}


class PollinationsClient:
    """Client for generating images via Pollinations.ai."""

    def __init__(
        self,
        default_output_dir: str | Path = "",
        default_model: str = "",
        timeout: int = 60,
    ):
        self.output_dir = Path(default_output_dir or DEFAULT_OUTPUT_DIR)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.default_model = default_model or DEFAULT_MODEL
        self.timeout = timeout
        self._session: requests.Session | None = None

    # ── Properties ──────────────────────────────────────────────────────────

    @property
    def session(self) -> requests.Session:
        if self._session is None:
            self._session = requests.Session()
            self._session.headers.update(
                {
                    "User-Agent": "Business-OS/1.0 (Pollinations Client)",
                }
            )
        return self._session

    # ── Core Generation ─────────────────────────────────────────────────────

    def generate(
        self,
        prompt: str,
        width: int = 0,
        height: int = 0,
        output_dir: str | Path = "",
        model: str = "",
        seed: int | None = None,
        brand_style: str = "",
        filename: str = "",
    ) -> Optional[Path]:
        """Generate a single image via Pollinations.ai.

        Args:
            prompt: The image description.
            width: Image width (default: DEFAULT_WIDTH).
            height: Image height (default: DEFAULT_HEIGHT).
            output_dir: Override output directory.
            model: Model name ("pollinations" or "flux").
            seed: Optional seed for reproducible results.
            brand_style: Optional brand style key from BRAND_STYLE_PREFIXES.
            filename: Optional custom filename (without extension).

        Returns:
            Path to the saved image, or None on failure.
        """
        # Resolve dimensions
        w = width or DEFAULT_WIDTH
        h = height or DEFAULT_HEIGHT

        # Build the prompt with optional brand style prefix
        full_prompt = prompt
        if brand_style and brand_style in BRAND_STYLE_PREFIXES:
            full_prompt = BRAND_STYLE_PREFIXES[brand_style] + prompt

        # Build the URL
        encoded = quote(full_prompt)
        url = f"{POLLINATIONS_BASE}/{encoded}"

        params: dict[str, object] = {
            "width": w,
            "height": h,
            "model": model or self.default_model,
        }
        if seed is not None:
            params["seed"] = seed

        # Attempt the request
        try:
            logger.info(
                "Generating image: prompt='%s' size=%dx%d model=%s",
                prompt[:60],
                w,
                h,
                params["model"],
            )
            resp = self.session.get(url, params=params, timeout=self.timeout)
            resp.raise_for_status()
        except requests.RequestException as exc:
            logger.error("Image generation failed: %s", exc)
            return None

        # Determine output path
        out_dir = Path(output_dir or self.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        if filename:
            stem = filename
        else:
            # Generate a deterministic filename from the prompt
            hash_suffix = hashlib.md5(prompt.encode()).hexdigest()[:8]
            safe_label = "".join(c if c.isalnum() or c in " -_" else "_" for c in prompt[:40]).strip()
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            stem = f"{safe_label}_{timestamp}_{hash_suffix}"

        output_path = out_dir / f"{stem}.png"

        # Save the image
        try:
            with open(output_path, "wb") as f:
                f.write(resp.content)
            logger.info("Saved image: %s (%d bytes)", output_path, len(resp.content))
            return output_path
        except OSError as exc:
            logger.error("Failed to save image: %s", exc)
            return None

    # ── Platform-specific Generation ────────────────────────────────────────

    def generate_for_platform(
        self,
        prompt: str,
        platform_key: str,
        output_dir: str | Path = "",
        model: str = "",
        seed: int | None = None,
        brand_style: str = "",
    ) -> Optional[Path]:
        """Generate an image sized for a specific platform.

        Args:
            prompt: The image description.
            platform_key: Key from PLATFORM_IMAGE_SPECS (e.g. "instagram_square").
            output_dir: Override output directory.
            model: Model name.
            seed: Optional seed.
            brand_style: Optional brand style key.

        Returns:
            Path to the saved image, or None.
        """
        spec = PLATFORM_IMAGE_SPECS.get(platform_key)
        if not spec:
            logger.warning("Unknown platform key: %s", platform_key)
            return None

        filename = f"{platform_key}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"

        return self.generate(
            prompt=prompt,
            width=spec["width"],
            height=spec["height"],
            output_dir=output_dir,
            model=model,
            seed=seed,
            brand_style=brand_style,
            filename=filename,
        )

    # ── Batch Generation ────────────────────────────────────────────────────

    def generate_batch(
        self,
        specs: list[dict],
        max_workers: int = 4,
    ) -> list[Optional[Path]]:
        """Generate multiple images concurrently.

        Each spec dict can contain:
            - prompt (required): str
            - width: int
            - height: int
            - output_dir: str | Path
            - model: str
            - seed: int | None
            - brand_style: str
            - filename: str
            - platform_key: str (alternative to width/height)

        Args:
            specs: List of generation spec dicts.
            max_workers: Max concurrent threads.

        Returns:
            List of output paths (None for failures).
        """
        results: list[Optional[Path]] = []

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = []
            for spec in specs:
                prompt = spec.get("prompt", "")
                if not prompt:
                    futures.append(None)
                    continue

                if "platform_key" in spec:
                    future = executor.submit(
                        self.generate_for_platform,
                        prompt=prompt,
                        platform_key=spec["platform_key"],
                        output_dir=spec.get("output_dir", ""),
                        model=spec.get("model", ""),
                        seed=spec.get("seed"),
                        brand_style=spec.get("brand_style", ""),
                    )
                else:
                    future = executor.submit(
                        self.generate,
                        prompt=prompt,
                        width=spec.get("width", 0),
                        height=spec.get("height", 0),
                        output_dir=spec.get("output_dir", ""),
                        model=spec.get("model", ""),
                        seed=spec.get("seed"),
                        brand_style=spec.get("brand_style", ""),
                        filename=spec.get("filename", ""),
                    )
                futures.append(future)

            for future in as_completed([f for f in futures if f is not None]):
                try:
                    results.append(future.result())
                except Exception as exc:
                    logger.error("Batch task failed: %s", exc)
                    results.append(None)

        return results

    # ── Brand Image Generation ──────────────────────────────────────────────

    def generate_brand_image(
        self,
        prompt: str,
        brand_style: str = "calm",
        platform_key: str = "square",
    ) -> Optional[Path]:
        """Generate a brand-consistent image in one call.

        Convenience wrapper that applies Calm Mind Blueprint branding.

        Args:
            prompt: The image description.
            brand_style: Brand style key ("calm", "nature", "modern", "luxury", "meditation").
            platform_key: Platform dimension key.

        Returns:
            Path to the saved image, or None.
        """
        return self.generate_for_platform(
            prompt=prompt,
            platform_key=platform_key,
            brand_style=brand_style,
        )


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Pollinations.ai Image Generation Client"
    )
    parser.add_argument("--prompt", type=str, default="",
                        help="Image description prompt")
    parser.add_argument("--width", type=int, default=0,
                        help="Image width")
    parser.add_argument("--height", type=int, default=0,
                        help="Image height")
    parser.add_argument("--model", type=str, default="",
                        help="Model (pollinations or flux)")
    parser.add_argument("--seed", type=int, default=None,
                        help="Random seed for reproducibility")
    parser.add_argument("--style", type=str, default="",
                        help="Brand style prefix (calm, nature, modern, luxury, meditation)")
    parser.add_argument("--platform", type=str, default="",
                        help="Platform key for preset dimensions")
    parser.add_argument("--output-dir", type=str, default="",
                        help="Output directory")
    parser.add_argument("--batch", type=str, default="",
                        help='JSON array of spec dicts for batch generation')
    parser.add_argument("--list-platforms", action="store_true",
                        help="List available platform specs")
    parser.add_argument("--list-styles", action="store_true",
                        help="List available brand styles")

    args = parser.parse_args()

    if args.list_platforms:
        print("\nAvailable Platform Specs:")
        for key, spec in PLATFORM_IMAGE_SPECS.items():
            print(f"  {key:<25} {spec['width']}x{spec['height']}  ({spec['label']})")
        return

    if args.list_styles:
        print("\nAvailable Brand Styles:")
        for key, prefix in BRAND_STYLE_PREFIXES.items():
            print(f"  {key:<15} {prefix}")
        return

    client = PollinationsClient()

    if args.batch:
        try:
            specs = json.loads(args.batch)
        except json.JSONDecodeError as exc:
            print(f"[ERROR] Invalid JSON for --batch: {exc}")
            return
        results = client.generate_batch(specs)
        success = sum(1 for r in results if r is not None)
        print(f"\nBatch complete: {success}/{len(results)} images generated")
        for r in results:
            print(f"  {'✅' if r else '❌'} {r if r else 'failed'}")
        return

    if not args.prompt:
        parser.print_help()
        return

    if args.platform:
        result = client.generate_for_platform(
            prompt=args.prompt,
            platform_key=args.platform,
            output_dir=args.output_dir,
            model=args.model,
            seed=args.seed,
            brand_style=args.style,
        )
    else:
        result = client.generate(
            prompt=args.prompt,
            width=args.width,
            height=args.height,
            output_dir=args.output_dir,
            model=args.model,
            seed=args.seed,
            brand_style=args.style,
        )

    if result:
        print(f"✅ Image saved: {result}")
    else:
        print("❌ Image generation failed")
        exit(1)


if __name__ == "__main__":
    main()
