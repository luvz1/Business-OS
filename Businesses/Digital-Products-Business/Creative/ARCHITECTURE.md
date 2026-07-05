# AI Production Department — Architecture

> **Purpose:** Defines the complete architecture of the AI Production Department, showing how all components integrate from research through to publishing.
> **Owner:** Creative-Agent / Production-Agent
> **Version:** 2.0.0 — AI Production Department Upgrade

---

## Pipeline Overview

```
Research ──► Strategy ──► Content ──► Video Director ──► Asset Generator ──► MPT Content Factory / Kie.ai ──► Publishing
   │            │            │              │                    │                    │               │
   ▼            ▼            ▼              ▼                    ▼                    ▼               ▼
 Market      Content      Topic +       Production           Asset                Scene          WoopSocial
 Research    Brief        Platform +   Strategy            Manifest             Assembly        / Buffer
 Buyer       Angle        Body + CTA   (9 formats)         (images,             + Audio         / API
 Personas    Tone                       confidence          video, avatar,       + Effects
               |                        scores)             stock, scenes)       + Compositing
               |
               ▼
          Brand
          Voice
```

---

## Component Architecture

```
┌──────────────────────────────────────────────────────────────────────────────────────┐
│                                AI PRODUCTION DEPARTMENT                               │
│                                                                                      │
│  ┌──────────────────────┐    ┌──────────────────────┐    ┌────────────────────────┐  │
│  │   Video Director     │    │   Asset Generator     │    │    Script Writer       │  │
│  │   (video_director.py)│───►│   (asset_generator.py)│───►│    (script.py)         │  │
│  │                      │    │                      │    │                        │  │
│  │  LLM-powered format  │    │  Determines assets   │    │  Format-aware scripts  │  │
│  │  selection from 9    │    │  per format: images, │    │  with camera/audio     │  │
│  │  production formats  │    │  video, avatar,      │    │  direction per shot    │  │
│  │                      │    │  stock, scenes       │    │                        │  │
│  └──────────┬───────────┘    └──────────┬───────────┘    └───────────┬────────────┘  │
│             │                          │                            │               │
│             ▼                          ▼                            ▼               │
│  ┌──────────────────────┐    ┌──────────────────────┐    ┌────────────────────────┐  │
│  │   Storyboard         │    │  [REMOVED]           │    │    Kie.ai Integration  │  │
│  │   (storyboard.py)    │───►│  Remotion Director   │    │    (kie_integration.py)│  │
│  │                      │    │  was pure Python     │    │                        │  │
│  │  Shot-by-shot specs  │    │  mock, not real      │    │  AI actors, talking    │  │
│  │  with exact colors   │    │  Remotion.js.        │    │  heads, lip-sync,      │  │
│  │  and typography      │    │  Replaced by MPT     │    │  UGC-style generation  │  │
│  │                      │    │  Content Factory.    │    │                        │  │
│  └──────────────────────┘    └──────────┬───────────┘    └───────────┬────────────┘  │
│                                         │                            │               │
│                                         ▼                            ▼               │
│                              ┌────────────────────────────────────────────────────┐  │
│                              │            Production Router (Production/Content-Factory/pipeline.py)         │  │
│                              │                                                    │  │
│                              │  Kie.ai path ──► AI Actor / Talking Head / UGC    │  │
│                              │  MPT path ────► Stock footage / TTS / Subtitles   │  │
│                              │  Mix path ──────► Composite from multiple sources │  │
│                              │  Fallback path ──► Pillow+moviepy (existing)      │  │
│                              └──────────────────────┬─────────────────────────────┘  │
│                                                     │                                │
│                                                     ▼                                │
│                              ┌────────────────────────────────────────────────────┐  │
│                              │           Platform Adaptation Layer                │  │
│                              │                                                    │  │
│                              │  TikTok: UGC / Fast cuts / Vertical 9:16          │  │
│                              │  Instagram: Reels / Visual storytelling / 9:16    │  │
│                              │  YouTube Shorts: Educational presenter / 9:16     │  │
│                              │  Pinterest: Visual infographic / 2:3 (1000×1500)  │  │
│                              └──────────────────────┬─────────────────────────────┘  │
│                                                     │                                │
│                                                     ▼                                │
│                              ┌────────────────────────────────────────────────────┐  │
│                              │               Publisher (Production/Content-Factory/publishing_bridge.py)  │  │
│                              │                                                    │  │
│                              │  WoopSocial MCP ──► TikTok / Instagram / YouTube  │  │
│                              │  Buffer GraphQL ──► Bluesky / YouTube             │  │
│                              │  Direct API ──────► Pinterest / Custom            │  │
│                              └────────────────────────────────────────────────────┘  │
│                                                                                      │
│  ┌────────────────────────────────────────────────────────────────────────────────┐  │
│  │                        Provider Chain (provider.py)                            │  │
│  │                                                                                │  │
│  │  NVIDIA (primary) ──► OpenRouter (fallback 1) ──► Gemini (fallback 2)         │  │
│  │                                                                                │  │
│  │  Model Routing:                                                                │  │
│  │    • Strategy & Scripting     → Nemotron-3-Ultra-550B                          │  │
│  │    • Research & Hooks         → DeepSeek V4 Pro                                │  │
│  │    • Audience Intelligence    → Kimi 2.5                                       │  │
│  │    • Transcription/Captions   → Whisper Large V3                               │  │
│  └────────────────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 9 Production Formats

| # | Format | Visual Style | Asset Requirements | Best For | Platform Fit |
|---|--------|-------------|-------------------|----------|--------------|
| 1 | **Talking Head** | Real person on camera | Video capture, microphone, lighting | Authority, expertise, personal stories | YouTube Longform, Instagram |
| 2 | **AI Avatar** | AI-generated presenter | Kie.ai / AI video generation | Scalable talking-head, faceless channels | YouTube Shorts, TikTok |
| 3 | **UGC Style** | Hand-held, casual aesthetic | Stock footage or real capture | Relatable, authentic content | TikTok, Instagram |
| 4 | **Animation** | Animated illustrations | Motion graphics assets, vector art | Explainer, complex concepts | YouTube Shorts, Instagram |
| 5 | **Motion Graphics** | Charts, diagrams, data viz | Data visualization assets | Science, statistics, comparisons | All platforms |
| 6 | **B-Roll Documentary** | Footage + voiceover | Stock footage, archival clips | Storytelling, case studies | YouTube, Instagram |
| 7 | **Slideshow** | Sequential slides | Images, screenshots, graphics | Tutorials, step-by-step, lists | Pinterest, Instagram Carousel |
| 8 | **Text-on-Screen** | Text + background | None | Hooks, quick tips, quotes | TikTok, YouTube Shorts |
| 9 | **Hybrid** | Mixed: talking head + text + B-roll | Multiple asset types | Deep dives, comprehensive content | YouTube Longform |

---

## Quick-Reference: When Each Format Wins

| You have... | Best Format | Why |
|------------|-------------|-----|
| No video assets, need speed | Text-on-Screen | Zero external assets needed |
| A strong personality / face | Talking Head | Builds trust fastest |
| No face, want a face | AI Avatar | Scalable, no camera needed |
| Authenticity required | UGC Style | Relatability beats polish |
| Complex concept to explain | Animation | Visual clarity |
| Data to present | Motion Graphics | Numbers tell the story |
| A story to tell | B-Roll Documentary | Emotional arc |
| Step-by-step instructions | Slideshow | Clear progression |
| Everything combined | Hybrid | Maximum production value |

---

## File Map

| File | Layer | Purpose |
|------|-------|---------|
| `__init__.py` | — | Module exports |
| `ARCHITECTURE.md` | — | This file |
| `README.md` | — | Usage documentation |
| `styles.py` | Visual Style | VisualStyle enum (9 formats) + StyleTemplates |
| `director.py` | Creative Director | Original style decision engine (fallback) |
| `video_director.py` | **Video Director** | LLM-powered format selection + strategy |
| `asset_generator.py` | **Asset Generator** | Asset manifest generation per format |
| `provider.py` | **Provider Chain** | NVIDIA → OpenRouter → Gemini fallback |
| `script.py` | Script Writer | Format-aware shot scripts |
| `storyboard.py` | Storyboard | Shot spec → render specs |
| ~~`remotion_director.py`~~ | ~~**Remotion Director**~~ | ~~Cinematic scene plans~~ ❌ DELETED |
| `kie_integration.py` | **Kie.ai Bridge** | AI actor / talking head integration |
| `renderer.py` | Creative Renderer | MP4 production (all styles) |
| `pinterest_renderer.py` | **Pinterest** | Infographic-style image + video renderer |
| ~~`pipeline.py`~~ | ~~**Orchestrator**~~ | ~~Production router~~ ❌ MOVED to `Production/Content-Factory/pipeline.py` |
| ~~`bridge.py`~~ | ~~**Integration**~~ | ~~Connected to legacy content_package~~ ❌ DELETED — replaced by publishing_bridge.py |
| `test_production.py` | **Tests** | End-to-end production tests |

**Bold** = new in v2.0.0

---

## Data Flow

### Standard Path (Text-on-Screen, Motion Graphics, Slideshow)
```
Topic + Platform → VideoDirector (fallback to CreativeDirector)
                    → ScriptWriter
                    → StoryboardCreator
                    → CreativeRenderer (Pillow+moviepy)
                    → MP4
