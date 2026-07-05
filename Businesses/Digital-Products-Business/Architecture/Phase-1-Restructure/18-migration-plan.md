# Deliverable 18 — Migration Plan

> **Purpose:** Phased migration from current state to target department structure.
> **Deliverable:** 18 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Migration Philosophy

**"Move first, break nothing, then clean."**

Every move operation preserves file content. No data is deleted without verification. Each phase has a rollback plan.

---

## Phase 0: Immediate Cleanup (Day 1)

**Risk: Low. No running systems depend on these files.**

| Task | Action | Verification |
|------|--------|-------------|
| Delete nested duplicate | `rm -rf Businesses/Digital-Products-Business/Businesses/` | Confirm gone |
| Delete 43 screenshot PNGs | `rm *.png` (after review) | Confirm clean |
| Remove phantom file refs from Creative docs | Edit Creative/README.md and ARCHITECTURE.md | Re-read docs |

**Rollback:** `git checkout` for deleted files. Docs can be reverted.

---

## Phase 1: File Relocation (Day 2-3)

**Risk: Medium. Automation scripts reference root-level paths.**

### Step 1.1: Move root scripts → Operations

| Action | Command |
|--------|---------|
| Move scripts | `git mv daily_automation.py Operations/Scripts/` |
| Move scripts | `git mv automation-content-publisher.py Operations/Scripts/` |
| Move scripts | `git mv automation-playwright.py Operations/Scripts/` |
| Move scripts | `git mv daily_content.py Operations/Scripts/` |
| Move scripts | `git mv daily_report.py Operations/Scripts/` |
| Move scripts | `git mv engine.py Operations/Scripts/` (if applicable) |

**Dependency check:** Before moving, audit imports and cron references:
```bash
grep -r "daily_automation" --include="*.py" --include="*.md" --include="*.json"
grep -r "automation-content-publisher" --include="*"
```

**Rollback:** `git mv Operations/Scripts/*.py .` to restore.

### Step 1.2: Move Revenue/ → Sales/

| Action | Command |
|--------|---------|
| Move directory | `git mv Revenue/ Sales/Revenue/` |

**Cross-reference update:** Check files referencing `Revenue/` path.
```bash
grep -r "Revenue/" --include="*.md" --include="*.py"
```

**Rollback:** `git mv Sales/Revenue/ Revenue/`

### Step 1.3: Move Offer/ → Sales/

| Action | Command |
|--------|---------|
| Move directory | `git mv Offer/ Sales/Offer/` |

**Rollback:** `git mv Sales/Offer/ Offer/`

### Step 1.4: Move Queue/ → Operations/

| Action | Command |
|--------|---------|
| Move directory | `git mv Queue/ Operations/Queue/` |

**Rollback:** `git mv Operations/Queue/ Queue/`

### Step 1.5: Move Intelligence/ → Research/

| Action | Command |
|--------|---------|
| Move directory | `git mv Intelligence/ Research/Intelligence/` |

**Rollback:** `git mv Research/Intelligence/ Intelligence/`

### Step 1.6: Move Deploy/ → Operations/

| Action | Command |
|--------|---------|
| Move directory | `git mv Deploy/ Operations/Deploy/` |

**Rollback:** `git mv Operations/Deploy/ Deploy/`

### Step 1.7: Create missing department directories

| Department | Command |
|-----------|---------|
| Strategy | `mkdir -p Strategy` |
| Design | `mkdir -p Design` |
| Customer | `mkdir -p Customer` |
| Maintenance | `mkdir -p Maintenance` |

### Step 1.8: Move brand_style.json → Design/

| Action | Command |
|--------|---------|
| Move file | `git mv brand_style.json Design/brand_style.json` |

**Rollback:** `git mv Design/brand_style.json .`

---

## Phase 2: Codebase Consolidation (Day 4-7)

**Risk: Medium-High. Code changes may impact pipeline execution.**

### Step 2.1: Archive content_pipeline/

| Action | Command |
|--------|---------|
| Create archive dir | `mkdir -p Production/Content-Factory/archived/` |
| Move pipeline code | `git mv content_pipeline/ Production/Content-Factory/archived/content_pipeline/` |
| Keep schema.py | Copy to `Production/Content-Factory/schemas/` before archiving |

### Step 2.2: Merge content_package/ into Production/

