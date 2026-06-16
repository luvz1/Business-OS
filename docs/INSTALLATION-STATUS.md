# 📊 Business-OS Installation Status

**Audit Date:** 2026-06-10  
**Audit Scope:** User environment at `C:\Users\tnduk` — runtimes, packages, MCP servers, frameworks  
**Auditor:** Claude Code

---

## Environment Summary

| Component | Version | Location |
|-----------|---------|----------|
| OS | Windows 11 Home 10.0.26200 | — |
| Python | 3.14.3 | `C:\Python314\` |
| Python (legacy) | 3.11 | `C:\Program Files\Python311\` |
| Node.js | 25.8.1 | `C:\Program Files\nodejs\` |
| npm | 11.11.0 | — |
| Bun | 1.3.14 | `C:\Users\tnduk\.bun\` |
| Git | (installed) | `C:\Program Files\Git\` |
| Docker | ❌ Not installed | — |
| Chrome | 149.0.7827.54 | `C:\Program Files\Google\Chrome\` |
| Playwright | 1.60.0 | Available via npx |
| uv | (installed) | `C:\Users\tnduk\.local\bin\uv.exe` |

---

## Audit Results

### 1. Graphiti ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip show graphiti-python` | ❌ Not found |
| `pip show graphiti` | ❌ Not found |
| npm package | ❌ Not found |
| Any Graphiti process/binary | ❌ Not found |
| **Status** | **Not Installed** |

---

### 2. Mem0 ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip show mem0` | ❌ Not found |
| npm package | ❌ Not found |
| Any config/env references | ❌ Not found |
| **Status** | **Not Installed** |

---

### 3. Zep ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip show zep` | ❌ Not found |
| @getzep/zep-js (direct install) | ❌ Not found |
| Zep server process | ❌ Not running |
| Docker (required for Zep server) | ❌ Docker not installed |
| *Note: `@getzep/zep-cloud` and `@getzep/zep-js` appear in the npx n8n dependency tree as transitive deps but are NOT installed as tools.* | |
| **Status** | **Not Installed** |

---

### 4. Supermemory ⬜ Not Installed

| Check | Result |
|-------|--------|
| npm package | ❌ Not found |
| pip package | ❌ Not found |
| Any config/env references | ❌ Not found |
| Docker | ❌ Not installed (required for self-host) |
| **Status** | **Not Installed** |

---

### 5. Qdrant ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip install qdrant-client` | ❌ Not found |
| Qdrant standalone binary | ❌ Not found |
| Qdrant Docker container | ❌ Docker not installed |
| npm package | ❌ Not found |
| **Status** | **Not Installed** |

---

### 6. Playwright MCP 🟡 Partially Installed

| Check | Result |
|-------|--------|
| `@playwright/mcp` via npx | ✅ Available (`npx @playwright/mcp --help` works) |
| Playwright version | ✅ 1.60.0 |
| MCP config in Claude Code | ✅ Configured for `C:\Windows\System32` project context |
| MCP config for Business-OS (`C:\Users\tnduk`) | ❌ NOT configured |
| Playwright browsers installed | ⚠️ Untested — needs `npx playwright install` to verify |
| **Status** | **Partially Installed** — CLI available, MCP registered only for a different project scope, not wired into Business-OS workspace. |

---

### 7. Firecrawl MCP ⬜ Not Installed

| Check | Result |
|-------|--------|
| npm package | ❌ Not found (`@anthropic-ai/firecrawl-mcp`, `@firecrawl/mcp`) |
| MCP config entries | ❌ Not found |
| Any env/api keys | ❌ Not found |
| **Status** | **Not Installed** |

---

### 8. GitHub MCP 🟡 Partially Installed

| Check | Result |
|-------|--------|
| `@modelcontextprotocol/server-github` via npx | ✅ Available |
| MCP config in Claude Code | ✅ Configured for `C:\Windows\System32` project context |
| MCP config for Business-OS (`C:\Users\tnduk`) | ❌ NOT configured |
| GitHub authentication | ⚠️ Not verified — requires `GITHUB_TOKEN` env var or gh CLI auth |
| `gh` CLI (GitHub CLI) | ❌ Not found in PATH |
| **Status** | **Partially Installed** — server is available via npx and configured for one project scope. Not wired into the Business-OS workspace. Missing `gh` CLI for auth workflows. |

