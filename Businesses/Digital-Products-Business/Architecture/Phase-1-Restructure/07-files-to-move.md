# Deliverable 7 — Files That Should Be Moved

> **Purpose:** Complete relocation manifest — every file that belongs in a different department.
> **Deliverable:** 7 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Move Summary

| Source | Target Department | Files | Size Estimate |
|--------|------------------|-------|---------------|
| Root .py scripts | Operations | 6 scripts | ~3,400 lines |
| Revenue/ | Sales | 5 files | ~30 KB |
| Offer/ | Sales | 6 files | ~20 KB |
| Content/ | Marketing | 21 files | ~60 KB |
| Intelligence/ | Research | 8 files | ~200 KB |
| Queue/ | Operations | 48 dirs, 3,443 files | ~15 MB |
| Memory/ (business-level) | Operations | 3 files | ~10 KB |
| content_package/ | Production | 16 files | ~3,500 lines |
| content_pipeline/ | Production | 7 files | ~1,500 lines |
| content_pool/ | Production | 8 files | ~200 KB |
| Brand_style.json (root) | Design | 1 file | ~13 KB |
| Root-level scripts | Operations | 6 files | ~3,400 lines |
| 43 PNG screenshots | Maintenance (→ delete) | 43 files | ~50 MB |
| Nested duplicate | Maintenance (→ delete) | 4+ files | ~20 MB |

**Total to move: ~116 files across ~10 source locations into 5 target departments.**
**Total to delete: ~47 files (screenshots + nested duplicate).**

---

## 1. Root-Level Python Scripts → Operations

These scripts are operational automation scripts that belong under the Operations department. They currently sit at the business root `Businesses/Digital-Products-Business/`.

| Current Path | Target Path | Description | Lines | Status |
|-------------|-------------|-------------|-------|--------|
| `daily_automation.py` | `Operations/Scripts/daily_automation.py` | Daily automation runner | 528 | Active |
| `automation-content-publisher.py` | `Operations/Scripts/automation-content-publisher.py` | Automated content publishing | 524 | Active |
| `automation-playwright.py` | `Operations/Scripts/automation-playwright.py` | Playwright automation | ~400 | Active |
| `daily_content.py` | `Operations/Scripts/daily_content.py` | Daily content generation | ~300 | Active |
| `daily_report.py` | `Operations/Scripts/daily_report.py` | Daily report generation | ~200 | Active |
| `engine.py` (root) | `Operations/Scripts/engine.py` | Core engine (check if active) | ~300 | Needs check |

**Move action:** `git mv` each file into `Operations/Scripts/`. Update any import paths or cron references.

**Dependency check:** Search for hardcoded paths referencing these files at root level (cron jobs, automation scripts, other imports).

---

## 2. Revenue/ → Sales (Merge)

Revenue is a sales function — revenue analytics, attribution, and forecasting belong under Sales department.

| Current Path | Target Path | Description | Status |
|-------------|-------------|-------------|--------|
| `Revenue/Revenue-Attribution-Model.md` | `Sales/Revenue/revenue-attribution-model.md` | Attribution model | Active |
| `Revenue/Revenue-Forecasts.md` | `Sales/Revenue/revenue-forecasts.md` | Revenue forecasts | Active |
| `Revenue/latest-revenue.json` | `Sales/Revenue/latest-revenue.json` | Latest revenue data | Active |
| `Revenue/analytics-report-*.md` | `Sales/Revenue/` | Analytics reports | Active |
| `Revenue/readme.md` | `Sales/Revenue/readme.md` | Documentation | Active |

**Move action:** `git mv Revenue/ Sales/Revenue/`. Update any cross-references in other docs.

---

## 3. Offer/ → Sales (Merge)

Offer assets are sales collateral. They belong under Sales department.

| Current Path | Target Path | Description | Status |
|-------------|-------------|-------------|--------|
| `Offer/OFFER.md` | `Sales/Offer/offer.md` | Main offer definition | Active |
| `Offer/hooks.json` | `Sales/Offer/hooks.json` | Sales hooks collection | Active |
| `Offer/messaging.md` | `Sales/Offer/messaging.md` | Messaging framework | Active |
| `Offer/objections.md` | `Sales/Offer/objections.md` | Objection handling | Active |
| `Offer/readme.md` | `Sales/Offer/readme.md` | Documentation | Active |
| `Offer/upsells.md` | `Sales/Offer/upsells.md` | Upsell strategies | Active |

