"""
renderer.py — Programmatic video renderer for TikTok Reel / Instagram video bundles.

Reads a script-draft or platform-bundle JSON and produces a 9:16 MP4 video
with gradient backgrounds, text overlays, transitions, and proper section timing.

Handles three input formats:
  1. Script-draft format  → "sections" array with type/text/duration_seconds
  2. Carousel-slide format → "slides" array with slide_number/type/text
  3. Bundle format         → top-level hook, body, cta, hashtags

Uses Pillow for frame rendering and moviepy + FFmpeg for video assembly.
"""

from __future__ import annotations

import json
import logging
import math
import os
import subprocess
import time
from pathlib import Path
from typing import Any, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont

logger = logging.getLogger(__name__)

# ── Constants ──────────────────────────────────────────────────────────────

WIDTH = 1080
HEIGHT = 1920
FPS = 30

# YouTube landscape dimensions
YOUTUBE_WIDTH = 1920
YOUTUBE_HEIGHT = 1080

# Platform → dimensions mapping
PLATFORM_DIMENSIONS: dict[str, tuple[int, int]] = {
    "tiktok": (1080, 1920),
    "instagram": (1080, 1920),
    "youtube_short": (1920, 1080),
    "youtube_longform": (1920, 1080),
    "youtube": (1920, 1080),
}

OUTPUT_DIR = Path("Businesses/Digital-Products-Business/Marketing/Production/output")

# ── Color Palettes ─────────────────────────────────────────────────────────

PALETTES: dict[str, dict[str, Any]] = {
    "calm": {
        "top_bg": (13, 27, 42),
        "bottom_bg": (27, 53, 80),
        "text": (255, 255, 255),
        "accent": (100, 180, 255),
        "shadow": (0, 0, 0),
    },
    "warm": {
        "top_bg": (62, 38, 18),
        "bottom_bg": (92, 62, 38),
        "text": (255, 255, 255),
        "accent": (255, 200, 120),
        "shadow": (40, 20, 10),
    },
    "brand": {
        "top_bg": (10, 22, 42),
        "bottom_bg": (28, 52, 84),
        "text": (255, 255, 255),
        "accent": (72, 149, 239),
        "shadow": (0, 0, 0),
    },
    "dark": {
        "top_bg": (5, 5, 15),
        "bottom_bg": (20, 20, 40),
        "text": (230, 230, 240),
        "accent": (120, 120, 200),
        "shadow": (0, 0, 0),
    },
}

SECTION_PALETTES: dict[str, str] = {
    "hook": "brand",
    "body": "calm",
    "cta": "warm",
    "cover": "brand",
}


# ── Font Resolution ────────────────────────────────────────────────────────

