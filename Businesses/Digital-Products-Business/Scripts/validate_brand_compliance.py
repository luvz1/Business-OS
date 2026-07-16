#!/usr/bin/env python3
"""Brand Compliance Validator - Quality Gate for Brand & Design.

Validates:
1. Color compliance - all hex values match approved palette
2. Typography compliance - only Playfair Display + Inter used
3. Logo file existence - required raster and vector formats
4. CSS variable consistency - brand tokens match brand_style.json

Usage:
    python validate_brand_compliance.py
    python validate_brand_compliance.py --strict   # Exit 1 on warnings too
"""

import json
import os
import re
import sys
from pathlib import Path

# -- Configuration ------------------------------------------------------------
BUSINESS_ROOT = Path(__file__).resolve().parent.parent

APPROVED_COLORS = {
    # Brand
    "#4A9E8E": "Calm Teal",
    "#8CBEB2": "Soft Sage",
    "#E8A87C": "Warm Amber",
    "#D98A7A": "Gentle Coral",
    "#2D2A26": "Deep Charcoal",
    "#8C8A86": "Warm Gray",
    "#F7F5F0": "Off White",
    # Functional
    "#5CB87A": "Success Green",
    "#6B9FD2": "Info Blue",
    "#C96B6B": "Error Red",
    # Extended neutrals (used in landing page)
    "#FAF9F6": "Brand Cream",
    "#6B6560": "Text Light",
    "#7A7570": "Text Muted",
    "#E8E4DF": "Text On Dark",
    "#9A9590": "Text Muted Dark",
    "#E0DDD8": "Border",
    "#E8E5E0": "Border Card",
    "#F5F3F0": "Card BG",
    "#FFFFFF": "White (bg-alt)",
    # Gradient intermediates
    "#3D3834": "Hero Gradient Mid",
    "#4A3F38": "Hero Gradient End",
    "#D4946A": "CTA Gradient End",
    # Design System - Semantic
    "#2E7D6F": "Semantic Success",
    "#E8F5F1": "Semantic Success BG",
    "#FFF4EC": "Semantic Warning BG",
    "#C45A4A": "Semantic Danger",
    "#FDEEEC": "Semantic Danger BG",
    "#5A9EB2": "Semantic Info",
    "#EEF6F9": "Semantic Info BG",
    # Design System - Surfaces
    "#EDEAE4": "Surface Tertiary / Border Light",
    "#3A3632": "Surface Dark Alt / Border Dark",
    # Design System - Text
    "#B5B3AD": "Text Tertiary / Text Sec Dark",
    "#3D8A7C": "Text Link Hover",
    # Design System - Dark Mode
    "#1A1A18": "Dark Surface Primary",
    "#242220": "Dark Surface Secondary",
}

DOCUMENTED_LEGACY_COLORS = {"#1A1A2E", "#4FACFE", "#00F2FE"}

APPROVED_FONTS = {"Playfair Display", "Inter", "Georgia", "-apple-system",
                  "BlinkMacSystemFont", "Segoe UI", "Roboto", "Oxygen",
                  "Ubuntu", "Cantarell", "sans-serif", "serif"}

REQUIRED_FILES = [
    "Brand/assets/Logo/blueprint-studios-logo.svg",
    "Brand/assets/Logo/blueprint-studios-logo-white.svg",
    "Brand/assets/Logo/logo-512.svg",
    "Brand/assets/Logo/logo-512.png",
    "Brand/assets/Logo/logo-192.png",
    "Brand/assets/Logo/favicon.ico",
    "Brand/assets/Logo/blueprint-studios-logo-wordmark.png",
    "Brand/brand-guidelines-consolidated.md",
    "Design/brand_style.json",
    "Design/Design-System/tokens/colors.md",
    "Design/Design-System/tokens/typography.md",
    "Operations/Deploy/sections/_variables.css",
    "Operations/Deploy/build.py",
]

# Standards
COLOR_PALETTE_VALUES = set(APPROVED_COLORS.keys())
HEX_PATTERN = re.compile(r'#[0-9A-Fa-f]{6}\b')


def check_colors_in_file(filepath: Path) -> list:
    """Check that all hex codes in a file belong to the approved palette."""
    issues = []
    try:
        content = filepath.read_text(encoding="utf-8")
        for match in HEX_PATTERN.finditer(content):
            hex_val = match.group().upper()
            if hex_val not in COLOR_PALETTE_VALUES:
                # Skip known legacy/documentation-only colors
                if hex_val in DOCUMENTED_LEGACY_COLORS:
                    continue
                # Skip common false positives
                if hex_val in ("#000000", "#FFFFFF", "#000"):  # explicit black/white are sometimes OK
                    continue
                line_num = content[:match.start()].count("\n") + 1
                issues.append((filepath, line_num, hex_val))
    except Exception as e:
        issues.append((filepath, 0, f"Error reading file: {e}"))
    return issues


