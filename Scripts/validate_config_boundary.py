#!/usr/bin/env python3
"""Config Portal Boundary Validator.

Checks that MCP server definitions live ONLY in Business-OS/.mcp.json
and that ~/.claude.json has mcpServers: {} (empty) in all project sections.

Usage:
    python Scripts/validate_config_boundary.py

Exit codes:
    0 - Config boundary is clean
    1 - Boundary breach(es) detected
"""

import json
import sys
from pathlib import Path

# Windows console compatibility
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")


BUSINESS_OS = Path(r"C:\Users\tnduk\Business-OS")
CLAUDE_JSON = Path(r"C:\Users\tnduk\.claude.json")
MCP_JSON = BUSINESS_OS / ".mcp.json"


def check_claude_json() -> list[str]:
    """Check ~/.claude.json has no inline mcpServers in any project section."""
    breaches = []
    try:
        with open(CLAUDE_JSON, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        return [f"  !!Cannot read ~/.claude.json: {e}"]

    projects = data.get("projects", {})
    if not projects:
        return ["  [WARN] No 'projects' key found in ~/.claude.json"]

    for project_path, project_config in projects.items():
        servers = project_config.get("mcpServers", {})
        if server_count := len(servers):
            breach = (
                f"  !!BREACH: project '{project_path}' has "
                f"{server_count} inline MCP server(s): {list(servers.keys())}"
            )
            breaches.append(breach)
        else:
            pass  # mcpServers is empty — clean

    if not breaches:
        print("  [OK] ~/.claude.json — mcpServers: {} in all project sections")
    return breaches


def check_mcp_json_exists() -> list[str]:
    """Check Business-OS/.mcp.json exists and is valid JSON."""
    breaches = []
    if not MCP_JSON.exists():
        breaches.append(f"  !!BREACH: {MCP_JSON} does not exist")
        return breaches

    try:
        with open(MCP_JSON, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        breaches.append(f"  !!BREACH: {MCP_JSON} is invalid JSON: {e}")
        return breaches

    servers = data.get("mcpServers", {})
    if not servers:
        breaches.append(f"  !!BREACH: {MCP_JSON} has no mcpServers defined")
    else:
        print(f"  [OK] {MCP_JSON} — {len(servers)} MCP servers defined:")
        for name, config in sorted(servers.items()):
            transport = config.get("type", "unknown")
            print(f"      • {name} ({transport})")
    return breaches


def check_claude_json_enabled_mcps() -> list[str]:
    """Check Business-OS project section has enabledMcpjsonServers populated."""
    breaches = []
    try:
        with open(CLAUDE_JSON, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

    bizos = data.get("projects", {}).get("C:/Users/tnduk/Business-OS", {})
    enabled = bizos.get("enabledMcpjsonServers", [])

    if not enabled:
        breaches.append(
            "  !!BREACH: Business-OS project has empty enabledMcpjsonServers — "
            "no MCP servers will load"
        )
    else:
        print(f"  [OK] enabledMcpjsonServers has {len(enabled)} servers configured")
    return breaches


def main():
    print("== Config Portal Boundary Validator ==")
    print(f"  ~/.claude.json : {CLAUDE_JSON}")
    print(f"  .mcp.json      : {MCP_JSON}")
    print()

    all_breaches = []
    all_breaches += check_claude_json()
    all_breaches += check_mcp_json_exists()
    all_breaches += check_claude_json_enabled_mcps()

    print()
    if all_breaches:
        print("!! BOUNDARY BREACHES DETECTED:")
        for b in all_breaches:
            print(b)
        print()
        print("Remediation:")
        print("  1. Move inline mcpServers from ~/.claude.json to Business-OS/.mcp.json")
        print("  2. Set mcpServers: {} in ~/.claude.json")
        print("  3. Set enabledMcpjsonServers in the Business-OS project section")
        print("  4. Re-run this validator")
        sys.exit(1)
    else:
        print("[OK] Config portal boundary is clean. No breaches detected.")
        sys.exit(0)


if __name__ == "__main__":
    main()
