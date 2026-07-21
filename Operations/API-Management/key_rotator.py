#!/usr/bin/env python3
"""
Key Rotator — Automatic API key rotation with multi-account failover.

Uses stored key files to cycle through API keys when one reaches
its rate limit or quota. Supports MagicHour, Pollinations, and
other services with multiple key files.

Usage:
    python key_rotator.py                          # Rotate all eligible keys
    python key_rotator.py --dry-run                # Report without rotating
    python key_rotator.py --service magichour      # Rotate only one service
    python key_rotator.py --show-keys              # Show available key sets
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

# Key storage locations
KEY_STORES = {
    "magichour": {
        "env_var": "MAGIC_HOUR_API_KEY",
        "key_file": ROOT / "Businesses" / "Digital-Products-Business" / "Infrastructure" / "API-Keys" / "magichour_keys.json",
        "key_field": "api_key",
    },
    "nvidia": {
        "env_var": "NVIDIA_API_KEY",
        "key_file": ROOT / "Businesses" / "Digital-Products-Business" / "Infrastructure" / "API-Keys" / "nvidia_keys.json",
        "key_field": "api_key",
    },
    "pollinations": {
        "env_var": "POLLINATIONS_API_KEY",
        "key_file": ROOT / "Businesses" / "Digital-Products-Business" / "Infrastructure" / "API-Keys" / "pollinations_key.json",
        "key_field": "api_key",
    },
    "buffer": {
        "env_var": "BUFFER_ACCESS_TOKEN",
        "key_file": ROOT / "Businesses" / "Digital-Products-Business" / "Infrastructure" / "API-Keys" / "buffer_key.json",
        "key_field": "access_token",
    },
}


def load_key_set(service: str) -> list:
    """Load all available keys for a service from its key file."""
    config = KEY_STORES.get(service)
    if not config:
        return []

    key_file = config["key_file"]
    if not key_file.exists():
        return []

    try:
        data = json.loads(key_file.read_text(encoding="utf-8"))
        # Handle both single key and key array formats
        if isinstance(data, list):
            keys = data
        elif isinstance(data, dict):
            field = config["key_field"]
            if field in data:
                keys = [data]
            else:
                # Try to find an array
                for val in data.values():
                    if isinstance(val, list):
                        keys = val
                        break
                else:
                    keys = [data]
        else:
            return []

        return keys
    except Exception:
        return []


def get_active_key(service: str) -> str:
    """Get the currently active key for a service from env."""
    config = KEY_STORES.get(service)
    if not config:
        return ""
    return os.environ.get(config["env_var"], os.environ.get(config["env_var"].lower(), ""))


def rotate_key(service: str, dry_run: bool = False) -> dict:
    """Rotate to the next available key for a service."""
    config = KEY_STORES.get(service)
    if not config:
        return {"status": "error", "detail": f"Unknown service: {service}"}

    keys = load_key_set(service)
    if not keys:
        return {"status": "error", "detail": f"No key store found for {service}"}

    current = get_active_key(service)
    field = config["key_field"]
    current_key_val = ""
    for k in keys:
        if isinstance(k, dict) and k.get(field):
            current_key_val = k[field]

    if not current_key_val:
        return {"status": "error", "detail": "No key value in store", "service": service}

    result = {
        "service": service,
        "env_var": config["env_var"],
        "current_value": current[:8] + "..." if current and len(current) > 8 else "not_set",
        "key_file": str(config["key_file"]),
        "available_keys": len(keys),
        "timestamp": datetime.now().isoformat(),
    }

    # Find the next key that isn't the current one
    for k in keys:
        val = k.get(field, "") if isinstance(k, dict) else str(k) if isinstance(k, str) else ""
        if val and val != current:
            result["new_value"] = val[:8] + "..." if len(val) > 8 else val
            result["status"] = "ready"

            if not dry_run:
                # Update the env var (session-only — .env update requires manual intervention)
                os.environ[config["env_var"]] = val
                result["env_updated"] = True

                # Mark rotation in key file
                if isinstance(k, dict):
                    k["last_used"] = datetime.now().isoformat()

                key_data = keys
                if isinstance(key_data, list):
                    config["key_file"].write_text(json.dumps(key_data, indent=2), encoding="utf-8")
                    result["key_file_updated"] = True

            return result

    result["status"] = "no_alternate"
    return result


def show_available_keys():
    """Display all available key sets."""
    for service, config in KEY_STORES.items():
        keys = load_key_set(service)
        current = get_active_key(service)
        icon = "✅" if current else "❌"
        print(f"\n  {icon} {service}:")
        print(f"     Env var: {config['env_var']}")
        print(f"     Key file: {config['key_file'].relative_to(ROOT)}")
        print(f"     Available: {len(keys)} key(s)")
        if current:
            print(f"     Current: {current[:12]}...{current[-4:]}" if len(current) > 16 else f"     Current: {current}")


def main():
    parser = argparse.ArgumentParser(description="API Key Rotator")
    parser.add_argument("--dry-run", action="store_true", help="Report without rotating")
    parser.add_argument("--service", type=str, help="Rotate only one service")
    parser.add_argument("--show-keys", action="store_true", help="Show available key sets")
    args = parser.parse_args()

    if args.show_keys:
        show_available_keys()
        return

    if args.service:
        result = rotate_key(args.service, dry_run=args.dry_run)
        print(json.dumps(result, indent=2))
        return

    # Rotate all
    results = {}
    for service in KEY_STORES:
        result = rotate_key(service, dry_run=args.dry_run)
        results[service] = result
        print(f"  {service}: {result['status']}")

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
