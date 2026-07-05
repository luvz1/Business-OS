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

### Quick — Render via VideoDirectorAgent

```python
from Creative.video_director import VideoDirectorAgent, ProductionStrategy

# Create strategy for your topic and platform
strategy = ProductionStrategy(
    topic="Nervous System Regulation",
    platform="tiktok",
    format="text_on_screen",
    duration_seconds=34,
)

agent = VideoDirectorAgent()
result = agent.produce(strategy)
print(f"Video: {result.output_path}")
```

### Using individual Creative modules

```python
from Creative.director import CreativeDirector
from Creative.script import ScriptWriter
from Creative.storyboard import StoryboardCreator
from Creative.renderer import CreativeRenderer

director = CreativeDirector()
decision = director.decide(topic="Nervous System Regulation", platform="tiktok")

script = ScriptWriter()
shots = script.write(decision=decision, body="The physiological sigh is the fastest known way...")

storyboard = StoryboardCreator()
specs = storyboard.create(shots)

renderer = CreativeRenderer()
output = renderer.render(specs)
print(f"Video: {output}")
```

### CLI — from terminal

Creatives can be rendered via the VideoDirectorAgent module:

```bash
python -m Creative.video_director --topic "Nervous System Regulation" --platform tiktok
```

### Pipeline integration

The full production pipeline (Research -> Content -> Creative -> Production -> Publishing)
lives in `Production/Content-Factory/pipeline.py`. The Creative department modules
are used by the pipeline as the visual-media generation layer:

```python
from Production.Content_Factory.pipeline import run_content_factory

# High-level: runs the complete pipeline including creative
result = run_content_factory(topic="...", platform="...")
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
