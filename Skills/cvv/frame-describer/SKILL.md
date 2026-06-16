---
name: frame-describer
origin: claude-video-vision
source_url: https://github.com/jordanrendric/claude-video-vision
mapped_to: Video-Agent
priority: high
drift_prone: true
---

# frame-describer

> **Purpose:** Convert video frames into detailed text descriptions covering people, text, objects, setting, and changes between frames.
> **Origin:** [Claude Video Vision](https://github.com/jordanrendric/claude-video-vision) — plugin agent

## When to Activate

- Describing visual content of extracted video frames
- Documenting what appears in each scene
- Identifying text overlays and on-screen information
- Tracking visual changes across frame sequences
- Creating accessible descriptions of video content

## Key Rules / Workflow

1. Extract frames via `video_watch` or `video_analyze`
2. For each frame, produce description covering:
   - **People:** Who is visible, their expressions, actions
   - **Text:** Any text overlays, captions, or on-screen information
   - **Objects:** Key objects, products, or items visible
   - **Setting:** Location, environment, background
   - **Changes:** What changed from the previous frame

## Template

```
Frame at [timestamp] — [description covering People / Text / Objects / Setting / Changes from previous frame]
```

## Dependencies

- **Plugin:** Claude Video Vision (depends on video-perception)
- **MCP Server:** claude-video-vision
- **Model:** Sonnet (recommended in source agent definition)
- **Backends:** Gemini, Whisper (OpenAI), or OpenAI API

## Canonical Source

`https://github.com/jordanrendric/claude-video-vision/blob/main/agents/frame-describer.md`
