#!/usr/bin/env python3
"""
MCP Health Check — Standalone / GitHub Action

Tests all MCP servers by hitting their public API endpoints directly.
Can run on any machine with Python 3 and curl/requests.

Usage:
    python Scripts/check_mcp_health.py          # uses .env for keys
    python Scripts/check_mcp_health.py --json   # JSON output (for CI)
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime

# ── Configuration ──────────────────────────────────────────────────────────
SERVICES = [
    {
        "name": "Firecrawl",
        "test": lambda key: _curl(
            "POST", "https://api.firecrawl.dev/v1/search",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            body='{"query":"test","limit":1}',
            expect_contains='"success":true'
        ),
        "key_var": "FIRECRAWL_API_KEY",
    },
    {
        "name": "WoopSocial (API reachable)",
        "test": lambda key: _curl(
            "POST", "https://api.woopsocial.com/posts/validate",
            headers={"x-api-key": key, "Content-Type": "application/json"},
            body='{"content":[{"text":"health check"}],"schedule":{"type":"DRAFT"},"socialAccounts":[]}',
            expect_contains="validation"  # Will get 422 (expected) not 401/403
        ),
        "key_var": "WOOP_API_KEY",
    },
    {
        "name": "GitHub API",
        "test": lambda key: _curl(
            "GET", "https://api.github.com/repos/luvz1/Business-OS",
            headers={"Authorization": f"token {key}", "Accept": "application/vnd.github.v3+json"},
            expect_contains='"full_name"'
        ),
        "key_var": "GITHUB_TOKEN",
    },
    {
        "name": "muapi CLI",
        "test": lambda _: _run("npx muapi-cli --version 2>&1", expect_contains="0."),
        "key_var": None,
    },
]

# ── Helpers ────────────────────────────────────────────────────────────────

def _curl(method, url, headers=None, body=None, expect_contains=None):
    """Run curl and return (ok, detail)."""
    cmd = ["curl", "-s", "-o", "-", "-w", "\n%{http_code}", "-X", method]
    for k, v in (headers or {}).items():
        cmd.extend(["-H", f"{k}: {v}"])
    if body:
        cmd.extend(["-d", body])
    cmd.append(url)

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT (15s)"
    except FileNotFoundError:
        return False, "curl not found"

    output = result.stdout.strip()
    if not output:
        return False, f"empty response (stderr: {result.stderr[:200]})"

    *body_lines, http_code = output.rsplit("\n", 1)
    http_code = http_code.strip()
    body_text = "\n".join(body_lines)

    if expect_contains and expect_contains in body_text:
        return True, f"HTTP {http_code} — matched expected pattern"
    if not expect_contains and http_code.startswith("2"):
        return True, f"HTTP {http_code}"
    return False, f"HTTP {http_code}, body: {body_text[:300]}"


def _run(cmd, expect_contains=None):
    """Run a shell command and return (ok, detail)."""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT (15s)"
    except Exception as e:
        return False, str(e)

    output = (result.stdout + result.stderr).strip()
    if expect_contains and expect_contains in output:
        return True, output[:200]
    if not expect_contains and result.returncode == 0:
        return True, output[:200]
    return False, output[:300]


def load_env():
    """Load .env file if it exists."""
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, _, v = line.partition("=")
                    os.environ.setdefault(k.strip(), v.strip())


# ── Main ───────────────────────────────────────────────────────────────────

def main():
    load_env()

    results = []
    for svc in SERVICES:
        name = svc["name"]
        key = os.environ.get(svc["key_var"]) if svc["key_var"] else "none"
        if not key and svc["key_var"]:
            results.append({"name": name, "status": "SKIPPED", "detail": f"${svc['key_var']} not set"})
            continue

        try:
            ok, detail = svc["test"](key)
            status = "WORKING" if ok else "BROKEN"
        except Exception as e:
            status = "ERROR"
            detail = str(e)

        results.append({"name": name, "status": status, "detail": detail})

    # ── Summary ────────────────────────────────────────────────────────────
    working = sum(1 for r in results if r["status"] == "WORKING")
    broken = sum(1 for r in results if r["status"] == "BROKEN")
    skipped = sum(1 for r in results if r["status"] == "SKIPPED")
    errored = sum(1 for r in results if r["status"] == "ERROR")

    report = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "results": results,
        "summary": {
            "total": len(results),
            "working": working,
            "broken": broken,
            "skipped": skipped,
            "errored": errored,
        },
    }

    if "--json" in sys.argv:
        print(json.dumps(report, indent=2))
    else:
        print("\n═══════════════════════════════════════════")
        print("        MCP HEALTH CHECK REPORT")
        print("═══════════════════════════════════════════\n")
        for r in results:
            icon = {"WORKING": "✅", "BROKEN": "❌", "SKIPPED": "⚠️", "ERROR": "💥"}.get(r["status"], "❓")
            print(f"{icon} {r['name']}: {r['status']} — {r['detail']}")

        print(f"\n📊 Summary: {len(results)} MCPs | ✅ {working} working | ❌ {broken} broken "
              f"| ⚠️ {skipped} skipped | 💥 {errored} errored")

        if broken > 0 or errored > 0:
            print("\n⚠️ Action needed: Fix the failing MCPs above.")
            sys.exit(1)

    return report


if __name__ == "__main__":
    main()