**Move action:** `git mv Offer/ Sales/Offer/`. Update cross-references.

---

## 4. Content/ → Marketing

Content templates, editorial calendar, and generated content files belong under Marketing, not at root level.

| Current Path | Target Path | Description | Status |
|-------------|-------------|-------------|--------|
| `Content/overview.md` | `Marketing/Content/overview.md` | Content system overview | Stale |
| `Content/` (remaining 20 files) | `Marketing/Content/` | Content library | Mixed |

**Note:** Several files under Content/ may relate to the Content-Factory production pipeline. Audit each file to determine whether it belongs in Marketing (campaign planning) or Production (pipeline execution). Split accordingly.

**Move action:** `git mv Content/ Marketing/Content/` after auditing which files belong in Production.

---

## 5. Intelligence/ → Research

Intelligence documents (competitor analysis, market intelligence) are research outputs.

| Current Path | Target Path | Description | Status |
|-------------|-------------|-------------|--------|
| `Intelligence/` (8 files) | `Research/Intelligence/` | Intel briefs | Active |

**Move action:** `git mv Intelligence/ Research/Intelligence/`.

---

## 6. Queue/ → Operations

Queue directories are operational task queues — they belong under Operations.

| Current Path | Target Path | Count |
|-------------|-------------|-------|
| `Queue/` | `Operations/Queue/` | 48 dirs, 3,443 files |

**Move action:** `git mv Queue/ Operations/Queue/`. After move, standardize naming conventions (see Deliverable 9 — duplicates).

---

## 7. Memory/ (business-level) → Operations

Business-level memory files (persistent state) belong under Operations.

| Current Path | Target Path | Description | Status |
|-------------|-------------|-------------|--------|
| `Memory/business-state.md` | `Operations/Memory/business-state.md` | Business state | Active |
| `Memory/decisions.md` | `Operations/Memory/decisions.md` | Business decisions | Active |
| `Memory/active-projects.md` | `Operations/Memory/active-projects.md` | Active projects | Active |

**Note:** This is the `Businesses/Digital-Products-Business/Memory/` directory, NOT the root `Business-OS/Memory/`. Clarify separation.

**Move action:** `git mv Memory/ Operations/Memory/`.

---

## 8. content_package/ → Production

The content_package codebase (16 .py files, platform-specific generators) belongs under Production/Content-Factory/.

| Current Path | Target Path | Description | Lines |
|-------------|-------------|-------------|-------|
| `content_package/engine.py` | Deprecate (56.5% fabrication) | Engine | ~400 |
| `content_package/generators/` (10 files) | `Production/Content-Factory/generators/` | Platform generators | ~2,000 |
| `content_package/publisher.py` | `Production/Content-Factory/publishers/` | Publisher adapter | ~300 |
| `content_package/renderer.py` | `Production/Content-Factory/renderers/` | Video renderer | ~300 |
| `content_package/schema.py` | `Production/Content-Factory/schemas/` | Data schemas | ~200 |
| `content_package/utils.py` | `Production/Content-Factory/utils/` | Utilities | ~200 |

**Move action:** Merge relevant modules into Content-Factory directory structure. Deprecate engine.py. Archive original.

---

## 9. content_pipeline/ → Production (Archive)

The content_pipeline codebase is superseded by Content-Factory pipeline. Relevant schema modules should be merged; the rest archived.

| Current Path | Action | Reason |
|-------------|--------|--------|
| `content_pipeline/orchestrator.py` | Archive | Superseded by Content-Factory pipeline.py |
| `content_pipeline/engine.py` | Archive | Disabled — documented as broken |
| `content_pipeline/schema.py` | Merge → Content-Factory | Types may be useful |
| `content_pipeline/research_brief_builder.py` | Archive | Untested |
| `content_pipeline/content_agent.py` | Archive | Untested |
| `content_pipeline/writer_agent.py` | Archive | Untested |
| `content_pipeline/validator.py` | Archive | Untested |
| `content_pipeline/media_agent.py` | Archive | Untested |

