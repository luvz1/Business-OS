# Phase 1.6 — Production Flow

> **Purpose:** Detailed production flow diagrams for Phase 1.6 pipeline.
> **Date:** 2026-07-06

---

## 1. End-to-End Pipeline Flow (Text)

```
                               CONTENT PIPELINE — PHASE 1.6
                               ==============================


    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │                           01. RESEARCH & STRATEGY                                │
    │                                                                                  │
    │   Topic + Platform + Audience ──► Research (insights, angles)                    │
    │                                    │                                             │
    │                                    ▼                                             │
    │                              Content Strategy (core angle, target emotion)       │
    └──────────────────────────────────────────┬───────────────────────────────────────┘
                                               │
                                               ▼
    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │                           02. HOOK & SCRIPT                                      │
    │                                                                                  │
    │   Hook Director ──► Scroll-stopping hook (curiosity gap, <12 words)              │
    │        │                                                                         │
    │        ▼                                                                         │
    │   Viral Script Writer ──► High-retention script (hook → story → CTA)             │
    │        │                                                                         │
    │        ▼                                                                         │
    │   Offer Injection ──► Platform-appropriate CTA (gumroad / newsletter / freebie)  │
    └──────────────────────────────────────────┬───────────────────────────────────────┘
                                               │
                                               ▼
    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │   ★ 03. CREATIVE DIRECTOR (formerly ViMax renderer)                              │
    │                                                                                  │
    │   Input: Script + Offer + Topic                                                   │
    │   Output: JSON Scene Plan with 37+ fields/scene                                  │
    │                                                                                  │
    │   ┌───────────────────────────────┐                                              │
    │   │ Scene 1: Scene 2: ... Scene N │ ◄── Each scene has:                          │
    │   │ Camera: angle, focal length,  │      - Camera direction                      │
    │   │   framing, movement, DoF      │      - Lighting setup                        │
    │   │ Lighting: setup, key source,  │      - Character + environment               │
    │   │   mood, color temp            │      - Cinematic style                       │
    │   │ Character: ID, expression,    │      - Sound design                          │
    │   │   body language, clothing     │      - Continuity notes                      │
    │   │ Environment: location,        │      - Image/gen/video prompts               │
    │   │   weather, time of day        │                                              │
    │   │ Cinematic: style, lens,       │                                              │
    │   │   grain, color grading        │                                              │
    │   │ Sound: effects, ambient,      │                                              │
    │   │   music                       │                                              │
    │   │ Prompts: T2V, I2V, negative   │                                              │
    │   └───────────────────────────────┘                                              │
    │                                                                                  │
    │   Continuity DB tracks characters, wardrobe, locations across renders            │
    └──────────────────────────────────────────┬───────────────────────────────────────┘
                                               │ Scene Plan (JSON)
                                               ▼
    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │   ★ 04. RENDERER ROUTER V2                                                       │
    │                                                                                  │
    │   Evaluates content type, platform, environment, and routes to optimal renderer  │
    │                                                                                  │
    │                                    ┌──────────────────────┐                      │
    │                                    │ Content Analysis:     │                      │
    │                                    │ 1. LLM-based routing  │                      │
    │                                    │ 2. Rule-based fallback│                      │
    │                                    │ 3. Platform check     │                      │
    │                                    │ 4. Env readiness      │                      │
    │                                    └──────────┬───────────┘                      │
    │                                               │                                  │
    │          ┌────────────────────────────────────┼──────────────────────────┐        │
    │          ▼                                    ▼                         ▼        │
    │   ┌─────────────┐                    ┌────────────────┐        ┌───────────┐     │
    │   │  MAGICHOUR   │                    │  MONEY PRINTER │        │  KIE.AI   │     │
    │   │  (PRIMARY)   │                    │  TURBO         │        │ (FALLBACK)│     │
    │   │              │                    │  (SECONDARY)   │        │           │     │
    │   │ Talking head │                    │ Stock footage  │        │ Never     │     │
    │   │ Avatar       │                    │ Educational    │        │ primary   │     │
    │   │ Lip sync     │                    │ Motion graphics│        │           │     │
    │   │ Cinematic    │                    │ B-roll         │        │           │     │
    │   │ Presenter    │                    │ Typography     │        │           │     │
    │   └──────┬───────┘                    └───────┬────────┘        └───────────┘     │
    │          │                                    │                                  │
    └──────────┼────────────────────────────────────┼──────────────────────────────────┘
               │                                    │
               ▼                                    ▼
    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │   ★ 05. MAGICHOUR PRODUCTION MANAGER (multi-account)                             │
    │                                                                                  │
    │   Segment Rendering with 11-Account Rotation:                                    │
    │                                                                                  │
    │   ┌─────────────────────────────────────────────────────────┐                    │
    │   │ Platform      Segments  Primary Accts  Duration  Target │                    │
    │   ├─────────────────────────────────────────────────────────┤                    │
    │   │ TikTok           2       1, 2           8s        16s   │                    │
    │   │ Instagram Reel   2       3, 4           8s        16s   │                    │
    │   │ YouTube Short    3       5, 6, 7        12s       36s   │                    │
    │   │ Pinterest        2       1, 8           8s        16s   │                    │
    │   └─────────────────────────────────────────────────────────┘                    │
    │                                                                                  │
    │   Each segment:                                                                  │
    │     1. next_healthy() → pick account                                              │
    │     2. submit_job() → API call                                                    │
    │     3. poll_job() → wait for completion                                           │
    │     4. download_result() → save segment clip                                      │
    │     5. record_usage() → track credits                                             │
    │                                                                                  │
    │   Retry: Up to 3 retries across different accounts                               │
    └──────────────────────────────────────────┬───────────────────────────────────────┘
                                               │ N segment clips
                                               ▼
    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │   ★ 06. VIDEO MERGE AGENT                                                        │
    │                                                                                  │
    │   Input: N segment clips                                                         │
    │   Output: 1 merged video with crossfade transitions                              │
    │                                                                                  │
    │   ┌───────────────────────────────────────────────┐                              │
    │   │ Segment A ──┐                                 │                              │
    │   │             ├─── xfade (crossfade 0.3s) ───►  │                              │
    │   │ Segment B ──┘            │                     │                              │
    │   │                          ├─── xfade ──►        │                              │
    │   │ Segment C ───────────────┘                     │                              │
    │   │                                                │                              │
    │   │ Audio: acrossfade for smooth audio transitions  │                              │
    │   │ Subtitle burn-in (optional)                     │                              │
    │   │ Music overlay (optional)                        │                              │
    │   └───────────────────────────────────────────────┘                              │
    │                                                                                  │
    │   Resolution: 720×1280 (portrait)                                                │
    └──────────────────────────────────────────┬───────────────────────────────────────┘
                                               │ Merged video
                                               ▼
    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │   ★ 07. UPSCALER AGENT                                                           │
    │                                                                                  │
    │   Auto-detects input resolution and upscales with Lanczos resampling:            │
    │                                                                                  │
    │   ┌────────────────────────────────────────────┐                                 │
    │   │ Source         Input    Output   Method    │                                 │
    │   ├────────────────────────────────────────────┤                                 │
    │   │ MagicHour      480p     720p     Lanczos   │                                 │
    │   │ MPT            1080p    Keep     Copy      │                                 │
    │   │ Kie.ai         720p     720p     Copy      │                                 │
    │   └────────────────────────────────────────────┘                                 │
    │                                                                                  │
    │   Encoding: H.264, CRF 16, slow preset, 192k AAC audio                          │
    └──────────────────────────────────────────┬───────────────────────────────────────┘
                                               │ Final video
                                               ▼
    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │                           08. QUALITY GATE                                       │
    │                                                                                  │
    │   8-dimension scoring (pass threshold: 8.0/10):                                  │
    │   - hook_strength (×0.20), curiosity (×0.10), retention (×0.15)                  │
    │   - emotional_impact (×0.10), shareability (×0.10), purchase_intent (×0.10)      │
    │   - authority (×0.10), product_relevance (×0.05), conversion (×0.10)             │
    │                                                                                  │
    │   PASS (≥8.0) ──► Continue to Platform Optimizer                                 │
    │   FAIL (<8.0)  ──► Auto-rewrite (max 3 attempts) → Re-check                     │
    └──────────────────────────────────────────┬───────────────────────────────────────┘
                                               │
                                               ▼
    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │                 09. PLATFORM OPTIMIZER → 10. PUBLISHING                          │
    │                                                                                  │
    │   Platform adaptation: hashtags, caption, best-time posting                      │
    │   Publishing: WoopSocial API (TikTok / Instagram / Pinterest)                    │
    └──────────────────────────────────────────┬───────────────────────────────────────┘
                                               │
                                               ▼
    ┌──────────────────────────────────────────────────────────────────────────────────┐
    │                    11. ANALYTICS → 12. REPORTS → 13. CLEANUP                     │
    │                                                                                  │
    │   8 production reports generated:                                                │
    │   1. Pipeline Report        — Full pipeline state                                │
    │   2. Renderer Usage         — Renderer selection breakdown                       │
    │   3. Account Health         — MagicHour account pool status                      │
    │   4. Credit Tracking        — Credits used per account                           │
    │   5. Quality Gate           — Quality metrics                                    │
    │   6. Production Log         — Chronological activity log                         │
    │   7. Error/Failure          — Errors and retries                                 │
    │   8. Performance            — Timing per stage                                   │
    └──────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Component Interaction Diagram

```
                          ┌─────────────┐
                          │   PIPELINE  │
                          │   (Step 1-5)│
                          └──────┬──────┘
                                 │ script, offer, topic
                                 ▼
                    ┌─────────────────────────┐
                    │   CREATIVE DIRECTOR     │
                    │   (creative_director.py)│
                    └────────────┬────────────┘
                                 │ JSON scene plan
                                 ▼
                    ┌─────────────────────────┐
                    │   RENDERER ROUTER V2    │
                    │   (router_v2.py)        │
                    └────────────┬────────────┘
                                 │ magichour / mpt
                                 ▼
                    ┌─────────────────────────┐
                    │  PRODUCTION MANAGER     │
                    │  (production_manager.py)│
                    └────────────┬────────────┘
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
                    ▼            ▼            ▼
              ┌──────────┐ ┌──────────┐ ┌──────────┐
              │ Account  │ │ API      │ │ Segment  │
              │ Pool     │ │ Rotation │ │ Jobs     │
              │ (pool)   │ │ (plan)   │ │ (exec)   │
              └──────────┘ └──────────┘ └────┬─────┘
                                             │ N clips
                                             ▼
                    ┌─────────────────────────┐
                    │   VIDEO MERGE AGENT     │
                    │   (merger.py)           │
                    └────────────┬────────────┘
                                 │ 1 merged video
                                 ▼
                    ┌─────────────────────────┐
                    │   UPSCALER AGENT        │
                    │   (upscaler.py)         │
                    └────────────┬────────────┘
                                 │ final video
                                 ▼
                    ┌─────────────────────────┐
                    │   QUALITY GATE          │
                    │   (quality_gate.py)     │
                    └────────────┬────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                         │
                    ▼                         ▼
            ┌──────────────┐          ┌──────────────┐
            │   PUBLISH    │          │   REPORTS    │
            │   (WoopSocial)│          │   (8 JSON)   │
            └──────────────┘          └──────────────┘
