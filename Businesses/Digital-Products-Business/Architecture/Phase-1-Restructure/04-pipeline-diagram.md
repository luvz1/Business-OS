# Deliverable 4 — Pipeline Diagrams

> **Purpose:** Document all existing pipelines, their relationships, and the canonical pipeline.
> **Deliverable:** 4 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Current Pipeline Landscape (3 Pipelines, 2 Active)

### Pipeline A: Content-Factory Pipeline 2.0 (VERIFIED ✅ — CANONICAL)
**Location:** `Production/Content-Factory/pipeline.py`
**Status:** ✅ Verified — all 12 steps execute, 8.60/10 quality gate
**Type:** Production pipeline (research → publishing)
**Owner:** Production Department

```
Topic → [01] Research ──► [02] Content Strategy ──► [03] Hook Director
  ──► [04] Viral Script Writer ──► [05] Offer Injection ──► [06] Scene Director
  ──► [07] Renderer Router ──┬─ MoneyPrinterTurbo
                              ├─ MagicHour
                              ├─ ViMax
                              └─ Kie AI
  ──► [08] Quality Gate ──┬─ Pass ──► [09] Platform Optimizer
                            └─ Fail ──► Auto-Rewrite (max 3)
  ──► [10] Publishing Bridge ──► [11] Analytics Consumer ──► [12] Cleanup Agent
```

**Modules:**
| Step | Module | Lines | Status |
|------|--------|-------|--------|
| 1 | `pipeline.py` (inline research) | ~950 total | ✅ |
| 2 | `pipeline.py` (inline strategy) | same file | ✅ |
| 3 | `Creative/hook_director.py` | ~150 | ✅ (LLM + inline fallback) |
| 4 | `viral_script_writer.py` | ~200 | ✅ |
| 5 | `offer_injection.py` | ~80 | ✅ |
| 6 | `scene_director.py` | ~200 | ✅ |
| 7 | `renderer_router.py` + `magichour_renderer.py` | ~180 | ✅ |
| 8 | `quality_gate.py` | ~150 | ✅ |
| 9 | `platform_optimizer.py` | ~100 | ✅ |
| 10 | `publishing_bridge.py` | ~80 | ✅ (WoopSocial) |
| 11 | `analytics_consumer.py` | ~80 | ✅ |
| 12 | `cleanup_agent.py` | ~100 | ✅ |

---

### Pipeline B: content_pipeline (LEGACY — 8-step)
**Location:** `content_pipeline/orchestrator.py`
**Status:** ⚠️ Stale — engine.py disabled, documented as broken
**Type:** Research → Content pipeline

```
Research Brief → Content Brief → Writer Agent → Validator →
Media Agent → Publisher (via content_package)
```

**Modules:**
| Step | Module | Status |
|------|--------|--------|
| 1-2 | `research_brief_builder.py` | ⚠️ Untested |
| 3 | `content_agent.py` | ⚠️ Untested |
| 4-5 | `writer_agent.py` | ⚠️ Untested |
| 6 | `validator.py` | ⚠️ Untested |
| 7 | `media_agent.py` | ⚠️ Untested |
| 8 | `content_package/publisher.py` | ⚠️ Untested |

---

### Pipeline C: Creative Pipeline (DOCUMENTED BUT PHANTOM)
**Location:** `Creative/README.md` and `Creative/ARCHITECTURE.md`
**Status:** ❌ Does not exist — `Creative/pipeline.py` and `Creative/bridge.py` are documented but missing
**Type:** Creative production pipeline

```
Creative.pipeline module: documented as `from Creative.pipeline import creative_render`
Creative.bridge module: documented as `patch_media_executor()`
```

---

## Target Pipeline: Unified V2

```
RESEARCH (Dept) ──► research_package.json
  │
  ▼
STRATEGY (Dept) ──► strategy_decision.json
  │
  ▼
CEO (Approval) ──► approved_strategy.json
  │
  ▼
PRODUCT (Dept) ──► product_spec.json
  │
  ▼
DESIGN (Dept) ──► design_assets.json
  │
  ▼
MARKETING (Dept) ──► campaign_brief.json
  │
  ▼
CREATIVE (Dept) ──► creative_assets.json
  │
  ▼
CONTENT FACTORY (Production) ──► production_output.json
  │  ├─ [1] Research Ingest
  │  ├─ [2] Content Strategy
  │  ├─ [3] Hook Director
  │  ├─ [4] Viral Script Writer
  │  ├─ [5] Offer Injection
  │  ├─ [6] Scene Director
  │  ├─ [7] Renderer Selection (MPT / MagicHour / ViMax / KiE)
  │  ├─ [8] Quality Gate (≥8.0)
  │  ├─ [9] Platform Optimization
  │  └─ [10] Cleanup
  │
  ▼
PUBLISHING (Dept) ──► publish_result.json
  │  ├─ WoopSocial (TikTok, IG, Pinterest)
  │  └─ Playwright (Reddit, Quora, Medium, Bluesky)
  │
  ▼
SALES (Dept) ──► sales_report.json
  │
  ▼
CUSTOMER (Dept) ──► feedback.json
  │
  ▼
ANALYTICS (Dept) ──► analytics_report.json
  │
  ▼
REPORTING (Dept) ──► executive_report.json
  │
  ▼
CEO (Review) ──► strategic_direction.json → cycle restarts
```

**Phase 2 will implement the JSON handoffs between departments.**
**Pipeline steps 1-12 remain in Content-Factory (Production) with enhanced Research/Strategy/Creative inputs.**

---

## Content Codebase Consolidation Plan

| Codebase | Files | Action |
|----------|-------|--------|
| `content_package/` | 16 .py | MOVE into `Production/Content-Factory/content-package/` |
| `content_pipeline/` | 7 .py | MERGE relevant modules into Content-Factory; archive rest |
| `content_pipeline/content_pool/` | ~8 JSON | MERGE into `Production/Content-Factory/pool/` |
| `content_pool/` | ~8 JSON | MERGE into `Production/Content-Factory/pool/` |
| `Creative/pipeline.py` (phantom) | Documented only | Either CREATE or remove from docs |

### Consolidation Logic
- **content_package/generators/** → Keep — 11 platform-specific generators are valuable
- **content_package/engine.py** → Deprecate — ContentEngine.derive() is broken (56.5% fabrication)
- **content_package/publisher.py** → Keep — unified adapter pattern is the right design
- **content_package/renderer.py** → Merge into Creative/renderer.py or deprecate
- **content_pipeline/orchestrator.py** → Archive — Content-Factory pipeline.py supersedes it
- **content_pipeline/schema.py** → Merge types into content_package/schema.py
