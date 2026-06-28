# Digital Products Business — Drill-Down & Operations Reference

> **Purpose:** Quick-reference operational detail for the Digital Products Business.
> **Owner:** Orchestrator-Agent
> **Status:** 🟢 Active

## Product

| Field | Value |
|-------|-------|
| Name | The Calm Mind Blueprint |
| Price | $19.00 |
| Net | $17.10 |
| Platform | Gumroad (blueprintstudios.gumroad.com) |
| Status | Pre-launch |
| Sales | 0 |
| Revenue | $0 |

## Content Cadence (Total: ~12 posts/day + 2 articles/week + engagement)

| Platform | Frequency | Format | Tool |
|----------|-----------|--------|------|
| TikTok | 3/day | REEL/POST | WoopSocial |
| Instagram | 1 post + 3 stories/day | REEL/CAROUSEL/STORY | WoopSocial |
| Pinterest | 3-5/day | PIN | WoopSocial |
| Reddit | 3-5 value posts/week | POST/COMMENT | Playwright |
| Quora | 2-3/week | ANSWER | Playwright |
| Bluesky | 3-5/day | POST/THREAD | Playwright |
| Medium | 2/week | ARTICLE | Playwright |

## Publishing Tool Matrix

| Tool | Platform Agents | Auth Required |
|------|----------------|---------------|
| WoopSocial MCP | TikTok, Instagram, Pinterest | API Key (configured) |
| Playwright MCP | Reddit, Quora, Bluesky, Medium | Manual login |

## Analytics Status

| System | Status | Next Step |
|--------|--------|-----------|
| Gumroad API | 🔴 Blocked | Generate API key in Gumroad settings |
| Social Analytics MCP | 🔴 Blocked | Complete OAuth flow |
| GSC MCP | 🔴 401 | Link GSC property |
| WoopSocial Delivery | 🟢 Partial | Via API |

## Key Blocker List

| Blocker | Impact | Severity | Resolution |
|---------|--------|----------|------------|
| engine.py disabled | All content generation | HIGH | Use MCP-based pipeline |
| PubCycle3 crashes (exit -1073741510) | Publishing automation | HIGH | Deprecated — use agents |
| No Gumroad API key | Revenue tracking | MEDIUM | Manual step |
| Social Analytics not integrated | Performance tracking | MEDIUM | Complete OAuth |
| GSC 401 | SEO data | MEDIUM | Link property |
| Queue naming inconsistency | Content tracking | LOW | Normalize naming |
| No production posts | Revenue generation | HIGH | Start posting |
| Untested Python scripts | Can't verify | LOW | Delete or test |
