# 📋 Standard Operating Procedures — Digital Products Business

> **Purpose:** Business-level SOPs for consistent execution
> **Owner:** Operations-Agent
> **Last Updated:** 2026-06-20

---

## SOP Index

| SOP | Owner | Frequency | Status |
|-----|-------|-----------|--------|
| Daily Intelligence Cycle | Master-Intelligence-Agent | Daily 06:20 | ✅ Active |
| Daily CEO Activation | CEO-Agent | Daily 06:45 | ✅ Active |
| 4x Publishing Cycles | Multi-Platform-Publishing-Agent | 12/15/18/21:00 | ✅ Active |
| Viral Content Optimization | 7 Viral Agents | Daily 08:00 | 🟡 Draft |
| Product Pipeline Execution | Product Dept (9 agents) | Daily 09:00-11:30 | ✅ Active |
| Daily Wrap & Logging | Operations-Agent | Daily 23:00 | 🟡 Draft |

## SOP 001: Daily Intelligence Cycle

```mermaid
graph LR
    A[06:20 Trigger] --> B[Collect Logs]
    B --> C[Synthesize Intel]
    C --> D[Generate Brief]
    D --> E[Route to CEO]
```

**Steps:**
1. Master Intelligence collects posting logs, monitoring data, queue status, agent health
2. Synthesize across all 85 agents and 13 departments
3. Generate structured CEO brief at `Research/intelligence/`
4. Route department-specific insights via Knowledge-Router-Skill
5. Log completion to `Analytics/master-intel/`

## SOP 002: 4x Publishing Cycles

**Steps:**
1. Check queue status — ensure content exists
2. Best to WoopSocial-enabled platforms (TikTok, IG, Pinterest)
3. Log results after each cycle
4. Flag failures > 20% for Risk-Monitor-Skill

## SOP 003: New Agent Onboarding

1. Create directory: `Agents/<Agent-Name>/`
2. Write 5 mandatory files (role, goals, memory, tools, workflows)
3. Register in `Stack/Installed-Agents.md`
4. Add to `Dashboard/active-agents.md`
5. Add to `Dashboard/daily-operations-hierarchy.md`
6. Map MCP tools in agent's tools.md
