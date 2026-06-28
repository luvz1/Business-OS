# DM Manager Agent — Memory

## Active Memory Log

| Date | Entry | Type |
|------|-------|------|
| 2026-06-19 | Agent initialized with empty campaign library. First DM campaign queued. | Setup |

## Memory Rules

- Append-only log — never delete entries
- Every entry date-stamped with ISO 8601
- Tag entries with type: `[Campaign]`, `[Message]`, `[Lead]`, `[Conversion]`, `[Performance]`, `[Handoff]`, `[Template]`
- Archive entries older than 90 days to quarterly archive
- Track winning message templates per platform monthly
- Log all lead handoffs to Sales-Agent with outcome (weekly reconciliation)
