# 🧠 Skills — Agent Specialization Map

## Purpose

The **Agent Specialization Map** defines which skills each agent can execute, which skills are their specialty, and how skills are assigned, shared, and transferred across the agent ecosystem.

---

## Specialization Framework

```
┌──────────────────────────────────────────────────────────┐
│               AGENT SKILL SPECIALIZATION                  │
│                                                            │
│  Primary: Skills the agent is uniquely qualified to run    │
│  Secondary: Skills the agent can run (not primary owner)  │
│  Tertiary: Skills the agent can run in fallback           │
│  Excluded: Skills the agent MUST NOT run                  │
└──────────────────────────────────────────────────────────┘
```

---

## Skill Assignment Matrix

| Skill | Primary Owner | Secondary | Fallback | Excluded |
|---|---|---|---|---|
| **deep-research** | Research | Product | Content | Ops, Auto |
| **competitive-analysis** | Research | Product | Marketing | Content, Ops |
| **trend-scanning** | Research | Marketing | Product | Content, Ops |
| **content-production** | Content | Marketing | — | Research, Ops |
| **seo-optimization** | Content | Marketing | — | Research, Product |
| **content-repurposing** | Content | Marketing | — | Research, Ops |
| **campaign-analysis** | Marketing | Operations | — | Content, Research |
| **funnel-audit** | Marketing | Operations | — | Content, Research |
| **channel-optimization** | Marketing | Operations | — | Content, Research |
| **task-routing** | Operations | Automation | — | All others |
| **health-check** | Automation | Operations | — | All others |
| **error-recovery** | Automation | Operations | — | All others |
| **pricing-analysis** | Product | Research | Marketing | Content, Ops |
| **signal-review** | Product | Research | — | Content, Marketing |
| **workflow-execution** | Automation | Operations | — | All others |

---

## Skill Ownership Rules

| Rule | Description |
|---|---|
| **Primary Owner** | Runs the skill by default. Responsible for quality and improvements. |
| **Secondary Access** | Can run the skill when primary is unavailable or overloaded. |
| **Fallback Only** | Only runs when primary and secondary are unavailable. May produce lower quality. |
| **Excluded** | MUST NOT run this skill. Technical or policy restriction. |

---

## Skill Handoff Protocol

```
Agent A needs skill owned by Agent B:

1. Agent A requests skill execution through MCP
2. MCP routes to Agent B (primary owner)
3. Agent B acknowledges or declines
4. If declined → MCP routes to secondary owner
5. If all unavailable → skill queued or agent notified

Handoff Context Package:
  ├─ Original request with parameters
  ├─ Agent A's context relevant to the request
  ├─ Priority and deadline
  └─ Return path for results
```

---

## Cross-Training Schedule

| Skill | Cross-Trained Agents | Frequency | Certification |
|---|---|---|---|
| **deep-research** | Product-Agent | Quarterly | Quarterly assessment |
| **content-production** | Marketing-Agent | Quarterly | Quarterly assessment |
| **campaign-analysis** | Operations-Agent | Monthly | Monthly assessment |
| **task-routing** | Automation-Agent | Quarterly | Quarterly assessment |
| **workflow-execution** | Operations-Agent | Quarterly | Quarterly assessment |

---

## Governance

1. **Primary Responsibility** — Every skill has exactly one primary owner agent. No skills without an owner.
2. **No Exclusive Skills** — Critical skills have at least one cross-trained secondary. No single-agent dependency.
3. **Skill Transfers** — Skill ownership transfers follow a 30-day handover period with documented transition.
4. **Ownership Review** — Skill assignments reviewed quarterly. Stale assignments updated.
5. **New Skill Assignment** — New skills are assigned to the agent with the most relevant specialization.
6. **Conflict Resolution** — Skill assignment conflicts resolved by Operations-Agent based on capability data.
7. **Performance Tracking** — Skill execution quality tracked per agent. Chronic underperformance triggers reassignment.
8. **Agent Deprovisioning** — When an agent is removed, their primary skills are reassigned before deprovisioning.
