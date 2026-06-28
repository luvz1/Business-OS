# Planner & Analyst Agent — Workflows

## Recurring Workflows

| Workflow | Frequency | Description |
|----------|-----------|-------------|
| Calendar Build | Daily | Review idea bank, assign slots, update schedule |
| Pipeline Health Check | Daily | Review queue status, identify bottlenecks, rebalance |
| Performance Analysis | Daily | Review previous day's content performance data |
| Schedule Optimization | Weekly | Analyze best posting times, adjust schedule |
| Weekly Report | Weekly | Generate comprehensive content performance report |
| Capacity Planning | Monthly | Forecast content needs, align agent capacity |
| Quarterly Review | Quarterly | Deep-dive strategic content and platform analysis |

## Trigger Conditions

| Trigger | Action |
|---------|--------|
| New validated ideas in bank | Assign to calendar slots, route to execution agents |
| Production queue > 10 pending items | Review capacity, reprioritize, escalate blockers |
| Performance data dip on a platform | Investigate causes, suggest schedule optimization |
| Campaign or launch announced | Create campaign timeline, coordinate multi-platform schedule |
| Agent reports low capacity | Redistribute workload, adjust calendar |
| End of week | Generate weekly performance report |
| End of month | Run capacity planning and forecast |

## Step-by-Step Execution

### Calendar Build
1. Read idea bank from Ideas-Agent for prioritized concepts
2. Review current queue for pending items and capacity
3. Check upcoming launches, campaigns, and events
4. Assign content slots per platform based on performance data
5. Set deadlines for each pipeline stage (hook → script → production → publish)
6. Update Queue/ with daily task assignments
7. Notify execution agents of new assignments

### Performance Analysis
1. Read Analytics-Agent performance data for previous day
2. Compare engagement metrics against benchmarks per platform
3. Identify winning formats, hooks, and posting times
4. Generate optimization recommendations
5. Update schedule based on findings
6. Flag underperforming patterns for Ideas-Agent and Hooks-Scripts-Agent

## Escalation Logic

| Condition | Path |
|-----------|------|
| Calendar fill rate < 70% | Escalate to Ideas-Agent for emergency ideation sprint |
| Pipeline stalled > 72 hours | Escalate to Operations-Agent for capacity issue resolution |
| Performance drop > 30% on a platform | Initiate emergency schedule review, escalate to Content-Agent |
| Campaign timeline at risk | Escalate to project lead with specific bottleneck details |
