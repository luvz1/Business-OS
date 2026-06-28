# Media Agent — Memory

> **Purpose:** Persistent context and learned information that survives session restarts.
> **Owner:** Content Infrastructure

## Platform Capabilities

| Platform | Media Required | Asset Types | AI Models | Notes |
|----------|---------------|-------------|-----------|-------|
| tiktok | Yes | Video (9:16) | Kling, Veo3 | Video required. Cover not needed. |
| instagram | Yes | Image/Square, Video/Reel 9:16 | Flux, Seedream | Image for carousel/posts. |
| instagram_story | Yes | Image/Video 9:16 | Flux | Portrait 9:16. |
| pinterest | Yes | Image 2:3 | Flux | Vertical pin. Min 100px width. |
| reddit | No | None | — | Text-only. |
| quora | No | None | — | Text-only. |
| bluesky | No | None | — | Text-only. Max 300 chars. |
| medium | Yes | Image 16:9 | Flux | Header image for article. |
| youtube | Yes | Video 16:9 | Kling, Veo3 | Thumbnail + video. |
| x_twitter | No | None | — | Text-only. |

## AI Model Preferences

| Asset Type | Primary Model | Fallback Model | Notes |
|------------|--------------|----------------|-------|
| Static image | `flux2_image` (Flux 2 Pro) | `seedream_image` | Flux for photorealism, Seedream for artistic |
| Video | `kling_video` (Kling 3.0 std) | `veo3_generate_video` | Kling for speed, Veo3 for quality |
| Image edit | `seedream_image` | `flux2_image` | Seedream better for edit workflows |

## Fallback Chain

```
1. AI generation (primary model)
2. AI generation (fallback model)
3. Templated design (if templates available)
4. Generic fallback (platform-branded placeholder)
5. Skip platform with critical log
```

## Caching

- Cache key: SHA256 of `(platform, prompt, width, height, format)`
- Cache store: `Content/.media-cache/<hash>.json`
- Cache entries: `{ "hash": "...", "asset_path": "...", "media_id": "...", "created_at": "...", "platform": "..." }`
- TTL: No expiration — regenerated only if content changes
