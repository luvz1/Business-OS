# Ideas Agent — Workflows

## Recurring Workflows

| Workflow | Frequency | Description |
|----------|-----------|-------------|
| Daily Ideation Sprint | Daily | Generate 10-15 platform-specific content ideas |
| Trend Scan | Daily | Scan trending topics and map to content concepts |
| Idea Validation | Per concept | Score ideas on relevance, effort, and predicted impact |
| Idea Bank Refresh | Weekly | Add new ideas, purge stale ones, re-score remaining |
| Cross-Platform Mapping | Weekly | Adapt top ideas for 4+ platform formats |
| Performance Review | Monthly | Compare idea predictions vs actual production performance |

## Trigger Conditions

| Trigger | Action |
|---------|--------|
| New trend report from Trend-Research-Agent | Extract 3-5 trend-driven ideas |
| Research brief completed | Map key findings to content concepts |
| Product launch announced | Generate 5+ launch-related content ideas |
| Low idea bank count (< 50 active) | Emergency ideation sprint — 30 ideas in 2 hours |
| Platform algorithm update detected | Research new format opportunities, generate adaptation ideas |
| Content performance dip on a platform | Generate 10+ recovery concepts tailored to that platform |
| New audience persona documented | Create 15+ ideas targeting that persona |

## Step-by-Step Execution

### Daily Ideation Sprint
1. Check idea bank — count active, identify gaps by platform
2. Run trend scan — WebSearch trending topics in niche + platforms
3. Read latest research brief and competitor intelligence
4. Brainstorm 15 concepts, 3 per active platform
5. Score each idea (relevance, effort, predicted impact)
6. Tag with metadata (platform, format, hook type, funnel stage)
7. Write concept briefs for top-5 ideas
8. Update idea bank with all validated concepts
9. Route top-3 high-priority concepts to Hooks-Scripts-Agent

### Idea Validation
1. Check idea against brand voice guidelines
2. Verify platform format compatibility
3. Estimate production effort (low/medium/high)
4. Predict engagement potential (A/B/C tier)
5. Check for duplication with existing ideas or content
6. Assign final score and priority
7. Tag with recommended execution agent

## Escalation Logic

| Condition | Path |
|-----------|------|
| Cannot find trend-sourced ideas for 3+ days | Escalate to Trend-Research-Agent for deeper scan |
| Production team rejects >= 60% of ideas in a week | Review validation criteria, adjust scoring model |
| New platform emerges without idea coverage | Priority ideation sprint for new platform |
| Idea bank drops below 50 active concepts | Emergency mode: pause validation, focus on volume |
