# Creative Department — Production-Grade Platform-Native Media

> **Purpose:** The Creative Department is the visual intelligence layer that sits between content generation and publishing. It decides HOW a video looks based on WHAT the content is about and WHERE it's going.
>
> **Owner:** Creative-Agent
>
> **Live:** ✅ Production — all 3 core platforms rendering

---

## Architecture

```
Research                          → Topic + audience
    │
    ▼
Creative Director                ← Chooses visual style per topic+platform
    │                                (text_on_screen, motion_graphics,
    │                                 slideshow, split_screen, animated_typography)
    ▼
Script Writer                    ← Writes shot-by-shot script with
    │                                visual direction and timestamps
    ▼
Storyboard Creator               ← Translates script to rendering specs
    │                                with exact colors, fonts, and layouts
    ▼
Creative Renderer                ← Produces platform-native MP4 using
    │                                Pillow + moviepy + brand colors
    ▼
Platform Adaptation              ← Platform-specific formatting
    │                                (safe zones, durations, aspect ratios)
    ▼
Publisher                        ← WoopSocial / Buffer / direct API
```

### Style Decision Matrix

The Creative Director selects visual style automatically based on:

| Topic Category | TikTok | Instagram Reel | YouTube Short |
|---|---|---|---|
| Science / Education | Motion Graphics | Motion Graphics | Text-on-Screen |
| Technique Demo | Text-on-Screen | Slideshow | Text-on-Screen |
| Personal Story | Text-on-Screen | UGC-Style | Text-on-Screen |
| Hook / Viral | Animated Typography | Split Screen | Animated Typography |
| Authority / Credibility | Talking Head | Talking Head | — |
| Step-by-Step Tutorial | Slideshow | Slideshow | Motion Graphics |

---

## Files

| File | Layer | Purpose |
|---|---|---|
| `__init__.py` | — | Module exports |
| `director.py` | Creative Director | Style selection engine with classification matrix |
| `styles.py` | — | VisualStyle enum + StyleTemplates configs |
| `script.py` | Script Writer | Shot-by-shot script generation with visual direction |
| `storyboard.py` | Storyboard Creator | Shot → RenderSpec translation with exact colors |
| `renderer.py` | Creative Renderer | MP4 production with 5 visual styles + brand colors |
| `retention_director.py` | Retention Director | Hook scoring and retention optimization |
| `hook_director.py` | Hook Director | Hook generation and selection per platform |
| `video_director.py` | Video Director | Video production pipeline for platform-native output |
| `visual_director.py` | Visual Director | Platform-specific visual adaptation engine |
| `README.md` | — | This file |

---

## Usage

### Quick — Render one platform

```python
from Creative.pipeline import creative_render

output = creative_render(
    topic="Nervous System Regulation",
    platform="tiktok",
    hooks=["Your body has an off-switch for anxiety. Here it is."],
    body="The physiological sigh is the fastest known way to reset...",
    cta="Follow @thecalmmindz for more science-backed anxiety relief.",
)
print(f"Video: {output}")
```

### Batch — Render all 3 platforms

```python
from Creative.pipeline import batch_creative_render

results = batch_creative_render(
    topic="Nervous System Regulation",
    platforms=["tiktok", "instagram_reel", "youtube_short"],
    hooks=["Your body has an off-switch for anxiety."],
    body="The physiological sigh is the fastest known way to reset...",
    cta="Follow @thecalmmindz for more science-backed anxiety relief.",
)

for platform, path in results.items():
    print(f"{platform}: {path}")
```

### CLI — from terminal

```bash
# Single platform
python -m Creative.pipeline \
    --topic "Nervous System Regulation" \
    --platform tiktok \
    --hook "Your body has an off-switch for anxiety." \
    --body "The physiological sigh is the fastest known way..." \
    --cta "Follow for more."

# All platforms
python -m Creative.pipeline \
    --topic "Nervous System Regulation" \
    --platform all \
    --body "The physiological sigh is the fastest known way..."
```

### Pipeline integration

```python
from Creative.bridge import patch_media_executor

# Call once at startup to route all media generation through Creative Dept
patch_media_executor()
```

---

## Visual Styles

| Style | Background | Text Placement | Best For |
|---|---|---|---|
| `text_on_screen` | Vertical gradient | Center, readable | Technique demos, educational hooks |
| `motion_graphics` | Animated bars + accent | Center with key number emphasis | Science explainers, data |
| `slideshow` | Centered card with border | Centered card body | Step-by-step tutorials, listicles |
| `split_screen` | Left gradient + right solid | Left third | Comparisons, demos |
| `animated_typography` | Solid dark background | Massive center, no distractions | Viral hooks, quotable content |
| `talking_head` | Requires real video capture | — | Authority content |
| `ugc_style` | Requires real video capture | — | Relatable content |
| `ai_actor` | Requires Higgsfield MCP | — | Scalable talking-head |

---

## Production-Ready Checklist

- ✅ **TikTok** — vertical 9:16, 33.8s, 5 visual styles, brand colors, section labels
- ✅ **Instagram Reel** — vertical 9:16, 24.9s, split-screen style, safe-zone aware
- ✅ **YouTube Short** — vertical 9:16, 24.9s, animated typography style, SEO-ready
- 🔲 **YouTube Longform** — horizontal 16:9, talking head style (requires video capture)
- 🔲 **Instagram Carousel** — 4:5 images (separate from video)

---

## File Locations

All rendered videos go to:
```
Businesses/Digital-Products-Business/Marketing/Production/output/
    tiktok/      ← TikTok MP4s
    instagram/   ← Instagram Reel MP4s
    youtube/     ← YouTube Short/Longform MP4s
```

Each rendered MP4 has a matching `.json` metadata file with the creative decision.
