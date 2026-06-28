# Resource-Allocator-Skill

> **Purpose:** Assigns work to departments — maps priorities to execution
> **Owner:** COO-Agent · Strategy-Agent
> **Last Updated:** 2026-06-20

---

## Description

Takes the day's priority list and assigns work to specific departments and agents. Ensures:
- No department is overloaded beyond capacity
- Work is distributed according to agent availability
- Cross-department dependencies are respected
- The 4x publishing schedule is staffed properly

## Trigger

| Condition | Action |
|-----------|--------|
| Priority list generated (07:00) | Allocate work across all departments |
| Time-based handoff | 07:00 allocation → 09:00 production begins |
| Emergency reallocation | High-urgency priority override |

## Allocation Map

| Department | Capacity | Allocation Rule |
|------------|----------|-----------------|
| **Product** | 9 agents | Full pipeline 09:00-11:30 |
| **Content Research** | 9 agents | Early shift 06:20-08:00 |
| **Content Strategy** | 4 agents | 07:00-08:00 planning |
| **Content Creation** | 6 agents | 09:00-11:30 production |
| **Video & Visual** | 7 agents | 09:00-11:30 + thumbnail at 15:00 |
| **Publishing** | 8 agents | 12:00/15:00/18:00/21:00 cycles |
| **Viral Optimization** | 7 agents | 08:00-09:00 optimization |
| **Marketing** | 14 agents | 09:00-11:30 campaigns |
| **Operations** | 6 agents | Ongoing system health |
| **Finance** | 4 agents | Ongoing tracking |
| **Support** | 2 agents | 09:00-17:00 coverage |

## Success Criteria

- All critical tasks have an owner
- No agent is assigned to conflicting tasks
- Publishing cycles always have content ready before deadline

## Usage

```bash
# Check current allocation
python -c "
from pathlib import Path
alloc = Path('Dashboard/daily-operations-hierarchy.md').read_text()
# Review department capacities
"
```
