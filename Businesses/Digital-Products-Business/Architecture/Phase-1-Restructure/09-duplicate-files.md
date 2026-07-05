# Deliverable 9 — Duplicate Files

> **Purpose:** Complete inventory of all duplicate, overlapping, or redundant files.
> **Deliverable:** 9 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Duplicate Summary

| Dup Group | Files | Locations | Consolidation Action |
|-----------|-------|-----------|---------------------|
| Content pools | ~16 JSON | content_pool/, content_pipeline/content_pool/ | Merge into Production/Content-Factory/pool/ |
| Video renderers | 2 .py | Creative/renderer.py, content_package/renderer.py | Merge into Production/Content-Factory/ |
| Data schemas | 2 .py | content_package/schema.py, content_pipeline/schema.py | Merge into Production/Content-Factory/ |
| Pipeline orchestrators | 2+ .py | Content-Factory/pipeline.py, content_pipeline/orchestrator.py, Creative/pipeline.py (phantom) | Keep Content-Factory, archive rest |
| Publisher adapters | 2 .py | content_package/publisher.py, Content-Factory/publishing_bridge.py | Merge |
| Platform generators | 11 .py | content_package/generators/ | Merge into Production/Content-Factory/ |
| Offer injection | 2+ .py | Creative/offer_injection.py, pipeline inline | Consolidate in Creative |
| Queue naming patterns | 3 conventions | 48 dirs | Standardize naming |
| Nested duplicate directory | 4+ files | Businesses/Digital-Products-Business/Businesses/ | Delete |

---

## 1. Content Pools (Duplicated Data)

| File | Pool 1 (content_pool/) | Pool 2 (content_pipeline/content_pool/) | Action |
|------|-----------------------|-----------------------------------------|--------|
| TikTok pool | content_pool/tiktok_content_pool.json | content_pipeline/content_pool/tiktok.json | Merge |
| Instagram pool | content_pool/instagram_content_pool.json | content_pipeline/content_pool/instagram.json | Merge |
| YouTube pool | content_pool/youtube_content_pool.json | content_pipeline/content_pool/youtube.json | Merge |
| General pool | content_pool/general_content_pool.json | content_pipeline/content_pool/general.json | Merge |
| Additional pools | ~4 more JSON | ~4 more JSON | Merge |

**Detection method:** Both pools contain overlapping content items for the same platforms. content_pipeline/content_pool/ has more recent filenames (simpler naming). content_pool/ has older, more detailed JSON.

**Consolidation plan:**
1. Read both pools for each platform
2. Merge by unique content ID, keeping newest items
3. Write unified pools to `Production/Content-Factory/pool/`
4. Delete both source directories

---

## 2. Video Renderers (Duplicated Code)

### renderer.py A: content_package/renderer.py
- **Format:** 9:16 (TikTok/Reels) and 16:9 (YouTube)
- **Dependencies:** Pillow + moviepy
- **Features:** Text overlay, brand colors, image compositing
- **Style:** Direct script execution, standalone renderer

### renderer.py B: Creative/renderer.py
- **Format:** 9:16 only
- **Dependencies:** Pillow + moviepy
- **Features:** 5 visual styles, brand colors, text rendering
- **Style:** Class-based, imported by pipeline

### Overlap:
- Both render 9:16 video with text overlays
- Both use Pillow + moviepy
- Both define brand colors independently
- Both handle text-to-video rendering

### Consolidation:
- Merge into `Production/Content-Factory/renderers/renderer.py`
- Keep Creative/renderer.py's style system (5 visual styles)
- Keep content_package/renderer.py's 16:9 YouTube format
- Unify brand colors from both (currently defined in each file)

---

## 3. Data Schemas (Duplicated Types)

| Schema File | Content | Action |
|-------------|---------|--------|
| content_package/schema.py | Content item, pool, platform types | Merge into Content-Factory/schemas/ |
| content_pipeline/schema.py | Brief, content, pipeline types | Merge into Content-Factory/schemas/ |

**Overlap:** Both define content item types with overlapping fields. Neither is used by the active Content-Factory pipeline (which defines schemas inline).

**Consolidation:** Extract common types into `Production/Content-Factory/schemas/content.py`. Import by both Content-Factory pipeline and any remaining generator code.

---

## 4. Pipeline Orchestrators (3 Way Duplicate)

| Pipeline | Status | Verification | Action |
|----------|--------|-------------|--------|
| Content-Factory/pipeline.py | ACTIVE | ✅ Verified (8.60/10) | KEEP — canonical |
| content_pipeline/orchestrator.py | STALE | ⚠️ engine.py disabled | ARCHIVE |
| Creative/pipeline.py | PHANTOM | ❌ Does not exist | DELETE from docs |

