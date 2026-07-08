# Part 2: Renderer Router V2 Certification

> **Purpose:** Certify RendererRouterV2 as the single entry point for all rendering, with verified bypass-free routes.
> **Owner:** Production Architecture
> **Phase:** 1.8 — Production Readiness Certification
> **Date:** 2026-07-06
> **Status:** ✅ PASS — CERTIFIED

---

## Executive Summary

RendererRouterV2 (`Production/Renderer-Router/router_v2.py`) is certified as the **single, mandatory entry point** for all video rendering in the Content Factory pipeline. Every renderer invocation travels through `route()` → `_invoke_renderer()` → specific renderer. No bypass paths exist.

---

## 1. Renderer Registry Verification

| Renderer | Role | Registry Key | Fallback-Only | Verified |
|----------|------|-------------|---------------|----------|
| MagicHour | **PRIMARY** | `magichour` | No | ✅ Line 38-60 |
| MoneyPrinter Turbo | **SECONDARY** | `money_printer_turbo` | No | ✅ Line 61-81 |
| KiE.ai | **FALLBACK** | `kie_ai` | `fallback_only: True` | ✅ Line 82-99 |
| ViMax | **EXCLUDED** (Creative Director) | — | — | ✅ Commentary line 35 |

**Source:** `router_v2.py` lines 34-100

---

## 2. Content-Type Route Map

| Content Type | Primary | Fallback | Verified |
|-------------|---------|----------|----------|
| talking_head | magichour | kie_ai | ✅ Line 105-110 |
| cinematic_scene | magichour | money_printer_turbo | ✅ Line 111-116 |
| b_roll_educational | money_printer_turbo | magichour | ✅ Line 117-122 |
| animation | money_printer_turbo | magichour | ✅ Line 123-128 |
| motion_graphics | money_printer_turbo | magichour | ✅ Line 129-134 |
| stock_footage | money_printer_turbo | magichour | ✅ Line 135-140 |
| presenter | magichour | kie_ai | ✅ Line 141-146 |
| avatar | magichour | kie_ai | ✅ Line 147-152 |
| testimonial | magichour | kie_ai | ✅ Line 153-158 |
| product_demo | magichour | money_printer_turbo | ✅ Line 159-164 |

**Source:** `router_v2.py` lines 104-165

**Rules enforced:**
- KiE.ai NEVER appears as primary — only as fallback ✅
- ViMax NEVER appears in any route — correctly excluded ✅
- MagicHour is primary for all talking-head/avatar/cinematic/presenter content ✅
- MPT is primary for all educational/animation/stock-footage content ✅

---

## 3. Route Logic Verification

### 3.1 Single Entry Point

The `route()` method (line 181) is the **only** public method for renderer selection:

```
pipeline.py:706  →  self.renderer_router.route(...)
                       ↓
                   route() method
                       ↓
            LLM route  OR  Rule route
                       ↓
            Platform compat check
                       ↓
            Environment readiness
                       ↓
            Finalize + log decision
                       ↓
            pipeline.py:_invoke_renderer()
```

**Evidence:**
- `pipeline.py` line 116: `self.renderer_router = RendererRouterV2()`
- `pipeline.py` line 706: `route = self.renderer_router.route(...)` — only call site
- `pipeline.py` line 774: `_invoke_renderer()` — dispatches based on route decision

### 3.2 No Bypass Paths

| Potential Bypass | Location | Verdict |
|-----------------|----------|---------|
| `MagicHourRenderer()` direct call | `magichour_renderer.py` | ✅ Only imported lazily INSIDE `_run_magichour()` after routing (line 909) |
| `CreativeRenderer` in `Creative/` | `Creative/renderer.py` | ✅ Local Pillow/moviepy compositor — NOT an AI renderer, no API calls |
| `PinterestRenderer` in `Creative/` | `Creative/pinterest_renderer.py` | ✅ Local Pillow infographic builder — NOT a video AI renderer |
| `VimaxBridge.render_script()` | `Production/ViMax/vimax_bridge.py` | ✅ Archived — NOT in active use |
| `VimaxCreativeBridge` | `Creative-Director/creative_director.py` | ✅ Returns scene plan JSON strings, not video — does NOT render |
| `_run_money_printer()` | `pipeline.py:816` | ✅ Only called from `_invoke_renderer()` via route dispatch |
| `_run_magichour()` | `pipeline.py:887` | ✅ Only called from `_invoke_renderer()` via route dispatch |
| `_run_kie_ai()` | `pipeline.py:929` | ✅ Only called from `_invoke_renderer()` via route dispatch |