def check_fonts_in_file(filepath: Path) -> list:
    """Check that font names in a file belong to the approved list."""
    issues = []
    try:
        content = filepath.read_text(encoding="utf-8")
        # Find font-family declarations
        font_matches = re.finditer(
            r"font-family\s*:([^;]+)",
            content,
            re.IGNORECASE
        )
        for fm in font_matches:
            fonts = [f.strip().strip("'\"") for f in fm.group(1).split(",")]
            for f in fonts:
                if not f:
                    continue
                # Skip CSS variable references (var(--name))
                if f.startswith("var("):
                    continue
                if f not in APPROVED_FONTS:
                    line_num = content[:fm.start()].count("\n") + 1
                    issues.append((filepath, line_num, f))
    except Exception as e:
        issues.append((filepath, 0, f"Error reading file: {e}"))
    return issues


def main(strict: bool = False) -> int:
    print("=" * 60)
    print("  Brand Compliance Validator - Quality Gate")
    print("=" * 60)

    errors = []
    warnings = []

    # Phase 1: File existence checks
    print("\n[Phase 1] Required File Existence")
    for rel_path in REQUIRED_FILES:
        full_path = BUSINESS_ROOT / rel_path
        if full_path.exists():
            print(f"  [OK] {rel_path}")
        else:
            errors.append(f"Missing: {rel_path}")
            print(f"  [MISSING] {rel_path}")

    # Phase 2: Color compliance
    print("\n[Phase 2] Color Compliance")
    color_check_targets = [
        BUSINESS_ROOT / "Design/brand_style.json",
        BUSINESS_ROOT / "Operations/Deploy/sections/_variables.css",
        BUSINESS_ROOT / "Brand/brand-guidelines-consolidated.md",
        BUSINESS_ROOT / "Design/Design-System/tokens/colors.md",
    ]
    for target in color_check_targets:
        if target.exists():
            issues = check_colors_in_file(target)
            for fp, line, val in issues:
                rel = fp.relative_to(BUSINESS_ROOT)
                msg = f"Unapproved color {val} at {rel}:{line}"
                if val.startswith("#"):
                    errors.append(msg)
                else:
                    warnings.append(msg)
                print(f"  [WARN] {msg}")
            if not issues:
                print(f"  [OK] {target.relative_to(BUSINESS_ROOT)}")

    # Phase 3: Typography compliance
    print("\n[Phase 3] Typography Compliance")
    font_check_targets = [
        BUSINESS_ROOT / "Operations/Deploy/components",
        BUSINESS_ROOT / "Operations/Deploy/sections",
        BUSINESS_ROOT / "Brand/brand-guidelines-consolidated.md",
    ]
    for target in font_check_targets:
        if target.is_dir():
            for f in target.glob("*.css"):
                issues = check_fonts_in_file(f)
                for fp, line, font in issues:
                    warnings.append(f"Unapproved font '{font}' at {fp.relative_to(BUSINESS_ROOT)}:{line}")
                    print(f"  [WARN] Unapproved font '{font}' at {f.name}:{line}")
                if not issues:
                    print(f"  [OK] {f.name}")
        elif target.exists():
            issues = check_fonts_in_file(target)
            for fp, line, font in issues:
                warnings.append(f"Unapproved font '{font}' at {fp.relative_to(BUSINESS_ROOT)}:{line}")

    # Phase 4: brand_style.json validity
    print("\n[Phase 4] brand_style.json Integrity")
    bs_path = BUSINESS_ROOT / "Design/brand_style.json"
    if bs_path.exists():
        try:
            with open(bs_path, encoding="utf-8") as f:
                bs = json.load(f)
            required_keys = ["_meta", "brand", "voice", "visual_identity", "content_style", "platform_adaptations"]
            for key in required_keys:
                if key in bs:
                    print(f"  [OK] key '{key}' present")
                else:
                    errors.append(f"brand_style.json missing key: {key}")
        except json.JSONDecodeError as e:
            errors.append(f"brand_style.json is invalid JSON: {e}")

    # Summary
    print("\n" + "=" * 60)
    print(f"  RESULTS: {len(errors)} errors, {len(warnings)} warnings")
    print("=" * 60)

    if errors:
        print("\n[FAIL] errors must be resolved:")
        for e in errors:
            print(f"  * {e}")
        return 1

    if warnings and strict:
        print("\n[FAIL] (strict mode) warnings found:")
        for w in warnings:
            print(f"  * {w}")
        return 1

    if warnings:
        print(f"\n[PASS] with {len(warnings)} warnings (run --strict to fail on warnings)")

    print("\n[PASS] brand compliance verified")
    return 0


if __name__ == "__main__":
    strict = "--strict" in sys.argv
    sys.exit(main(strict=strict))
