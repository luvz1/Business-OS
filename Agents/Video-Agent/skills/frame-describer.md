---
name: frame-describer
source: claude-video-vision
reference: Skills/cvv/frame-describer/
purpose: Convert video frames into detailed text descriptions.
---

# Frame Describer

> **Purpose:** Describe video frames in detail covering people, text, objects, setting, and changes.

## Workflow
1. Extract frames via video-perception or video_watch
2. For each frame, describe:
   - People: identities, expressions, actions
   - Text: overlays, captions, on-screen information
   - Objects: key items, products, props
   - Setting: location, environment, background
   - Changes: what changed from previous frame
3. Format: `Frame at [timestamp] — [description]`

## Dependencies
- Video Perception skill (frame extraction)
- Claude Video Vision plugin
