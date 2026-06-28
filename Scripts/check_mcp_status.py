#!/usr/bin/env python3
"""Check MCP server status for Business-OS"""
import json, os, sys
from pathlib import Path

# Force UTF-8 for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

os.chdir(Path(__file__).parent.parent)
from dotenv import load_dotenv
load_dotenv()

with open('.mcp.json') as f:
    data = json.load(f)

servers = data.get('mcpServers', {})
print(f"{'MCP Server':<25} {'Type':<10} {'Transport':<10} {'Status':<12} {'Issue'}")
print("-" * 80)

issues = []

for name, cfg in sorted(servers.items()):
    stype = cfg.get('type', 'stdio')
    env_vars = cfg.get('env', {})

    missing_vars = []
    for k, v in env_vars.items():
        if v and '${' in v and '}' in v:
            env_name = v.split('${')[1].split('}')[0]
            actual = os.getenv(env_name)
            if not actual:
                missing_vars.append(env_name)

    transport = 'stdio'
    if stype == 'http':
        transport = 'http'
        url = cfg.get('url', '')
        missing_vars.extend([f'URL unreachable: {url}' if '${' in url else ''])

    if missing_vars:
        status = 'BROKEN'
        issue = f"Missing: {', '.join(missing_vars)}"
    elif name == 'gsc':
        status = 'BROKEN'
        issue = 'Needs Google Cloud OAuth project'
    elif name == 'social-analytics':
        status = 'BROKEN'
        issue = 'Needs SOCIAL_ANALYTICS_API_KEY signup'
    elif name == 'higgsfield':
        status = 'PARTIAL'
        issue = 'Needs browser OAuth at mcp.higgsfield.ai/mcp'
    elif name == 'notebooklm':
        status = 'PARTIAL'
        issue = 'May need setup_auth re-run'
    elif name == 'agent-browser':
        status = 'DISABLED'
        issue = 'Not in enabledMcpjsonServers'
    elif name == 'resend':
        env_check = os.getenv('RESEND_API_KEY')
        if env_check:
            status = 'DISABLED'
            issue = 'Not in enabledMcpjsonServers'
        else:
            status = 'BROKEN'
            issue = 'Missing RESEND_API_KEY'
    else:
        status = 'READY'
        issue = 'Configured'

    print(f"{name:<25} {stype:<10} {transport:<10} {status:<12} {issue}")
    if 'BROKEN' in status or 'PARTIAL' in status or 'DISABLED' in status:
        issues.append((name, status, issue))

print(f"\n{'='*60}")
print(f"Total MCPs: {len(servers)} | Issues: {len(issues)}")
print(f"{'='*60}")
print()

if issues:
    print("=== FIXABLE ISSUES ===")
    print()

    # Disabled servers
    disabled = [i for i in issues if 'DISABLED' in i[1]]
    if disabled:
        print("1. ENABLE DISABLED SERVERS (in ~/.claude.json):")
        for n, s, i in disabled:
            print(f"   - {n}: {i}")
        print("   Fix: Add to enabledMcpjsonServers in project settings")
        print()

    # Missing env vars but we have them
    all_env_ok = True
    for name, cfg in sorted(servers.items()):
        for k, v in cfg.get('env', {}).items():
            if v and '${' in v and '}' in v:
                env_name = v.split('${')[1].split('}')[0]
                actual = os.getenv(env_name)
                if actual:
                    pass  # Already handled above

    print("2. BROKEN (needs external setup):")
    print("   - gsc: Google Cloud project + Search Console API + OAuth")
    print("   - social-analytics: Sign up at social.ezbizservices.com for API key")
    print()

    print("3. AUTH NEEDED (interactive):")
    print("   - notebooklm: Run 'setup_auth' tool for Google login")
    print("   - higgsfield: Open https://mcp.higgsfield.ai/mcp in browser")
    print()

    print(f"4. Missing env vars: {[i for i in issues if 'Missing' in i[2]]}")

# Check enabledMcpjsonServers from .claude.json
claude_path = Path.home() / '.claude.json'
if claude_path.exists():
    with open(claude_path) as f:
        claude_data = json.load(f)
    biz_path = str(Path.cwd()).replace('\\', '/').replace(':','')
    for proj_key, proj_val in claude_data.get('projects', {}).items():
        if 'Business-OS' in proj_key or 'business' in proj_key.lower():
            enabled = proj_val.get('enabledMcpjsonServers', [])
            print(f"\n{'='*60}")
            print("ENABLED MCP SERVERS (from ~/.claude.json):")
            for e in sorted(enabled):
                print(f"  {'✅' if e in servers else '❌ UNKNOWN'} {e}")

            not_enabled = [s for s in servers if s not in enabled]
            if not_enabled:
                print(f"\nNOT ENABLED: {', '.join(not_enabled)}")
            break
