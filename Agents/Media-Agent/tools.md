# Media Agent — Tools

> **Purpose:** Available tools, APIs, and MCP servers the Media Agent uses.
> **Owner:** Content Infrastructure

## MCP Servers

| Server | Tool | Purpose |
|--------|------|---------|
| `kie-ai` | `flux2_image` | Generate static images (Flux 2 Pro) |
| `kie-ai` | `seedream_image` | Generate/edit images (Seedream) |
| `kie-ai` | `kling_video` | Generate video (Kling 3.0) |
| `kie-ai` | `veo3_generate_video` | Generate video (Google Veo3) |
| `kie-ai` | `wait_for_task` | Poll async generation tasks |
| `kie-ai` | `get_task_status` | Check task status |
| `woopsocial` | `media_uploads_create_session` | Start media upload session |
| `woopsocial` | `media_uploads_complete_session` | Finalize upload session |
| `woopsocial` | `media_uploads_get_session` | Poll upload session status |

## Python Libraries

| Library | Purpose |
|---------|---------|
| `json` (stdlib) | Data serialization |
| `hashlib` (stdlib) | Content hashing for cache keys |
| `pathlib` (stdlib) | Path management |
| `logging` (stdlib) | Structured logging |
| `argparse` (stdlib) | CLI parsing |

## External APIs (via MCP)

- **WoopSocial Media API** — Upload and manage media assets
- **KIE AI Gateway** — Unified access to Flux 2, Seedream, Kling, Veo3
