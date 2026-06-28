# HR-Agent — Workflows

> **Purpose:** Define standard operating workflows for HR operations.
> **Owner:** Operations

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|----------|-----------|-------------|
| Onboarding | Per new member | Guide new team members through setup and training |
| Performance Review | Weekly | Track agent KPIs and flag deviations |
| Process Audit | Monthly | Review documentation coverage and quality |
| OKR Tracking | Quarterly | Review goals, measure progress, set new targets |

---

## 2. Trigger Conditions

| Trigger | Action |
|---------|--------|
| New team member added | Start onboarding workflow |
| Agent underperforming (KPIs < 80%) | Flag for review → notify Operations-Agent |
| Documentation outdated (> 90 days) | Flag for update → assign to owner |
| Quarterly review due | Compile performance data → schedule review |

---

## 3. Step-by-Step Execution

### Onboarding
```
1. Receive new member notification
2. Day 1: Create accounts (GitHub, Notion, Slack)
3. Day 1: Configure Claude Code environment
4. Day 1: Grant repository and MCP access
5. Day 1: Review CLAUDE.md and governance docs
6. Day 2-3: Walk through active projects and agent roles
7. Day 3-4: Shadow existing workflows
8. Day 5: First independent task with review
9. Day 5: Initial check-in → confirm fully operational
```

### Performance Review
```
1. Pull KPI data from all agents (daily)
2. Compare against targets
3. Flag any agent below 80% of target
4. Compile weekly performance summary
5. Report to Operations-Agent
6. Escalate if 3+ consecutive weeks below target
```

---

## 4. Escalation Logic

| Condition | Escalation Path |
|-----------|----------------|
| Onboarding stuck > 10 days | Operations-Agent |
| Repeated process failures | Operations-Agent + Automation-Agent review |
| Documentation gap > 30 days | Process owner notification |
| Team satisfaction < 3.5 | Operations-Agent immediate review |
