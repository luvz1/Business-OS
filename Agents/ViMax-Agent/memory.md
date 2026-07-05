# ViMax-Agent — Memory

> **Purpose:** Persistent context and learned information for ViMax video generation.
> **Owner:** Production Department

## Current State

- ViMax repository cloned to `Businesses/Digital-Products-Business/Production/ViMax/`
- Dependencies installed via `uv sync` (78 packages, Python 3.12)
- Python pinned to 3.12 via `.python-version` (tiktoken/jiter lack 3.14 wheels)
- All providers use OpenRouter with a single `OPENROUTER_API_KEY`
- Config templates: `configs/agent.local.yaml`, `configs/script2video.local.yaml`

## Architecture Decisions

| Decision | Rationale | Date |
|----------|-----------|------|
| OpenRouter as sole provider | We already have an `OPENROUTER_API_KEY`, no additional accounts needed | 2026-07-01 |
| Python 3.12 pin | Required packages (tiktoken 0.9.0, jiter 0.10.0) lack 3.14 wheels | 2026-07-01 |
| Image generator as new module | ViMax's built-in generators require Google/Yunwu keys we don't have | 2026-07-01 |
| Config YAML with empty api_key | Generators fall back to `OPENROUTER_API_KEY` env var; `VimaxBridge` maps env vars | 2026-07-01 |
| Short-form config separate | Different aspect ratios, shot counts, and pacing from narrative video | 2026-07-01 |

## Known Constraints

- Script2Video pipeline is designed for character-driven narrative — short-form social media content needs adaptation
- Frame generation uses OpenRouter images endpoint — quality depends on model selection
- Video generation via OpenRouter may have variable latency (poll-based, can take minutes per clip)
- ViMax's agent runtime (`main_agent.py`) exists but we use `Script2VideoPipeline` directly for integration
- Character portraits require at least one generated image per character (front, side, back) — adds to API cost

## Learned Optimizations

- Working directory caching avoids regenerating character portraits and frames on re-run
- Rate limiter prevents 429 errors (6 req/min for images, 2 req/min for video)
- Narration-to-script conversion uses a simple PRESENTER character pattern for social media content
