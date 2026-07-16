# Video Generator Evaluation — Duplicate Pipeline Assessment

> **Purpose:** Evaluate `video_generator.py` as a potential duplicate rendering pipeline 
>   in the context of Phase 1.5-1.6 architecture cleanup.
> **Owner:** Engineering — Phase 3 Audit
> **Date:** 2026-07-11

---

## Finding: NOT a Dangerous Duplicate Renderer

`video_generator.py` **correctly delegates** to the established architecture:

| Subsystem | How VideoGenerator References It | Verdict |
|-----------|--------------------------------|---------|
| **CreativeDirector** | Lazy import via `_get_creative_director()` → `CreativeDirector.direct()` | ✅ Correct |
| **RendererRouterV2** | Lazy import via `_get_renderer_router()` → `RendererRouterV2.route()` | ✅ Correct |
| **VideoMergeAgent** | Lazy import via `_get_merge_agent()` | ✅ Correct |
| **UpscalerAgent** | Lazy import via `_get_upscaler()` | ✅ Correct |
| **MagicHour** | Via Production Manager → MagicHourRenderer (PRIMARY) | ✅ Correct |
| **MoneyPrinterTurbo** | Via subprocess CLI call (SECONDARY) | ✅ Correct |
| **KiE.ai** | Via REST API (FALLBACK ONLY) | ✅ Correct |

The file's docstring explicitly states the correct Phase 1.6 architecture:
- "Creative Director (ViMax) → scene plans only, never renders"
- "Renderer Router V2 → always in place, selects best renderer"
- "MagicHour (PRIMARY) / MPT (SECONDARY) / KiE.ai (FALLBACK ONLY)"

**This is NOT a duplicate rendering pipeline.** It does not bypass Router V2 or create
a parallel renderer registry. It is a convenience orchestrator that wires the same
established subsystems into a callable class.

---

## Secondary Finding: Redundant Orchestrator

`video_generator.py` IS a duplicate *orchestrator* alongside `pipeline.py`.

| Dimension | `pipeline.py` | `video_generator.py` |
|-----------|--------------|---------------------|
| **Location** | `Content-Factory/pipeline.py` | `Video-Generation/video_generator.py` |
| **Scope** | 15-step end-to-end (research → publish) | 7-step video-only (script → quality) |
| **Video flow** | Inline in steps 6-10 | `VideoGenerator` class |
| **Uses VideoGenerator?** | No — duplicates logic inline | N/A (is itself) |
| **Script gen** | Via `ViralScriptWriter` | Has own `_generate_script()` |
| **Fallback route** | Via `RendererRouterV2` only | Has own `_fallback_route()` |
| **Minimal scene plan** | Via CreativeDirector | Has own `_build_minimal_scene_plan()` |

**Duplication details:**

1. **Script generation** (`_generate_script`, lines 463-507) duplicates what `ViralScriptWriter` 
   in `pipeline.py` does. Inline fallback script at line 499-507 is hardcoded.

2. **Fallback routing** (`_fallback_route`, lines 639-679) duplicates `RendererRouterV2`'s 
   routing logic. Called when Router V2 throws — but its rules may drift from V2's logic.

3. **Minimal scene plan** (`_build_minimal_scene_plan`, lines 547-581) builds a flat dict
   rather than a full 37+ field schema. Used when CreativeDirector fails.

4. **`pipeline.py` ignores VideoGenerator entirely** — its steps 6-10 (creative direction,
   routing, rendering, merge, upscale, quality) are implemented inline rather than calling
   `VideoGenerator.generate_video_pipeline_step()`.

---

## Assessment

| Criterion | Score | Notes |
|-----------|-------|-------|
| **Architecture compliance** | ✅ Pass | Correctly delegates to established subsystems |
| **Render bypass risk** | ✅ None | Always routes through RendererRouterV2 |
| **Code duplication** | ⚠️ Moderate | 3 duplicated methods (~150 lines) |
| **Maintenance burden** | ⚠️ Low | Duplicated logic is simple fallback code, unlikely to drift dangerously |
| **Phase 1.6 correctness** | ✅ Pass | Correctly reflects ViMax=Creative Director, correct renderer hierarchy |

---

## Recommendations

1. **Keep the file** — it provides a clean `VideoGenerator` class API that `pipeline.py`
   SHOULD use but currently doesn't. The class design is sound.

2. **Add a `DEPRECATED` notice** if `pipeline.py` is the canonical entry point, directing 
   users to `ContentPipeline` for full pipeline runs.

3. **Medium-term refactor:** Make `pipeline.py` steps 6-10 call 
   `VideoGenerator.generate_video_pipeline_step()` instead of duplicating the logic.

---

*Evaluation complete — finding filed under Phase 3 Engineering Audit.*
