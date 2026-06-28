import json, os
from pathlib import Path
os.chdir(Path(__file__).parent.parent)
from dotenv import load_dotenv
load_dotenv()

with open('.mcp.json') as f:
    servers = json.load(f)['mcpServers']

for name in sorted(servers):
    cfg = servers[name]
    t = cfg.get('type', 'stdio')
    env = cfg.get('env', {})
    url = cfg.get('url', '')

    auth_needed = []
    auth_ok = True

    if t == 'http' and url:
        auth_needed.append(f'remote: {url}')

    for k, v in env.items():
        if '${' in v and '}' in v:
            en = v.split('${')[1].split('}')[0]
            actual = os.getenv(en, '')
            if actual:
                auth_needed.append(f'{en}=SET')
            else:
                auth_needed.append(f'{en}=MISSING')
                auth_ok = False

    status = 'OK' if auth_ok else 'MISSING ENV'
    print(f'{name:22s} {t:6s} {status:12s} {" | ".join(auth_needed)}')
