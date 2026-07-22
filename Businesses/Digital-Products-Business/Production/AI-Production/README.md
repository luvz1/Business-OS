# AI Production Pipeline

> **Purpose:** AI-powered content production directory — video generation, image generation, and asset creation.
> **Owner:** Content Factory / AI Production
> **Version:** 1.0.0

## Overview

The AI Production directory hosts the automated content generation infrastructure for the Digital Products Business. It works alongside the Content Factory to produce all media assets needed for daily publishing operations.

## Production Chain

```
Research → Content Factory (scripts/strategy) → AI Production (media generation) → Publishing Bridge → Platforms
```

## What Goes Here

| Subdirectory | Purpose | Tool |
|-------------|---------|------|
| `scripts/` | Image generation scripts | Pollinations.ai |
| `videos/` | Generated video output | MagicHour, MoneyPrinter Turbo |
| `audio/` | Voiceover / background music | TTS engines |
| `assets/` | Rendered asset staging | All renderers |

## Daily Production (Phase 4)

Per the 24-hour operating timetable:

| Time | Action | Department |
|------|--------|------------|
| 07:00 | Video batch 1 (Instagram + TikTok) | Publishing |
| 10:00 | Design assets — 15+ via Pollinations | Brand & Design |
| 12:00 | Video batch 2 (Instagram + TikTok) | Publishing |
| 17:00 | Video batch 3 (Instagram + TikTok) | Publishing |
| 18:00 | YouTube Video 2 (MoneyPrinter) | Publishing |
| 20:00 | Video batch 4 (Instagram + TikTok) | Publishing |

## Platform Content Specs

| Platform | Daily Images | Specs |
|----------|-------------|-------|
| Instagram | 1 carousel (3-5) + 2 single | 1080×1350 portrait |
| TikTok | 3 image posts | 1080×1920 vertical |
| Pinterest | 4 pins with CTA + Gumroad link | 1000×1500 2:3 |
| Medium | 1 feature image | 1200×630 1.91:1 |
| Bluesky | 1 optional image | 1080×1080 square |
| YouTube | 1 thumbnail | 1280×720 16:9 |

## Related Scripts

- `Content-Factory/scripts/image_generator.py` — Pollinations-powered image generation with brand enforcement
- `Content-Factory/scripts/daily_publish.py` — Daily publishing orchestration
- `MagicHour-Production-Manager/production_manager.py` — MagicHour video rendering
- `MagicHour-Production-Manager/api_rotation.py` — API pool rotation for renderers
