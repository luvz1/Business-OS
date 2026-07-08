# Phase 1.6 — Production Department Restructure

> **Purpose:** Complete architectural documentation of the Production Department restructuring for Phase 1.6.
> **Date:** 2026-07-06
> **Version:** 1.6.0

---

## 1. Architecture Overview

Phase 1.6 redefines the Production Department's rendering pipeline. The key architectural change is:

- **MagicHour** becomes the **PRIMARY renderer** for text-to-video, talking head, avatar, lip sync, presenter, and AI cinematic content
- **MoneyPrinter Turbo** handles stock footage, educational explainers, motion graphics, B-roll, and animated typography
- **Kie.ai** is **FALLBACK ONLY** — never selected as primary
- **ViMax** is **NOT a renderer** — it is the **Creative Director** (AI Film Director), producing JSON scene plans that MagicHour renders

### 1.1 Key Principles

| Principle | Description |
|-----------|-------------|
| **Renderer Separation** | Each renderer has a single, well-defined purpose |
| **Creative != Render** | The Creative Director plans; renderers execute |
| **Fallback Chain** | Every primary renderer has a configured fallback |
| **No Single Point of Failure** | 11 MagicHour accounts with auto-rotation |
| **Quality Gate** | Every output passes through an 8-dimension quality check |

### 1.2 Renderer Roles

| Renderer | Role | Use Cases |
|----------|------|-----------|
| MagicHour | PRIMARY | Text-to-video, image-to-video, talking head, avatar, lip sync, presenter, AI cinematic scenes |
| MoneyPrinter Turbo | SECONDARY | Stock footage, educational explainers, motion graphics, B-roll, animated typography, screen recording |
| Kie.ai | FALLBACK | Talking head, avatar, lip sync (fallback only — never primary) |
| ViMax | CREATIVE DIRECTOR | Produces JSON scene plans with 37+ fields per scene. Does NOT render video. |

---

## 2. Full Pipeline Flow

```
[01] Research ──► [02] Content Strategy
      │                    │
      └─────────┬──────────┘
                ▼
         [03] Hook Director
                │
                ▼
         [04] Script Writer
                │
                ▼
         [05] Offer Injection
                │
                ▼
         [06] Creative Director (ViMax) ← JSON Scene Plan (37+ fields/scene)
                │
                ▼
         [07] Renderer Router V2
                │
         ┌──────┼──────────┐
         ▼      ▼          ▼
    [MagicHour] [MPT]   [Kie] ← fallback only
         │      │
         ▼      ▼
         [08] Video Merge Agent ← FFmpeg crossfade
                │
                ▼
         [09] Upscaler Agent ← Lanczos, CRF 16
                │
                ▼
         [10] Quality Gate
                │
         ┌──────┴──────┐
         ▼              ▼
       PASS            FAIL
         │              │
         ▼              ▼
   [11] Platform    [Rewrite]
   Optimizer          │
         │            ▼
         ▼        [Re-check]
   [12] Publishing
         │
         ▼
   [13] Analytics
         │
         ▼
   [14] Cleanup
```

---

## 3. New Components

### 3.1 Creative Director (`Production/Creative-Director/`)

The Creative Director (formerly ViMax renderer) produces structured JSON scene plans for video content. It never renders video output.

**Key files:**
- `creative_director.py` — Core class with `direct()` method producing scene plans
- `continuity_db.py` — Persistent continuity database (7 registries)

**Scene Plan Schema (37+ fields per scene):**
- **Camera**: angle, focal_length_mm, framing, movement, depth_of_field
- **Transition**: in, out
- **Lighting**: setup, key_source, mood, color_temperature
- **Character**: character_id, facial_expression, body_language, clothing, props
- **Environment**: location, weather, time_of_day, color_palette
- **Cinematic**: style, lens_style, grain, color_grading
- **VFX**: visual_effects
- **Sound**: sound_effects, ambient_sound, music_suggestion, music_timing
- **Continuity**: character_consistency, object_consistency, color_continuity, style_continuity
- **Prompts**: image_generation, image_to_video, text_to_video, negative_prompt
- **Priority**: render_priority

### 3.2 MagicHour Production Manager (`Production/MagicHour-Production-Manager/`)

Manages 11 API accounts with health tracking, credit tracking, auto-rotation, and retry.

**Key files:**
- `account_pool.py` — 11-account pool management with health state
- `production_manager.py` — Core orchestration with job execution, segment rendering, merge
- `api_rotation.py` — Per-platform rotation planner

**Platform → Account Mapping:**
| Platform | Segments | Primary Accounts | Segment Duration | Merge Target |
|----------|----------|-----------------|------------------|--------------|
| TikTok | 2 | 1, 2 | 8s | 16s |
| Instagram Reel | 2 | 3, 4 | 8s | 16s |
| YouTube Short | 3 | 5, 6, 7 | 12s | 36s |
| Pinterest | 2 | 1, 8 | 8s | 16s |

### 3.3 Video Merge Agent (`Production/Video-Merge-Agent/`)

FFmpeg-based segment assembly with crossfade transitions.

**Key file:** `merger.py`

