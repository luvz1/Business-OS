# Deliverable 14 — Missing Queues

> **Purpose:** Inventory of queue gaps across departments and cross-department handoff tracking.
> **Deliverable:** 14 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Current Queue State

| Queue | Location | Files | Naming Pattern | Status |
|-------|----------|-------|----------------|--------|
| Daily task queue | Queue/ | 48 dirs, 3,443 files | 3 conflicting patterns | ⚠️ Active but chaotic |
| Content pool | content_pool/ | ~8 JSON | content type | ⚠️ Duplicated |
| Content pool | content_pipeline/content_pool/ | ~8 JSON | platform name | ⚠️ Duplicated |

---

## Queue Naming Chaos

The daily task queue uses THREE incompatible naming conventions:

| Convention | Example | Count | Period |
|-----------|---------|-------|--------|
| `day-NNN` (lowercase) | `day-045` | 6 dirs | Early June 2026 |
| `DAY-NNN` (uppercase) | `DAY-045` | 33 dirs | Mid-Late June 2026 |
| `day-YYYY-MM-DD` (unnumbered) | `day-2026-06-12` | 15 dirs | June 2026 |
| `DAY-CONTENT-YYYY-MM-DD` (content prefix) | `DAY-CONTENT-2026-06-08` | 1 dir | June 2026 |

**Impact:** Impossible to tell chronological order at a glance. Numbering resets between conventions. Automation scripts must handle 3 naming patterns.

---

## Target Queue Structure

Standardize on: `day-NNN-YYYY-MM-DD`

Example: `day-045-2026-07-04`

```
Operations/Queue/
├── day-001-2026-01-01/
│   ├── tasks.json
│   ├── content-queue.json
│   └── publish-log.jsonl
├── day-002-2026-01-02/
│   └── ...
└── ...
```

---

## Missing Queue Types

| Queue | Department | Purpose | Priority |
|-------|-----------|---------|----------|
| Research queue | Research | Topics to research, intelligence gathering priorities | P2 |
| Strategy queue | Strategy | Strategy decisions pending CEO approval | P2 |
| Product pipeline | Product | Products in concept/development/launch pipeline | P2 |
| Design queue | Design | Design requests from Product and Marketing | P3 |
| Campaign queue | Marketing | Campaigns in planning/execution/review | P2 |
| Creative queue | Creative | Hooks, scripts, storyboards to generate | P1 |
| Production queue | Production | Content items in pipeline (partially exists in Content-Factory) | P1 |
| Publishing queue | Publishing | Posts scheduled for publishing | P1 |
| Sales queue | Sales | Orders to process, customers to follow up | P1 |
| Customer queue | Customer | Support tickets, feedback to process | P3 |
| Analytics queue | Analytics | Reports to generate, data to process | P3 |

---

## Queue Consolidation Plan

| Action | Current | Target | Phase |
|--------|---------|--------|-------|
| Standardize naming | 3 conventions | `day-NNN-YYYY-MM-DD` | P1 — rename |
| Unify content pools | 2 locations | `Production/Content-Factory/pool/` | P1 — merge |
| Move Queue/ under Operations | Queue/ root | Operations/Queue/ | P1 — move |
| Implement department queues | None | Per-department queues | P2 — create |
| Add queue_status.json output | None | Operations/queue_status.json | P2 — implement |
| Archive old queues (pre-July) | 48 dirs | Keep last 14 days | P1 — cleanup |
