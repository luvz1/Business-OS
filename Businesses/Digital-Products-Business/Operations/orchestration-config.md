# Orchestration Configuration

> **Purpose:** Defines how the Orchestrator-Agent coordinates the Digital Products Business agent ecosystem.
> **Owner:** Orchestrator-Agent
> **Status:** 🟢 Active

## Agent Hierarchy

```
Orchestrator-Agent
├── Revenue-Agent          ← Revenue, attribution, KPIs
├── Sales-Agent            ← Conversions, email, pipeline
├── Intelligence-Agent     ← Research, trends, competitive intel
├── Product-Agent          ← Product definition, launches
├── Finance-Agent          ← Unit economics, costs
├── Support-Agent          ← Customer tickets, SLA
├── Content-Agent          ← Pipeline, templates, queue
├── TikTok-Agent           ← Platform content + publishing
├── Instagram-Agent        ← Platform content + publishing
├── Pinterest-Agent        ← Platform content + publishing
├── Reddit-Agent           ← Platform engagement
├── Quora-Agent            ← Platform engagement
├── Bluesky-Agent          ← Platform engagement
└── Medium-Agent           ← Platform engagement
```

## Daily Orchestration Cycle

### 06:00 UTC — Morning Sync
1. Check Revenue-Agent for overnight sales (via Gumroad)
2. Check Intelligence-Agent for overnight signals
3. Check Support-Agent for SLA breaches
4. Review today's content queue
5. Assign content generation tasks to platform agents
6. Log status to Dashboard/system-overview.md

### 12:00 UTC — Midday Check
1. Verify WoopSocial delivery for morning posts
2. Check Reddit/Quora engagement
3. Resolve any cross-agent conflicts
4. Log mid-day status

### 18:00 UTC — Evening Review
1. Verify afternoon posting completion
2. Collect Intelligence-Agent findings
3. Update task queue for next day
4. Log daily summary

## Escalation Paths

| Issue | Primary | Escalation |
|-------|---------|------------|
| Content generation failure | Platform agent | Content-Agent → Agent vs Agent |
| WoopSocial publish failure | Platform agent | WoopSocial MCP → Manual |
| Analytics data missing | Revenue-Agent | Intelligence-Agent → Manual |
| SLA breach | Support-Agent | Orchestrator-Agent |
| System-wide failure | Orchestrator-Agent | Manual intervention |

## Communication Protocol

- All cross-agent communication routed through Orchestrator-Agent
- Agents report status via queue files and log entries
- Orchestrator-Agent monitors logs via file system
- Critical failures: Orchestrator notifies via Claude Code session
