---
name: video-perception
origin: claude-video-vision
source_url: https://github.com/jordanrendric/claude-video-vision
mapped_to: Video-Agent
priority: high
drift_prone: true
---

# video-perception

> **Purpose:** Analyze video content — extract frames, detect scenes, identify motion, and process audio.
> **Origin:** [Claude Video Vision](https://github.com/jordanrendric/claude-video-vision) — plugin for Claude Code

## When to Activate

- Analyzing existing video content for quality and optimization
- Extracting key frames for visual analysis
- Detecting scene changes and motion patterns
- Processing video audio for transcription
- Assessing video structure and pacing

## Key Rules / Workflow

1. Load video via `video_watch` to extract frames and process audio
2. Run `video_analyze` to detect scenes and motion using ffmpeg filters
3. Use `video_detail` to drill into specific video moments
4. Query with `video_info` for metadata without processing
5. Configure analysis settings via `video_configure`
6. Apply frame descriptions when `frame_mode=descriptions`

## Dependencies

- **Plugin:** Claude Video Vision (requires MCP registration)
- **MCP Server:** claude-video-vision (config in MCP/.mcp.json)
- **System:** ffmpeg, yt-dlp (optional, for YouTube analysis)
- **Backends:** Gemini, Whisper (OpenAI), or OpenAI API

## Canonical Source

`https://github.com/jordanrendric/claude-video-vision/blob/main/skills/video-perception/SKILL.md`
