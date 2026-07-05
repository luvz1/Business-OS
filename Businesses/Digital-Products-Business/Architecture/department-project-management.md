# Project Management Department

> **Purpose:** Task tracking, workflow management, department coordination, bottleneck identification, automation tracking
> **Owner:** PM-Agent

## Department Structure

| Role | Responsibility |
|------|---------------|
| PM-Agent | Task coordination, workflow management |
| Automation-Agent | Automation tracking, system health |

## Task Management System

Tasks are managed via Claude Code's Task system. Each task has:
- Subject, description, status (pending/in_progress/completed)
- Department ownership
- Priority (Critical/High/Medium/Low)
- Revenue impact score

## Priority Matrix

| Impact | Effort Low | Effort Medium | Effort High |
|--------|-----------|--------------|-------------|
| **High Revenue** | DO FIRST | Do second | Schedule |
| **Medium Revenue** | Do second | Schedule | Delegate |
| **Low Revenue** | Schedule | Delegate | Eliminate |

## Active Workflows

### Daily Workflow
```
Morning (6:00 AM)
├── Trigger: Time-based
├── Action: Generate morning report
├── Check: Revenue, content published, system health
└── Output: Executive Report

Throughout Day
├── Trigger: Content publishing schedule
├── Action: Create and publish content per platform
└── Output: Published content + engagement tracking

Evening (9:00 PM)
├── Trigger: Time-based
├── Action: Day-end review
├── Analyze: What worked, what didn't
├── Queue: Next day's tasks
└── Output: Performance summary
```

### Weekly Workflow
```
Sunday
├── Review past week performance
├── Plan next week content calendar
├── Identify system improvements
└── Set weekly targets

Daily Standup (via Report)
├── Progress update
├── Blockers identified
└── Adjustments made
```

## Bottleneck Identification

Bottlenecks are identified by:
1. Tasks consistently overdue
2. Content publishing delays
3. Revenue below target
4. Low engagement rates
5. Automation failures

Each bottleneck gets:
- Root cause analysis
- Fix plan
- Owner assignment
- Resolution deadline

## Automation Tracking

| Automation | Status | Last Run | Success Rate | Issues |
|-----------|--------|----------|-------------|--------|
| Content Research | 🟡 Setting up | — | — | — |
| Content Creation | 🟡 Setting up | — | — | — |
| Content Publishing | 🟡 Setting up | — | — | — |
| Competitor Research | 🟡 Setting up | — | — | — |
| Daily Report | 🟡 Setting up | — | — | — |
