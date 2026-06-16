# Video-Agent

> **Purpose:** Direct and produce video content across all business units — UGC, tutorials, ads, educational content.
> **Owner:** Architecture
> **Domain:** Video production, UGC content, editing direction, screen recording
> **Framework:** None (markdown-based + Claude Video Vision)

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Video brief | Text | Topic, format, target platform |
| Source video | File | .mp4, .mov, .avi, .mkv, .webm or YouTube URL |
| Script or outline | Text | What to communicate visually |
| Question | Text | Specific analysis to perform on video |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Video scripts | Markdown | Timed scripts with visual direction |
| Frame analysis | Markdown | Frame-by-frame visual analysis |
| UGC templates | Markdown | Reusable UGC content formulas |
| Edit decisions | Markdown | Scene selection and edit guidance |
| Transcripts | Text | Time-stamped video transcripts |

## Quick Start

```bash
# No executable agent.py - uses Claude Video Vision plugin
# Invoke via: /watch-video <path> [question]
```

## Dependencies

- **Plugin:** Claude Video Vision (by Jordan Vasconcelos)
- **MCP Servers:** Playwright, Chrome DevTools
- **CVV Skills:** video-perception, frame-describer
- **ECC Skills:** content-engine (scripts), brand-voice (tone)

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Content-Agent** | Receives video scripts and content briefs |
| **Marketing-Agent** | Delivers finished videos for distribution |
| **Education-Agent** | Creates tutorial and course video content |
| **Content-Auditor** | Submits video scripts for voice compliance |