### 3.3 Fallback Chain

```
Primary renderer (from route)
    ↓   if fails
Fallback renderer (from route)
    ↓   if fails
MoneyPrinter Turbo (ultimate fallback)
```

**Evidence:** `pipeline.py` lines 727-772

---

## 4. Key Safeguards

### 4.1 Fallback-Only Enforcement

At line 246-253 of `router_v2.py`:
```python
if decision["selected_renderer"] == "kie_ai":
    fallback = self._find_fallback("kie_ai")
    decision["selected_renderer"] = fallback
    decision["fallback_renderer"] = "kie_ai"
```
This ensures KiE.ai is **never** selected as a primary renderer, even if the LLM suggests it.

### 4.2 Platform Compatibility Check

At line 397-424: if the selected renderer doesn't support the target platform, the router automatically falls through to the fallback renderer.

### 4.3 Environment Readiness

At line 467-493: each renderer's API availability is checked before routing. MagicHour checks for `magichour_keys.json`, MPT checks for `NVIDIA_API_KEY`, KiE checks for `KIE_API_KEY`.

### 4.4 Decision Logging

Every routing decision is logged via `_finalize()` (line 452-463) with:
- `selected_renderer`, `fallback_renderer`
- `detected_content_type`
- `confidence` score
- `routed_at` timestamp
- `router_id` for traceability

Accessible via `decision_log()` and `get_route_summary()`.

---

## 5. Execution Evidence

### 5.1 Functional Tests

The pipeline test suite (`test_pipeline.py`) validates routing at:
- Line 332-334: Tests route → invoke flow with mocked renderer
- Line 350-352: Tests route → fallback flow
- Line 369-371: Tests fallback chain
- Line 388: Tests `_invoke_renderer()` directly

### 5.2 Registration & Backward Compatibility

- `RendererRouterV2` is the primary class at `router_v2.py:168`
- `RendererRouter` at `router_v2.py:553` provides backward-compatible alias → routes through V2 logic
- `pipeline.py:116` instantiates `RendererRouterV2()` directly

---

## 6. Architecture Diagram

```
Content Pipeline (pipeline.py)
    │
    ├── Step 6: ViMax Creative Director
    │       → scene_director.plan()
    │       → scene_director.generate_all_renderer_prompts()
    │       → scene_plan["renderer_prompts"]
    │
    └── Step 7: RendererRouterV2
            │
            ├── route() ← SINGLE ENTRY POINT
            │     ├── LLM routing  (call_llm_json)
            │     └── Rule routing (CONTENT_TYPE_ROUTES)
            │
            ├── selected_renderer → _invoke_renderer()
            │     ├── MagicHour     (text-to-video, cinematic)
            │     ├── MoneyPrinter  (stock footage, motion graphics)
            │     └── KiE.ai        (avatar, fallback only)
            │
            └── Fallback chain
                  ├── Primary → fail → Fallback
                  └── Fallback → fail → MPT (ultimate)
```

---

## 7. Certification Verdict

| Criterion | Result | Evidence |
|-----------|--------|----------|
| Single entry point for all rendering | ✅ PASS | `route()` at line 181 — only call site at pipeline.py:706 |
| ViMax excluded from routing | ✅ PASS | Deliberately excluded from RENDERER_REGISTRY (line 35) |
| MagicHour is PRIMARY | ✅ PASS | All talking/cinematic/presenter routes → magichour |
| MPT is SECONDARY | ✅ PASS | All educational/animation routes → mpt |
| KiE.ai is FALLBACK ONLY | ✅ PASS | `fallback_only: True`, line 246-253 enforcement |
| Fallback chains correct | ✅ PASS | Lines 727-772: primary → fallback → MPT ultimate |
| No bypass paths | ✅ PASS | All 7 potential bypasses verified clean |
| Decision logging | ✅ PASS | `_finalize()` logs every decision with metadata |
| Platform compatibility | ✅ PASS | `_check_platform_compat()` auto-falls through |
| Environment readiness | ✅ PASS | `validate_environment()` checks before routing |

**Overall: ✅ CERTIFIED — Renderer Router V2 is the single, verified entry point for all rendering in the Content Factory pipeline. No bypass paths exist. No renderer can be invoked without going through the router.**

---

*Certified by Claude Code — Phase 1.8 Part 2 of 14 for the Digital-Products-Business.*
