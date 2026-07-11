"""Pollinations AI Image Client — Free text-to-image generation.

Uses the Pollinations.ai public API (https://image.pollinations.ai)
to generate images from text prompts. No API key required.

Supports:
  - Multiple models (flux, any-dark, etc.)
  - Custom dimensions (width/height)
  - Seed for reproducibility
  - Batch generation
  - Brand-aware prompt construction

Usage:
    from pollinations_client import PollinationsClient

    client = PollinationsClient()

    # Simple generation
    result = client.generate(
        prompt="A calm teal gradient background with geometric shapes",
        width=1024, height=1024,
    )
    # result = {"path": "...", "width": 1024, "height": 1024, "size_bytes": ...}

    # With brand context
    result = client.generate_with_brand(
        prompt="Wellness workbook cover with calming nature elements",
        brand_context="calm, teal, sage green, minimalist",
        width=850, height=1100,
    )
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import time
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import requests

# ── Logging ─────────────────────────────────────────────────────────────────
logger = logging.getLogger("pollinations_client")


# ── Constants ───────────────────────────────────────────────────────────────

POLLINATIONS_IMAGE_URL = "https://image.pollinations.ai/prompt"
DEFAULT_MODEL = "flux"
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 1024
REQUEST_TIMEOUT = 60  # seconds
MAX_RETRIES = 2

# Models known to work well with Pollinations
AVAILABLE_MODELS = {
    "flux": "Flux (default, high quality, general purpose)",
    "any-dark": "Dark/moody aesthetic variant",
}

# ── Client ──────────────────────────────────────────────────────────────────


class PollinationsClient:
    """Client for the Pollinations.ai image generation API.

    Args:
        output_dir: Directory to save generated images.
            Defaults to ``Design/output/images/``.
        default_model: Default model to use for generation.
        request_timeout: HTTP request timeout in seconds.
        max_retries: Number of retry attempts on failure.
    """

    def __init__(
        self,
        output_dir: Optional[Path] = None,
        default_model: str = DEFAULT_MODEL,
        request_timeout: int = REQUEST_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ):
        if output_dir is None:
            output_dir = Path(__file__).resolve().parent / "output" / "images"
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.default_model = default_model
        self.request_timeout = request_timeout
        self.max_retries = max_retries

        self.generation_history: list[dict] = []

    # ── Public API ──────────────────────────────────────────────────────────

    def generate(
        self,
        prompt: str,
        width: int = DEFAULT_WIDTH,
        height: int = DEFAULT_HEIGHT,
        model: Optional[str] = None,
        seed: Optional[int] = None,
        filename: Optional[str] = None,
        nologo: bool = True,
        private: bool = False,
        subdir: Optional[str] = None,
    ) -> dict[str, Any]:
        """Generate an image from a text prompt.

        Args:
            prompt: Text description of the desired image.
            width: Image width in pixels.
            height: Image height in pixels.
            model: Model to use (default: flux).
            seed: Random seed for reproducible results.
            filename: Custom filename (auto-generated if omitted).
            nologo: Whether to hide the Pollinations watermark.
            private: Whether to prevent caching of the image.
            subdir: Optional subdirectory under output_dir.

        Returns:
            Dict with keys: path, width, height, size_bytes, model, seed,
            prompt, url, generated_at.
        """
        model = model or self.default_model
        save_dir = self.output_dir
        if subdir:
            save_dir = save_dir / subdir
            save_dir.mkdir(parents=True, exist_ok=True)

        # Build the request URL
        url = self._build_url(prompt, width, height, model, seed, nologo, private)

        # Auto-generate filename if not provided
        if not filename:
            prompt_hash = hashlib.md5(prompt.encode()).hexdigest()[:10]
            filename = (
                f"{model}_{width}x{height}_{prompt_hash}_{int(time.time())}.jpg"
            )

        filepath = save_dir / filename

        # Fetch the image with retries
        image_data = self._fetch(url)
        if image_data is None:
            raise RuntimeError(
                f"Pollinations image generation failed after "
                f"{self.max_retries + 1} attempts for prompt: {prompt[:60]}..."
            )

        # Save to disk
        filepath.write_bytes(image_data)
        size_bytes = len(image_data)
        logger.info(
            "Generated image: %s (%dx%d, %s, %s)",
            filepath.name, width, height,
            _format_size(size_bytes), model,
        )

        result = {
            "path": str(filepath.resolve()),
            "filename": filepath.name,
            "width": width,
            "height": height,
            "size_bytes": size_bytes,
            "size_formatted": _format_size(size_bytes),
            "model": model,
            "seed": seed,
            "prompt": prompt,
            "url": url,
            "generated_at": _now_iso(),
        }
        self.generation_history.append(result)
        return result

    def generate_with_brand(
        self,
        prompt: str,
        brand_context: str = "",
        width: int = DEFAULT_WIDTH,
        height: int = DEFAULT_HEIGHT,
        model: Optional[str] = None,
        seed: Optional[int] = None,
        filename: Optional[str] = None,
        subdir: Optional[str] = None,
    ) -> dict[str, Any]:
        """Generate an image with brand-aware prompt enhancement.

        Prepends brand visual context to the prompt for consistent
        brand-aligned outputs.

        Args:
            prompt: Core image description.
            brand_context: Brand visual context string (e.g., colour palette,
                style keywords). Prepended to the prompt.
            width: Image width in pixels.
            height: Image height in pixels.
            model: Model to use.
            seed: Random seed.
            filename: Custom filename.
            subdir: Optional subdirectory.

        Returns:
            Dict with generated image metadata.
        """
        enhanced = self._build_branded_prompt(prompt, brand_context)
        return self.generate(
            prompt=enhanced,
            width=width,
            height=height,
            model=model,
            seed=seed,
            filename=filename,
            subdir=subdir,
        )

    # ── URL Construction ────────────────────────────────────────────────────

    def _build_url(
        self, prompt: str, width: int, height: int,
        model: str, seed: Optional[int] = None,
        nologo: bool = True, private: bool = False,
    ) -> str:
        """Build the Pollinations image API URL."""
        encoded = urllib.parse.quote(prompt)
        base = f"{POLLINATIONS_IMAGE_URL}/{encoded}"

        params: dict[str, Any] = {
            "width": width,
            "height": height,
            "model": model,
        }
        if seed is not None:
            params["seed"] = seed
        if nologo:
            params["nologo"] = "true"
        if private:
            params["private"] = "true"

        qs = urllib.parse.urlencode(params)
        return f"{base}?{qs}"

    # ── HTTP Fetch ──────────────────────────────────────────────────────────

    def _fetch(self, url: str) -> Optional[bytes]:
        """Fetch image data from the Pollinations API with retries."""
        last_error = None
        for attempt in range(self.max_retries + 1):
            try:
                response = requests.get(
                    url,
                    timeout=self.request_timeout,
                    headers={"User-Agent": "Business-OS/1.0"},
                )
                response.raise_for_status()
                content_type = response.headers.get("content-type", "")
                if "image" not in content_type:
                    logger.warning(
                        "Pollinations returned non-image content-type: %s "
                        "(attempt %d/%d)",
                        content_type, attempt + 1, self.max_retries + 1,
                    )
                    if attempt < self.max_retries:
                        time.sleep(1)
                        continue
                    return None
                return response.content

            except requests.RequestException as exc:
                last_error = exc
                logger.warning(
                    "Pollinations request failed (attempt %d/%d): %s",
                    attempt + 1, self.max_retries + 1, exc,
                )
                if attempt < self.max_retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue

        logger.error(
            "Pollinations fetch failed after %d attempts: %s",
            self.max_retries + 1, last_error,
        )
        return None

    # ── Prompt Enhancement ──────────────────────────────────────────────────

    @staticmethod
    def _build_branded_prompt(prompt: str, brand_context: str) -> str:
        """Enhance a prompt with brand visual context."""
        if not brand_context:
            return prompt
        return f"{brand_context}, {prompt}"

    # ── Batch Generation ────────────────────────────────────────────────────

    def generate_batch(
        self,
        specs: list[dict],
        subdir: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        """Generate multiple images from a list of spec dicts.

        Each spec dict can contain: prompt, width, height, model, seed,
        filename, brand_context, subdir.

        Args:
            specs: List of generation spec dicts.
            subdir: Default subdirectory (can be overridden per spec).

        Returns:
            List of result dicts. Failed generations are included with
            an ``error`` key.
        """
        results = []
        for i, spec in enumerate(specs):
            prompt = spec.get("prompt", "")
            if not prompt:
                results.append({"error": f"No prompt in spec #{i}", "index": i})
                continue

            try:
                if spec.get("brand_context"):
                    result = self.generate_with_brand(
                        prompt=prompt,
                        brand_context=spec["brand_context"],
                        width=spec.get("width", DEFAULT_WIDTH),
                        height=spec.get("height", DEFAULT_HEIGHT),
                        model=spec.get("model"),
                        seed=spec.get("seed"),
                        filename=spec.get("filename"),
                        subdir=spec.get("subdir", subdir),
                    )
                else:
                    result = self.generate(
                        prompt=prompt,
                        width=spec.get("width", DEFAULT_WIDTH),
                        height=spec.get("height", DEFAULT_HEIGHT),
                        model=spec.get("model"),
                        seed=spec.get("seed"),
                        filename=spec.get("filename"),
                        subdir=spec.get("subdir", subdir),
                    )
                results.append(result)
            except Exception as exc:
                results.append({
                    "error": str(exc),
                    "index": i,
                    "prompt": prompt[:80],
                })
                logger.error("Batch item %d failed: %s", i, exc)

        return results

    # ── Reporting ───────────────────────────────────────────────────────────

    def get_stats(self) -> dict[str, Any]:
        """Return client statistics."""
        total = len(self.generation_history)
        total_bytes = sum(r.get("size_bytes", 0) for r in self.generation_history)
        models: dict[str, int] = {}
        for r in self.generation_history:
            m = r.get("model", "unknown")
            models[m] = models.get(m, 0) + 1

        return {
            "total_images": total,
            "total_size_bytes": total_bytes,
            "total_size_formatted": _format_size(total_bytes),
            "models": models,
            "output_dir": str(self.output_dir),
            "recent": [
                {
                    "filename": r["filename"],
                    "size": r.get("size_formatted", ""),
                    "dimensions": f"{r['width']}x{r['height']}",
                }
                for r in self.generation_history[-5:]
            ],
        }

    def list_images(self, subdir: str = "") -> list[dict[str, Any]]:
        """List all generated images on disk."""
        search_dir = self.output_dir
        if subdir:
            search_dir = search_dir / subdir

        images = []
        for f in sorted(search_dir.glob("*.*g")):  # *.jpg, *.jpeg, *.png
            stat = f.stat()
            images.append({
                "filename": f.name,
                "path": str(f.resolve()),
                "size_bytes": stat.st_size,
                "size_formatted": _format_size(stat.st_size),
                "modified": datetime.fromtimestamp(
                    stat.st_mtime, tz=timezone.utc
                ).isoformat(),
            })
        return images


# ── Utilities ───────────────────────────────────────────────────────────────


def _format_size(bytes_: int) -> str:
    """Format byte size to human-readable string."""
    if bytes_ < 1024:
        return f"{bytes_} B"
    elif bytes_ < 1024 * 1024:
        return f"{bytes_ / 1024:.1f} KB"
    else:
        return f"{bytes_ / (1024 * 1024):.1f} MB"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ── CLI ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Pollinations AI Image Client — Generate images from text prompts"
    )
    parser.add_argument("--prompt", type=str, default="",
                        help="Image description prompt")
    parser.add_argument("--width", type=int, default=1024,
                        help="Image width (default: 1024)")
    parser.add_argument("--height", type=int, default=1024,
                        help="Image height (default: 1024)")
    parser.add_argument("--model", type=str, default="flux",
                        help="Model (flux, any-dark)")
    parser.add_argument("--seed", type=int, default=None,
                        help="Random seed for reproducibility")
    parser.add_argument("--brand", type=str, default="",
                        help="Brand context (calm, teal, minimalist, etc.)")
    parser.add_argument("--subdir", type=str, default="",
                        help="Subdirectory under output/images/")
    parser.add_argument("--list", action="store_true",
                        help="List generated images")
    parser.add_argument("--stats", action="store_true",
                        help="Show client statistics")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")
    parser.add_argument("--batch-file", type=str, default="",
                        help="Path to JSON file with batch spec array")
    parser.add_argument("--filename", type=str, default="",
                        help="Custom output filename")

    args = parser.parse_args()
    client = PollinationsClient()

    if args.list:
        images = client.list_images(args.subdir)
        if args.json:
            print(json.dumps(images, indent=2))
        else:
            print(f"\nGenerated Images ({len(images)}):")
            for img in images:
                print(f"  {img['filename']:<50} {img['size_formatted']:>8}  "
                      f"{img['dimensions'] if 'dimensions' in img else img['modified'][:10]}")
        import sys
        sys.exit(0)

    if args.stats:
        stats = client.get_stats()
        if args.json:
            print(json.dumps(stats, indent=2))
        else:
            print(f"\nPollinations Client Statistics")
            print(f"  Total images:    {stats['total_images']}")
            print(f"  Total size:      {stats['total_size_formatted']}")
            print(f"  Models:          {', '.join(f'{m}={c}' for m, c in stats['models'].items())}")
            print(f"  Output dir:      {stats['output_dir']}")
        import sys
        sys.exit(0)

    if args.batch_file:
        batch_path = Path(args.batch_file)
        if not batch_path.exists():
            print(f"[WARN] Batch file not found: {batch_path}")
            import sys
            sys.exit(1)
        specs = json.loads(batch_path.read_text(encoding="utf-8"))
        results = client.generate_batch(specs, subdir=args.subdir or None)
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            success = sum(1 for r in results if "error" not in r)
            failed = sum(1 for r in results if "error" in r)
            print(f"\nBatch complete: {success} succeeded, {failed} failed")
            for r in results:
                if "error" in r:
                    print(f"  [ERR] #{r['index']}: {r['error']}")
                else:
                    print(f"  [OK]  {r['filename']:<50} "
                          f"{r['width']}x{r['height']}  {r['size_formatted']}")
        import sys
        sys.exit(0)

    if not args.prompt:
        parser.print_help()
        import sys
        sys.exit(1)

    try:
        if args.brand:
            result = client.generate_with_brand(
                prompt=args.prompt,
                brand_context=args.brand,
                width=args.width,
                height=args.height,
                model=args.model,
                seed=args.seed,
                filename=args.filename or None,
                subdir=args.subdir or None,
            )
        else:
            result = client.generate(
                prompt=args.prompt,
                width=args.width,
                height=args.height,
                model=args.model,
                seed=args.seed,
                filename=args.filename or None,
                subdir=args.subdir or None,
            )

        if args.json:
            print(json.dumps(result, indent=2))
        else:
            w, h = result["width"], result["height"]
            print(f"\n[OK] Image generated: {result['filename']}")
            print(f"  Dimensions: {w}x{h}")
            print(f"  Size:       {result['size_formatted']}")
            print(f"  Model:      {result['model']}")
            print(f"  Path:       {result['path']}")

    except Exception as exc:
        print(f"[ERR] {exc}")
        import sys
        sys.exit(1)