def _resolve_font(size: int) -> ImageFont.FreeTypeFont:
    """Find the best available TrueType font at a given size."""
    candidates = [
        "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\calibri.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\tahoma.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


# ── Background Generation ──────────────────────────────────────────────────

def _make_gradient(w: int, h: int, top_rgb: tuple, bot_rgb: tuple) -> Image.Image:
    """Render a vertical linear gradient image."""
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        r = int(top_rgb[0] + (bot_rgb[0] - top_rgb[0]) * t)
        g = int(top_rgb[1] + (bot_rgb[1] - top_rgb[1]) * t)
        b = int(top_rgb[2] + (bot_rgb[2] - top_rgb[2]) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return img


# ── Text Layout ────────────────────────────────────────────────────────────

def _wrap_text(draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont,
               max_width: int) -> list[str]:
    """Wrap text to fit within max_width pixels."""
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        w = bbox[2] - bbox[0]
        if w > max_width and current:
            lines.append(current)
            current = word
        else:
            current = test
    if current:
        lines.append(current)
    return lines


def _measure_lines(draw: ImageDraw.Draw, lines: list[str],
                   font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    """Return (max_width_px, total_height_px) for a list of wrapped lines."""
    max_w = 0
    total_h = 0
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        max_w = max(max_w, lw)
        total_h += lh + 4  # 4px line gap
    return max_w, total_h


# ── Frame Rendering ────────────────────────────────────────────────────────

def _render_frame(text: str, section_type: str, w: int = WIDTH,
                  h: int = HEIGHT) -> np.ndarray:
    """Render a single frame as a numpy array (H×W×3 uint8)."""
    palette_name = SECTION_PALETTES.get(section_type, "calm")
    pal = PALETTES[palette_name]

    # Background
    bg = _make_gradient(w, h, pal["top_bg"], pal["bottom_bg"])
    draw = ImageDraw.Draw(bg)

    # Font selection
    body_size = 54
    if section_type in ("hook", "cover"):
        body_size = 60
    elif section_type == "cta":
        body_size = 48

    font = _resolve_font(body_size)

    # ── Decorative accent line (top) ──
    accent_y1 = int(h * 0.06)
    bar_w = 160
    bar_x = (w - bar_w) // 2
    draw.rectangle([bar_x, accent_y1, bar_x + bar_w, accent_y1 + 3], fill=pal["accent"])

    # ── Section label ──
    label = section_type.upper().replace("_", " ")
    label_font = _resolve_font(22)
    label_bbox = draw.textbbox((0, 0), label, font=label_font)
    lx = (w - (label_bbox[2] - label_bbox[0])) // 2
    draw.text((lx, accent_y1 + 14), label, font=label_font, fill=pal["accent"])

    # ── Main content ──
    margin = 80
    content_w = w - 2 * margin

    lines = _wrap_text(draw, text, font, content_w)
    _, total_h = _measure_lines(draw, lines, font)
    line_h = total_h // max(len(lines), 1)
    line_gap = max(line_h + 4, body_size + 8)

    start_y = (h - total_h) // 2

    # Draw each line with drop shadow
    shadow_off = 3
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        lw = bbox[2] - bbox[0]
        x = (w - lw) // 2
        y = start_y + i * (body_size + 8)

        # Shadow
        draw.text((x + shadow_off, y + shadow_off), line, font=font,
                  fill=pal["shadow"])
        # Main text
        draw.text((x, y), line, font=font, fill=pal["text"])

    # ── Emoji / icon for hook sections ──
    if section_type == "hook":
        emoji_font = _resolve_font(48)
        emoji = "🧠"
        eb = draw.textbbox((0, 0), emoji, font=emoji_font)
        ex = (w - (eb[2] - eb[0])) // 2
        ey = int(h * 0.14)
        draw.text((ex, ey), emoji, font=emoji_font, fill=pal["accent"])

    # ── Bottom accent line ──
    accent_y2 = int(h * 0.94)
    draw.rectangle([bar_x, accent_y2, bar_x + bar_w, accent_y2 + 2], fill=pal["accent"])

    return np.array(bg, dtype=np.uint8)


# ── Moviepy Video Assembly ────────────────────────────────────────────────

def _build_clip(text: str, section_type: str, duration: float,
                w: int = WIDTH, h: int = HEIGHT) -> Any:
    """Create a moviepy ImageClip for one section."""
    from moviepy import ImageClip

    frame = _render_frame(text, section_type, w, h)
    clip = ImageClip(frame, duration=duration).with_fps(FPS)
    return clip


def _crossfade_chain(clips: list) -> Any:
    """Concatenate clips with optional crossfade transitions."""
    from moviepy import concatenate_videoclips

    if not clips:
        raise ValueError("No clips to concatenate")

    if len(clips) == 1:
        return clips[0]

    return concatenate_videoclips(clips, method="compose")


# ── Main Render Functions ─────────────────────────────────────────────────

def render_sections(sections: list[dict], output_path: Path,
                    w: Optional[int] = None, h: Optional[int] = None,
                    platform: str = "tiktok") -> Path:
    """Render a list of sections (from script-draft format) to an MP4.

    Each section dict must have 'type', 'text', and optionally 'duration_seconds'.
    """
    # Resolve dimensions from platform if not explicitly provided
    if w is None or h is None:
        dims = PLATFORM_DIMENSIONS.get(platform, (WIDTH, HEIGHT))
        w = w or dims[0]
        h = h or dims[1]

    clips = []
    for sec in sections:
        text = sec.get("text", "").strip()
        if not text:
            logger.warning("Empty section '%s' — skipping", sec.get("type", "?"))
            continue

        sec_type = sec.get("type", "body")
        duration = max(3.0, min(float(sec.get("duration_seconds", 5)), 30.0))

        try:
            clip = _build_clip(text, sec_type, duration, w, h)
            clips.append(clip)
        except Exception as exc:
            logger.error("Failed to build clip for section '%s': %s", sec_type, exc)
            continue

    if not clips:
        raise RuntimeError("No clips could be rendered — nothing to output")

    logger.info("Assembling %d clips → %s", len(clips), output_path.name)

    final = _crossfade_chain(clips)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    final.write_videofile(
        str(output_path),
        fps=FPS,
        codec="libx264",
        audio=False,
        preset="medium",
        bitrate="4000k",
        logger=None,
    )

    # Cleanup
    final.close()
    for c in clips:
        c.close()

    return output_path


def render_from_script(script_data: dict, output_path: Optional[Path] = None,
                       platform: str = "tiktok") -> Path:
    """Render from a script-draft JSON dict.

    Handles both:
      - Sections format  (script_data['sections'] → list of section dicts)
      - Slides format    (script_data['slides'] → list of slide dicts)

    Dimensions are auto-selected based on platform (9:16 for TikTok/Instagram,
    16:9 for YouTube).
    """
    # Resolve platform dimensions
    dims = PLATFORM_DIMENSIONS.get(platform, (WIDTH, HEIGHT))
    plat_w, plat_h = dims

    sections = script_data.get("sections", [])

    # Convert slides → sections for carousel format
    if not sections and "slides" in script_data:
        slides = script_data["slides"]
        for slide in slides:
            sec_type = slide.get("type", "body")
            text = slide.get("text", "").strip()
            if not text:
                continue
            sections.append({
                "type": sec_type,
                "text": text,
                "duration_seconds": 4.0,
            })

    # Fallback for plain hook/body/cta bundles
    if not sections:
        hook = script_data.get("hook", "")
        body = script_data.get("body", "")
        cta = script_data.get("cta", "")
        hashtags = script_data.get("hashtags", [])

        if body:
            # Split long body into sub-sections (~200 chars each)
            body_parts = []
            words = body.split()
            chunk = ""
            for w in words:
                if len(chunk) + len(w) > 200 and chunk:
                    body_parts.append(chunk)
                    chunk = w
                else:
                    chunk = f"{chunk} {w}".strip()
            if chunk:
                body_parts.append(chunk)
        else:
            body_parts = []

        if hook:
            sections.append({"type": "hook", "text": hook, "duration_seconds": 5})
        for part in body_parts:
            sections.append({"type": "body", "text": part, "duration_seconds": 8})
        if cta:
            cta_text = cta
            if hashtags:
                cta_text += "\n\n" + " ".join(hashtags[:5])
            sections.append({"type": "cta", "text": cta_text, "duration_seconds": 5})

    if not sections:
        raise ValueError("No sections, slides, or content found in script data")

    if output_path is None:
        platform_folder = platform.replace("instagram", "instagram")
        output_path = OUTPUT_DIR / f"{platform}_{script_data.get('content_type', 'video')}_{script_data.get('script_id', 'render')}.mp4"

    return render_sections(sections, output_path, w=plat_w, h=plat_h, platform=platform)


def render_from_bundle(bundle_path: Path, output_path: Optional[Path] = None,
                       platform: str = "tiktok") -> Path:
    """Render a platform-bundle JSON file to MP4."""
    with open(bundle_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if output_path is None:
        content_type = data.get("content_type", "content")
        stem = bundle_path.stem.replace("platform-bundle-", "")
        output_path = OUTPUT_DIR / f"{stem}_{content_type}_{bundle_path.parent.parent.name[:8]}.mp4"

    return render_from_script(data, output_path, platform)


# ── Pipeline Integration ──────────────────────────────────────────────────

def render_asset(script_path: Path, output_dir: Optional[Path] = None) -> Path:
    """High-level entry point: detect format and render.

    Args:
        script_path: Path to a JSON file (script-draft, platform-bundle, carousel).
        output_dir: Where to write the MP4 (default: OUTPUT_DIR).

    Returns:
        Path to the rendered MP4 file.
    """
    with open(script_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    platform = data.get("platform", "tiktok")

    if output_dir is None:
        output_dir = OUTPUT_DIR

    content_type = data.get("content_type", "video")
    script_id = data.get("script_id", "render")
    output_path = output_dir / f"{platform}_{content_type}_{script_id}.mp4"

    return render_from_script(data, output_path=output_path, platform=platform)


def render_from_text(text: str, platform: str = "tiktok",
                     output_path: Optional[Path] = None) -> Path:
    """Simple entry point for daily_run.py pipeline — render a topic text to video.

    Constructs a minimal three-section script (hook → body → cta) from the
    supplied text and renders it with the correct dimensions for the platform.

    Args:
        text: Topic or descriptive text to render.
        platform: Target platform ('tiktok', 'instagram', 'youtube_short', etc.)
        output_path: Where to save the MP4. Auto-generated if None.

    Returns:
        Path to the rendered MP4 file.
    """
    dims = PLATFORM_DIMENSIONS.get(platform, (WIDTH, HEIGHT))
    plat_w, plat_h = dims

    # Build minimal script from text
    hook = text
    body = f"Learn more about {text}"
    cta = f"Follow for more on {text}"

    script_data = {
        "hook": hook,
        "body": body,
        "cta": cta,
    }

    if output_path is None:
        slug = text.lower().replace(" ", "_").replace("-", "_")[:40]
        platform_folder = platform.replace("_short", "").replace("_longform", "")
        output_path = OUTPUT_DIR / platform_folder / f"{platform}_{slug}_{int(time.time())}.mp4"

    return render_from_script(script_data, output_path=output_path, platform=platform)


# ── CLI ───────────────────────────────────────────────────────────────────

def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Render a video from a script-draft or platform-bundle JSON",
    )
    parser.add_argument("input", help="Path to JSON file (script-draft or bundle)")
    parser.add_argument("--output", "-o", default=None,
                        help="Output MP4 path (default: production output dir)")
    parser.add_argument("--platform", "-p", default=None,
                        help="Platform override (tiktok, instagram)")
    parser.add_argument("--info", action="store_true",
                        help="Show file info and exit")

    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"✗ File not found: {input_path}")
        raise SystemExit(1)

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    platform = args.platform or data.get("platform", "tiktok")
    sections = data.get("sections", [])
    slides = data.get("slides", [])

    if args.info:
        print(f"File:    {input_path}")
        print(f"Platform: {platform}")
        print(f"Sections: {len(sections)}")
        print(f"Slides:   {len(slides)}")
        if sections:
            total_dur = sum(s.get("duration_seconds", 5) for s in sections)
            print(f"Duration: {total_dur}s")
            for s in sections:
                print(f"  [{s.get('type','?')}] {s.get('duration_seconds',5)}s — {s.get('text','')[:60]}...")
        elif slides:
            total_dur = len(slides) * 4
            print(f"Duration: ~{total_dur}s (4s/slide)")
            for s in slides:
                print(f"  [{s.get('type','?')}] slide {s.get('slide_number','?')} — {s.get('text','')[:60]}...")
        return

    print(f"\n🎬 Rendering {platform} video from {input_path.name}...")
    start = time.time()

    try:
        if args.output:
            output_path = Path(args.output)
        else:
            output_path = render_asset(input_path)

        elapsed = time.time() - start
        size_mb = output_path.stat().st_size / (1024 * 1024)

        print(f"✅ Rendered in {elapsed:.1f}s")
        print(f"   Output: {output_path.resolve()}")
        print(f"   Size:   {size_mb:.1f} MB")
        print(f"   Res:    {WIDTH}×{HEIGHT} @ {FPS}fps")

    except Exception as exc:
        logger.exception("Render failed")
        print(f"✗ Render failed: {exc}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
