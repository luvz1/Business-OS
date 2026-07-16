#!/usr/bin/env python3
"""Brand Compliance Checker — Quality Gate #2.

Validates that brand-critical assets and configurations are in place:
  - Logo files exist in all required formats
  - CSS variables are consistent with brand_style.json
  - Font loading is correct (Playfair Display + Inter)
  - OG meta tags exist in landing pages
  - Favicon is linked

Usage:
    python brand_compliance.py
    python brand_compliance.py --json
    python brand_compliance.py --verbose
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
logger = logging.getLogger("brand-compliance")

# ── Paths ─────────────────────────────────────────────────────────────────────

BASE = Path(__file__).resolve().parent.parent.parent  # Digital-Products-Business
BRAND_DIR = BASE / "Brand"
DESIGN_DIR = BASE / "Design"
DEPLOY_DIR = BASE / "Operations" / "Deploy"
LOGO_DIR = BRAND_DIR / "assets" / "Logo"
QUALITY_DIR = BRAND_DIR / "Quality-Gates"


# ── Required Assets ───────────────────────────────────────────────────────────

REQUIRED_LOGOS = [
    ("blueprint-studios-logo.svg", "vector"),
    ("blueprint-studios-logo-white.svg", "vector"),
    ("logo-512.png", "raster"),
    ("logo-192.png", "raster"),
    ("favicon.ico", "raster"),
    ("logo-512.svg", "vector"),
    ("apple-touch-icon.png", "raster"),
]

# Accept both naming conventions: Design-System (--bp-color-*) and Deploy (--brand-*)
REQUIRED_CSS_VARS = [
    ("", "#4A9E8E", "Primary calm teal (#4A9E8E)"),
    ("", "#8CBEB2", "Secondary soft sage (#8CBEB2)"),
    ("", "#E8A87C", "Accent warm amber (#E8A87C)"),
]

REQUIRED_META_TAGS = [
    ("og:title", "og_title"),
    ("og:description", "og_description"),
    ("og:image", "og_image"),
    ("og:url", "og_url"),
    ("twitter:card", "twitter_card"),
    ("twitter:title", "twitter_title"),
    ("twitter:description", "twitter_description"),
    ("twitter:image", "twitter_image"),
]


# ── Checks ────────────────────────────────────────────────────────────────────


def check_logos() -> list[dict[str, Any]]:
    """Verify all required logo files exist."""
    findings: list[dict[str, Any]] = []
    for filename, asset_type in REQUIRED_LOGOS:
        path = LOGO_DIR / filename
        if not path.exists():
            # Check deploy directory as fallback
            deploy_path = DEPLOY_DIR / filename
            if deploy_path.exists():
                findings.append({
                    "check": "logo_exists",
                    "status": "warning",
                    "message": f"Logo {filename} exists in Deploy/ but not in Brand/assets/Logo/",
                })
            else:
                findings.append({
                    "check": "logo_exists",
                    "status": "error",
                    "message": f"Logo {filename} is missing",
                })
        else:
            size = path.stat().st_size
            if size == 0:
                findings.append({
                    "check": "logo_exists",
                    "status": "error",
                    "message": f"Logo {filename} exists but is empty (0 bytes)",
                })
    return findings


def check_css_variables() -> list[dict[str, Any]]:
    """Verify CSS variables file has required brand tokens."""
    findings: list[dict[str, Any]] = []
    css_path = DEPLOY_DIR / "sections" / "_variables.css"

    if not css_path.exists():
        return [{
            "check": "css_variables",
            "status": "error",
            "message": "_variables.css not found",
        }]

    content = css_path.read_text(encoding="utf-8")

    for var_name, expected_value, description in REQUIRED_CSS_VARS:
        # Check if the hex color value exists in the file (any variable name)
        if expected_value not in content:
            findings.append({
                "check": "css_variables",
                "status": "error",
                "message": f"Brand color {description} not found in _variables.css",
            })

    # Verify heading font is present
    if "Playfair" not in content:
        findings.append({
            "check": "css_variables",
            "status": "error",
            "message": "Playfair Display heading font not found in _variables.css",
        })

    # Verify body font is present
    if "Inter" not in content:
        findings.append({
            "check": "css_variables",
            "status": "error",
            "message": "Inter body font not found in _variables.css",
        })

    # Verify CSS file has content beyond defaults
    if len(content) < 500:
        findings.append({
            "check": "css_variables",
            "status": "warning",
            "message": f"_variables.css seems incomplete ({len(content)} bytes)",
        })

    return findings


def check_fonts() -> list[dict[str, Any]]:
    """Verify Google Fonts are loaded correctly."""
    findings: list[dict[str, Any]] = []
    html_path = DEPLOY_DIR / "index.html"

    if not html_path.exists():
        return [{
            "check": "fonts",
            "status": "error",
            "message": "index.html not found",
        }]

    content = html_path.read_text(encoding="utf-8")

    required_fonts = [
        ("Playfair", "Playfair Display heading font"),
        ("Inter", "Inter body font"),
    ]

    for font_string, description in required_fonts:
        if font_string not in content:
            findings.append({
                "check": "fonts",
                "status": "error",
                "message": f"Font '{description}' not loaded in index.html",
            })

    # Verify Google Fonts CSS link exists
    if "fonts.googleapis.com" not in content:
        findings.append({
            "check": "fonts",
            "status": "error",
            "message": "No Google Fonts link found in index.html",
        })

    return findings


def check_og_tags() -> list[dict[str, Any]]:
    """Verify OG and Twitter card meta tags exist in HTML files."""
    findings: list[dict[str, Any]] = []

    for html_file in DEPLOY_DIR.rglob("*.html"):
        # Skip component/section files — they are not standalone pages
        if any(part in html_file.parts for part in ("components", "sections")):
            continue
        content = html_file.read_text(encoding="utf-8")

        for tag_name, _ in REQUIRED_META_TAGS:
            # Check for both property="name" and name="name" patterns
            prop_pattern = f'property="{tag_name}"'
            name_pattern = f'name="{tag_name}"'
            if prop_pattern not in content and name_pattern not in content:
                findings.append({
                    "check": "meta_tags",
                    "status": "warning",
                    "message": f"Missing meta tag '{tag_name}' in {html_file.name}",
                })

    return findings


def check_favicon() -> list[dict[str, Any]]:
    """Verify favicon is linked in landing pages."""
    findings: list[dict[str, Any]] = []
    html_path = DEPLOY_DIR / "index.html"

    if not html_path.exists():
        return findings

    content = html_path.read_text(encoding="utf-8")

    favicon_patterns = [
        'rel="icon"',
        'rel="apple-touch-icon"',
        "favicon.ico",
        "favicon.svg",
    ]

    for pattern in favicon_patterns:
        if pattern not in content:
            findings.append({
                "check": "favicon",
                "status": "warning",
                "message": f"Favicon reference '{pattern}' not found in index.html",
            })

    return findings


def check_brand_guidelines() -> list[dict[str, Any]]:
    """Verify consolidated brand guidelines exist."""
    findings: list[dict[str, Any]] = []
    guidelines_path = BRAND_DIR / "brand-guidelines-consolidated.md"

    if not guidelines_path.exists():
        findings.append({
            "check": "guidelines",
            "status": "error",
            "message": "Consolidated brand guidelines not found",
        })
    else:
        size = guidelines_path.stat().st_size
        if size < 1000:
            findings.append({
                "check": "guidelines",
                "status": "warning",
                "message": f"Brand guidelines may be incomplete ({size} bytes)",
            })

    return findings


def check_quality_gates() -> list[dict[str, Any]]:
    """Verify quality gate tools exist."""
    findings: list[dict[str, Any]] = []

    expected_gates = [
        ("color_validator.py", "Color validator"),
        ("brand_compliance.py", "Brand compliance checker"),
    ]

    for filename, description in expected_gates:
        path = QUALITY_DIR / filename
        if not path.exists():
            findings.append({
                "check": "quality_gates",
                "status": "error",
                "message": f"{description} ({filename}) not found",
            })

    return findings


# ── Aggregator ────────────────────────────────────────────────────────────────


def run_all_checks(verbose: bool = False) -> dict[str, Any]:
    """Run all brand compliance checks and return results."""
    all_findings: list[dict[str, Any]] = []
    scores: dict[str, int] = {}

    checks = {
        "logos": check_logos,
        "css_variables": check_css_variables,
        "fonts": check_fonts,
        "og_tags": check_og_tags,
        "favicon": check_favicon,
        "guidelines": check_brand_guidelines,
        "quality_gates": check_quality_gates,
    }

    for check_name, check_fn in checks.items():
        try:
            findings = check_fn()
            errors = sum(1 for f in findings if f["status"] == "error")
            warnings = sum(1 for f in findings if f["status"] == "warning")
            check_score = max(0, 100 - (errors * 15 + warnings * 5))
            scores[check_name] = check_score
            all_findings.extend(findings)
            if verbose and findings:
                for f in findings:
                    print(f"  [{f['status'].upper()}] {f['message']}")
        except Exception as exc:
            logger.error("Check %s failed: %s", check_name, exc)
            scores[check_name] = 0
            all_findings.append({
                "check": check_name,
                "status": "error",
                "message": f"Check crashed: {exc}",
            })

    total_score = round(sum(scores.values()) / len(scores)) if scores else 0
    total_errors = sum(1 for f in all_findings if f["status"] == "error")
    total_warnings = sum(1 for f in all_findings if f["status"] == "warning")

    return {
        "validator": "brand-compliance-checker",
        "timestamp": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc
        ).isoformat(),
        "overall_score": total_score,
        "errors": total_errors,
        "warnings": total_warnings,
        "checks": scores,
        "findings": all_findings,
        "passed": total_errors == 0,
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Brand Compliance Checker — Quality Gate #2"
    )
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")

    args = parser.parse_args()

    result = run_all_checks(verbose=args.verbose)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"\n{'='*60}")
        print(f"Brand Compliance Checker — Score: {result['overall_score']}/100")
        print(f"{'='*60}")
        print(f"  Errors:   {result['errors']}")
        print(f"  Warnings: {result['warnings']}")
        print(f"  Passed:   {'YES' if result['passed'] else 'NO'}")

        print(f"\n  Dimension Scores:")
        for check_name, score in sorted(result["checks"].items()):
            icon = "[OK]" if score >= 100 else "[!]" if score >= 70 else "[NO]"
            print(f"    {icon} {check_name:<20} {score}/100")

        if result["findings"]:
            print(f"\n  Findings ({len(result['findings'])}):")
            for f in result["findings"]:
                icon = "[NO]" if f["status"] == "error" else "[!]"
                print(f"    {icon} [{f['status'].upper()}] {f['message']}")

    if not result["passed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
