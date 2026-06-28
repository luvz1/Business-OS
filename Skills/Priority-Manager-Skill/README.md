# Priority-Manager-Skill

> **Purpose:** Decides what matters today — prioritizes across all departments
> **Owner:** CEO-Agent · Strategy-Agent
> **Last Updated:** 2026-06-20

---

## Description

Takes the CEO's strategic direction and Master Intelligence data, then produces a ranked priority list for the day. Every department receives a clear "what matters most today" directive.

Priorities are ranked by:
1. **Revenue impact** — Direct path to $71.43/day target
2. **Pipeline health** — Content queue, product readiness, publishing schedule
3. **Risk mitigation** — Anomalies, failures, blockers that need immediate attention
4. **Platform growth** — Viral opportunities and engagement patterns

## Trigger

| Condition | Action |
|-----------|--------|
| CEO daily review completes (06:45) | Generate priority deck for Strategy-Agent |
| Manual invocation | Review /Dashboard/task-queue.md and rank |

## Inputs

| Source | Format |
|--------|--------|
| CEO daily strategy directives | Markdown |
| Master Intelligence brief | `Research/intelligence/ceo-brief-YYYY-MM-DD.md` |
| Posting failure logs | `Analytics/posting-logs/` |
| Queue health | `Queue/DAY-*/manifest.json` |

## Output

**Structured priority list for each department:**

```json
{
  "date": "2026-06-20",
  "global_priority": "Execute 4 publishing cycles",
  "departments": {
    "Product": { "priority": "Complete content gap analysis", "urgency": "high" },
    "Content": { "priority": "Generate queue for next 3 days", "urgency": "high" },
    "Publishing": { "priority": "Post all 4 cycles", "urgency": "critical" },
    "Viral": { "priority": "Optimize top 3 pieces for TikTok", "urgency": "medium" }
  }
}
```

## Success Criteria

- Top priority is always the highest revenue-impact item
- Every department has exactly one priority
- Priority changes based on real data, not repetition

## Usage

```bash
# Run after CEO review
python -c "
from pathlib import Path
import json
# Read CEO brief, identify top priorities
brief = Path('Research/intelligence/ceo-brief-YYYY-MM-DD.md').read_text()
# Parse and rank (manual review)
"
```
