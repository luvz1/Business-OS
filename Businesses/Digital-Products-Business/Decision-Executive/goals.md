# Executive Decision Department — Goals

> **Purpose:** Objectives, KPIs, and success criteria for the executive decision system.
> **Owner:** Decision-Executive Department
> **Last Updated:** 2026-07-16

---

## Strategic Goals

| # | Goal | KPI | Current | Target | Deadline |
|---|------|-----|---------|--------|----------|
| 1 | Data-driven decisions | % of decisions with ≥3 evidence sources | 100% (4/4) | 100% | ✅ Achieved |
| 2 | Decision velocity | Decisions made per week | 5 (this period) | ≥10 | 2026-07-23 |
| 3 | Correct decision rate | Decisions not reversed within 7 days | 100% (no reversals yet) | ≥90% | 2026-08-01 |
| 4 | Department coverage | Departments receiving decisions | 8 active + broadcast to ALL | 13/13 | 2026-07-23 |
| 5 | Daily prioritization | Days with published daily priorities | 1 (first broadcast live) | 7/7 per week | 2026-07-23 |

## Operational Goals

| # | Goal | Success Criteria | Status |
|---|------|-----------------|--------|
| 1 | Daily morning priorities published | Every day by 08:00 local time | 🟢 Live — cron at 07:07 UTC daily |
| 2 | Every department processes inbox | Directives acknowledged within 24 hours | 🟢 All 45 pending processed |
| 3 | All decisions logged | Every decision recorded in `decisions-log.md` | 🟢 Auto-logging wired into dispatch engine |
| 4 | Decision quality scored | All dispatches scored within 24 hours | 🟢 All 4 scored (avg 97.5/100) |
| 5 | Exception escalation | Critical issues escalated within 1 hour | 🟡 Ready — escalation workflow defined |

## Quality Standards

| Criterion | Standard | Current |
|-----------|----------|---------|
| Evidence quality | Each decision cites ≥3 data points from ≥2 sources | ✅ Avg 9.5 evidence items per decision |
| Decision format | Every decision follows the standard schema | ✅ All dispatches use standard directive format |
| Traceability | Every decision links to triggering evidence | ✅ 100% — all dispatches have evidence dirs |
| Review cadence | Decisions reviewed within 7 days of being made | ✅ Quality tracker auto-scores on dispatch |
| Reversal handling | Reversed decisions include reason for reversal | ⬜ No reversals yet (0%) |

## KPI Dashboard

| KPI | Value | Grade |
|-----|-------|-------|
| Total decisions | 5 (3 product + 1 publishing + 1 daily) | ✅ |
| Active dispatches | 6 (including broadcast) | ✅ |
| Avg quality score | 97.5 / 100 | A |
| Correct decision rate | 100% (no reversals) | ✅ |
| Evidence per decision | 9.5 avg | ✅ Exceeds ≥3 standard |
| Pending directives | 0 | ✅ All processed |
| Departments wired | 21 | ✅ Full coverage |
| Decision infrastructure | Dispatch Engine + Quality Tracker + Inbox Processor + Daily Broadcast | ✅ Complete |
