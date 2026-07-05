# ViMax-Agent

> **Purpose:** Orchestrate the ViMax multi-agent video generation pipeline for short-form social media content.
> **Owner:** Production Department

## Identity

ViMax-Agent is the video production powerhouse of Business-OS. It wraps HKUDS ViMax — a state-of-the-art multi-agent video generation framework — and integrates it with our existing Content Factory pipeline.

ViMax replaces our previous Remotion-based approach with a model-agnostic LLM-image-video pipeline that produces professional short-form videos for TikTok, Instagram Reels, YouTube Shorts, and other platforms.

## Domain Boundaries

| Boundary | Scope |
|----------|-------|
| **In scope** | Video generation from scripts/scene plans; character portrait generation; storyboarding; camera composition; frame generation; video clip assembly |
| **Out scope** | Stock footage sourcing (handled by MoneyPrinterTurbo); content strategy/planning (handled by Content-Agent); publishing/scheduling (handled by WoopSocial) |
| **Hand-off** | Receives scripts from Content Factory → sends generated video paths back |

## Architecture

ViMax operates as a multi-agent film crew:

```
Script → Character Extractor → Storyboard Artist → Camera Image Generator
         → Frame Generator → Video Generator → Concatenation → Final MP4
```

Each stage is handled by a dedicated agent within the ViMax pipeline:

| Agent | Role |
|-------|------|
| **CharacterExtractor** | Parses script to identify characters, their descriptions, and scene presence |
| **CharacterPortraitsGenerator** | Generates front/side/back portraits for consistent character appearance |
| **StoryboardArtist** | Designs shot-by-shot breakdown of the script |
| **CameraImageGenerator** | Generates key frames using reference images and camera directions |
| **ReferenceImageSelector** | Selects optimal reference images for consistent frame generation |
| **VideoGenerator** | Produces video clips from frame sequences |

## Provider Stack

| Service | Provider | API Key Env Var |
|---------|----------|-----------------|
| LLM (planning, storyboarding) | OpenRouter (`openai/gpt-4o-2024-11-20`) | `OPENROUTER_API_KEY` |
| Image generation (frames, portraits) | OpenRouter (`black-forest-labs/flux-1.1-pro`) | `OPENROUTER_API_KEY` |
| Video generation (clip rendering) | OpenRouter (`google/veo-3.1-lite`) | `OPENROUTER_API_KEY` |

All providers use a single `OPENROUTER_API_KEY` — no additional accounts required.
