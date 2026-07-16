# Product Factory — Pipeline Architecture Map

> **Purpose:** Complete pipeline architecture for the Content-Factory and Products/Factory systems
> **Owner:** Product Factory Department
> **Audit Date:** 2026-07-12

---

## Content-Factory Pipeline (15 Steps)

### Flow Diagram

```
Research ──► Strategy/Market Validation ──► Hook Director ──► Viral Script Writer
    │                                                    │
    ▼                                                    ▼
Offer Injection ◄──────────────────────────────────────┘
    │
    ▼
Creative Director (ViMax Scene Plans)
    │
    ▼
Renderer Router V2
    │
    ├── PRIMARY: MagicHour (text-to-video, talking head, cinematic)
    ├── SECONDARY: MoneyPrinter Turbo (stock footage, motion graphics)
    └── FALLBACK: KiE.ai
    │
    ▼
Video Merge Agent ──► Upscaler Agent (480p → 720p)
                            │
                            ▼
                    Quality Gate (LLM + Heuristic — 9 dimensions)
                            │
              ┌─────────────┴─────────────┐
              │ PASS (≥8.0)              │ FAIL (<8.0)
              ▼                           ▼
      Platform Optimizer           Rewrite Loop (max 3)
              │                           │
              ▼                           │
      Publishing Bridge                    │
      (WoopSocial)                         │
              │                           │
              ▼                           │
      Analytics Consumer                   │
              │                           │
              ▼                           ▼
      Production Report ────► Cleanup (MD5 dedup, 14-day archive)
```

### Step Details

| Step | Module | Function | Type | Verified |
|------|--------|----------|------|----------|
| 1 | pipeline_orchestrator.py | `run_full_pipeline()` | Research | ✅ |
| 2 | config.py | `PLATFORM_CONFIGS` | Strategy | ✅ |
| 3 | pipeline.py | `generate_hook()` | LLM | ✅ |
| 4 | viral_script_writer.py | `generate_viral_script()` | LLM | ✅ |
| 5 | offer_injection.py | `inject_offers()` | Deterministic | ✅ |
| 6 | creative_director.py | `create_scene_plan()` | LLM | ✅ |
| 7 | pipeline.py | `router.select_renderer()` | Routing | ✅ |
| 8 | pipeline.py | `merge_video_segments()` | Merge | ✅ |
| 9 | pipeline.py | `upscale_video()` | Lanczos | ✅ |
| 10 | quality_gate.py | `score_and_filter()` | LLM+Heuristic | ✅ |
| 11 | platform_optimizer.py | `optimize_for_platform()` | Deterministic | ✅ |
| 12 | publishing_bridge.py | `publish()` | API | ✅ |
| 13 | analytics_consumer.py | `consume_analytics()` | CSV | ✅ |
| 14 | pipeline.py | `generate_report()` | Template | ✅ |
| 15 | cleanup_agent.py | `archive_old_files()` | MD5+Age | ✅ |

### LLM Provider Routing

```
                    ┌────────────────────┐
                    │  creative/provider  │
                    │   .py — Bridge     │
                    └────────────────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
         NVIDIA        OpenRouter      Gemini
        (Primary)     (Secondary)    (Fallback)
              │             │             │
              ▼             ▼             ▼
   Nemotron-3-     Fallback         Last resort
   Ultra-550B      chain per         — single
   DeepSeek V4     task type         model
   Pro
   Kimi K2.6
```

---

## Products/Factory Pipeline (4 Stages)

### Flow Diagram

```
Product Factory (Generation) ──► Design Brief ──► Quality Gate ──► Dispatch
        │                              │               │              │
        ▼                              ▼               ▼              ▼
  16 product types              Canva          12-point        Decision-
  Template-based                placeholder    binary          Executive
  No LLM calls                                 checklist       integration
```

### Stage Breakdown

| Stage | Module | Function | Type | Status |
|-------|--------|----------|------|--------|
| 1 | product_factory.py | `generate_product()` | Template | 🟢 |
| 2 | generation_pipeline.py Stage 2 | `create_design_brief()` | Placeholder | 🟡 |
| 3 | product_factory.py | `_quality_check()` | Binary | 🟢 |
| 4 | dispatches/latest-dispatch.json | `dispatch()` | JSON | 🟢 |

---

## Data Flow

### Inputs
- Research pipeline orchestration (daily briefs)
- Platform config from config.py (9 platforms)
- Hook parameters from pipeline configuration
- Product metadata (29 JSON files)

### Processing
- LLM calls go through creative/provider.py bridge
- Deterministic steps use template-based generation
- Quality gate applies 9-dimensional weighted scoring
- Rewrite loop fires up to 3 times for failing content

### Outputs
- Platform-optimized video content (9 platform variants)
- Publishing execution via WoopSocial (TikTok, IG, Pinterest)
- Analytics CSV (content-performance.csv)
- KPI history (kpi-history.json)
- Pipeline execution logs

---

## Cross-System Dependencies

| Dependency | Type | Impact if Down |
|------------|------|----------------|
| NVIDIA API | LLM Provider | Falls back to OpenRouter → Gemini |
| OpenRouter API | LLM Provider | Falls back to Gemini |
| Gemini API | LLM Provider | Pipeline halts on LLM steps |
| WoopSocial API | Publishing | Content queued, published later |
| MagicHour | Video Rendering | Falls back to MPT → KiE |
| MoneyPrinter Turbo | Video Rendering | Falls back to KiE |
| KiE.ai | Video Rendering | Content queued, rendered later |
| Decision-Executive | Dispatch | Products not dispatched |
