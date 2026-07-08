# Part 5: KiE.ai Fallback Certification

> **Purpose:** Certify KiE.ai as FALLBACK ONLY — never primary — with verified enforcement, appropriate scope, and no bypass paths.
> **Owner:** Production Architecture
> **Phase:** 1.8 — Production Readiness Certification
> **Date:** 2026-07-06
> **Status:** ✅ PASS — CERTIFIED

---

## Executive Summary

KiE.ai is certified as the **FALLBACK ONLY** renderer. It is explicitly flagged `fallback_only: True` in the Renderer Registry, enforced at the code level by a re-routing guard, and never appears as a primary renderer in any content-type route. KiE.ai handles talking head, avatar, lip-sync, and character animation when MagicHour (the PRIMARY) is unavailable or fails. All KiE.ai invocations travel through `_invoke_renderer()` from the router — no bypass paths exist.

---

## 1. Renderer Registry Role

| Property | Value | Verified |
|----------|-------|----------|
| Registry Key | `kie_ai` | ✅ `router_v2.py:82` |
| Role | **FALLBACK** | ✅ `router_v2.py:84` |
| `fallback_only` | **`True`** | ✅ `router_v2.py:98` |
| Strengths | talking_head, avatar, lip_sync, character_animation | ✅ `router_v2.py:85-90` |
| Max Duration | 120s | ✅ `router_v2.py:91` |
| Resolution | 720p | ✅ `router_v2.py:92` |
| Supported Platforms | TikTok, Instagram Reel, YouTube Short | ✅ `router_v2.py:93-95` |
| API Key Env | `KIE_API_KEY` | ✅ `router_v2.py:96` |
| Cost | $0.15/video | ✅ `router_v2.py:97` |

**Source:** `router_v2.py` lines 82-99 (RENDERER_REGISTRY)

---

## 2. Content-Type Routes (Fallback Only)

KiE.ai is the **fallback** (never primary) for these content types:

| Content Type | Primary | Fallback | Verified |
|-------------|---------|----------|----------|
| talking_head | magichour | **kie_ai** | ✅ `router_v2.py:105-110` |
| presenter | magichour | **kie_ai** | ✅ `router_v2.py:141-146` |
| avatar | magichour | **kie_ai** | ✅ `router_v2.py:147-152` |
| testimonial | magichour | **kie_ai** | ✅ `router_v2.py:153-158` |

KiE.ai does **NOT** appear as primary for any content type. All 10 content types have MagicHour or MPT as primary.

---

## 3. Fallback-Only Enforcement

### 3.1 Code-Level Guard

The `route()` method enforces KiE.ai as fallback-only at line 246-253:

```python
if decision["selected_renderer"] == "kie_ai":
    fallback = self._find_fallback("kie_ai")
    decision["selected_renderer"] = fallback
    decision["fallback_renderer"] = "kie_ai"
    decision["reason"] = (
        f"Kie.ai is fallback-only. Re-routed to {fallback} as primary."
    )
    decision["note"] = "Kie.ai selected as fallback renderer."
```

**Behavior:** Even if the LLM suggests KiE.ai as primary, it is automatically re-routed to its fallback (MagicHour). KiE.ai is always moved to the `fallback_renderer` slot.

### 3.2 Fallback Chain

When KiE.ai is the fallback and the primary fails:

```
Primary (magichour) → fails
    ↓
Fallback (kie_ai)   → fails
    ↓
MPT (ultimate fallback)
```

**Source:** `pipeline.py:727-772`

### 3.3 Ultimate Fallback Guard

The ultimate fallback checks that MPT wasn't already tried:
```python
# pipeline.py:753
if not video_paths and selected != "money_printer_turbo":
```
KiE.ai will never trigger this guard — when KiE.ai is the fallback, the selected renderer is its primary (magichour), so ultimate fallback is correctly available.

---

## 4. Invocation Verification

### 4.1 Pipeline Integration

The pipeline invokes KiE.ai via `_run_kie_ai()` at line 929:

```python
def _run_kie_ai(self, script: str, topic: str,
                 platform: str, duration_s: int) -> list[str]:
    api_key = __import__('os').getenv("KIE_API_KEY", "")
    if not api_key:
        print(f"  [KiE] Skipped — KIE_API_KEY not set")
        return []
    ...
    resp = requests.post(
        "https://api.kie.ai/api/v1/jobs/createTask",
        headers={"Authorization": f"Bearer {api_key}", ...},
        json={
            "model": "kling/ai-avatar-v1-pro",
            "input": {
                "prompt": (script or topic)[:500],
                "image_url": avatar_url,
                "audio_url": "",
            },
        },
        timeout=300,
    )
```

**Source:** `pipeline.py:929-990`

### 4.2 Invocation Behavior

| Aspect | Detail | Verified |
|--------|--------|----------|
| API Endpoint | `POST /api/v1/jobs/createTask` | ✅ `pipeline.py:944` |
| Model | `kling/ai-avatar-v1-pro` | ✅ `pipeline.py:947` |
| Reference Image | Catbox-hosted PNG | ✅ `pipeline.py:942` |
| Prompt | Script or topic, truncated to 500 chars | ✅ `pipeline.py:949` |
| Timeout | 300s HTTP, 120s download | ✅ `pipeline.py:954, 966` |
| Output | Downloads video to `VIDEOS_DIR` | ✅ `pipeline.py:968` |
| Graceful Skip | Returns `[]` if `KIE_API_KEY` not set | ✅ `pipeline.py:933-936` |
| Error Handling | Catches all exceptions, returns `[]` | ✅ `pipeline.py:987-990` |

### 4.3 Invocation Chain

```
Router V2 route() selects:
    primary: magichour   (never kie_ai)
    fallback: kie_ai

→ _invoke_renderer("magichour") → fails
    → _invoke_renderer("kie_ai")
        → _run_kie_ai()
            → GET KIE_API_KEY env var
            → POST to api.kie.ai
            → Download video (or return [] on failure)
```

---

## 5. Creative Director Integration

The Creative Director generates KiE.ai-specific prompts:

| Field | Value | Verified |
|-------|-------|----------|
| `renderer` | `"kie_ai"` | ✅ `creative_director.py:368` |
| `dialog` | Combined narration from all scenes | ✅ `creative_director.py:369` |
| `expressions` | All unique facial expressions across scenes | ✅ `creative_director.py:370` |
| `total_words` | Narration word count | ✅ `creative_director.py:371` |
| `instructions` | FALLBACK usage guidance with lip-sync note | ✅ `creative_director.py:372-374` |
| `fallback_only` | `True` | ✅ `creative_director.py:375` |

**Source:** `creative_director.py:347-377` (`_renderer_kie()`)

---

## 6. No Bypass Paths

| Potential Bypass | Location | Verdict |
|-----------------|----------|---------|
| `_run_kie_ai()` direct call | `pipeline.py:929` | ✅ Only called from `_invoke_renderer()` (line 803) |
| `_invoke_renderer()` bypass | `pipeline.py:774` | ✅ Only called from `_route_and_render()` |
| Direct API request to api.kie.ai | Any file | ✅ Only `pipeline.py:943` makes Kie API calls |
| `Creative/kie_integration.py` | `Creative/` | ✅ NOT imported by any Production/ code; standalone decision module |
| `Creative/test_kie_avatar.py` | `Creative/` | ✅ Standalone test script; NOT part of pipeline |
| Router V1 `kie_ai` routes | `renderer_router.py:36,60,72` | ✅ Pipeline uses V2 exclusively (`pipeline.py:116`); V1 is legacy deprecated |

---

## 7. Verification Tests

### 7.1 Router Tests (V1 — Legacy)

The `test_renderer_router.py` tests V1 routes (legacy `RendererRouter`, not V2):