---

### 9. Chrome DevTools MCP ⬜ Not Installed

| Check | Result |
|-------|--------|
| Chrome installation | ✅ Chrome 149.0.7827.54 installed |
| Chrome DevTools Protocol | ✅ Built into Chrome (native) |
| Dedicated Chrome DevTools MCP server | ❌ Not installed/configured |
| Playwright `--caps devtools` | ✅ Available as Playwright option |
| Any DevTools-specific MCP config | ❌ Not found |
| **Status** | **Not Installed** — Chrome provides CDP natively, and Playwright MCP can expose DevTools via `--caps devtools`, but no dedicated Chrome DevTools MCP server is set up. |

---

### 10. n8n MCP ⬜ Not Installed

| Check | Result |
|-------|--------|
| `n8n` via npx | ❌ Failed (npm resolution errors, not installed) |
| `n8n` npm global | ❌ Not installed |
| `n8n` as local project dep | ❌ Not found |
| n8n desktop app | ❌ Not installed |
| n8n MCP server | ❌ Not configured |
| Docker (required for n8n self-host) | ❌ Not installed |
| **Status** | **Not Installed** — npx attempted resolution but n8n is not available. n8n is a substantial app requiring either npm global install or Docker. |

---

### 11. LangGraph ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip show langgraph` | ❌ Not found |
| npm package | ❌ Not found |
| Any project references | ❌ Not found |
| **Status** | **Not Installed** |

---

### 12. CrewAI ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip show crewai` | ❌ Not found |
| npm package | ❌ Not found |
| Any project references | ❌ Not found |
| **Status** | **Not Installed** |

---

### 13. AutoGen ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip show autogen` | ❌ Not found |
| `pip show pyautogen` | ❌ Not found |
| npm package | ❌ Not found |
| Any project references | ❌ Not found |
| **Status** | **Not Installed** |

---

### 14. PydanticAI ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip show pydantic-ai` | ❌ Not found |
| `pip show pydantic` | ❌ Not found (not even base pydantic) |
| Any project references | ❌ Not found |
| **Status** | **Not Installed** |

---

### 15. OpenAI Agents SDK ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip show openai-agents` | ❌ Not found |
| `pip show openai` | ❌ Not found (not even base openai package) |
| npm `openai` package | ❌ Not globally installed |
| Any project references | ❌ Not found |
| **Status** | **Not Installed** |

---

### 16. Claude Peers ⬜ Not Available

| Check | Result |
|-------|--------|
| Claude Code CLI | ✅ 2.1.170 installed |
| Built-in peer/session-sharing feature | ⚠️ `claude` command supports multi-session but no distinct "Peers" tool |
| Business-OS peer config | ❌ Not documented or configured |
| **Status** | **Not Available** — Claude Code supports multi-agent workflows via its own architecture (subagents, plugins, MCP), but there is no standalone "Claude Peers" package or feature installed. The term may refer to Claude's collaboration features which require the desktop app or bridge. |

---

### 17. Anthropic Skills 🟡 Bundled with Claude Code

| Check | Result |
|-------|--------|
| Claude Code built-in skills | ✅ Available (code-review, simplify, run, init, etc.) |
| Claude Code plugin skills | ✅ claude-mem plugin provides additional skills (do, make-plan, how-it-works, etc.) |
| Claude Code `--disable-slash-commands` flag | ✅ Exists — confirms skills are a built-in feature |
| Business-OS custom skills | ❌ Not defined |
| **Status** | **Bundled (Not Installed as Standalone)** — "Anthropic Skills" refers to the skill/plugin system built into Claude Code. It's available as part of the Claude Code CLI but not as an independently installable package. The system is functional for the Claude Code environment. |

---

### 18. Langfuse ⬜ Not Installed

| Check | Result |
|-------|--------|
| `pip show langfuse` | ❌ Not found |
| npm package | ❌ Not found (not globally installed) |
| Langfuse self-host (Docker) | ❌ Docker not installed |
| Langfuse cloud config | ❌ No env/api keys found |
| Any observability config | ❌ Not found |
| **Status** | **Not Installed** |

---

## Summary Table