**Features:**
- Crossfade transitions via FFmpeg `xfade`/`acrossfade` filters
- Concat demuxer fallback for cuts
- Audio alignment and crossfade
- Subtitle burn-in support
- Background music overlay
- Duration detection via FFprobe

### 3.4 Upscaler Agent (`Production/Upscaler-Agent/`)

Auto-detects input resolution and upscales with Lanczos resampling.

**Key file:** `upscaler.py`

**Renderer Rules:**
| Source Renderer | Input | Min Output |
|----------------|-------|------------|
| MagicHour | 480p | 720p |
| MoneyPrinter Turbo | 1080p | Keep original |
| Kie.ai | 720p | 720p |

### 3.5 Renderer Router V2 (`Production/Renderer-Router/`)

Intelligent renderer selection — routes content to the optimal renderer.

**Key file:** `router_v2.py`

**Decision Logic:**
1. LLM-based routing (best match)
2. Rule-based fallback (`CONTENT_TYPE_ROUTES`)
3. Content-type detection from scene plans
4. Platform compatibility check
5. Environment readiness check

**Never routes to:** ViMax (Creative Director), Kie.ai (fallback only)

---

## 4. Component Registry

| Component | Location | Status | Lines |
|-----------|----------|--------|-------|
| Creative Director | `Production/Creative-Director/creative_director.py` | ✅ Complete | ~250 |
| Continuity DB | `Production/Creative-Director/continuity_db.py` | ✅ Complete | ~200 |
| Account Pool | `Production/MagicHour-Production-Manager/account_pool.py` | ✅ Complete | ~250 |
| API Rotation | `Production/MagicHour-Production-Manager/api_rotation.py` | ✅ Complete | ~100 |
| Production Manager | `Production/MagicHour-Production-Manager/production_manager.py` | ✅ Complete | ~300 |
| Video Merge Agent | `Production/Video-Merge-Agent/merger.py` | ✅ Complete | ~310 |
| Upscaler Agent | `Production/Upscaler-Agent/upscaler.py` | ✅ Complete | ~250 |
| Renderer Router V2 | `Production/Renderer-Router/router_v2.py` | ✅ Complete | ~320 |
| Production Reporter | `Production/Production-Reporting/reporter.py` | ✅ Complete | ~300 |

---

## 5. Data Flow

```
User Input (topic, platform, audience)
        │
        ▼
    Script + Offer
        │
        ▼
    Creative Director
        │  Produces JSON scene plan
        ▼
    Renderer Router V2
        │  Selects: magichour / money_printer_turbo / kie_ai
        ▼
    MagicHour Production Manager
        │  Rotates through 11 accounts
        │  Submits N segment jobs
        ▼
    Segment Clips (N files)
        │
        ▼
    Video Merge Agent
        │  Crossfade transitions
        ▼
    Merged Video
        │
        ▼
    Upscaler Agent
        │  Lanczos resampling
        ▼
    Final Video → Quality Gate → Publish
```

---

## 6. Continuity System

The Continuity DB maintains persistent state across renders:

| Registry | File | Purpose |
|----------|------|---------|
| Characters | `.continuity/characters.json` | Character IDs, descriptions, appearances |
| Wardrobe | `.continuity/wardrobe.json` | Clothing items with character bindings |
| Locations | `.continuity/locations.json` | Reusable location definitions |
| Camera Profiles | `.continuity/camera_profiles.json` | Camera setups by scene type |
| Lighting Profiles | `.continuity/lighting_profiles.json` | Lighting configurations |
| Prompt Memory | `.continuity/prompt_memory.json` | Successful prompt patterns |
| Story Memory | `.continuity/story_memory.json` | Plot and narrative continuity |

---

## 7. Configuration

### 7.1 Environment Variables

| Variable | Component | Required |
|----------|-----------|----------|
| `magichour_keys.json` | MagicHour Production Manager | ✅ (11 keys) |
| `NVIDIA_API_KEY` | MoneyPrinter Turbo | ✅ |
| `KIE_API_KEY` | Kie.ai | ⚠️ (fallback only) |

### 7.2 Platform Configs

Platform configurations are defined in `config.py` under `PLATFORM_CONFIGS`:
- aspect ratio, max duration, voice name, subtitle position
- offer types, concat mode, clip duration

---

## 8. Error Handling

| Scenario | Behaviour |
|----------|-----------|
| Account exhausted (402) | Mark exhausted, rotate to next account |
| Rate-limited (429) | Back off 60s, rotate |
| Server error (5xx) | Back off 30s, rotate |
| All accounts exhausted | Pipeline halt, report error |
| Renderer fails | Try fallback renderer |
| All renderers fail | Log failure, return empty |
| Quality gate < threshold | Auto-rewrite (max 3 attempts) |

---

## 9. Limitations

- **MagicHour free tier**: ~212 credits/account, ~8s per call at 24fps
- **Video extension endpoint**: Deprecated (404). Using independent T2V calls per segment
- **Account rotation**: Depends on credit replenishment cycle
- **MPT environment**: Requires NVIDIA API key and full Python environment
- **Kie.ai**: Requires hosted image URL for avatar generation
