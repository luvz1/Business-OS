#!/usr/bin/env python3
"""
Secrets Manager — Loads and manages secrets across the Business-OS.

Provides a unified interface for accessing API keys and secrets from
.env files, environment variables, and key stores.

Usage:
    python secrets_manager.py                       # List all secret sources
    python secrets_manager.py --get <key>           # Get a secret value
    python secrets_manager.py --verify              # Verify all secrets accessible
    python secrets_manager.py --missing             # Show missing secrets only
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


class SecretsManager:
    """Unified secrets access across env vars, .env files, and key stores."""

    def __init__(self):
        self._env_file = ROOT / ".env"
        self._env_example = ROOT / ".env.example"
        self._env_cache = None

    def _load_env_file(self) -> dict:
        """Load variables from .env file."""
        if self._env_cache is not None:
            return self._env_cache
        self._env_cache = {}
        if self._env_file.exists():
            for line in self._env_file.read_text(encoding="utf-8").split("\n"):
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    self._env_cache[key.strip()] = value.strip()
        return self._env_cache

    def get(self, key: str, default: str = "") -> str:
        """Get a secret value: env var first, then .env file."""
        # Check environment variable first
        value = os.environ.get(key) or os.environ.get(key.lower(), "")
        if value:
            return value
        # Check .env file
        env_vars = self._load_env_file()
        return env_vars.get(key, default)

    def has(self, key: str) -> bool:
        """Check if a secret is available."""
        return bool(self.get(key))

    def list_available(self) -> dict:
        """List all available secrets (keys only, not values)."""
        secrets = {}

        # From .env.example (known vars)
        if self._env_example.exists():
            for line in self._env_example.read_text(encoding="utf-8").split("\n"):
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key = line.split("=")[0].strip()
                    secrets[key] = {
                        "source": "env_example",
                        "available": self.has(key),
                    }

        # From .env
        env_vars = self._load_env_file()
        for key in env_vars:
            if key not in secrets:
                secrets[key] = {
                    "source": "env_file",
                    "available": self.has(key),
                }

        # From actual env
        for key, value in os.environ.items():
            if key not in secrets and not key.islower():
                secrets[key] = {
                    "source": "env_var",
                    "available": bool(value),
                }

        return secrets

    def verify(self) -> dict:
        """Verify all known secrets are accessible."""
        available = self.list_available()
        count_available = sum(1 for v in available.values() if v.get("available"))
        count_total = len(available)
        return {
            "timestamp": datetime.now().isoformat(),
            "total": count_total,
            "available": count_available,
            "missing": count_total - count_available,
            "status": "PASS" if count_available == count_total else "WARN",
        }


def main():
    parser = argparse.ArgumentParser(description="Secrets Manager")
    parser.add_argument("--get", type=str, help="Get a secret value")
    parser.add_argument("--verify", action="store_true", help="Verify all secrets accessible")
    parser.add_argument("--missing", action="store_true", help="Show missing secrets only")
    args = parser.parse_args()

    sm = SecretsManager()

    if args.get:
        value = sm.get(args.get)
        if value:
            # Show partial value
            if len(value) > 12:
                print(f"{value[:6]}...{value[-4:]}")
            else:
                print("*** (set)")
        else:
            print(f"(not set)")
        return

    if args.verify:
        result = sm.verify()
        status_icon = {"PASS": "✅", "WARN": "⚠️"}.get(result["status"], "❌")
        print(f"{status_icon} {result['available']}/{result['total']} secrets available ({result['missing']} missing)")
        return

    if args.missing:
        available = sm.list_available()
        for key, info in sorted(available.items()):
            if not info.get("available"):
                print(f"  ❌ {key}")
        return

    # Default: list all
    available = sm.list_available()
    print(f"\nSecrets Inventory ({len(available)} total):")
    for key, info in sorted(available.items()):
        icon = "✅" if info.get("available") else "❌"
        print(f"  {icon} {key:30s} ({info.get('source', '?')})")


if __name__ == "__main__":
    main()