**Move action:** Move archive-target files to `Production/Content-Factory/archived/`. Merge schema.py. All are untested and superseded.

---

## 10. content_pool/ → Production (Merge)

Both content_pool/ and content_pipeline/content_pool/ hold content data that should be unified.

| Source | Target | Files |
|--------|--------|-------|
| `content_pool/` | `Production/Content-Factory/pool/` | ~8 JSON |
| `content_pipeline/content_pool/` | `Production/Content-Factory/pool/` | ~8 JSON |

**Move action:** Merge both pools into a single `Production/Content-Factory/pool/`. Deduplicate by timestamp — keep newest.

---

## 11. brand_style.json → Design

The brand style guide belongs in the Design department.

| Current Path | Target Path |
|-------------|-------------|
| `brand_style.json` (root) | `Design/brand_style.json` |

**Move action:** `git mv brand_style.json Design/brand_style.json`. (Requires Design directory creation first.)

---

## 12. Deploy/ → Operations

Deployment configuration and infrastructure belong under Operations.

| Current Path | Target Path | Description |
|-------------|-------------|-------------|
| `Deploy/netlify/` | `Operations/Deploy/netlify/` | Netlify deployment |
| `Deploy/index.html` | `Operations/Deploy/index.html` | Landing page |
| `Deploy/capture-email.js` | `Operations/Deploy/capture-email.js` | Email capture function |
| `Deploy/package.json` | `Operations/Deploy/package.json` | Deploy dependencies |
| `Deploy/render.yaml` | `Operations/Deploy/render.yaml` | Render config |

**Move action:** `git mv Deploy/ Operations/Deploy/`.

---

## 13. Root-Level Screenshots → Maintenance (Delete)

43 screenshot PNG files at the business root are debugging/test artifacts. They should be deleted.

| Pattern | Count | Origin |
|---------|-------|--------|
| `reddit_*.png` | 13 | Reddit publishing tests |
| `bluesky_*.png` | 6 | Bluesky publishing tests |
| `quora_*.png` | 7 | Quora publishing tests |
| `medium_*.png` | 7 | Medium publishing tests |
| `other_*.png` | 10 | Various debugging |

**Action:** Delete all. These were generated during testing and should not be committed.

---

## 14. Nested Duplicate → Maintenance (Delete)

The nested duplicate at `Businesses/Digital-Products-Business/Businesses/Digital-Products-Business/` contains stale files.

| File | Size | Content |
|------|------|---------|
| `publish-log-2026-06-29.jsonl` | ~5 KB | Stale publish logs |
| `publish-log-2026-06-30.jsonl` | ~5 KB | Stale publish logs |
| `instagram_carousel_render.mp4` | ~10 MB | Render artifact |
| `tiktok_video_render.mp4` | ~10 MB | Render artifact |

**Action:** Delete entire nested directory tree. It is a migration artifact with no value.

---

## 15. Creative/ Phantom Files → Production or Remove

Creative/pipeline.py and Creative/bridge.py are documented in Creative/README.md and Creative/ARCHITECTURE.md but do not exist on disk.

**Options (Phase 2 decision):**
- Option A: Create the files (implements the documented interface)
- Option B: Remove the documentation references (files aren't needed)

**Recommendation:** Remove phantom file references from docs until Phase 2 determines whether they're needed.

---

## Relocation Priority

| Priority | Move | Reason |
|----------|------|--------|
| P0 | Delete nested duplicate + screenshots | Clutters repository, no value |
| P1 | Root .py scripts → Operations | Execution paths depend on location |
| P2 | Revenue/ → Sales, Offer/ → Sales | Business logic merge |
| P3 | Queue/ → Operations | Queue management is ops function |
| P4 | content_package + content_pipeline → Production | Codebase consolidation |
| P5 | Content/ → Marketing | Department ownership |
| P6 | Intelligence/ → Research | Research output ownership |
| P7 | Deploy/ → Operations | Infrastructure ownership |
| P8 | brand_style.json → Design | Asset ownership |
| P9 | Memory/ → Operations | State management |
| P10 | Creative phantom files | Documentation cleanup |
