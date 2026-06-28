# End-to-End Mock Test Report

> **Purpose:** Document the results of the Phase 6 end-to-end mock test of the Content-Agent produce pipeline.
> **Test Date:** 2026-06-26
> **Status:** ✅ ALL PIPELINE STEPS PASSED

---

## 1. Test Summary

| Dimension | Result |
|-----------|--------|
| Pipeline triggered | ✅ |
| PDE loaded | ✅ |
| Research enrichment loaded | ✅ |
| ContentBrief built | ✅ |
| ContentBrief validated | ✅ |
| Writer routing (format matching) | ✅ |
| Brief intake delivered | ✅ |
| Writer script generation | ✅ |
| Script collected (polled) | ✅ |
| Script Quality Gate | ✅ PASSED (after 5 bug fixes) |
| Production routing | ✅ Routed to Media-Agent |

---

## 2. Pipeline Walkthrough

### 2.1 PDE Input (Step 1)

**Source:** `Tests/output/production_requirements_reddit.json`

The PDE provides a fully enriched production decision with:
- `platform`: "reddit"
- `format`: "reddit_post"
- `content_type`: "education"
- `core_angle`: "Learn How to build a second brain with AI note-taking..."
- `key_points`: 5 topic-specific points
- `hook_direction`: "story"
- `cta`: "Bookmark this guide"
- `publishing_metadata.max_length`: 40000

### 2.2 Research Enrichment (Step 1a)

**Source:** `Tests/mock-data/reddit.json`

The Content-Agent loads research enrichment from disk. Research file key points:
- `trending_angle` → maps to strategy_builder's `research["trending_angle"]` ✅
- `key_points` → maps to strategy_builder's `research["key_points"]` ✅
- `audience_signals` → mapped ✅
- `competitive_landscape` → mapped ✅

**Fixed Bug:** `strategy_builder.py` now prepends research key_points before generic template points and uses `[:7]` instead of `[:5]` to prevent truncation.

### 2.3 ContentBrief Building (Step 2)

**Output:** `Agents/Content-Agent/briefs/c0548e7f-1a25-43e2-95ac-6d72d3c77160.json`

**Result: ✅ ALL FIELDS CORRECT**

| Brief Field | Expected (from PDE) | Actual | Match |
|-------------|--------------------|--------|-------|
| `platform` | "reddit" | "reddit" | ✅ |
| `format` | "reddit_post" | "reddit_post" | ✅ |
| `core_angle` | Topic-specific angle | ✅ Includes trending angle enrichment | ✅ |
| `key_points` | Research data first, then framework points | ✅ Research points prepended, 7 total | ✅ |
| `hook_direction` | "story" (from PDE) | "story" ✅ PDE value respected | ✅ |
| `cta_text` | "Bookmark this guide" | "Bookmark this guide" | ✅ |
| `constraints.character_limit` | 40000 | 40000 | ✅ |
| `references` | 3 URLs | 3 URLs passed through | ✅ |

### 2.4 Writer Routing (Step 4)

**Format matching:** `find_writers_by_format("reddit_post")` → `Social-Copy-Writer` ✅

**Brief delivered to:** `Agents/Social-Copy-Writer/intake/c0548e7f-1a25-43e2-95ac-6d72d3c77160.json` ✅

### 2.5 Script Generation by Social-Copy-Writer (Step 5)

**Output:** `Agents/Social-Copy-Writer/output/c0548e7f-1a25-43e2-95ac-6d72d3c77160.json`

**Result: ✅ OUTPUT SCHEMA ALIGNED**

| Aspect | Detail |
|--------|--------|
| Script written to output dir | ✅ |
| Character count | 618 (well under 40000 reddit limit) ✅ |
| Has top-level `hook` | ✅ Flattened from sections array |
| Has top-level `cta` | ✅ Flattened from sections array |
| Has `format` | ✅ |
| Has `source_brief` | ✅ |
| Has `references` | ✅ Passed through from brief |