| Action | Details |
|--------|---------|
| Create dirs | `mkdir -p Production/Content-Factory/generators/ Production/Content-Factory/publishers/ Production/Content-Factory/renderers/` |
| Move generators | `git mv content_package/generators/*.py Production/Content-Factory/generators/` |
| Move publisher | `git mv content_package/publisher.py Production/Content-Factory/publishers/` |
| Move renderer | `git mv content_package/renderer.py Production/Content-Factory/renderers/` |
| Move schema | Copy schema types into `Production/Content-Factory/schemas/` |
| Archive engine | `git mv content_package/engine.py Production/Content-Factory/archived/` |
| Archive rest | `git mv content_package/ Production/Content-Factory/archived/content_package/` |

### Step 2.3: Merge content pools

| Action | Details |
|--------|---------|
| Create pool dir | `mkdir -p Production/Content-Factory/pool/` |
| Merge pools | Script to deduplicate and merge content_pool/*.json and content_pipeline/content_pool/*.json |
| Delete old pools | `git rm -r content_pool/ content_pipeline/content_pool/` |

### Step 2.4: Consolidate renderers

| Action | Details |
|--------|---------|
| Merge Creative/renderer.py style system | Keep 5 visual styles |
| Merge content_package/renderer.py 16:9 format | Add YouTube format support |
| Unified renderer location | `Production/Content-Factory/renderers/renderer.py` |
| Creative/renderer.py → import from unified | Update import path |

### Step 2.5: Standardize queue naming

| Action | Details |
|--------|---------|
| Rename lowercase `day-NNN` | `day-NNN-YYYY-MM-DD` |
| Rename uppercase `DAY-NNN` | `day-NNN-YYYY-MM-DD` |
| Rename `day-YYYY-MM-DD` (unnumbered) | `day-NNN-YYYY-MM-DD` (assign number) |
| Archive pre-July queues | Keep only last 14 days |
| Update automation scripts | Handle new naming convention |

---

## Phase 3: Department Content Population (Week 2-3)

**Risk: Low. New files being created.**

| Task | Department | Details |
|------|-----------|---------|
| Create CEO directory | CEO | role.md, goals.md, memory.md, tools.md, workflows.md |
| Create Strategy directory | Strategy | strategy_decision.json workflow |
| Create Design directory | Design | Move brand_style.json, create design agent |
| Create Customer directory | Customer | support-workflow.md, onboarding docs |
| Create Maintenance directory | Maintenance | cleanup-schedule.md, maintenance_report.json |
| Populate Sales | Sales | Gumroad integration, sales_report.json |
| Populate Marketing platforms | Marketing | Content in scaffold directories |
| Populate Product subdirs | Product | Product pipeline content |

---

## Phase 4: Report Implementation (Week 3-4)

**Risk: Low-Medium. New JSON outputs being generated.**

| Priority | Report | Department | Dependencies |
|----------|--------|-----------|-------------|
| P0 | publish_result.json | Publishing | WoopSocial integration |
| P0 | sales_report.json | Sales | Gumroad API |
| P1 | campaign_brief.json | Marketing | None |
| P1 | creative_assets.json | Creative | Campaign brief |
| P1 | production_output.json | Production | Creative assets |
| P2 | research_package.json | Research | Sub-agent orchestration |
| P2 | strategy_decision.json | Strategy | Research package |
| P2 | CEO approval.json | CEO | Strategy decision |
| P3 | analytics_report.json | Analytics | All upstream data |
| P3 | executive_report.json | Reporting | Analytics report |
| P4 | feedback.json | Customer | First sales |
| P4 | execution_log.json | Operations | Automation runs |
| P4 | queue_status.json | Operations | Queue monitoring |
| P5 | maintenance_report.json | Maintenance | Cleanup runs |

---

## Migration Timeline

```
Day 1:   [P0 Cleanup]     ─► Delete duplicates, screenshots, fix phantom docs
Day 2-3: [P1 Relocation]  ─► Move files to correct departments
Day 4-7: [P2 Consolidate] ─► Merge codebases, pools, renderers, queues
Week 2:  [P3 Populate]    ─► Create missing depts, populate scaffolds
Week 3:  [P4 Reports]     ─► Implement first 5 JSON reports
Week 4+: [P4+ Continuation] ─► Remaining reports, agent enhancement

Each phase includes: Plan → Execute → Verify → Rollback-ready
```

---

## Rollback Procedures

| If this fails... | Do this... |
|-----------------|------------|
| Script path breakage | `git mv Operations/Scripts/*.py .` (restore root scripts) |
| Pipeline import error | `git revert` codebase consolidation commits |
| Queue automation breaks | Restore old queue naming, fix automation, re-rename |
| Content pool merge corrupts data | Restore from git backup of both pools |
| Report generation fails | Revert to inline output until JSON schema is fixed |

**Golden rule:** Commit after each atomic move. Never combine moves in one commit. This enables per-file rollback.
