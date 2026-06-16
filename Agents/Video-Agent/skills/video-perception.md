---
name: video-perception
source: claude-video-vision
reference: Skills/cvv/video-perception/
purpose: Full video analysis including frame extraction, scene detection, and audio processing.
---

# Video Perception

> **Purpose:** Analyze video content to extract frames, detect scenes, and process audio.

## Workflow
1. Load video via `video_watch` tool
2. Run `video_info` for metadata
3. Execute `video_analyze` for scene detection
4. Extract key frames at scene changes
5. Process audio for transcription
6. Analyze visual composition and quality
7. Generate analysis report with recommendations

## Dependencies
- Claude Video Vision plugin MCP
- ffmpeg (system)
- yt-dlp (optional)