```

---

## 3. Account Rotation Flow

```
                    ┌─────────────────────────┐
                    │  API ROTATION PLANNER   │
                    │  (api_rotation.py)      │
                    └────────────┬────────────┘
                                 │ Plan: [{account, segment, duration}]
                                 ▼
                    ┌─────────────────────────┐
                    │  ACCOUNT POOL           │
                    │  (account_pool.py)      │
                    └────────────┬────────────┘
                                 │ next_healthy()
                                 ▼
                    ┌─────────────────────────┐
                    │  Is account healthy?    │
                    │  ──► Yes: Use it        │
                    │  ──► No: Try next       │
                    │  ──► None: Halt         │
                    └─────────────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    │            │
                    ▼            ▼
            ┌────────────┐  ┌────────────┐
            │ Submit job │  │ Record     │
            │ (API call) │  │ usage +    │
            │            │  │ credits    │
            └────────────┘  └────────────┘
                    │
                    ▼
            ┌─────────────────────────┐
            │ Poll for completion     │
            │ (up to 600s timeout)    │
            └─────────────────────────┘
                    │
         ┌──────────┴──────────┐
         │                     │
         ▼                     ▼
    ┌────────────┐      ┌────────────┐
    │ Download   │      │ Retry:     │
    │ segment    │      │ try next   │
    │ clip       │      │ account    │
    └────────────┘      └────────────┘
```

---

## 4. Fallback Chain

```
                    ┌─────────────────────┐
                    │ PRIMARY RENDERER    │
                    │ (LLM/Rule Selected) │
                    └──────────┬──────────┘
                               │ FAILS?
                    ┌──────────┴──────────┐
                    │                     │
                    ▼                     ▼
            ┌──────────────┐      ┌──────────────┐
            │ SUCCESS      │      │ FALLBACK      │
            │ → Continue   │      │ RENDERER #1   │
            └──────────────┘      └──────┬───────┘
                                         │ FAILS?
                                ┌────────┴────────┐
                                │                 │
                                ▼                 ▼
                        ┌──────────────┐  ┌──────────────┐
                        │ SUCCESS      │  │ MPT ULTIMATE │
                        │ → Continue   │  │ FALLBACK     │
                        └──────────────┘  └──────┬───────┘
                                                 │ FAILS?
                                        ┌────────┴────────┐
                                        │                 │
                                        ▼                 ▼
                                ┌──────────────┐  ┌──────────────┐
                                │ SUCCESS      │  │ LOG FAILURE  │
                                │ → Continue   │  │ + REPORT     │
                                └──────────────┘  └──────────────┘
```
