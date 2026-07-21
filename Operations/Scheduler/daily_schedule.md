# Daily Operations Schedule

> **Purpose:** Canonical schedule for all daily operation phases.
> **Owner:** Operations Manager

## Time Windows

| Time | Phase | Duration | Days | Description |
|------|-------|----------|------|-------------|
| 05:00-06:00 | 1 - Research | 60 min | Daily | Market research, trend analysis, content discovery |
| 06:00-07:00 | 2 - Strategy | 60 min | Daily | Content strategy, topic selection, positioning |
| 07:00-09:00 | 3 - Content | 120 min | Daily | Article writing, design, media creation |
| 09:00-21:00 | 4 - Distribution | 720 min | Daily | Social media publishing, scheduling |
| 09:00-17:00 | 5 - Sales | 480 min | Daily | Sales pipeline, outreach |
| 17:00-18:00 | 6 - Customer Success | 60 min | Daily | Customer support, satisfaction |
| 09:00-10:00 | 7 - Product (Fri) | 60 min | Friday | Product backlog, features, improvements |
| 09:00-10:00 | 8 - Finance (Mon) | 60 min | Monday | Financial review, legal checks |
| 21:00-22:00 | 9 - Reporting | 60 min | Daily | Performance reports, KPI updates |

## Windows Scheduled Tasks

| Task Name | Time | Description |
|-----------|------|-------------|
| Business-OS-Daily-Pipeline | 06:55 | Full daily pipeline run |
| Business-OS-Monitor | 12:00 | Midday status check |
| Business-OS-Evening-Report | 21:00 | Evening reporting phase |

## SLA Targets

| Metric | Target |
|--------|--------|
| Phase start within window | ≤ 1 min of scheduled time |
| Phase completion | ≤ window duration |
| Critical phase retries | ≤ 3 attempts |
| Non-critical phase retries | ≤ 2 attempts |
| Daily completion rate | ≥ 80% |
