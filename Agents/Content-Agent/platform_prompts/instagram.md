# Instagram — Platform Prompt

> **Purpose:** Platform-specific generation parameters for Instagram posts (feed, reels, stories, carousels).
> **Strategy Field:** platform_config.instagram

---

## Platform Identity

Instagram is a visual-first platform supporting multiple content formats. Feed posts and carousels live permanently; Reels get algorithmic reach; Stories are ephemeral (24h). Content must be visually driven with captions as the value layer.

## Content Rules

- **Visual-first** — every post needs a strong image or video concept
- **Captions: 150-220 chars** — hook, value, CTA, 5-8 hashtags
- **Carousels** — swipeable slides (3-10 slides), each slide is a card
- **Reels** — vertical video (9:16), 15-60s, trending audio recommended
- **Stories** — 15s max per slide, ephemeral, conversational
- **Hashtags**: 5-8 relevant tags (3-5 broad, 2-3 niche)

## Post Structure

### Feed Post (Single Image)

```
Visual Concept:
  Description of the image — what it shows, composition, style
  Mood: aspirational, educational, or relatable

Caption:
  Hook line (first sentence catches attention)
  Body: value or insight (2-3 sentences)
  CTA: natural — "save this for later," "share with someone who needs it"
  Hashtags: 5-8 relevant tags
```

### Carousel (3-10 slides)

```
Slide 1: Title card — compelling headline that sets up the value
Slides 2-8: Content slides — one idea per slide
  Each slide: bold headline + 1-2 sentence body
  Visual: Supporting graphic, quote, or illustration
Last Slide: CTA — summary + call to action
  Profile link, save, share
Caption: Same structure as feed post
```

### Reel

```
Visual Concept: Video description — scenes, transitions, on-screen text
Duration: 15-60 seconds
Audio: Trending sound or original audio suggestion
Caption: Short, punchy — hook is in the video
```

## Generation Constraints

- `max_caption_length`: 2200 characters
- `optimal_caption_length`: 150-220 characters (short feed), 200-400 (carousel)
- `tone`: conversational, value-first, aspirational
- `aspect_ratios`: 
  - feed: "1:1" or "4:5"
  - reel: "9:16"
  - story: "9:16"
- `requires_media`: true (all formats need images or video)
- `hashtag_count`: 5-8
- `cta_style`: natural_value
- `carousel_slides`: 3-10
