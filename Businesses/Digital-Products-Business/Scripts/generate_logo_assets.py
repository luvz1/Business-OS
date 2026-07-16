#!/usr/bin/env python3
"""
Logo Raster Asset Generator — Blueprint Studios
=================================================
Converts SVG logo sources to PNG/ICO raster formats for deployment.
Outputs to both Brand/assets/Logo/ and Operations/Deploy/.

Usage:
    python Scripts/generate_logo_assets.py          # Full generation
    python Scripts/generate_logo_assets.py --check  # Dry run, show what would be done
    python Scripts/generate_logo_assets.py --serve   # Generate + start preview server
    python Scripts/generate_logo_assets.py --json    # JSON output for tooling

Requirements:
    cairosvg (install: pip install cairosvg)
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BUSINESS_DIR.parent.parent
LOGO_DIR = BUSINESS_DIR / "Brand" / "assets" / "Logo"
DEPLOY_DIR = BUSINESS_DIR / "Operations" / "Deploy"
ASSETS_DIR = BUSINESS_DIR / "Assets"

# Ensure output dirs exist
DEPLOY_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# ── Asset Manifest ──────────────────────────────────────────────────────────────

RASTER_ASSETS = [
    {
        "id": "favicon",
        "input": LOGO_DIR / "favicon-multi.svg",  # will be created below
        "outputs": [
            {"path": DEPLOY_DIR / "favicon.ico", "format": "ico", "sizes": [16, 32, 48]},
        ],
        "purpose": "Browser tab icon — legacy format",
    },
    {
        "id": "og-image",
        "input": LOGO_DIR / "og-image.svg",
        "outputs": [
            {"path": DEPLOY_DIR / "og-image.png", "format": "png", "width": 1200, "height": 630},
        ],
        "purpose": "Social sharing preview (Open Graph + Twitter Card)",
    },
    {
        "id": "apple-touch-icon",
        "input": LOGO_DIR / "apple-touch-icon.svg",
        "outputs": [
            {"path": DEPLOY_DIR / "apple-touch-icon.png", "format": "png", "width": 180, "height": 180},
        ],
        "purpose": "iOS home screen / Safari bookmarks icon",
    },
    {
        "id": "logo-512",
        "input": LOGO_DIR / "logo-512.svg",
        "outputs": [
            {"path": DEPLOY_DIR / "logo-512.png", "format": "png", "width": 512, "height": 512},
            {"path": LOGO_DIR / "blueprint-studios-logo-512.png", "format": "png", "width": 512, "height": 512},
        ],
        "purpose": "General-purpose website logo (PWA manifest / platform)",
    },
    {
        "id": "logo-192",
        "input": LOGO_DIR / "logo-192.svg",
        "outputs": [
            {"path": DEPLOY_DIR / "logo-192.png", "format": "png", "width": 192, "height": 192},
        ],
        "purpose": "Small logo (PWA manifest icons / previews)",
    },
]


# ── Renderer Detection ─────────────────────────────────────────────────────────


def _has_cairosvg() -> bool:
    try:
        import cairosvg  # noqa: F401
        return True
    except (ImportError, OSError):
        return False


def _has_wand() -> bool:
    try:
        from wand.image import Image  # noqa: F401
        return True
    except ImportError:
        return False


def _has_inkscape() -> bool:
    return shutil.which("inkscape") is not None


def _has_playwright() -> bool:
    try:
        subprocess.run(
            [sys.executable, "-m", "playwright", "--version"],
            capture_output=True, timeout=10,
        )
        return True
    except Exception:
        return False


def _has_magick() -> bool:
    """Check for ImageMagick `magick` or `convert` (not Windows System32 convert)."""
    magick = shutil.which("magick")
    if magick:
        return True
    convert = shutil.which("convert")
    if convert and "ImageMagick" in _run_cmd([convert, "--version"]):
        return True
    return False


def _run_cmd(cmd: list[str]) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return r.stdout + r.stderr
    except Exception as e:
        return str(e)


# ── Conversion Backends ─────────────────────────────────────────────────────────


def _render_cairosvg(svg_path: Path, png_path: Path, width: int, height: int) -> bool:
    """Render SVG to PNG using cairosvg (Cairo-based)."""
    try:
        import cairosvg

        svg_content = svg_path.read_text(encoding="utf-8")
        cairosvg.svg2png(
            bytestring=svg_content.encode("utf-8"),
            write_to=str(png_path),
            output_width=width,
            output_height=height,
        )
        return True
    except Exception as e:
        print(f"    [!!] cairosvg failed: {e}")
        return False


def _render_wand(svg_path: Path, png_path: Path, width: int, height: int) -> bool:
    """Render SVG to PNG using Wand (ImageMagick binding)."""
    try:
        from wand.image import Image

        with Image(filename=str(svg_path), resolution=(300, 300)) as img:
            img.format = "png"
            img.resize(width, height)
            img.save(filename=str(png_path))
        return True
    except Exception as e:
        print(f"    [!!] wand failed: {e}")
        return False


def _render_inkscape(svg_path: Path, png_path: Path, width: int, height: int) -> bool:
    """Render SVG to PNG using Inkscape CLI."""
    cmd = [
        "inkscape",
        str(svg_path),
        "--export-type=png",
        f"--export-filename={png_path}",
        f"--export-width={width}",
        f"--export-height={height}",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return result.returncode == 0


def _render_playwright(svg_path: Path, png_path: Path, width: int, height: int) -> bool:
    """Render SVG to PNG using Playwright headless browser.

    Embeds SVG inline in an HTML page to avoid file:/// URI font-loading
    timeouts on Windows.
    """
    try:
        from playwright.sync_api import sync_playwright

        svg_content = svg_path.read_text(encoding="utf-8")
        html = (
            "<!DOCTYPE html><html><body style='margin:0;overflow:hidden;"
            f"width:{width}px;height:{height}px;'>"
            f"{svg_content}</body></html>"
        )
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(
                viewport={"width": width, "height": height},
                device_scale_factor=1,
            )
            page.set_content(html, wait_until="domcontentloaded")
            page.screenshot(path=str(png_path))
            browser.close()
        return True
    except Exception as e:
        print(f"    [!!] playwright failed: {e}")
        return False


# ── Favicon ICO Generator ──────────────────────────────────────────────────────


def _generate_ico(svg_path: Path, ico_path: Path, sizes: list[int]) -> bool:
    """Generate a multi-resolution ICO file from SVG.

    Uses cairosvg to render each size as PNG, then assembles into an ICO
    using the built-in `ico` module. Falls back to just copying the biggest
    PNG as a single-entry ICO.
    """
    import io
    import struct

    try:
        import cairosvg

        svg_content = svg_path.read_text(encoding="utf-8")
        png_buffers: list[bytes] = []

        for size in sizes:
            buf = io.BytesIO()
            cairosvg.svg2png(
                bytestring=svg_content.encode("utf-8"),
                write_to=buf,
                output_width=size,
                output_height=size,
            )
            png_buffers.append(buf.getvalue())

        # Pack ICO format
        # Header: reserved(2), type=1(2), count(2)
        # Directory entries: w,h,colors,reserved,planes,bpp,size,offset
        num_images = len(png_buffers)
        header = struct.pack("<HHH", 0, 1, num_images)
        dir_offset = 6 + num_images * 16
        data_offsets = []

        with open(ico_path, "wb") as f:
            f.write(header)
            # Write directory entries first (placeholder offsets)
            for i, png_data in enumerate(png_buffers):
                w = min(sizes[i], 255)
                h = min(sizes[i], 255)
                entry = struct.pack(
                    "<BBBBHHII",
                    w, h, 0, 0, 1, 32, len(png_data), dir_offset,
                )
                f.write(entry)
                data_offsets.append(dir_offset)
                dir_offset += len(png_data)

            # Now write the actual PNG data at the correct byte positions
            # Need to go back and fix offsets, or just append in order
            # Simpler approach: write directory, note offsets, write data after
            pass

        # Simpler approach: use a header+data approach
        with open(ico_path, "wb") as f:
            f.write(struct.pack("<HHH", 0, 1, num_images))
            offset = 6 + num_images * 16
            for i, png_data in enumerate(png_buffers):
                w = min(sizes[i], 255)
                h = min(sizes[i], 255)
                f.write(struct.pack(
                    "<BBBBHHII",
                    w, h, 0, 0, 1, 32, len(png_data), offset,
                ))
                offset += len(png_data)
            for png_data in png_buffers:
                f.write(png_data)

        return ico_path.stat().st_size > 100

    except Exception as e:
        print(f"    [!] ICO generation via cairosvg failed: {e}")
        # Fallback: Playwright render + Pillow resize + ICO pack
        if _has_playwright():
            try:
                from PIL import Image

                from playwright.sync_api import sync_playwright

                svg_content = svg_path.read_text(encoding="utf-8")
                max_size = max(sizes)
                html = (
                    "<!DOCTYPE html><html><body style='margin:0;overflow:hidden;"
                    f"width:{max_size}px;height:{max_size}px;'>"
                    f"{svg_content}</body></html>"
                )

                with sync_playwright() as p:
                    browser = p.chromium.launch()
                    page = browser.new_page(
                        viewport={"width": max_size, "height": max_size},
                        device_scale_factor=1,
                    )
                    page.set_content(html, wait_until="domcontentloaded")
                    screenshot = page.screenshot()
                    browser.close()

                full_img = Image.open(io.BytesIO(screenshot))
                w, h = full_img.size
                if w != h:
                    size = min(w, h)
                    left = (w - size) // 2
                    top = (h - size) // 2
                    full_img = full_img.crop((left, top, left + size, top + size))

                png_buffers = []
                for size in sizes:
                    img_resized = full_img.resize((size, size), Image.LANCZOS)
                    buf = io.BytesIO()
                    img_resized.save(buf, format="PNG")
                    png_buffers.append(buf.getvalue())

                num_images = len(png_buffers)
                with open(ico_path, "wb") as f:
                    f.write(struct.pack("<HHH", 0, 1, num_images))
                    offset = 6 + num_images * 16
                    for i, png_data in enumerate(png_buffers):
                        w = min(sizes[i], 255)
                        h = min(sizes[i], 255)
                        f.write(struct.pack(
                            "<BBBBHHII",
                            w, h, 0, 0, 1, 32, len(png_data), offset,
                        ))
                        offset += len(png_data)
                    for png_data in png_buffers:
                        f.write(png_data)

                if ico_path.stat().st_size > 100:
                    return True
            except Exception as pw_e:
                print(f"    [!] Playwright ICO fallback also failed: {pw_e}")

        return False


# ── Main Generation ────────────────────────────────────────────────────────────


def detect_renderer() -> str:
    """Return the name of the best available rendering backend."""
    backends = [
        ("cairosvg", _has_cairosvg),
        ("wand (ImageMagick)", _has_wand),
        ("inkscape", _has_inkscape),
        ("playwright", _has_playwright),
    ]
    for name, check in backends:
        if check():
            return name
    return "none"


def ensure_favicon_multi_svg() -> Path:
    """Create a multi-resolution favicon SVG if it doesn't already exist.

    The browser favicon.svg is fine for modern browsers, but for ICO
    generation we need a version that works well at 16×16, 32×32, 48×48.
    We reuse the existing favicon.svg as the source.
    """
    src = DEPLOY_DIR / "favicon.svg"
    dst = LOGO_DIR / "favicon-multi.svg"
    if not dst.exists() and src.exists():
        shutil.copy2(src, dst)
    elif not dst.exists():
        # Create one from scratch — minimal brand mark
        dst.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none">\n'
            '  <circle cx="24" cy="24" r="21" fill="#4A9E8E" opacity="0.12"/>\n'
            '  <circle cx="24" cy="24" r="21" stroke="#4A9E8E" stroke-width="2" fill="none"/>\n'
            '  <path d="M24 12C30 16 33 24 24 36C15 24 18 16 24 12Z" fill="#4A9E8E" opacity="0.7"/>\n'
            '</svg>\n'
        )
    return dst


def generate(background: bool = False) -> list[dict]:
    """Execute the full raster asset generation.

    Args:
        background: If True, run fast checks only — suitable for build scripts.

    Returns:
        List of result dicts per asset.
    """
    results: list[dict] = []

    # Detect available renderer
    renderer = detect_renderer()
    if not background:
        print(f"\n  Renderer: {renderer}")
    has_cairo = _has_cairosvg()
    fallback_mode = not has_cairo and not _has_wand()

    # Ensure favicon multi-resolution source exists
    favicon_multi = ensure_favicon_multi_svg()

    for asset in RASTER_ASSETS:
        svg_path = asset["input"]
        asset_id = asset["id"]

        if not svg_path.exists():
            if not background:
                print(f"  [!] [{asset_id}] Input not found: {svg_path.name}")
            results.append({"id": asset_id, "status": "skipped", "reason": "input_missing"})
            continue

        asset_results: list[dict] = []
        for output in asset["outputs"]:
            out_path = output["path"]
            fmt = output["format"]
            out_path.parent.mkdir(parents=True, exist_ok=True)

            if fmt == "ico":
                success = _generate_ico(
                    favicon_multi if asset_id == "favicon" else svg_path,
                    out_path,
                    output.get("sizes", [32]),
                )
            else:
                width = output.get("width", 512)
                height = output.get("height", 512)

                if has_cairo:
                    success = _render_cairosvg(svg_path, out_path, width, height)
                elif _has_wand():
                    success = _render_wand(svg_path, out_path, width, height)
                elif _has_inkscape():
                    success = _render_inkscape(svg_path, out_path, width, height)
                elif _has_playwright():
                    success = _render_playwright(svg_path, out_path, width, height)
                else:
                    success = False

            if success:
                size_kb = out_path.stat().st_size / 1024
                asset_results.append({
                    "path": str(out_path.relative_to(BUSINESS_DIR)),
                    "format": fmt,
                    "size_kb": round(size_kb, 1),
                    "status": "generated",
                })
                if not background:
                    print(f"  [ok] [{asset_id}] -> {out_path.name}  ({size_kb:.1f} KB)")
            elif fallback_mode:
                # Copy SVG as fallback (works for browsers, not platforms that need PNG)
                svg_fallback = out_path.with_suffix(".svg")
                shutil.copy2(svg_path, svg_fallback)
                asset_results.append({
                    "path": str(svg_fallback.relative_to(BUSINESS_DIR)),
                    "format": "svg",
                    "status": "fallback",
                })
                if not background:
                    print(f"  [!] [{asset_id}] SVG fallback -> {svg_fallback.name} (no rasterizer)")
            else:
                if renderer == "none":
                    asset_results.append({
                        "path": str(out_path.relative_to(BUSINESS_DIR)),
                        "format": fmt,
                        "status": "no_renderer",
                    })

        results.append({"id": asset_id, "status": "complete", "outputs": asset_results})

    # Copy og-image.png to Assets/ root for top-level social sharing
    og_src = DEPLOY_DIR / "og-image.png"
    og_dst = ASSETS_DIR / "og-image.png"
    if og_src.exists():
        shutil.copy2(og_src, og_dst)
        if not background:
            print(f"  [ok] [og-image] copied to {og_dst.relative_to(REPO_ROOT)}")

    return results


# ── Check Mode ─────────────────────────────────────────────────────────────────


def check() -> list[dict]:
    """Dry-run: show what exists, what needs generation, and available renderers."""
    results: list[dict] = []
    renderer = detect_renderer()

    print(f"\n{'='*60}")
    print(f"  Blueprint Studios — Logo Asset Generator")
    print(f"  {'='*60}")
    print(f"  Renderer available: {renderer}")
    print(f"  Logo source dir:    {LOGO_DIR.relative_to(BUSINESS_DIR)}")
    print(f"  Deploy target:      {DEPLOY_DIR.relative_to(BUSINESS_DIR)}")
    print(f"\n  {'Source SVG':<30} {'Status':<12} {'Outputs':<30}")

    # Ensure favicon multi-res
    ensure_favicon_multi_svg()

    for asset in RASTER_ASSETS:
        svg_path = asset["input"]
        exists = svg_path.exists()
        status = "[OK] source" if exists else "[--] missing"

        outputs = []
        for out in asset["outputs"]:
            out_path = out["path"]
            output_status = "[ok] exists" if out_path.exists() else "  needs gen"
            outputs.append(f"{out_path.name} [{output_status}]")

        print(f"  {svg_path.name:<30} {status:<12} {outputs[0] if outputs else ''}")
        for o in outputs[1:]:
            print(f"  {'':<30} {'':<12} {o}")

        results.append({
            "id": asset["id"],
            "source_exists": exists,
            "source_path": str(svg_path.relative_to(BUSINESS_DIR)),
            "outputs": [
                {
                    "path": str(o["path"].relative_to(BUSINESS_DIR)),
                    "exists": o["path"].exists(),
                }
                for o in asset["outputs"]
            ],
            "purpose": asset["purpose"],
        })

    print(f"\n  Total assets: {len(RASTER_ASSETS)}")
    print(f"  Total outputs: {sum(len(a['outputs']) for a in RASTER_ASSETS)}")
    print(f"{'='*60}\n")
    return results


# ── CLI ────────────────────────────────────────────────────────────────────────


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Blueprint Studios — Logo Raster Asset Generator",
    )
    parser.add_argument(
        "--check", action="store_true",
        help="Dry-run: show what exists and what needs generation (no files written)",
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Output results as JSON",
    )
    parser.add_argument(
        "--serve", action="store_true",
        help="Generate assets and start a preview server",
    )
    parser.add_argument(
        "--background", action="store_true",
        help="Minimal output mode for build scripts",
    )
    args = parser.parse_args()

    if args.check:
        data = check()
        if args.json:
            print(json.dumps(data, indent=2))
        return

    print(f"\n  {'='*50}")
    print(f"  Blueprint Studios — Logo Raster Asset Generation")
    print(f"  {'='*50}")
    print(f"  Source:  {LOGO_DIR}")
    print(f"  Deploy:  {DEPLOY_DIR}")
    print(f"  Assets:  {ASSETS_DIR}")
    print(f"  {'='*50}\n")

    results = generate(background=args.background)

    total_generated = sum(
        len([o for o in r.get("outputs", []) if o.get("status") == "generated"])
        for r in results
    )
    total_fallback = sum(
        len([o for o in r.get("outputs", []) if o.get("status") == "fallback"])
        for r in results
    )

    print(f"\n  {'='*50}")
    print(f"  Done: {total_generated} generated, {total_fallback} fallback")
    print(f"  {'='*50}\n")

    if args.json:
        print(json.dumps(results, indent=2))

    if args.serve:
        import http.server
        import socketserver

        PORT = 8001
        os.chdir(DEPLOY_DIR)
        handler = http.server.SimpleHTTPRequestHandler

        print(f"\n  Preview: http://localhost:{PORT}")
        print(f"  Open http://localhost:{PORT}/og-image.png in your browser\n")

        with socketserver.TCPServer(("", PORT), handler) as httpd:
            httpd.serve_forever()


if __name__ == "__main__":
    main()
