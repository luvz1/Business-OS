# Content Pipeline Configuration

> **Purpose:** Configuration for the content generation pipeline — replacing the broken engine.py approach.
> **Owner:** Content Agent / Automation Agent
> **Status:** 🔴 Not operational

---

## Pipeline Architecture

```
[MCP Tool Calls] → [Content Formatter] → [Queue Directory] → [Publisher]
```

## Generation Methods

| Method | Tool | Use Case | Status |
|--------|------|----------|--------|
| Direct Claude generation | Built-in LLM | Platform-adapted content | ✅ Ready |
| NotebookLM research + generation | NotebookLM MCP | Research-backed content | ✅ Authenticated |
| Firecrawl research | Firecrawl MCP | Trend-based content | ✅ Ready |
| kie.ai media generation | kie.ai MCP | Images, videos, audio | ✅ Ready |

## Pipeline Steps

1. **Research** — Gather topic/trend/angle (Firecrawl/NotebookLM)
2. **Generate** — Create platform-adapted content (Claude direct)
3. **Media** — Generate images/video if needed (kie.ai MCP)
4. **Format** — Apply platform-specific template
5. **Queue** — Write to content queue
6. **Publish** — WoopSocial or Playwright execution

## Known Issues

1. engine.py is deprecated — DO NOT use
2. Both orchestrators (Systems/Execution-Engine/orchestrator.py, Scripts/run.py) call engine.py — DO NOT use
3. No automated pipeline ties research → generation → publishing together
