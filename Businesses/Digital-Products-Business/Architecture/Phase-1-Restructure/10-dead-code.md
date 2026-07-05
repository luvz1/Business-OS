# Deliverable 10 — Dead Code

> **Purpose:** Complete inventory of dead, deprecated, or non-functional code.
> **Deliverable:** 10 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Dead Code Categories

| Category | Count | Total Size | Action |
|----------|-------|------------|--------|
| Superseded pipeline code | 7 files | ~1,500 lines | Archive |
| Deprecated engine | 2 files | ~800 lines | Remove or flag |
| Phantom documented files | 2 files | Documented only | Remove from docs |
| Empty scaffolds | 100+ dirs | 0 content | Populate or delete |
| Stale reports | 2 files | ~15 KB | Update or archive |
| Stale overview docs | 3+ files | ~10 KB | Update or remove |
| Debug/Test artifacts | 47 files | ~70 MB | Delete |
| Broken API integrations | 1 (GSC) | N/A | Fix or remove |

---

## 1. Superseded Pipeline Code (content_pipeline/)

**Location:** `content_pipeline/`

| File | Lines | Current Use | Verdict |
|------|-------|-------------|---------|
| `orchestrator.py` | ~300 | None — engine.py is disabled | **DEAD** — archive |
| `engine.py` | ~400 | Documented as "DISABLED — broken" | **DEAD** — archive or delete |
| `research_brief_builder.py` | ~100 | None — untested | **DEAD** — archive |
| `content_agent.py` | ~150 | None — untested | **DEAD** — archive |
| `writer_agent.py` | ~200 | None — untested | **DEAD** — archive |
| `validator.py` | ~150 | None — untested | **DEAD** — archive |
| `media_agent.py` | ~100 | None — untested | **DEAD** — archive |
| `schema.py` | ~100 | None — Content-Factory has inline types | **MAYBE KEEP** — schema types may be reusable |

**Total: ~1,500 lines of dead code.**

**Action:** Move entire content_pipeline/ to `Production/Content-Factory/archived/content_pipeline/` except schema.py which should be merged into Content-Factory/schemas/.

---

## 2. Deprecated Engine (content_package/engine.py)

**File:** `content_package/engine.py`

| Metric | Value |
|--------|-------|
| Lines | ~400 |
| Status | Documented as disabled |
| Fabrication rate | 56.5% (verified by audit) |
| Last used | Unknown — before Content-Factory pipeline existed |
| Dependencies | content_package/generators/, content_package/publisher.py |

**Why it's dead:**
- ContentEngine.derive() generates fabricated content (56.5% of output is not real)
- Content-Factory pipeline supersedes it with verified quality (8.60/10)
- No active workflow calls it

**Action:** Deprecate formally. Move to archive. If generator code is needed, extract individually.

---

## 3. Phantom Files (Documented But Missing)

| File | Documented In | Status |
|------|--------------|--------|
| `Creative/pipeline.py` | Creative/README.md, Creative/ARCHITECTURE.md | ❌ Does not exist |
| `Creative/bridge.py` | Creative/README.md, Creative/ARCHITECTURE.md | ❌ Does not exist |

**Impact:** Any developer reading Creative/ documentation will expect these files to exist. They don't. This causes confusion and wasted debugging.

**Action:** Remove all references to Creative/pipeline.py and Creative/bridge.py from Creative/README.md and Creative/ARCHITECTURE.md. If Phase 2 decides to implement them, add them back.

---

## 4. Empty Scaffolds

These directories exist but contain no executable code or meaningful content.

### Agent Scaffolds (Empty)

| Agent Directory | Contents | Verdict |
|----------------|----------|---------|
| `Agents/CEO-Agent/` | Empty directory | Scaffold only |
| `Agents/Research-Agent/` | Empty directory | Scaffold only |
| `Agents/Support-Agent/` | Empty directory | Scaffold only |
| `Agents/Analytics-Agent/` | Empty directory | Scaffold only |
| `Agents/Remotion-Agent/` | 6 files recently deleted (git shows D) | Recently cleaned |