```

### AI Avatar Path
```
Topic + Platform → VideoDirector (selects AI_AVATAR)
                    → ScriptWriter (talking-head script)
                    → StoryboardCreator
                    → AssetGenerator (avatar assets)
                    → KieIntegration (generate talking head)
                    → CreativeRenderer (overlay text/graphics)
                    → MP4
```

### Full Production Path (Hybrid, B-Roll, Animation)
```
Topic + Platform → VideoDirector (selects format)
                    → ScriptWriter (cinematic script)
                    → StoryboardCreator
                    → AssetGenerator (full manifest)
                    → MPT Content Factory (stock footage + TTS + subtitles)
                    → OR KieIntegration (Kling/Veo3)
                    → Scene assembly + audio + effects
                    → MP4
```

---

## Decision Logic

### Format Selection Priority
```
┌─ User explicitly specifies format? ── Yes ──► Use specified format
├─ LLM available? ───────────────────── Yes ──► LLM-powered selection
│                                              (9 formats, confidence scores)
├─ Has AI avatar service? ───────────── Yes ──► Can select AI_AVATAR
├─ Has stock footage? ───────────────── Yes ──► Can select B_ROLL / UGC
└─ No external services ─────────────────────► Keyword-based classification
                                              (5 categories → text-based formats)
