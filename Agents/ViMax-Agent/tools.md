# ViMax-Agent — Tools

> **Purpose:** Available tools, APIs, and MCP servers used by ViMax.
> **Owner:** Production Department

## Local Tools (ViMax Framework)

| Tool | File | Purpose |
|------|------|---------|
| `ImageGeneratorOpenRouterAPI` | `tools/image_generator_openrouter_api.py` | Image generation via OpenRouter `/api/v1/images` |
| `VideoGeneratorOpenRouterAPI` | `tools/video_generator_openrouter_api.py` | Video generation via OpenRouter `/api/v1/videos` |
| `RenderBackend` | `tools/render_backend.py` | Config-driven factory for generator instantiation |
| `Script2VideoPipeline` | `pipelines/script2video_pipeline.py` | Full script-to-video pipeline |
| `VimaxBridge` | `vimax_bridge.py` | Content Factory → ViMax integration wrapper |

## ViMax Internal Agents

| Agent | Source | Purpose |
|-------|--------|---------|
| CharacterExtractor | `agents/character_extractor.py` | Parse script characters |
| CharacterPortraitsGenerator | `agents/character_portraits_generator.py` | Generate character reference images |
| StoryboardArtist | `agents/storyboard_artist.py` | Design shot-by-shot storyboard |
| CameraImageGenerator | `agents/camera_image_generator.py` | Generate key frames with camera direction |
| ReferenceImageSelector | `agents/reference_image_selector.py` | Select optimal reference images |

## External APIs

| API | Endpoint | Usage | Auth |
|-----|----------|-------|------|
| OpenRouter Chat | `POST /api/v1/chat/completions` | Script planning, storyboarding | `OPENROUTER_API_KEY` |
| OpenRouter Images | `POST /api/v1/images` | Character portraits, key frames | `OPENROUTER_API_KEY` |
| OpenRouter Video | `POST /api/v1/videos` | Video clip generation | `OPENROUTER_API_KEY` |

## Configuration Files

| File | Purpose |
|------|---------|
| `configs/agent.local.yaml` | ViMax agent runtime config (LLM, images, video) |
| `configs/script2video.local.yaml` | Script2Video pipeline config (model class paths, rate limits) |
| `configs/script2video.yaml` | Template (committed, use `.local.yaml` for local overrides) |

## Environment Variables

| Variable | Required | Purpose |
|----------|----------|---------|
| `OPENROUTER_API_KEY` | Yes | All OpenRouter API calls |
| `VIMAX_LLM_MODEL` | No | Override LLM model for planning |
| `VIMAX_IMAGE_MODEL` | No | Override image generation model |
| `VIMAX_VIDEO_MODEL` | No | Override video generation model |
| `VIMAX_VIDEO_REQUEST_TIMEOUT_SECONDS` | No | Video create request timeout (default: 60) |
| `VIMAX_VIDEO_QUERY_TIMEOUT_SECONDS` | No | Video poll timeout (default: 600) |
| `VIMAX_OPENROUTER_IMAGE_MODEL` | No | Override image model (per-generator) |
| `VIMAX_OPENROUTER_IMAGE_RESOLUTION` | No | Image resolution: 1K, 2K, 4K (default: 1K) |
| `VIMAX_OPENROUTER_IMAGE_FORMAT` | No | Image output format: png, jpeg, webp (default: png) |
