# Publishing Ownership Matrix

> **Purpose:** Defines which agent owns publishing for each platform and which tool is used.
> **Owner:** Orchestrator-Agent
> **Status:** 🟢 Active

## Agent-to-Platform Ownership

| Platform | Publishing Agent | Publishing Tool | Post Type | Cadence | Status |
|----------|-----------------|-----------------|-----------|---------|--------|
| TikTok | TikTok-Agent | WoopSocial MCP | REEL, POST | 3/day | 🟢 Active |
| Instagram | Instagram-Agent | WoopSocial MCP | POST, REEL, STORY | 1 post + 3 stories/day | 🟢 Active |
| Pinterest | Pinterest-Agent | WoopSocial MCP | PIN | 3-5/day | 🟢 Active |
| YouTube | YouTube-Agent | **Buffer MCP** | VIDEO, SHORT | 2/day | 🟢 Active |
| Bluesky | Bluesky-Agent | **Buffer MCP** | POST | 4/day | 🟢 Active |
| Reddit | Reddit-Agent | Playwright MCP | POST, COMMENT | 3-5 value posts/week | 🟢 Active |
| Quora | Quora-Agent | Playwright MCP | ANSWER | 2-3/week | 🟢 Active |
| Medium | Medium-Agent | Playwright MCP | ARTICLE | 2/week | 🟢 Active |

## Tool Ownership

| Tool | Owned By | Purpose |
|------|----------|---------|
| WoopSocial MCP | TikTok-Agent, Instagram-Agent, Pinterest-Agent | Automated publishing to TikTok/IG/Pinterest |
| Playwright MCP | Reddit-Agent, Quora-Agent, Medium-Agent | Manual publishing to Reddit/Quora/Medium |
| **Buffer MCP** | **YouTube-Agent, Bluesky-Agent** | **Automated publishing to YouTube/Bluesky via Buffer API** |
| kie.ai MCP | TikTok-Agent, Instagram-Agent, Pinterest-Agent | Media generation (images, video) |
| Firecrawl MCP | All content agents | Research and monitoring |

## Pipeline Ownership

| Pipeline Stage | Owned By | Description |
|---------------|----------|-------------|
| Research | Intelligence-Agent, Content-Agent | Topic discovery, trend monitoring |
| Content Generation | Platform-specific agent | Platform-adapted content creation |
| Media Generation | TikTok-Agent, Instagram-Agent, Pinterest-Agent | Image/video/audio creation |
| Queue Management | Orchestrator-Agent | Content queue tracking |
| Publishing | Platform-specific agent | WoopSocial, Buffer, or Playwright execution |
| Performance | Orchestrator-Agent, Intelligence-Agent | Post-delivery tracking, analytics |

## Publishing Workflow

```
Platform Agent detects publishing time
    ↓
Agent generates content (copy + media)
    ↓
Agent publishes via owned tool
    ↓
Agent writes to Publishing/Logs/publishing-log.md
    ↓
Orchestrator-Agent monitors delivery status
    ↓
Performance data flows to Analytics/
```
