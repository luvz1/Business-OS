import json, os, sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

os.chdir(Path(__file__).parent.parent)
from dotenv import load_dotenv
load_dotenv()

with open('.mcp.json') as f:
    data = json.load(f)
servers = data.get('mcpServers', {})

print(f"{'MCP':<22} {'Type':<8} {'Env Status':<30} {'Issue'}")
print("-"*80)

issues = []
for name in sorted(servers):
    cfg = servers[name]
    stype = cfg.get('type', 'stdio')
    env_vars = cfg.get('env', {})
    missing = []
    for k, v in env_vars.items():
        if v and '${' in v and '}' in v:
            en = v.split('${')[1].split('}')[0]
            if not os.getenv(en):
                missing.append(en)

    # Known states
    state = 'OK'
    note = ''
    if missing:
        state = 'BROKEN'
        note = f'missing: {",".join(missing)}'
    elif name == 'gsc':
        state = 'BROKEN'
        note = 'needs GCP OAuth project'
    elif name == 'social-analytics':
        state = 'BROKEN'
        note = 'needs API key signup'
    elif name == 'higgsfield':
        state = 'PARTIAL'
        note = 'needs browser OAuth'
    elif name == 'notebooklm':
        state = 'PARTIAL'
        note = 'may need auth re-run'
    elif name == 'agent-browser':
        state = 'DISABLED'
        note = 'not in enabledMcpjsonServers'
    elif name == 'resend':
        if os.getenv('RESEND_API_KEY'):
            state = 'DISABLED'
            note = 'not in enabledMcpjsonServers'
        else:
            state = 'BROKEN'
            note = 'missing RESEND_API_KEY'
    else:
        # Test connectivity
        note = 'configured'

    print(f"{name:<22} {stype:<8} {state:<12} {note}")
    if state != 'OK':
        issues.append((name, state, note))

print(f"\nTotal: {len(servers)} servers | Issues: {len(issues)}")
print()

# Check enabled list
claude = Path.home() / '.claude.json'
if claude.exists():
    with open(claude) as f:
        cd = json.load(f)
    for pk, pv in cd.get('projects', {}).items():
        if 'Business' in pk:
            enabled = pv.get('enabledMcpjsonServers', [])
            not_enabled = [s for s in servers if s not in enabled]
            if not_enabled:
                print(f"Not enabled in session: {', '.join(not_enabled)}")
