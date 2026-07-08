# Video Generation System

> **Purpose:** Unified orchestrator for all video production pipeline.
> **Owner:** Content Factory / Production
> **Status:** Phase 1.6 — Complete

## Architecture

```
[Topic / Script]
       │
       ▼
┌─────────────────────────────┐
│  Creative Director (ViMax)  │  ← Scene planning ONLY. Never renders.
│  - 37+ fields per scene     │
│  - Camera, lighting, sound  │
│  - Continuity tracking      │
└──────────┬──────────────────┘
           │ scene_plan
           ▼
┌─────────────────────────────┐
│  Renderer Router V2         │  ← Always in place for routing.
│  - LLM-based decision       │
│  - Rule-based fallback      │
│  - Platform compatibility   │
└──────────┬──────────────────┘
           │ selected_renderer
           ▼
┌──────────────────┐  ┌────────────────────┐  ┌──────────────────┐
│   MagicHour.ai   │  │ MoneyPrinter Turbo  │  │    KiE.ai        │
│   (PRIMARY)      │  │ (SECONDARY)         │  │ (FALLBACK ONLY)  │
│                  │  │                     │  │                  │
│ Text-to-video    │  │ Stock footage       │  │ Talking head     │
│ Cinematic        │  │ Educational         │  │ Avatar           │
│ Talking head     │  │ Motion graphics     │  │ Never primary    │
│ 480p → FFmpeg    │  │ Up to 1080p         │  │ 720p output      │
└────────┬─────────┘  └──────────┬──────────┘  └────────┬─────────┘
         │                      │                       │
         └──────────────────────┼───────────────────────┘
                                │ video segments
                                ▼
┌─────────────────────────────────────┐
│       Video Merge Agent             │  ← Crossfade transitions
│  - FFmpeg segment assembly          │
│  - Audio alignment                  │
└──────────────┬──────────────────────┘
               │ merged video
               ▼
┌─────────────────────────────────────┐
│        Upscaler Agent               │  ← 480p → 720p min
│  - Lanczos resampling               │
│  - Renderer-specific rules          │
└──────────────┬──────────────────────┘
               │ upscaled video
               ▼
┌─────────────────────────────────────┐
│        Quality Gate                 │  ← LLM-based validation
│  - Score 1-10                       │
│  - Pass/fail threshold              │
└──────────────┬──────────────────────┘
               │ final_video
               ▼
          ✅ Complete
```

## Renderer Tier System

| Tier | Renderer | Role | When Used |
|------|----------|------|-----------|
| 🥇 PRIMARY | MagicHour.ai | Text-to-video, cinematic, talking head | Default for short-form video |
| 🥈 SECONDARY | MoneyPrinter Turbo | Stock footage, educational explainers | When MagicHour unavailable or content type matches |
| 🛡️ FALLBACK | KiE.ai | Talking head / avatar only | Fallback-only (never primary) |

**Fallback chain:** Primary → Fallback → MPT Ultimate Fallback

## Key Files

| File | Purpose |
|------|---------|
| `video_generator.py` | Unified orchestrator — main entry point |
| `__init__.py` | Package exports |
| `README.md` | This file |

### External Dependencies

| Module | Path |
|--------|------|
| Creative Director | `Production/Creative-Director/creative_director.py` |
| Renderer Router V2 | `Production/Renderer-Router/router_v2.py` |
| MagicHour Production Manager | `Production/MagicHour-Production-Manager/production_manager.py` |
| MagicHour Legacy | `Production/Content-Factory/magichour_renderer.py` |
| MoneyPrinter Turbo | `Production/MoneyPrinterTurbo/` |
| KiE.ai | `Creative/kie_integration.py` |
| Video Merge Agent | `Production/Video-Merge-Agent/merger.py` |
| Upscaler Agent | `Production/Upscaler-Agent/upscaler.py` |
| Content Factory Config | `Production/Content-Factory/config.py` |

## Usage

### Standalone

```python
from video_generator import VideoGenerator

gen = VideoGenerator()
result = gen.generate_video(
    topic="Nervous System Regulation",
    platform="tiktok",
    content_type="educational",
    duration_s=30,
)

print(f"Video: {result['video_path']}")
print(f"Renderer: {result['renderer_used']}")
print(f"Quality: {result['quality_score']}/10")
```

### Pipeline Step

```python
result = gen.generate_video_pipeline_step(
    topic=topic,
    script=script_dict,       # From Viral Script Writer
    scene_plan=scene_plan,    # From Creative Director
    platform=platform,
    duration_s=30,
    content_type="educational",
)
```

### CLI

```bash
python -m Production.Video-Generation.video_generator \
    "Nervous System Regulation" \
    --platform tiktok \
    --duration 30 \
    --content-type educational
```

## Render Manifest

Every render produces a manifest JSON at `output/videos/generator/manifests/manifest-<run_id>.json`
with full traceability: scene plan path, router decision, renderer used, fallback chain,
segment paths, merge/upscale results, and quality score.

## Quality Gate

- Score range: 1-10
- Passing threshold: 7.0+
- Dimensions: hook strength, curiosity, retention, emotional impact, shareability

## Integration with Pipeline

The `generate_video_pipeline_step()` method is designed to replace Steps 6-10 in
the 15-step `ContentPipeline`:

- **Step 6** (Creative Director) → passed in as `scene_plan`
- **Step 7** (Renderer Router) → handled internally
- **Step 8** (Video Merge) → handled internally
- **Step 9** (Upscaler) → handled internally
- **Step 10** (Quality Gate) → handled internally

Returns a result dict compatible with pipeline result merging.

## Governance

- ViMax is Creative Director ONLY — never renders video
- MagicHour is the primary renderer for all text-to-video
- MPT is secondary for stock footage / education / motion graphics
- KiE.ai is fallback-only, never primary
- Renderer Router V2 is always in place for routing decisions
- Every render produces a manifest for audit and analytics
