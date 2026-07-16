# 🔌 Installed MCPs

> **Owned By:** Infrastructure-Agent · **Last Updated:** 2026-06-14 · **Phase:** 11

---

## Active MCPs

| # | MCP | Version | Purpose | Installed | Authenticated | Tested | Ready |
|---|-----|---------|---------|-----------|---------------|--------|-------|
| 1 | `playwright` | 0.0.76 | Browser automation (navigation, clicks, screenshots, form filling, network inspection) | ✅ | ❌ No auth needed | ✅ 23+ tools via stdio | ✅ **READY** |
| 2 | `chrome-devtools` | 1.2.0 | Chrome DevTools protocol — performance, network, DOM, screenshots, coverage | ✅ | ❌ No auth needed | ✅ Version 1.2.0 | 🟡 Chrome must be running |
| 3 | `notebooklm` | 2.0.0 | Google NotebookLM research partner — Gemini 2.5, RAG sessions, audio generation | ✅ | 🟡 Needs `setup_auth` | ✅ 20 tools | 🟡 Auth pending |
| 4 | `github` | 2025.4.8 | GitHub API — issues, PRs, repos, search (deprecated, still functional) | ✅ | 🔴 `gh auth login` needed | ✅ Server starts | 🔴 Auth needed |
| 5 | `firecrawl` | 3.20.4 | Web scraping, search, LLM content analysis, batch page processing | ✅ | ✅ API key configured | 🟡 Binary runs | 🟡 Needs session restart to activate |
| 6 | `muapi` | 0.2.5 | 100+ generative AI models — image (flux/Midjourney), video (veo3/kling), audio (Suno) | ✅ | ✅ API key configured | 🟡 CLI works | 🟡 Needs session restart to activate |
| 7 | `gsc` | 2.2.2 | Google Search Console — SEO analysis, quick wins, traffic drops, content decay, indexing | ✅ | 🔴 Needs Google Cloud OAuth | 🟡 Server starts | 🔴 Needs GCP project |
| 8 | `claude-peers` | 0.8.3 | Claude Code peer discovery & messaging — multi-agent collaboration, LAN/WAN federation | ✅ | 🟡 Needs broker init | 🟡 CLI works | 🟡 Needs `rotate-token` |
| 9 | `woopsocial` | Latest | Social media publishing & scheduling — 13 tools across 7 platforms (Facebook, Instagram, LinkedIn, Pinterest, YouTube, TikTok, X/Twitter) | ✅ (Remote HTTP) | ✅ API key configured | ✅ Remote server | ✅ **READY** |
| 10 | `buffer` | Latest | Buffer social media publishing — YouTube & Bluesky via HTTP API (https://mcp.buffer.com/mcp) | ✅ HTTP (remote) | ✅ BUFFER_ACCESS_TOKEN configured in `.mcp.json` | ✅ Server added to `.mcp.json` | ✅ **READY** |
| 11 | `pollinations` | Latest | Multimodal generative AI — images, video, text, audio, speech via pollinations.ai | ✅ npx: @pollinations/mcp | ✅ Key configured in DPB.env | ✅ npm installed globally | 🟡 Needs session restart |

---

## Config Location

MCP servers are now configured via **portable `.mcp.json`** at `Business-OS/.mcp.json` (canonical source). The global `~/.claude.json` uses `mcpServers: {}` with `enabledMcpjsonServers` pointing to the portable config. See `MCP/README.md` for details.

---

## Authentication Matrix

| MCP | Auth Type | Status | How to Activate |
|-----|-----------|--------|-----------------|
| Playwright | None | ✅ Bypassed | Nothing needed |
| Chrome DevTools | None | ✅ Bypassed | Chrome must be running |
| NotebookLM | Google OAuth (browser) | 🟡 Pending | Call `setup_auth` MCP tool |
| GitHub | GitHub OAuth (device code) | 🔴 Blocked | `! gh auth login --web -h github.com` → enter code at github.com/login/device |
| Firecrawl | API Key | ✅ Configured | Key set in `.mcp.json` + `.env` |
| muapi | API Key | ✅ Configured | Key set in `.mcp.json` + `.env` |
| GSC | Google Cloud OAuth | 🔴 Blocked | Create GCP project → enable Search Console API → set env vars |
| Claude Peers | Token-based | 🟡 Pending | `npx claude-peers rotate-token` |
| WoopSocial | API Key | ✅ Configured | Key set in `.env` and registered via `claude mcp add` |
| Buffer | API Token | ✅ Configured | `BUFFER_ACCESS_TOKEN` set in `.env` |
| Pollinations | API Key | ✅ Configured | `POLLINATIONS_API_KEY` in DPB's `.env` |

---

## Connection Configuration

### Canonical Config (`Business-OS/.mcp.json`)

All MCP server definitions are in the **portable `.mcp.json`** at the project root:

| File | Role |
|------|------|
| `Business-OS/.mcp.json` | ✅ **Canonical** — all 10 MCP server definitions |
| `Business-OS/MCP/.mcp.json` | 🔄 Mirror of root config |
| `~/.claude.json` | ⚙️ Auto-managed runtime; `mcpServers: {}`, `enabledMcpjsonServers` points to `.mcp.json` |

### Claude Code Global (`~/.claude.json` — `C:/Users/tnduk/Business-OS` project)

After migration, the global config is clean:

```json
{
  "mcpServers": {},
  "enabledMcpjsonServers": [
    "playwright", "github", "chrome-devtools", "notebooklm",
    "firecrawl", "muapi", "claude-peers", "gsc", "woopsocial",
    "buffer", "pollinations"
  ]
}
```

Claude Code loads the server definitions from `Business-OS/.mcp.json` and enables only those listed in `enabledMcpjsonServers`.

---

## Globally Installed npm Packages (MCP-related)

```
@playwright/mcp@0.0.76                         ✅ Playwright MCP
@modelcontextprotocol/server-github@2025.4.8  ✅ GitHub MCP (deprecated)
firecrawl-mcp@3.20.4                           ✅ Firecrawl MCP
chrome-devtools-mcp@1.2.0                      ✅ Chrome DevTools MCP
notebooklm-mcp@2.0.0                           ✅ NotebookLM MCP
muapi-cli@0.2.5                                ✅ OpenGen MCP
claude-peers@0.8.3                             ✅ Claude Peers MCP
suganthan-gsc-mcp@2.2.2                        ✅ Google Search Console MCP
@gkzhb/crawl4ai-mcp@0.2.2                      ⏸️ Crawl4AI (non-functional, needs Docker)
@woopsocial/mcp                                 ✅ WoopSocial Social Media MCP
@pollinations/mcp                                ✅ Pollinations AI MCP
buffer (HTTP)                                    ✅ Buffer Social Media Publishing (YouTube + Bluesky)
```

> **Note:** Buffer uses remote HTTP MCP (`https://mcp.buffer.com/mcp`), not the npm package. The `@damusix/buffer-mcp` npm package is listed in the global prefix for reference but is unused.

---

## Retired / Replaced

| MCP | Version | Reason | Replaced By |
|-----|---------|--------|-------------|
| `@mikusnuz/gsc-mcp` | 1.3.1 | Fewer tools (13 vs 20+), no browser OAuth | `suganthan-gsc-mcp@2.2.2` |

---

*Managed by Claude Code · Next review: 2026-06-27*