| # | Tool | Status | Type | Key Dependency |
|---|------|--------|------|----------------|
| 1 | **Graphiti** | ⬜ Not Installed | Memory/Vector DB | Docker, Python 3.10+ |
| 2 | **Mem0** | ⬜ Not Installed | Memory Layer | Python/Pip, Qdrant/Chroma |
| 3 | **Zep** | ⬜ Not Installed | Memory Layer | Docker (server) |
| 4 | **Supermemory** | ⬜ Not Installed | Memory Hub | Docker, npm |
| 5 | **Qdrant** | ⬜ Not Installed | Vector Database | Docker or binary |
| 6 | **Playwright MCP** | 🟡 Partially Installed | MCP Server | Node.js, Chromium browser |
| 7 | **Firecrawl MCP** | ⬜ Not Installed | MCP Server | npm, API key |
| 8 | **GitHub MCP** | 🟡 Partially Installed | MCP Server | npm, GitHub token |
| 9 | **Chrome DevTools MCP** | ⬜ Not Installed | MCP Server | Chrome, npm |
| 10 | **n8n MCP** | ⬜ Not Installed | Automation MCP | Docker or npm global |
| 11 | **LangGraph** | ⬜ Not Installed | Agent Framework | Python (LangChain) |
| 12 | **CrewAI** | ⬜ Not Installed | Agent Framework | Python |
| 13 | **AutoGen** | ⬜ Not Installed | Agent Framework | Python |
| 14 | **PydanticAI** | ⬜ Not Installed | Agent Framework | Python |
| 15 | **OpenAI Agents SDK** | ⬜ Not Installed | Agent Framework | Python |
| 16 | **Claude Peers** | ⬜ Not Available | Collaboration | Claude Code Desktop |
| 17 | **Anthropic Skills** | 🟡 Bundled | Skill System | Claude Code CLI (built-in) |
| 18 | **Langfuse** | ⬜ Not Installed | Observability | Docker or cloud, SDK |

### Counts

| Status | Count | Tools |
|--------|-------|-------|
| ✅ Installed | 0 | — |
| 🟡 Partially Installed | 3 | Playwright MCP, GitHub MCP, Anthropic Skills |
| ⬜ Not Installed | 14 | Graphiti, Mem0, Zep, Supermemory, Qdrant, Firecrawl MCP, Chrome DevTools MCP, n8n MCP, LangGraph, CrewAI, AutoGen, PydanticAI, OpenAI Agents SDK, Langfuse |
| ⬜ Not Available | 1 | Claude Peers |

---

## Conflicts & Compatibility Notes

| Issue | Details | Impact |
|-------|---------|--------|
| **No Docker** | Docker is not installed. Multiple tools (Qdrant, Zep, Supermemory, n8n, Langfuse self-host) require Docker. | Blocks ~40% of the install list until Docker Desktop or Docker Engine is installed. |
| **Python 3.14.3** | Very new Python version. Some agent frameworks (CrewAI, AutoGen, LangGraph) may not yet be compatible with Python 3.14. | Install Python 3.11/3.12 as an alternative runtime via uv for agent frameworks. |
| **Project-scoped MCP configs** | Playwright MCP & GitHub MCP are configured only under `C:\Windows\System32` project scope, not for the Business-OS workspace at `C:\Users\tnduk`. | Need duplicate or global MCP configuration. Consider using `.mcp.json` in the Business-OS root. |
| **npm global installs vs npx** | Currently using npx for most MCP servers. npx is fine for dev but lacks persistence for production. | For production stability, install MCP servers globally or pin versions. |
| **Missing `gh` CLI** | GitHub CLI not installed — needed for GitHub MCP authentication. | Install `gh` and authenticate before using GitHub MCP. |
| **Bun vs npm** | Both Bun (1.3.14) and npm (11.11.0) are available. Some MCP servers assume Node.js runtime. | Bun can run npm packages but behavior varies. Stick with Node.js/npm for MCP servers. |
| **Legacy Python 3.11** | Old Python 3.11 available at `C:\Program Files\Python311`. | Use uv to manage Python versions per project for framework compatibility. |

---

## Recommended Installation Order

This order minimizes blockers and maximizes functionality at each stage.

### Phase 0: Prerequisites (Day 1)

