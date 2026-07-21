#!/usr/bin/env python3
"""
Environment Validator — Validates that all required environment variables
are present and have values before startup.

Usage:
    python env_validator.py                        # Validate all env vars
    python env_validator.py --minimal              # Only check critical vars
    python env_validator.py --export-missing       # Export missing vars list
    python env_validator.py --fix-env              # Create .env from .env.example
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent.parent
ENV_DIR = Path(__file__).resolve().parent

ENV_FILE = ROOT / ".env"
ENV_EXAMPLE = ROOT / ".env.example"

# Critical vars — without these, the system cannot run
CRITICAL_VARS = [
    "WOOP_API_KEY",
    "FIRECRAWL_API_KEY",
    "GITHUB_TOKEN",
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
]

# All known vars from .env.example
KNOWN_VARS = [
    # MCP & API
    "WOOP_API_KEY",
    "FIRECRAWL_API_KEY",
    "GITHUB_TOKEN",
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "GOOGLE_API_KEY",
    # Social
    "TIKTOK_API_KEY",
    "FACEBOOK_ACCESS_TOKEN",
    "INSTAGRAM_ACCESS_TOKEN",
    "LINKEDIN_ACCESS_TOKEN",
    "REDDIT_CLIENT_ID",
    "REDDIT_CLIENT_SECRET",
    "QUORA_ACCESS_TOKEN",
    "PINTEREST_ACCESS_TOKEN",
    # Media
    "POLLINATIONS_API_KEY",
    "MAGIC_HOUR_API_KEY",
    "SEGMAKER_API_KEY",
    "NVIDIA_API_KEY",
    # Business
    "GUMROAD_API_KEY",
    "STRIPE_API_KEY",
    # Analytics
    "GSC_EMAIL",
    "GSC_PRIVATE_KEY",
    # Other
    "BUFFER_ACCESS_TOKEN",
]


def check_vars(vars_list: list) -> dict:
    """Check which variables are set in the environment."""
    results = {}
    for var in vars_list:
        value = os.environ.get(var) or os.environ.get(var.lower(), "")
        results[var] = {
            "found": bool(value),
            "value_length": len(value),
            "has_value": bool(value) and value.strip() not in ("", "your_...", "<your_...>"),
        }
    return results


def validate(minimal: bool = False) -> dict:
    """Run full validation."""
    vars_to_check = CRITICAL_VARS if minimal else KNOWN_VARS
    results = check_vars(vars_to_check)

    # Parse .env.example for authoritative list
    example_vars = set()
    if ENV_EXAMPLE.exists():
        for line in ENV_EXAMPLE.read_text(encoding="utf-8").split("\n"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key = line.split("=")[0].strip()
                example_vars.add(key)

    # Check .env file
    env_vars = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").split("\n"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                env_vars[key] = value.strip()

    found = sum(1 for v in results.values() if v.get("has_value"))
    missing = sum(1 for v in results.values() if not v.get("has_value"))
    total = len(results)

    return {
        "timestamp": datetime.now().isoformat(),
        "total_checked": total,
        "found": found,
        "missing": missing,
        "status": "PASS" if missing == 0 else "WARN" if missing <= total * 0.3 else "FAIL",
        "critical": {v: results.get(v, {}) for v in CRITICAL_VARS},
        "all": results,
        "env_file_exists": ENV_FILE.exists(),
        "env_example_exists": ENV_EXAMPLE.exists(),
        "env_file_vars": len(env_vars),
        "example_vars": len(example_vars),
    }


def export_missing(report: dict) -> list:
    """Export list of missing variables."""
    missing = []
    for var, info in report.get("all", {}).items():
        if not info.get("has_value"):
            missing.append(var)
    return missing


def fix_env(dry_run: bool = False) -> dict:
    """Create/update .env from .env.example, copying default values."""
    if not ENV_EXAMPLE.exists():
        return {"status": "error", "detail": ".env.example not found"}

    result = {"timestamp": datetime.now().isoformat(), "vars_added": [], "vars_updated": [], "errors": []}
    example_vars = {}
    for line in ENV_EXAMPLE.read_text(encoding="utf-8").split("\n"):
        stripped = line.strip()
        if stripped and not stripped.startswith("#") and "=" in stripped:
            key, value = stripped.split("=", 1)
            example_vars[key.strip()] = value.strip()

    env_content = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").split("\n"):
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "=" in stripped:
                key, value = stripped.split("=", 1)
                env_content[key.strip()] = value.strip()

    for key, default_value in example_vars.items():
        if key not in env_content:
            result["vars_added"].append(key)
        elif not env_content[key] and default_value:
            result["vars_updated"].append(key)

    if not dry_run and (result["vars_added"] or result["vars_updated"]):
        # Build the new .env content
        lines = []
        added_keys = set(result["vars_added"] + result["vars_updated"])
        for key, default_value in example_vars.items():
            if key in env_content and env_content[key]:
                lines.append(f"{key}={env_content[key]}")
            else:
                lines.append(f"{key}={default_value}")

        # Preserve comments from .env.example header
        header = []
        for line in ENV_EXAMPLE.read_text(encoding="utf-8").split("\n"):
            if line.startswith("#"):
                header.append(line)
            else:
                break

        full_content = "\n".join(header + [""] + lines) + "\n"
        ENV_FILE.write_text(full_content, encoding="utf-8")
        result["status"] = "updated"
    else:
        result["status"] = "no_changes_needed" if not result["vars_added"] else "dry_run"

    return result


def main():
    parser = argparse.ArgumentParser(description="Environment Validator")
    parser.add_argument("--minimal", action="store_true", help="Only check critical vars")
    parser.add_argument("--export-missing", action="store_true", help="Export missing vars list")
    parser.add_argument("--fix-env", action="store_true", help="Create .env from .env.example")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    if args.fix_env:
        result = fix_env()
        print(json.dumps(result, indent=2))
        return

    report = validate(minimal=args.minimal)

    if args.export_missing:
        missing = export_missing(report)
        for var in missing:
            print(f"  {var}")
        return

    if args.json:
        print(json.dumps(report, indent=2, default=str))
        return

    # Human-readable output
    icon = {"PASS": "✅", "WARN": "⚠️", "FAIL": "❌"}
    print(f"\n{'='*50}")
    print(f"  ENVIRONMENT VALIDATION — {report['timestamp']}")
    print(f"  Status: {icon.get(report['status'], '?')} {report['status']}")
    print(f"  {report['found']}/{report['total_checked']} vars found ({report['missing']} missing)")
    print(f"{'='*50}")

    # Critical vars
    print(f"\n  Critical:")
    for var, info in report.get("critical", {}).items():
        i = "✅" if info.get("has_value") else "❌"
        print(f"    {i} {var}")

    # All vars
    print(f"\n  All checked:")
    for var, info in sorted(report.get("all", {}).items()):
        i = "✅" if info.get("has_value") else "❌"
        print(f"    {i} {var}")

    print(f"\n  .env file: {'exists' if report.get('env_file_exists') else 'missing'}")
    print(f"  .env.example: {'exists' if report.get('env_example_exists') else 'missing'}")


if __name__ == "__main__":
    main()
