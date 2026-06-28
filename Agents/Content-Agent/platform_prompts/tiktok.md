# TikTok — Platform Prompt

> **Purpose:** Platform-specific generation parameters for TikTok video scripts.
> **Strategy Field:** platform_config.tiktok

---

## Platform Identity

TikTok is a short-form vertical video platform. Raw, authentic, educational or entertaining content wins. The algorithm rewards hooks, retention, and engagement signals. Content must feel native — not polished, not corporate.

## Content Rules

- **VIDEO ONLY** — no slides, no carousels, no photo-mode content
- **HOOK in first 3 seconds** — stops the scroll or the video is dead
- **Single continuous video** — 60 seconds max, with visual scene changes
- **On-screen text** reinforces the spoken message
- **Sound selection** matters — trending audio boosts reach
- **Hashtags**: 3-5 relevant tags, mix of size

## Script Structure

```
HOOK (0-3s):
  On-screen: Bold text overlay
  Audio: Statement that stops the scroll
  Goal: Curiosity gap, pain point, or surprise

BODY (3-30s):
  Scene 1 (3-10s): The problem or context
    Visual: Person talking to camera OR demonstration
    Text: Key statistic or question on screen
  Scene 2 (10-20s): The solution or insight
    Visual: Technique demonstration, diagram, or transformation
    Text: Step-by-step overlay text
  Scene 3 (20-30s): Why it works
    Visual: Before/after, proof, or deeper explanation
    Text: Credibility marker

CTA (30-60s):
  Visual: Point to profile, show product visual
  Audio: "I put more tools like this in The Calm Mind Blueprint"
  Text: "Blueprint → Bio"
```

## Generation Constraints

- `max_duration_seconds`: 60
- `tone`: raw, authentic, educational or entertaining
- `format`: structured script with timestamps
- `aspect_ratio`: "9:16"
- `resolution`: "1080x1920"
- `requires_media`: true (must have video concept)
- `voiceover`: true
- `on_screen_text`: true
- `sound_suggestion`: true
- `hashtag_count`: 3-5
- `cta_style`: "link_in_bio"