| Step | What | Why |
|------|------|-----|
| 0.1 | **Install Docker Desktop** | Required for Qdrant, Zep, Supermemory, Langfuse, n8n |
| 0.2 | **Install GitHub CLI (`gh`)** & authenticate | Required for GitHub MCP auth |
| 0.3 | **Configure Python via uv** (install 3.11/3.12 venv) | Agent frameworks need older Python than 3.14 |

### Phase 1: Memory & Vector Layer (Days 2–3)

| Step | What | Depends On | Why First |
|------|------|------------|-----------|
| 1.1 | **Qdrant** (Docker) | Docker | Foundation for Graphiti, Mem0, Supermemory |
| 1.2 | **Mem0** (pip, Qdrant backend) | Python, Qdrant | Client-facing memory layer |
| 1.3 | **Graphiti** (pip, needs Qdrant or Neo4j) | Docker, Python | Temporal knowledge graph memory |
| 1.4 | **Zep** (Docker server + SDK) | Docker | Alternative memory with built-in chat history |
| 1.5 | **Supermemory** | Docker, Qdrant | Memory hub for user-facing search |

### Phase 2: MCP Servers (Days 3–4)

| Step | What | Depends On | Notes |
|------|------|------------|-------|
| 2.1 | **GitHub MCP** (configure for Business-OS) | gh CLI, npm | Wire into `.mcp.json` at Business-OS root |
| 2.2 | **Playwright MCP** (configure for Business-OS) | npm, Chromium | Same — add to project `.mcp.json` |
| 2.3 | **Chrome DevTools MCP** | npm, Chrome | Adds programmatic CDP access |
| 2.4 | **Firecrawl MCP** | npm, API key | Web scraping for agents |
| 2.5 | **n8n MCP** | Docker or npm | Workflow automation with AI nodes |

### Phase 3: Agent Frameworks (Days 4–6)

| Step | What | Depends On | Notes |
|------|------|------------|-------|
| 3.1 | **LangGraph** (pip, Python 3.11 venv) | Python (3.11), LangChain | Best for complex agent orchestration |
| 3.2 | **PydanticAI** (pip) | Python | Lightweight, type-safe framework |
| 3.3 | **CrewAI** (pip, Python 3.11) | Python (3.11) | Multi-agent collaboration |
| 3.4 | **OpenAI Agents SDK** (pip) | Python | Official OpenAI agent framework |
| 3.5 | **AutoGen** (pip, Python 3.11) | Python (3.11) | Microsoft's multi-agent framework |

### Phase 4: Observability (Day 6)

| Step | What | Depends On | Notes |
|------|------|------------|-------|
| 4.1 | **Langfuse** (cloud or Docker) | Docker/API key | LLM observability, tracing, prompt management |

### Phase 5: Claude Ecosystem (Day 7)

| Step | What | Depends On | Notes |
|------|------|------------|-------|
| 5.1 | **Anthropic Skills** — define Business-OS custom skills | Claude Code | Already available; create Business-OS-specific skills as Claude Code skills |
| 5.2 | **Claude Peers** — set up multi-session bridge | Claude Code Desktop | For multi-agent collaboration between Claude Code sessions |
| 5.3 | Consolidate MCP configs into Business-OS `.mcp.json` | Steps 2.1–2.5 | Single source of truth for all MCP servers |

---

## Dependency Graph

```
Docker ─┬─ Qdrant ─┬─ Mem0
         │          ├─ Graphiti
         │          └─ Supermemory
         ├─ Zep
         ├─ n8n MCP
         └─ Langfuse (self-host)

gh CLI ── GitHub MCP

npm ─┬─ Playwright MCP
     ├─ Chrome DevTools MCP
     ├─ Firecrawl MCP
     └─ n8n MCP (alternative)

Python 3.11 ─┬─ LangGraph ── LangChain ecosystem
             ├─ CrewAI
             ├─ AutoGen
             ├─ PydanticAI
             └─ OpenAI Agents SDK
```

**Key insight:** Docker is the single biggest blocker. Installing Docker Desktop unlocks 6+ tools immediately. Use `uv` to manage Python versions since Python 3.14.3 is too new for most agent frameworks.

---

*Report generated by Claude Code. Audit covers 18 tools across memory systems, MCP servers, agent frameworks, observability, and Claude ecosystem.*
