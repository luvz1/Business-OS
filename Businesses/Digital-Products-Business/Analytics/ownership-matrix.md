# Analytics Ownership Matrix

> **Purpose:** Defines which agent owns each analytics system and the data flow.
> **Owner:** Revenue-Agent
> **Status:** 🟢 Active

## Agent-to-Analytics Ownership

| Analytics System | Data Owner | Integration Agent | Status | Resolution |
|-----------------|------------|-------------------|--------|------------|
| Gumroad Revenue | Revenue-Agent | Intelligence-Agent | 🔴 Not integrated | Awaiting Gumroad API key |
| Social Analytics | Intelligence-Agent | Orchestrator-Agent | 🔴 API key blocked | Social Analytics MCP needs OAuth |
| Google Search Console | Intelligence-Agent | Orchestrator-Agent | 🔴 401 Unauthorized | GSC MCP needs property access |
| WoopSocial Delivery | TikTok/IG/Pinterest Agents | Orchestrator-Agent | 🟢 Partial | Delivery status available via API |

## Data Flow

```
Platform Agents publish content
    ↓
WoopSocial MCP returns delivery status
    ↓
Publishing/Logs/publishing-log.md updated
    ↓
[Gumroad API] → Revenue data (awaiting integration)
[Social Analytics MCP] → Engagement data (awaiting OAuth)
[GSC MCP] → Traffic data (awaiting access)
    ↓
Revenue-Agent consolidates into Reports/
```

## Current Blockers

| Blocked Item | Blocker | Owner | Priority |
|-------------|---------|-------|----------|
| Gumroad revenue tracking | No API key provisioned | Sales-Agent | High |
| Social analytics | MCP requires OAuth | Orchestrator-Agent | Medium |
| GSC traffic data | 401 — property not linked | Orchestrator-Agent | Medium |

## Reporting Ownership

| Report Type | Owner | Frequency | Status |
|-------------|-------|-----------|--------|
| Daily content report | Platform agents | Daily | 🟠 Manual |
| Weekly analytics summary | Intelligence-Agent | Weekly | 🔴 Not started |
| Monthly revenue report | Revenue-Agent | Monthly | 🔴 Not started |
| Quarterly strategy review | Orchestrator-Agent | Quarterly | 🔴 Not started |