| Test | Assertion | Note |
|------|-----------|------|
| `test_route_talking_head` | kie_ai is primary | V1 only — V2 routes talking_head to magichour |
| `test_route_product_demo` | kie_ai is primary | V1 only — V2 routes product_demo to magichour |
| `test_route_testimonial` | kie_ai is primary | V1 only — V2 routes testimonial to magichour |

**These tests confirm V1's different routing, NOT the active V2 routing.** The pipeline uses V2 exclusively.

### 7.2 V2 Verification (custom verification)

The `_verify_phase_1_6.py` script explicitly confirms V2 correctness:

| Check | Result | Source |
|-------|--------|--------|
| `kie_ai` role is `FALLBACK` | ✅ PASS | `_verify_phase_1_6.py:173` |
| `kie_ai` is `fallback_only` | ✅ PASS | `_verify_phase_1_6.py:174` |
| No kie_ai primary for any content type | ✅ PASS | `_verify_phase_1_6.py:166` |
| talking_head fallback = kie_ai | ✅ PASS | `_verify_phase_1_6.py:129` |
| presenter fallback = kie_ai | ✅ PASS | `_verify_phase_1_6.py:135` |
| avatar fallback = kie_ai | ✅ PASS | `_verify_phase_1_6.py:136` |
| testimonial fallback = kie_ai | ✅ PASS | `_verify_phase_1_6.py:137` |

### 7.3 Pipeline Tests (V2)

| Test | Purpose | Source |
|------|---------|--------|
| `test_route_and_render_fallback` | Primary fails → fallback invoked | `test_pipeline.py:350-352` |
| `test_route_and_render_ultimate_fallback` | Both fail → MPT ultimate | `test_pipeline.py:366-383` |

---

## 8. Certification Verdict

| Criterion | Result | Evidence |
|-----------|--------|----------|
| KiE.ai is FALLBACK ONLY | ✅ PASS | `fallback_only: True` in RENDERER_REGISTRY |
| Never primary in any content route | ✅ PASS | All 4 routes with kie_ai use it as fallback |
| Code-level fallback enforcement | ✅ PASS | `route()` lines 246-253 re-routes kie_ai to fallback |
| LLM routing cannot select kie_ai as primary | ✅ PASS | Even if LLM suggests it, guard catches and re-routes |
| Creative Director marks it fallback_only | ✅ PASS | `creative_director.py:375` |
| Only invoked via _invoke_renderer() | ✅ PASS | No bypass paths |
| Graceful skip if API key missing | ✅ PASS | Returns `[]` with log message |
| Correct fallback chain | ✅ PASS | MagicHour → KiE → MPT ultimate |
| No circular fallback | ✅ PASS | Ultimate fallback guarded by `selected != "money_printer_turbo"` |
| Pipeline attaches to Creative Director output | ✅ PASS | `_renderer_kie()` generates dialog + expressions |
| V1 legacy routes not used | ✅ PASS | Pipeline uses V2 exclusively (`pipeline.py:116`) |

**Overall: ✅ CERTIFIED — KiE.ai is a correct FALLBACK-ONLY renderer with code-level enforcement, appropriate scope, and no bypass paths. It can never be selected as primary, even by the LLM routing path.**

---

## 9. Known Operational Notes

| Note | Detail |
|------|--------|
| `KIE_API_KEY` required | If not set, KiE is silently skipped (returns `[]`) |
| Reference image | Hardcoded to `https://files.catbox.moe/wftn8l.png` — may need rotation if link expires |
| Async tasks | If API returns `taskId` without `video_url`, video is not downloaded (returns `[]`) |
| Cost | $0.15/video — the only paid renderer in the stack |
| V1 router tests outdated | `test_renderer_router.py` tests V1 routes where kie_ai appears as primary — these are legacy tests, not V2 |
| Creative/kie_integration.py | Standalone decision module in `Creative/` — NOT imported by Production code. Not a bypass. |

---

*Certified by Claude Code — Phase 1.8 Part 5 of 14 for the Digital-Products-Business.*