**Fixed Bugs:**
- **Character limit:** Changed constraint lookup from `brief["platform"]` ("reddit") to `brief.get("format", platform)` ("reddit_post"), resolving to the correct 40000 char limit
- **Output schema:** Added `source_brief`, `format`, `hook`, `cta` as top-level fields matching `REQUIRED_SCRIPT_FIELDS`

### 2.6 Script Collection (Step 5)

**Mechanism:** `writer_registry.collect_script()` polls `writer.output_dir / "{brief_id}.json"` every 30 seconds.

| Aspect | Detail |
|--------|--------|
| Polling started | ✅ |
| First check (30s) | Not yet written |
| Second check (60s) | Found ✅ |
| Total wait | ~60 seconds |

### 2.7 Script Quality Gate (Step 6 — ✅ PASSED)

**Result: ✅ ALL VALIDATIONS PASSED**

The Content-Agent's `output_validator.py` checks for `REQUIRED_SCRIPT_FIELDS`:

```python
REQUIRED_SCRIPT_FIELDS = [
    "script_id", "source_brief", "platform",
    "format", "script_body", "hook", "cta"
]
```

**All 7 fields present and populated: ✅**

| Field | Status | Value |
|-------|--------|-------|
| `script_id` | ✅ PASS | `"soc-c0548e7f"` |
| `source_brief` | ✅ PASS | `"c0548e7f-1a25-43e2-95ac-6d72d3c77160"` |
| `platform` | ✅ PASS | `"reddit"` |
| `format` | ✅ PASS | `"reddit_post"` |
| `script_body` | ✅ PASS | 618 characters |
| `hook` | ✅ PASS | 200-character story hook |
| `cta` | ✅ PASS | `"Bookmark this guide"` |

**Additional gates passed:**
- Character count (618) within platform limit (40000) ✅
- No visual_cues requirement (text-only format `reddit_post` does not require them) ✅
- No unreferenced claims detected (references array populated with 3 URLs) ✅
- Hook length sufficient (200 chars > 15 min) ✅

### 2.8 Production Routing (Step 7 — ✅ REACHED)

**Route determined:** `Media-Agent` (non-video formats go to Media-Agent per `_infer_production_target()`)

**Validated script saved to:** `Agents/Content-Agent/scripts/soc-c0548e7f.json`

---

## 3. Bugs Found and Fixed

| # | Severity | Component | Description | Fix |
|---|----------|-----------|-------------|-----|
| 1 | **MEDIUM** | `strategy_builder.py:137` | `points[:5]` truncated research points; only generic template points survived | Changed to `research["key_points"] + points[:7]` — research prepended, cap raised to 7 |
| 2 | **LOW** | `strategy_builder.py` `_select_hook_direction()` | PDE's hook_direction override was ignored; platform defaults always won | Changed to `pde.get("hook_direction") or _select_hook_direction()` — PDE value respected |
| 3 | **HIGH** | `Social-Copy-Writer/agent.py` | Character limit lookup used `brief["platform"]` ("reddit") against format-keyed dict → fell back to 280 | Changed to `brief.get("format", platform)` → resolves `"reddit_post"` → 40000 |
| 4 | **BLOCKER** | Schema mismatch | Script output schema (sections[]) didn't match validator expectations (top-level hook/cta) | Added `source_brief`, `format`, `hook`, `cta` as top-level fields in writer output |
| 5 | **LOW** | `output_validator.py` | `visual_cues` required for ALL scripts, including text-only formats (reddit, x, bluesky) | Made visual_cues validation conditional on format containing "video", "reel", "short", or "carousel" |

---

## 4. Architecture Audit

