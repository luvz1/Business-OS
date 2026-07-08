# Phase 1.6 — Production Department Tree

> **Purpose:** Complete directory tree of the Production Department, updated for Phase 1.6.
> **Date:** 2026-07-06

---

## Department Structure

```
Production/
│
├── Content-Factory/
│   ├── __init__.py
│   ├── pipeline.py                              ← Pipeline orchestrator (12 steps)
│   ├── config.py                                ← Shared config + LLM bridge
│   ├── log.py                                   ← Structured logging
│   ├── viral_script_writer.py                   ← Step 4: Script generation
│   ├── offer_injection.py                       ← Step 5: CTA injection
│   ├── scene_director.py                        ← Step 6: Scene plan (legacy)
│   ├── renderer_router.py                       ← Step 7: Renderer selection (legacy)
│   ├── magichour_renderer.py                    ← Step 7: MagicHour bridge (legacy)
│   ├── quality_gate.py                          ← Step 8: Quality scoring
│   ├── platform_optimizer.py                    ← Step 9: Platform adaptation
│   ├── publishing_bridge.py                     ← Step 10: WoopSocial publish
│   ├── analytics_consumer.py                    ← Step 11: Analytics
│   ├── cleanup_agent.py                         ← Step 12: Temp file cleanup
│   ├── archiving_agent.py                       ← Archival workflow
│   ├── content_pool.py                          ← Content queue management
│   ├── output/                                  ← Generated outputs
│   │   ├── reports/
│   │   ├── scripts/
│   │   ├── scenes/
│   │   ├── videos/
│   │   └── logs/
│   └── archived/                                ← Historical runs
│
├── Creative-Director/                           ← ★ NEW in Phase 1.6
│   ├── __init__.py
│   ├── creative_director.py                     ← Scene plan generation (37+ fields/scene)
│   └── continuity_db.py                         ← Persistent continuity (7 registries)
│
├── MagicHour-Production-Manager/                ← ★ NEW in Phase 1.6
│   ├── __init__.py
│   ├── account_pool.py                          ← 11-account management + health
│   ├── production_manager.py                    ← Job orchestration + segment rendering
│   └── api_rotation.py                          ← Per-platform rotation planner
│
├── Renderer-Router/                             ← ★ NEW in Phase 1.6
│   ├── __init__.py
│   └── router_v2.py                             ← Intelligent renderer selection (V2)
│
├── Video-Merge-Agent/                           ← ★ NEW in Phase 1.6
│   ├── __init__.py
│   └── merger.py                                ← FFmpeg crossfade merge
│
├── Upscaler-Agent/                              ← ★ NEW in Phase 1.6
│   ├── __init__.py
│   └── upscaler.py                              ← Lanczos resampling upscaler
│
├── Production-Reporting/                        ← ★ NEW in Phase 1.6
│   ├── __init__.py
│   └── reporter.py                              ← 8-report analytics system
│
├── MoneyPrinterTurbo/                           ← Existing (cloned submodule)
│   ├── cli.py
│   ├── app/
│   └── ...
│
├── ViMax/                                       ← Existing (Creative Director migrated out)
│   └── ...                                      ← ViMax is NOT a renderer
│
└── Content-Factory (legacy)/
    └── ...
```

## Component Summary

| Component | Directory | Status | Role |
|-----------|-----------|--------|------|
| Content Factory | `Content-Factory/` | ✅ Existing | Pipeline orchestrator, config, quality, publishing |
| Creative Director | `Creative-Director/` | ✅ NEW | Produces scene plans (37+ fields/scene) |
| Continuity DB | `Creative-Director/` | ✅ NEW | Persistent continuity across renders |
| Account Pool | `MagicHour-Production-Manager/` | ✅ NEW | 11-account management |
| API Rotation | `MagicHour-Production-Manager/` | ✅ NEW | Per-platform rotation planner |
| Production Manager | `MagicHour-Production-Manager/` | ✅ NEW | Job orchestration |
| Renderer Router V2 | `Renderer-Router/` | ✅ NEW | Intelligent renderer selection |
| Video Merge Agent | `Video-Merge-Agent/` | ✅ NEW | FFmpeg crossfade assembly |
| Upscaler Agent | `Upscaler-Agent/` | ✅ NEW | Lanczos resampling |
| Production Reporter | `Production-Reporting/` | ✅ NEW | 8-report analytics |
| MoneyPrinter Turbo | `MoneyPrinterTurbo/` | ✅ Existing | Stock/motion graphics renderer |
| ViMax | `ViMax/` | ⚠️ Existing | Creative Director logic migrated |

## New Files vs Pipeline Steps

| Pipeline Step | Module | New in 1.6? |
|---------------|--------|-------------|
| 1. Research | `pipeline.py` (inline) | ❌ Existing |
| 2. Content Strategy | `pipeline.py` (inline) | ❌ Existing |
| 3. Hook Director | `Creative/hook_director.py` | ❌ Existing |
| 4. Script Writer | `viral_script_writer.py` | ❌ Existing |
| 5. Offer Injection | `offer_injection.py` | ❌ Existing |
| **6. Creative Director** | **`Creative-Director/creative_director.py`** | **✅ NEW** |
| **7. Renderer Router V2** | **`Renderer-Router/router_v2.py`** | **✅ NEW** |
| **8. MagicHour Render** | **`MagicHour-Production-Manager/production_manager.py`** | **✅ NEW** |
| **9. Video Merge** | **`Video-Merge-Agent/merger.py`** | **✅ NEW** |
| **10. Upscaler** | **`Upscaler-Agent/upscaler.py`** | **✅ NEW** |
| 11. Quality Gate | `quality_gate.py` | ❌ Existing |
| 12. Platform Optimizer | `platform_optimizer.py` | ❌ Existing |
| 13. Publishing | `publishing_bridge.py` | ❌ Existing |
| 14. Analytics | `analytics_consumer.py` | ❌ Existing |
| 15. Cleanup | `cleanup_agent.py` | ❌ Existing |
| **Reports** | **`Production-Reporting/reporter.py`** | **✅ NEW** |
