#!/usr/bin/env python3
"""Brand Color Validator — Quality Gate #1.

Checks CSS, HTML, and JSON files for brand color compliance.
Verifies that the primary palette (#4A9E8E, #8CBEB2, #E8A87C) is used
consistently and no unauthorized colors appear in brand-adjacent contexts.

Usage:
    python color_validator.py                         # Full scan
    python color_validator.py --file index.html        # Single file
    python color_validator.py --json                   # JSON output
    python color_validator.py --threshold 95           # Fail below 95%
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger("color-validator")

# ── Brand Color Palette (Calm Mind Blueprint) ─────────────────────────────────

BRAND_COLORS = {
    "calm_teal": "#4A9E8E",
    "soft_sage": "#8CBEB2",
    "warm_amber": "#E8A87C",
    "deep_teal": "#2E7D6D",
    "dark_slate": "#2C3E50",
    "light_sand": "#F5F0EB",
    "off_white": "#FAF8F6",
    "pure_white": "#FFFFFF",
    "dark_text": "#1A1A2E",
    "medium_gray": "#6B7280",
    "light_gray": "#E5E7EB",
    "soft_cream": "#FDFBF7",
    "error_red": "#DC2626",
    "success_green": "#16A34A",
    "info_blue": "#2563EB",
}

# Tolerance: colors within this Euclidean distance (in hex) are accepted
HEX_TOLERANCE = 3  # ~2% per channel

BASE = Path(__file__).resolve().parent.parent.parent  # Digital-Products-Business

SCAN_DIRS = [
    BASE / "Operations" / "Deploy",
    BASE / "Design" / "Design-System",
    BASE / "Brand" / "brand-guidelines-consolidated.md",
]


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert hex color string to RGB tuple."""
    h = hex_color.lstrip("#")
    try:
        return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))
    except (ValueError, IndexError):
        return (0, 0, 0)


def color_distance(c1: str, c2: str) -> float:
    """Euclidean distance between two hex colors in RGB space."""
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    return ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5


def is_brand_color(hex_color: str, tolerance: int = HEX_TOLERANCE) -> tuple[bool, str]:
    """Check if a hex color is within tolerance of any brand color.

    Returns:
        (is_brand, closest_brand_color_name)
    """
    best_distance = float("inf")
    best_name = "unknown"
    for name, brand_hex in BRAND_COLORS.items():
        dist = color_distance(hex_color, brand_hex)
        if dist < best_distance:
            best_distance = dist
            best_name = name
    return (best_distance <= tolerance, best_name)


# ── Scanners ──────────────────────────────────────────────────────────────────


def scan_css(content: str, file_path: str) -> list[dict[str, Any]]:
    """Scan CSS content for color declarations."""
    findings: list[dict[str, Any]] = []
    hex_pattern = re.compile(r"#[0-9a-fA-F]{6}\b")
    css_var_pattern = re.compile(r"--[\w-]+:\s*#[0-9a-fA-F]{6}")

    for match in css_var_pattern.finditer(content):
        line_start = content.rfind("\n", 0, match.start()) + 1
        line_num = content[: match.start()].count("\n") + 1
        line = content[line_start : content.find("\n", match.start())].strip()

        var_name, hex_val = line.split(":", 1)
        var_name = var_name.strip()
        hex_val = hex_val.strip().rstrip(";")

        if hex_val.startswith("#"):
            is_brand, closest = is_brand_color(hex_val)
            if not is_brand:
                findings.append({
                    "file": file_path,
                    "line": line_num,
                    "type": "css_variable",
                    "value": hex_val,
                    "closest_brand": closest,
                    "context": line,
                })

    for match in hex_pattern.finditer(content):
        hex_val = match.group()
        # Skip inside comments and URLs
        pos = match.start()
        if content[max(0, pos - 2) : pos] == "//":
            continue
        if content[max(0, pos - 4) : pos] == "http":
            continue

        is_brand, closest = is_brand_color(hex_val)
        if not is_brand:
            line_num = content[:pos].count("\n") + 1
            line_start = content.rfind("\n", 0, pos) + 1
            line = content[line_start : content.find("\n", pos)].strip()

            # Skip known non-brand contexts (example files, test data)
            if "example" in file_path.lower() or "test" in file_path.lower():
                continue

            findings.append({
                "file": file_path,
                "line": line_num,
                "type": "color_usage",
                "value": hex_val,
                "closest_brand": closest,
                "context": line,
            })

    return findings