**Decision:** Content-Factory pipeline is the canonical pipeline. All three codebases converge on it.

---

## 5. Publisher Adapters (Duplicated)

| File | Method | Target Platforms |
|------|--------|-----------------|
| content_package/publisher.py | Unified adapter pattern | WoopSocial + Playwright |
| Content-Factory/publishing_bridge.py | Direct WoopSocial calls | WoopSocial |

**Overlap:** Both publish to WoopSocial. content_package/publisher.py uses a more elegant adapter pattern. Content-Factory/publishing_bridge.py is simpler.

**Consolidation:** Merge publisher logic into `Production/Content-Factory/publishers/`. Keep the adapter pattern from content_package, integrate with Content-Factory pipeline.

---

## 6. Platform Generators (content_package/generators/)

**11 platform-specific generator files** that overlap with Content-Factory's platform optimization:

| Generator | Target | Overlap with Content-Factory |
|-----------|--------|------------------------------|
| tiktok_generator.py | TikTok | Content-Factory platform_optimizer.py |
| instagram_generator.py | Instagram | Content-Factory platform_optimizer.py |
| youtube_generator.py | YouTube | Content-Factory platform_optimizer.py |
| pinterest_generator.py | Pinterest | Content-Factory platform_optimizer.py |
| x_generator.py | X/Twitter | Content-Factory platform_optimizer.py |
| linkedin_generator.py | LinkedIn | Content-Factory platform_optimizer.py |
| facebook_generator.py | Facebook | Content-Factory platform_optimizer.py |
| threads_generator.py | Threads | Content-Factory platform_optimizer.py |
| bluesky_generator.py | Bluesky | Content-Factory platform_optimizer.py |
| medium_generator.py | Medium | Content-Factory platform_optimizer.py |
| quora_generator.py | Quora | Content-Factory platform_optimizer.py |

**Consolidation:** Move generators into `Production/Content-Factory/generators/`. Each generator has valuable platform-specific formatting that should be preserved and imported by the platform optimizer.

---

## 7. Offer Injection (2 Locations)

| File | Status |
|------|--------|
| Creative/offer_injection.py | ✅ Active — standalone module |
| pipeline.py (inline offer injection, step 5) | ✅ Active — imports from Creative/ |

**Note:** These are not truly duplicated — pipeline.py imports Creative/offer_injection.py. But Creative/offer_injection.py also exists in Content-Factory's pool_manager.py. Verify the import chain and consolidate if needed.

---

## 8. Queue Naming (3 Conventions)

| Pattern | Example | Count | Period |
|---------|---------|-------|--------|
| `day-NNN` (lowercase) | `day-045` | 6 dirs | ~June 2026 |
| `DAY-NNN` (uppercase) | `DAY-045` | 33 dirs | ~June-July 2026 |
| `day-YYYY-MM-DD` (unnumbered) | `day-2026-06-12` | 15 dirs | ~June 2026 |
| `DAY-CONTENT-YYYY-MM-DD` (content prefix) | `DAY-CONTENT-2026-06-08` | 1 dir | June 2026 |

**Consolidation:** Standardize to `day-NNN-YYYY-MM-DD` format. Rename all existing dirs. Or purge old queues and start fresh with consistent naming.

---

## 9. Nested Duplicate Directory

**Path:** `Businesses/Digital-Products-Business/Businesses/Digital-Products-Business/`

**Files:**
| File | Description |
|------|-------------|
| publish-log-2026-06-29.jsonl | Stale publish logs |
| publish-log-2026-06-30.jsonl | Stale publish logs |
| instagram_carousel_render.mp4 | Render artifact |
| tiktok_video_render.mp4 | Render artifact |

**Action:** Delete entire nested directory. It's a migration artifact with zero value.

---

## Consolidation Priority

| Priority | Duplicate Group | Risk | Value |
|----------|----------------|------|-------|
| P0 | Nested duplicate dir | None — delete | Cleans structure |
| P1 | Queue naming | Low — just rename | Clean operations |
| P2 | Content pools | Low — merge then delete | Unifies codebase |
| P3 | Video renderers | Medium — must not break pipeline | Unifies rendering |
| P4 | Publisher adapters | Low — merge, keep adapter pattern | Cleaner publishing |
| P5 | Platform generators | Medium — pipeline depends on platform optimizer | Unifies platform code |
| P6 | Data schemas | Low — no active consumer | Cleaner types |
| P7 | Pipeline orchestrators | Low — Content-Factory is canonical | Cleaner pipeline ownership |
| P8 | Offer injection | Low — already importing correctly | Verify import chain |
