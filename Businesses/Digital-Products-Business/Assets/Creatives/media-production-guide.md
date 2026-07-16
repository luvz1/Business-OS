# Media Production Guide

> **Purpose:** Exact media asset specifications, creation workflow, and file management for all social platforms.
> **Owner:** Marketing Agent / Video Agent / Content Agent
> **Status:** 🟡 Initialized

---

## Why This Matters

The distribution engine (`Systems/Execution-Engine/phases/phase4_distribution.py`) requires **actual media files** on disk to post to TikTok, Instagram, and Facebook. Text-only posts fail because these platforms reject content without media attachments.

---

## Platform Requirements

### TikTok — Vertical Video (15-60s)

| Spec | Value |
|------|-------|
| **Dimensions** | 1080×1920 (9:16 portrait) |
| **Format** | MP4 (H.264 codec) |
| **Duration** | 15-60 seconds |
| **Max File Size** | 500 MB |
| **Aspect Ratio** | 9:16 |
| **FPS** | 30 (recommended) |
| **Required Content** | Hook in first 3 frames, captions burned in, CTA at end |

**Storage Path:** `Assets/Creatives/tiktok/<content-slug>.mp4`
**Fallback:** If no video available, use static graphic with Ken Burns zoom (1080×1920 PNG → video)

### Instagram — Carousel Images

| Spec | Value |
|------|-------|
| **Dimensions** | 1080×1080 (square) or 1080×1350 (portrait) |
| **Format** | JPG or PNG |
| **Count** | 5-10 slides per carousel |
| **Max File Size** | 8 MB per image |
| **Required Content** | Slide 1 = hook, Slides 2-N = content, Last slide = CTA |

**Storage Path:** `Assets/Creatives/instagram/carousels/<content-slug>/slide-01.jpg`
**File Naming:** `slide-01.jpg`, `slide-02.jpg`, ... `slide-10.jpg` (zero-padded)

### Instagram Story — Vertical Image/Video

| Spec | Value |
|------|-------|
| **Dimensions** | 1080×1920 (9:16 portrait) |
| **Format** | JPG/PNG for images, MP4 for video |
| **Duration (video)** | 15 seconds max |
| **Max File Size** | 4 MB (image), 50 MB (video) |

**Storage Path:** `Assets/Creatives/instagram/stories/<content-slug>.jpg`

### Facebook — Image with Text

| Spec | Value |
|------|-------|
| **Dimensions** | 1200×630 (link preview) or 1080×1080 (feed post) |
| **Format** | JPG or PNG |
| **Max File Size** | 8 MB |

**Storage Path:** `Assets/Creatives/facebook/<content-slug>.jpg`

### Pinterest — Vertical Pin Image

| Spec | Value |
|------|-------|
| **Dimensions** | 1000×1500 (2:3 ratio) |
| **Format** | JPG or PNG |
| **Max File Size** | 8 MB |

**Storage Path:** `Assets/Creatives/pinterest/<content-slug>.jpg`

### YouTube — Thumbnail

| Spec | Value |
|------|-------|
| **Dimensions** | 1280×720 (16:9) |
| **Format** | JPG |
| **Max File Size** | 2 MB |
| **Text** | 3-5 words max, bold sans-serif |

**Storage Path:** `Assets/Creatives/youtube/thumbnails/<content-slug>.jpg`

---

## Media Asset Directory Structure

```
Assets/Creatives/
├── tiktok/                    # Final rendered TikTok videos
│   ├── hook_and_intro-20260630_004853.json   # Creative brief (hook, body, CTA, hashtags)
│   ├── main_content-20260630_005036.json
│   └── end_card_cta-20260630_005206.json
├── instagram/
│   ├── carousels/             # Carousel image sets (slide-01.jpg ... slide-N.jpg)
│   ├── stories/               # Single-image stories (1080×1920)
│   └── posts/                 # Static feed posts
├── facebook/                  # Facebook feed images
├── pinterest/                 # Pinterest vertical pin images
├── youtube/
│   └── thumbnails/            # Video thumbnails (1280×720)
└── templates/                 # Reusable Canva/PSD templates
    ├── tiktok-video-template.canva
    ├── instagram-carousel-template.canva
    ├── instagram-story-template.canva
    └── pinterest-pin-template.canva
```

---

## Content Production Workflow

### Step 1: Create Creative Brief

Each post starts as a JSON creative brief in the platform's directory:
```json
{
  "hook": "One-liner that grabs attention",
  "body": "Main message / technique / insight",
  "cta": "Call to action (follow, share, download)",
  "hashtags": ["#tag1", "#tag2"],
  "content_type": "video | carousel | static | story",
  "platform": "tiktok | instagram | pinterest | facebook | youtube"
}
```

### Step 2: Produce Media Asset

Create the actual media file matching platform specs above.

- **For video:** Record/edit → export as MP4 → save to `Assets/Creatives/<platform>/`
- **For images:** Design in Canva → export at correct dimensions → save to `Assets/Creatives/<platform>/`

### Step 3: Register in Content Queue

Add the media file path to the day's content manifest in `Queue/day-NNN-YYYY-MM-DD/`. The distribution engine needs the `image_path` parameter to find the file.

---

## Platform Quick Reference — What Each Post Type Needs

| Platform | Post Type | Media Required | Accepted Format |
|----------|-----------|----------------|-----------------|
| TikTok | VIDEO | ✅ Must have video | MP4 (1080×1920) |
| Instagram | CAROUSEL | ✅ Must have images | JPG/PNG (1080×1080) |
| Instagram | STORY | ✅ Must have image/video | JPG/PNG/MP4 (1080×1920) |
| Instagram | REEL | ✅ Must have video | MP4 (1080×1920) |
| Facebook | IMAGE | ✅ Must have image | JPG/PNG (1200×630) |
| Facebook | TEXT_ONLY | ❌ Text only | N/A |
| Pinterest | Idea Pin | ✅ Must have image | JPG/PNG (1000×1500) |
| YouTube | Video | ✅ Must have video + thumbnail | MP4 + JPG |
| X | Text | ❌ Text only | N/A |
| LinkedIn | Text | ❌ Text only | N/A |
| Email | Text | ❌ Text only | N/A |

---

## Generating Media Without Design Tools

When no designer or Canva is available, use Pollinations MCP to generate on-brand images:

**Prompt Template:**
```
Create a calm, minimalist image for a mental wellness brand.
Colors: calm teal (#4A9E8E), warm amber (#E8A87C), off white (#F7F5F0).
Style: clean, modern, serene. No text.
Theme: [INSERT TOPIC — e.g., "deep breathing", "morning calm routine"]
Dimensions: [1080x1080 or 1080x1920 or 1000x1500]
```

---

## First Media Batch — Priority Queue

These 10 assets should be created first to unblock all platforms:

1. **TikTok:** 3 x 15-30s videos (anxiety tip, breathing technique, product teaser)
2. **Instagram:** 2 x carousel sets (5 slides each — "5 Signs of Anxiety" + "3 Breathing Techniques")
3. **Instagram:** 3 x story images (daily check-in prompts)
4. **Pinterest:** 2 x infographic pins ("Anxiety Cycle" + "Calm Routine")