def scan_html(content: str, file_path: str) -> list[dict[str, Any]]:
    """Scan HTML for inline styles and color attributes."""
    findings: list[dict[str, Any]] = []
    hex_pattern = re.compile(r"#[0-9a-fA-F]{6}\b")
    style_pattern = re.compile(r"color:\s*#[0-9a-fA-F]{6}", re.IGNORECASE)
    bg_pattern = re.compile(r"background(?:-color)?:\s*#[0-9a-fA-F]{6}", re.IGNORECASE)

    for pattern in [style_pattern, bg_pattern]:
        for match in pattern.finditer(content):
            hex_val = match.group().split("#")[1]
            hex_full = f"#{hex_val}"
            is_brand, closest = is_brand_color(hex_full)
            if not is_brand:
                line_num = content[: match.start()].count("\n") + 1
                findings.append({
                    "file": file_path,
                    "line": line_num,
                    "type": "inline_style",
                    "value": hex_full,
                    "closest_brand": closest,
                })

    # Also catch bare hex in style attributes
    style_attr_pattern = re.compile(r'style="([^"]*)"')
    for match in style_attr_pattern.finditer(content):
        style_content = match.group(1)
        for hm in hex_pattern.finditer(style_content):
            is_brand, closest = is_brand_color(hm.group())
            if not is_brand:
                line_num = content[: match.start()].count("\n") + 1
                findings.append({
                    "file": file_path,
                    "line": line_num,
                    "type": "style_attribute",
                    "value": hm.group(),
                    "closest_brand": closest,
                })

    return findings


def scan_json(content: str, file_path: str) -> list[dict[str, Any]]:
    """Scan JSON for color values."""
    findings: list[dict[str, Any]] = []
    hex_pattern = re.compile(r'#[0-9a-fA-F]{6}\b')

    for match in hex_pattern.finditer(content):
        hex_val = match.group()
        is_brand, closest = is_brand_color(hex_val)
        if not is_brand:
            line_num = content[: match.start()].count("\n") + 1
            findings.append({
                "file": file_path,
                "line": line_num,
                "type": "json_color",
                "value": hex_val,
                "closest_brand": closest,
            })

    return findings


# ── Main Validator ────────────────────────────────────────────────────────────


def validate_file(file_path: str) -> list[dict[str, Any]]:
    """Run all relevant scanners on a single file."""
    findings: list[dict[str, Any]] = []
    path = Path(file_path)

    if not path.exists():
        logger.warning("File not found: %s", file_path)
        return findings

    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        try:
            content = path.read_text(encoding="cp1252")
        except (OSError, UnicodeDecodeError) as exc:
            logger.warning("Cannot read %s: %s", file_path, exc)
            return findings

    ext = path.suffix.lower()

    if ext == ".css":
        findings.extend(scan_css(content, file_path))
    elif ext == ".html":
        findings.extend(scan_html(content, file_path))
        findings.extend(scan_css(content, file_path))
    elif ext == ".json":
        findings.extend(scan_json(content, file_path))
    elif ext == ".md":
        findings.extend(scan_html(content, file_path))
        findings.extend(scan_css(content, file_path))
        findings.extend(scan_json(content, file_path))
    else:
        # Unknown type — try all
        findings.extend(scan_css(content, file_path))
        findings.extend(scan_html(content, file_path))
        findings.extend(scan_json(content, file_path))

    return findings


def run_scan(target_paths: list[str]) -> dict[str, Any]:
    """Run the full brand color scan.

    Returns:
        dict with summary and per-file findings.
    """
    all_findings: list[dict[str, Any]] = []
    files_scanned = 0

    for target in target_paths:
        path = Path(target)
        if path.is_file():
            files_scanned += 1
            all_findings.extend(validate_file(str(path)))
        elif path.is_dir():
            for f in sorted(path.rglob("*")):
                if f.is_file() and f.suffix.lower() in (".css", ".html", ".json", ".md"):
                    ext = f.suffix.lower()
                    # Skip node_modules, .git, __pycache__
                    if any(
                        part in f.parts
                        for part in ("node_modules", ".git", "__pycache__", ".venv")
                    ):
                        continue
                    files_scanned += 1
                    all_findings.extend(validate_file(str(f)))

    # Calculate score
    violations = len(all_findings)
    score = max(0, 100 - (violations * 2))

    return {
        "validator": "brand-color-validator",
        "files_scanned": files_scanned,
        "violations": violations,
        "score": score,
        "findings": all_findings,
        "passed": violations == 0,
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Brand Color Validator — Quality Gate #1"
    )
    parser.add_argument("--file", type=str, default="",
                        help="Single file to validate")
    parser.add_argument("--json", action="store_true",
                        help="JSON output")
    parser.add_argument("--threshold", type=int, default=100,
                        help="Minimum score to pass (default: 100)")

    args = parser.parse_args()

    if args.file:
        targets = [args.file]
    else:
        targets = SCAN_DIRS

    result = run_scan(targets)
    passed = result["score"] >= args.threshold

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"\n{'='*60}")
        print(f"Brand Color Validator — Score: {result['score']}/100")
        print(f"{'='*60}")
        print(f"  Files scanned: {result['files_scanned']}")
        print(f"  Violations:    {result['violations']}")
        print(f"  Threshold:     {args.threshold}")
        print(f"  Result:        {'✅ PASSED' if passed else '❌ FAILED'}")

        if result["findings"]:
            print(f"\n  Findings:")
            for f in result["findings"][:20]:  # Show top 20
                print(f"    [{f['type']}] {f['file']}:{f['line']}")
                print(f"      Value: {f['value']} (near brand: {f['closest_brand']})")
                if f.get("context"):
                    print(f"      Context: {f['context']}")

            if len(result["findings"]) > 20:
                print(f"    ... and {len(result['findings']) - 20} more")

    if not passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