### Marketing Platform Scaffolds (120 Empty Subdirs)

Each of the 12 platform directories under Marketing/ contains 10 empty subdirectories:
- Analytics/, Audience/, Content/, Hooks/, Media/, Memory/, Publisher/, Research/, Scripts/, SOPs/

**120 directories with zero files.** These are placeholders.

### Product Subdirectories (8 Empty)

| Dir | Contents |
|-----|----------|
| `Products/Active/` | Empty |
| `Products/Concepts/` | Empty |
| `Products/Ideas/` | Empty |
| `Products/Launched/` | Empty |
| `Products/Messaging/` | Empty |
| `Products/Pipeline/` | Empty |
| `Products/Pricing/` | Empty |
| `Products/Research/` | Empty |

**Action for empty scaffolds:**
- **Phase 1:** Mark all as "scaffolds — need content" in documentation
- **Phase 2:** Populate with actual content, or remove if not needed

---

## 5. Stale Reports

| Report | Date | Current Accuracy | Action |
|--------|------|-----------------|--------|
| `Reports/overview.md` | Jun 22 | STALE — says reports "not generating" | Update or archive |
| `Marketing/overview.md` | Unknown | STALE — refers to outdated structure | Update |

**Action:** Update overview.md files to reflect current state, or archive them.

---

## 6. Stale/Untracked Overview Docs

| File | Issue | Action |
|------|-------|--------|
| `Content/overview.md` | Says "pipeline is broken — engine.py disabled" | STALE — Content-Factory pipeline is working |
| `Sales/overview.md` | $0 sales, no implementation | Mark as current (accurately reflects state) |
| `Operations/overview.md` | Single overview file | Needs expansion |

**Action:** Update Content/overview.md to reflect Content-Factory pipeline. Other overviews are accurate (they correctly show empty/incomplete state).

---

## 7. Debug/Test Artifacts (47 Files)

| Group | Count | Size | Source |
|-------|-------|------|--------|
| reddit post screenshots | 13 | ~15 MB | Reddit Playwright tests |
| bluesky post screenshots | 6 | ~7 MB | Bluesky Playwright tests |
| quora post screenshots | 7 | ~8 MB | Quora Playwright tests |
| medium post screenshots | 7 | ~8 MB | Medium Playwright tests |
| other debug screenshots | 10 | ~12 MB | Various pipeline tests |
| MP4 render artifacts | 2 | ~20 MB | Pipeline test renders |

**Action:** Delete all 47 files. These are test artifacts that shouldn't be in the repository.

---

## 8. Broken API Integration (GSC)

**Google Search Console:** Returns 401 error. Authentication is broken.

| Impact | Severity |
|--------|----------|
| Analytics dashboard shows no GSC data | Medium |
| Content performance attribution missing | Medium |
| SEO keyword data unavailable | Low (no active SEO strategy) |

**Action:** Either fix GSC auth or remove the integration reference from active dashboards.

---

## 9. content_package Format Conversion Module

**File:** `content_package/format_conversion.py` (if exists)

Various format conversion utilities may exist that are unused by the active pipeline. Each should be checked individually.

---

## Dead Code Summary

| Category | Count | Impact | Action Priority |
|----------|-------|--------|-----------------|
| ✨ Phantom files (documented) | 2 docs | Confusion | P0 — fix docs now |
| 🗑️ Debug artifacts | 47 files | ~70 MB bloat | P0 — delete now |
| 🗑️ Nested duplicate | 4 files | ~20 MB bloat | P0 — delete now |
| 💀 Dead pipeline code | 7 files | ~1,500 lines | P1 — archive |
| 💀 Deprecated engine | 1 file | ~400 lines | P1 — archive |
| 🏗️ Empty scaffolds | 100+ dirs | Structural noise | P2 — populate or delete |
| 📄 Stale docs | 5+ files | Misinformation | P2 — update |
| 🔌 Broken API | 1 (GSC) | Missing data | P3 — fix or remove |
