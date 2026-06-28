# Media Agent

Plan, generate, and upload platform-ready media assets for the Business-OS content pipeline.

## Architecture

```
PlatformPackages (from Content Agent)
        │
        ▼
  ┌─────────────┐
  │ media_plan  │── reads media_requirements + media_prompt
  │ planner     │── checks cache → dedup
  └──────┬──────┘
         │ media-plan.json
         ▼
  ┌─────────────┐
  │  generator  │── dispatch to AI models (Flux, Kling, Veo3)
  │             │── fallback chain: AI → template → generic → skip
  └──────┬──────┘
         │ media-assets.json
         ▼
  ┌─────────────┐
  │  uploader   │── WoopSocial media upload
  │             │── record media IDs
  └──────┬──────┘
         │ media-ids.json
```

## Usage

```bash
# Phase 1: Plan what media is needed
python Agents/Media-Agent/agent.py --action plan \
    --master-content Content/day-001-2026-06-12 \
    --output Content/day-001-2026-06-12/media-plan.json

# Phase 2: Generate assets
python Agents/Media-Agent/agent.py --action generate \
    --media-plan Content/day-001-2026-06-12/media-plan.json \
    --output-dir Content/day-001-2026-06-12/media

# Phase 3: Upload to WoopSocial
python Agents/Media-Agent/agent.py --action upload \
    --media-dir Content/day-001-2026-06-12/media \
    --output Content/day-001-2026-06-12/media-ids.json

# Single-shot: all three phases
python Agents/Media-Agent/agent.py --action all \
    --master-content Content/day-001-2026-06-12 \
    --output-dir Content/day-001-2026-06-12
```

## Platform Coverage

| Platform | Asset Type | Generation | Upload |
|----------|-----------|-----------|--------|
| TikTok | Video 9:16 | Kling / Veo3 | WoopSocial |
| Instagram | Image 1:1 / Reel | Flux / Seedream | WoopSocial |
| Pinterest | Image 2:3 | Flux | WoopSocial |
| YouTube | Video 16:9 + Thumbnail | Kling / Veo3 + Flux | WoopSocial |
| Medium | Image 16:9 | Flux | WoopSocial |
| Reddit | None | — | — |
| Quora | None | — | — |
| Bluesky | None | — | — |
| X/Twitter | None | — | — |

## Dependencies

- Python 3.11+ (stdlib only — no pip dependencies for v1)
- MCP servers: `kie-ai`, `woopsocial`