```

### Production Routing Priority
```
┌─ Format is AI_AVATAR / TALKING_HEAD? ──── Yes ──► Kie.ai path (if available)
│                                                      Fallback: CreativeRenderer
├─ Format needs external assets? ─────────── Yes ──► MPT Content Factory or Kie.ai
│                                                      Fallback: CreativeRenderer
└─ Text-only format ──────────────────────────────► CreativeRenderer (Pillow+moviepy)
```

---

## Integration Points

### Inbound (from Content Pipeline)
- `Production/Content-Factory/pipeline.py` → topic, platform, content text (canonical Content-Factory pipeline)
- `Creative/script.py`, `Creative/storyboard.py` → local creative pipeline modules

### Outbound (to Publishing)
- `Production/Content-Factory/publishing_bridge.py` → WoopSocial publishing integration
- WoopSocial MCP → social media publishing
- Playwright MCP → alternative publishing path (for unsupported platforms)

---

## Environment Variables

```env
# Provider Chain
NVIDIA_API_KEY=                    # Primary LLM provider
OPENROUTER_API_KEY=                # Fallback 1
GEMINI_API_KEY=                    # Fallback 2

# Model Selection (optional overrides)
LLM_MODEL_STRATEGY=                # Default: Nemotron-3-Ultra-550B / gpt-4o
LLM_MODEL_RESEARCH=                # Default: DeepSeek V4 Pro
LLM_MODEL_AUDIENCE=                # Default: Kimi 2.5

# Kie.ai (AI actors / talking heads)
KIE_API_KEY=                       # Kie.ai service key
KIE_BASE_URL=                      # Kie.ai API endpoint

# Feature Flags
USE_AI_PRODUCTION=                 # Enable AI Production Department (true/false)
```

---

## Provider Configuration

| Provider | Key Env Var | Base URL | Default Model |
|----------|------------|----------|---------------|
| NVIDIA | `NVIDIA_API_KEY` | `https://integrate.api.nvidia.com/v1` | `nvidia/nemotron-3-ultra-550b` |
| OpenRouter | `OPENROUTER_API_KEY` | `https://openrouter.ai/api/v1` | `openai/gpt-4o-2024-11-20` |
| Gemini | `GEMINI_API_KEY` | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini/gemini-2.0-flash-exp` |

---

## Kie.ai Decision Matrix

| Scenario | Use Kie.ai? | Alternative |
|----------|-------------|-------------|
| No real video footage available, need face | ✅ Yes | Fallback to Text-on-Screen |
| Have real footage of presenter | ❌ No | Use existing Talking Head path |
| Need UGC-style content at scale | ✅ Yes | Fallback to Stock footage |
| Short budget (< $1/video) | ❌ No | Text-on-Screen or Slideshow |
| High-quality production needed | ✅ Yes | Kie.ai or MPT Content Factory |
| API key not configured | ❌ No | Fallback to CreativeRenderer |

---

## Changelog

| Date | Version | Change |
|------|---------|--------|
| 2026-06-25 | 2.0.0 | AI Production Department architecture — added Video Director, Asset Generator, Kie.ai integration, Pinterest renderer, provider chain (Remotion Director was removed in v2.1 — replaced by MPT Content Factory) |
| 2026-07-01 | 2.1.0 | Removed Remotion Director (pure Python mock, not real Remotion.js). Replaced by MoneyPrinterTurbo Content Factory pipeline. All code and docs cleaned. |
| 2026-06-14 | 1.0.0 | Original Creative Department architecture |