| Component | Status | Notes |
|-----------|--------|-------|
| PDE produces platform decisions | ✅ | Production requirements JSON is well-formed |
| Reddit Division enriches brief | ✅ | Content brief includes platform-specific strategy |
| Content-Agent (Strategy Director) | ✅ | Brief building works; strategy enrichment now correct |
| Writer Registry (format matching) | ✅ | `reddit_post` → Social-Copy-Writer matched correctly |
| Social-Copy-Writer | ✅ | Generates output with correct schema and constraints |
| Script collection mechanism | ✅ | 30s polling works |
| Output Validator | ✅ | All gates pass for text-only social posts |
| Media-Agent targeting | ✅ | Pipeline routes non-video formats to Media-Agent |

---

## 5. Recommendations

### 5.1 Completed Fixes

1. ✅ **Social-Copy-Writer output aligned to validator schema** — `source_brief`, `format`, `hook`, `cta` added as top-level fields
2. ✅ **Character limit lookup fixed** — uses `format` key instead of `platform` for constraint dict lookup
3. ✅ **Research key_points preserved** — prepended before generic template points, cap raised to 7
4. ✅ **PDE hook_direction respected** — PDE value takes precedence over platform default
5. ✅ **Visual_cues validation scoped** — only required for video/carousel formats

### 5.2 Strategic Improvements (future)

6. **Define a shared script schema contract:**
   - Create `Agents/shared/script-schema.json` as the canonical schema
   - Both writers and validator import from the shared schema
   - Prevents field name drift between components — would have prevented Bug #4

7. **Hook quality improvements:**
   - Social-Copy-Writer's template-based hooks produce functional but rough copy
   - Core_angle text from strategy_builder can produce awkward concatenations
   - Future: use LLM-powered hook generation or validate hook readability

---

## 6. Test Artifacts

| Artifact | Path |
|----------|------|
| PDE Input | `Tests/output/production_requirements_reddit.json` |
| Research Enrichment | `Tests/mock-data/reddit.json` |
| Content-Agent Brief | `Agents/Content-Agent/briefs/c0548e7f-1a25-43e2-95ac-6d72d3c77160.json` |
| Writer Intake | `Agents/Social-Copy-Writer/intake/c0548e7f-1a25-43e2-95ac-6d72d3c77160.json` |
| Writer Output | `Agents/Social-Copy-Writer/output/c0548e7f-1a25-43e2-95ac-6d72d3c77160.json` |
| Validated Script | `Agents/Content-Agent/scripts/soc-c0548e7f.json` |
| End-to-End Log | See task output log above |

---

## 7. Conclusion

The Content-Agent produce pipeline **completes all 8 steps successfully**. 5 bugs were identified, fixed, and verified across the re-run:

| Step | First Run | After Fixes |
|------|-----------|-------------|
| PDE Input | ✅ | ✅ |
| ContentBrief Build | ⚠️ 2 bugs | ✅ |
| ContentBrief Validate | ✅ | ✅ |
| Writer Route | ✅ | ✅ |
| Script Generate | ⚠️ 2 bugs | ✅ |
| Script Collect | ✅ | ✅ |
| Script Quality Gate | ❌ 5 failures | ✅ |
| Production Route | ⏹ Not reached | ✅ |

**Pipeline log output:**
```
06:22:29 [INFO] content-agent.produce: ============================================================
06:22:29 [INFO] content-agent.produce:   PRODUCTION PIPELINE COMPLETE
06:22:29 [INFO] content-agent.produce:   PDE:     Tests\output\production_requirements_reddit.json
06:22:29 [INFO] content-agent.produce:   Brief:   c0548e7f-1a25-43e2-95ac-6d72d3c77160 (reddit_post)
06:22:29 [INFO] content-agent.produce:   Writer:  Social-Copy-Writer
06:22:29 [INFO] content-agent.produce:   Script:  soc-c0548e7f
06:22:29 [INFO] content-agent.produce:   Route:   Media-Agent
06:22:29 [INFO] content-agent.produce: ============================================================
```

**Phase 6 is complete.** The architecture is validated: PDE → ContentBrief → Writer routing → Script generation → Validation → Production routing works end-to-end for text-based content on social platforms.
