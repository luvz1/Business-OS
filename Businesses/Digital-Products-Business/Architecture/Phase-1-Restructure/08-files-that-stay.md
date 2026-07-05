# Deliverable 8 — Files That Should Stay

> **Purpose:** Document which files are already correctly placed and should NOT be moved.
> **Deliverable:** 8 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Files Correctly Placed (No Move Required)

These files already reside in their correct department directory and require no relocation.

### 1. Creative/ (Creative Department) — ✅ CORRECT

| File | Purpose | Why It Stays |
|------|---------|-------------|
| `Creative/hook_director.py` | Hook generation and scoring | Core Creative function |
| `Creative/viral_script_writer.py` | Script writing | Core Creative function |
| `Creative/style_system.py` | Visual style definitions | Core Creative function |
| `Creative/storyboard_creator.py` | Storyboard generation | Core Creative function |
| `Creative/offer_injection.py` | Offer integration into scripts | Creative → Production bridge |
| `Creative/scene_director.py` | Scene direction for video | Creative function |
| `Creative/provider.py` | Creative provider module | Creative infrastructure |
| `Creative/renderer.py` | Creative rendering | Creative function |
| `Creative/ARCHITECTURE.md` | Architecture documentation | Creative documentation |
| `Creative/README.md` | Usage documentation | Creative documentation |
| `Creative/audio_description_generator.py` | Audio descriptions | Creative function |
| `Creative/visual_narrative_generator.py` | Visual narrative | Creative function |
| `Creative/script_library.py` | Script storage | Creative function |
| `Creative/hook_library.py` | Hook storage | Creative function |
| `Creative/storyboard_library.py` | Storyboard storage | Creative function |
| `Creative/template_system.py` | Template management | Creative function |

**Exception:** `Creative/pipeline.py` and `Creative/bridge.py` are documented but missing — see Deliverable 7 (phantom files).

### 2. Production/ (Production Department) — ✅ CORRECT

| Path | Purpose | Why It Stays |
|------|---------|-------------|
| `Production/Content-Factory/pipeline.py` | Canonical pipeline | Core production pipeline |
| `Production/Content-Factory/quality_gate.py` | Quality assurance | Core production function |
| `Production/Content-Factory/platform_optimizer.py` | Platform optimization | Core production function |
| `Production/Content-Factory/publishing_bridge.py` | Publishing integration | Production → Publishing bridge |
| `Production/Content-Factory/analytics_consumer.py` | Analytics consumption | Production → Analytics bridge |
| `Production/Content-Factory/cleanup_agent.py` | Pipeline cleanup | Production step 12 |
| `Production/Content-Factory/pool_manager.py` | Content pool management | Production data |
| `Production/Content-Factory/media_executor.py` | Media execution | Production function |
| `Production/Content-Factory/video_processor.py` | Video processing | Production function |
| `Production/Content-Factory/renderer_router.py` | Renderer selection | Production function |
| `Production/Content-Factory/magichour_renderer.py` | MagicHour integration | Production tool |
| `Production/MoneyPrinterTurbo/` | Video rendering tool | Production tool (28 files) |
| `Production/ViMax/` | Video rendering tool | Production tool (45 files) |

### 3. Publishing/ (Publishing Department) — ✅ CORRECT

| File | Purpose | Why It Stays |
|------|---------|-------------|
| `Publishing/platform-config.md` | Platform configuration | Publishing documentation |
| `Publishing/platform-schedule.md` | Publishing schedule | Publishing documentation |
| `Publishing/platform-strategy.md` | Platform strategy | Publishing documentation |
| `Publishing/cross-platform-schedule.md` | Cross-platform timing | Publishing documentation |
| `Publishing/content-publishing-checklist.md` | Publishing process | Publishing documentation |
| `Publishing/woopsocial-integration.md` | WoopSocial docs | Publishing documentation |
| `Publishing/publishing-sop.md` | Standard operating procedures | Publishing documentation |
| `Publishing/live-posting-verification.md` | Post verification | Publishing documentation |

### 4. Analytics/ (Analytics Department) — ✅ CORRECT

| File | Purpose | Why It Stays |
|------|---------|-------------|
| `Analytics/live-metrics.json` | Real-time metrics | Core analytics data |
| `Analytics/kpi-*.json` | KPI tracking data | Core analytics data |
| `Analytics/kpi-history.json` | Historical KPI data | Core analytics data |
| `Analytics/revenue/latest-revenue.json` | Revenue analytics | Core analytics data |

### 5. Reports/ (Reporting Department) — ✅ CORRECT

| File | Purpose | Why It Stays |
|------|---------|-------------|
| `Reports/daily-report-*.md` | 15 daily email reports | Active reporting |
| `Reports/full-system-audit-*.md` | System audits | Active reporting |
| `Reports/revenue-acceleration-audit-*.md` | Revenue audits | Active reporting |
| `Reports/phase-*-report.md` | Phase completion reports | Active reporting |
| `Reports/verification-report-*.md` | Verification reports | Active reporting |

### 6. Products/ (Product Department) — ✅ CORRECT (but incomplete)

| File | Purpose | Why It Stays |
|------|---------|-------------|
| `Products/overview.md` | Product overview | Core product documentation |
| `Products/calm-mind-blueprint.md` | Product definition | Core product definition |

**Note:** 8 product subdirectories exist but are EMPTY. They are correctly placed but need content.

### 7. Sales/ (Sales Department) — ✅ CORRECT (but empty)

| File | Purpose | Why It Stays |
|------|---------|-------------|
| `Sales/overview.md` | Sales overview | Core sales documentation |

**Note:** Sales/ needs Revenue/, Offer/, and Gumroad integration merged in.

### 8. Marketing/ (Marketing Department) — ✅ CORRECT (but needs consolidation)

| File | Purpose | Why It Stays |
|------|---------|-------------|
| `Marketing/overview.md` | Marketing overview | Core marketing document |
| `Marketing/*/strategy.md` (12 platforms) | Platform strategies | Marketing planning |

**Note:** Each platform has 10 empty subdirectories. These are correctly placed scaffolds but need content or removal.

### 9. Operations/ (Operations Department) — ✅ CORRECT (but empty)

| File | Purpose | Why It Stays |
|------|---------|-------------|
| `Operations/overview.md` | Operations overview | Core operations document |

**Note:** Needs Queue/, Deploy/, Scripts/, Memory/ merged in.

---

## Root Files That Should Stay (Business Level)

These files belong at the business root per the CLAUDE.md root-level file allowlist (Section 4.2).

| File | Justification |
|------|--------------|
| `README.md` | Business-level documentation (project overview) |
| `.gitignore` | Git exclusion rules (repository-level, but may have business-specific rules) |
| `requirements.txt` | Python dependencies (if shared across all business operations) |
| `.mcp.json` | MCP config — but this is at repository root, not business root |

**Note:** The business root should NOT contain multiple .mcp.json files. Only `Business-OS/.mcp.json` is canonical.

---

## Summary

| Category | Count | Action |
|----------|-------|--------|
| ✅ Correctly placed (stay) | ~50+ files | No action needed |
| 🔄 To be moved | ~116 files | Relocate to target departments |
| 🗑️ To be deleted | ~47 files | Remove from repository |
| ❓ Needs audit (Content/) | ~20 files | Determine Marketing vs Production target |
