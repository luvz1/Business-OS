#!/usr/bin/env python3
"""
API Key Manager — API key inventory, quota monitoring, and rotation.

Tracks all API keys used across the Business-OS, monitors usage,
and supports rotation for failover between key sets.

Usage:
    python api_manager.py                          # Show API key inventory
    python api_manager.py --check                  # Check all keys have env vars
    python api_manager.py --rotate <service>       # Rotate a service's keys
    python api_manager.py --export                 # Export key status report
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent.parent
APIM_DIR = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env"
ENV_EXAMPLE = ROOT / ".env.example"

# Known API keys — documented in .env.example
# Each entry: key name, description, rotation support
KNOWN_KEYS = {
    # MCP servers
    "WOOP_API_KEY": {"service": "woopsocial", "description": "WooSocial MCP", "rotation": False},
    "FIRECRAWL_API_KEY": {"service": "firecrawl", "description": "Firecrawl scraping", "rotation": False},
    "GITHUB_TOKEN": {"service": "github", "description": "GitHub API", "rotation": False},
    "OPENAI_API_KEY": {"service": "openai", "description": "OpenAI API", "rotation": False},
    "ANTHROPIC_API_KEY": {"service": "anthropic", "description": "Anthropic/Claude API", "rotation": False},
    "GOOGLE_API_KEY": {"service": "google", "description": "Google APIs", "rotation": False},

    # Social platforms
    "TIKTOK_API_KEY": {"service": "tiktok", "description": "TikTok API", "rotation": False},
    "FACEBOOK_ACCESS_TOKEN": {"service": "facebook", "description": "Facebook Graph API", "rotation": False},
    "INSTAGRAM_ACCESS_TOKEN": {"service": "instagram", "description": "Instagram Basic Display", "rotation": False},
    "LINKEDIN_ACCESS_TOKEN": {"service": "linkedin", "description": "LinkedIn API", "rotation": False},
    "REDDIT_CLIENT_ID": {"service": "reddit", "description": "Reddit API client ID", "rotation": False},
    "REDDIT_CLIENT_SECRET": {"service": "reddit", "description": "Reddit API secret", "rotation": False},
    "QUORA_ACCESS_TOKEN": {"service": "quora", "description": "Quora API", "rotation": False},
    "PINTEREST_ACCESS_TOKEN": {"service": "pinterest", "description": "Pinterest API", "rotation": False},

    # Media / design
    "POLLINATIONS_API_KEY": {"service": "pollinations", "description": "Pollinations AI media", "rotation": False},
    "MAGIC_HOUR_API_KEY": {"service": "magichour", "description": "Magic Hour video API", "rotation": False},
    "SEGMAKER_API_KEY": {"service": "segmaker", "description": "Segmaker API", "rotation": False},
    "NVIDIA_API_KEY": {"service": "nvidia", "description": "NVIDIA AI API", "rotation": False},

    # Business
    "GUMROAD_API_KEY": {"service": "gumroad", "description": "Gumroad API", "rotation": False},
    "STRIPE_API_KEY": {"service": "stripe", "description": "Stripe payment API", "rotation": False},

    # Analytics
    "GSC_EMAIL": {"service": "google-search-console", "description": "GSC service account email", "rotation": False},
    "GSC_PRIVATE_KEY": {"service": "google-search-console", "description": "GSC private key", "rotation": False},

    # Other
    "BUFFER_ACCESS_TOKEN": {"service": "buffer", "description": "Buffer publish API", "rotation": False},
}

# Services with multi-key failover support
FAILOVER_SERVICES = {
    "magichour": {
        "keys": ["MAGIC_HOUR_API_KEY_1", "MAGIC_HOUR_API_KEY_2", "MAGIC_HOUR_API_KEY_3"],
        "files": [ROOT / "Businesses" / "Digital-Products-Business" / "Infrastructure" / "API-Keys" / "magichour_keys.json"],
    },
}


def check_env_vars() -> dict:
    """Check which keys have environment variables set."""
    results = {}
    for key_name, info in KNOWN_KEYS.items():
        value = os.environ.get(key_name) or os.environ.get(key_name.lower())
        status = "SET" if value else "MISSING"
        results[key_name] = {
            "service": info["service"],
            "description": info["description"],
            "status": status,
            "has_env_var": status == "SET",
        }
    return results


def check_env_file() -> dict:
    """Check which keys are defined in .env or .env.example."""
    results = {}
    env_vars = set()

    # Parse .env.example
    if ENV_EXAMPLE.exists():
        for line in ENV_EXAMPLE.read_text(encoding="utf-8").split("\n"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key = line.split("=")[0].strip()
                env_vars.add(key)

    # Check .env
    env_values = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").split("\n"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                env_values[key] = value.strip()

    for key_name in KNOWN_KEYS:
        in_example = key_name in env_vars
        in_env = key_name in env_values
        has_value = in_env and bool(env_values[key_name])
        results[key_name] = {
            "service": KNOWN_KEYS[key_name]["service"],
            "in_env_example": in_example,
            "in_env_file": in_env,
            "has_value": has_value,
            "status": "OK" if has_value else "WARN" if in_example else "MISSING",
        }

    return results


def show_inventory():
    """Display API key inventory."""
    env_check = check_env_vars()
    file_check = check_env_file()

    print(f"\n{'='*60}")
    print(f"  API KEY INVENTORY — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*60}")

    for key_name, info in sorted(KNOWN_KEYS.items()):
        env_status = env_check.get(key_name, {}).get("status", "?")
        file_status = file_check.get(key_name, {}).get("status", "?")

        status_icon = {"OK": "✅", "SET": "✅", "WARN": "⚠️", "MISSING": "❌"}.get(env_status, "?")
        print(f"  {status_icon} {key_name:30s} | {info['description']:30s} | env:{env_status} | file:{file_status}")

    # Summary
    count_total = len(KNOWN_KEYS)
    count_set = sum(1 for v in env_check.values() if v.get("status") == "SET")
    count_missing = sum(1 for v in env_check.values() if v.get("status") == "MISSING")

    print(f"\n  Summary: {count_set}/{count_total} set ({count_missing} missing)")


def rotate_service(service: str) -> dict:
    """Rotate keys for a service with failover support."""
    if service not in FAILOVER_SERVICES:
        return {"status": "error", "detail": f"No failover config for '{service}'", "service": service}

    config = FAILOVER_SERVICES[service]
    result = {"service": service, "timestamp": datetime.now().isoformat(), "status": "checking"}

    # Check which keys are currently in env
    current_key = os.environ.get(config["keys"][0]) if len(config["keys"]) > 0 else None

    if current_key:
        # Try next key in the list
        for i, key_name in enumerate(config["keys"]):
            value = os.environ.get(key_name)
            if value and value != current_key:
                # Found an alternate key
                result["previous_key"] = config["keys"][0]
                result["new_key"] = key_name
                result["status"] = "ready_for_rotation"

                _log(f"[API] Service '{service}' can rotate: {config['keys'][0]} -> {key_name}")
                return result
        result["status"] = "no_alternate_found"
    else:
        result["status"] = "no_current_key"

    return result


def export_report() -> dict:
    """Export full API key status report."""
    env_check = check_env_vars()
    file_check = check_env_file()

    report = {
        "timestamp": datetime.now().isoformat(),
        "total_keys": len(KNOWN_KEYS),
        "env_set": sum(1 for v in env_check.values() if v.get("has_env_var")),
        "env_missing": sum(1 for v in env_check.values() if not v.get("has_env_var")),
        "in_example": sum(1 for v in file_check.values() if v.get("in_env_example")),
        "in_env_file": sum(1 for v in file_check.values() if v.get("in_env_file")),
        "keys": {k: v for k, v in env_check.items()},
    }
    return report


def main():
    parser = argparse.ArgumentParser(description="API Key Manager")
    parser.add_argument("--check", action="store_true", help="Check all keys have env vars")
    parser.add_argument("--rotate", type=str, help="Rotate keys for a service")
    parser.add_argument("--export", action="store_true", help="Export key status report")
    args = parser.parse_args()

    if args.check:
        results = check_env_vars()
        for key, info in sorted(results.items()):
            icon = "✅" if info["has_env_var"] else "❌"
            print(f"  {icon} {key:30s} {info['description']}")
        return

    if args.rotate:
        result = rotate_service(args.rotate)
        print(json.dumps(result, indent=2))
        return

    if args.export:
        report = export_report()
        print(json.dumps(report, indent=2))
        return

    # Default: show inventory
    show_inventory()


def _log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


if __name__ == "__main__":
    main()
