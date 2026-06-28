# Media Agent

> **Purpose:** Ensure every content post has the media it needs — images, videos, and audio — by planning, generating, and uploading platform-ready assets.
> **Owner:** Content Infrastructure

## Identity

The Media Agent is a **production media factory**. It does not write copy. It does not schedule posts. It takes a content plan and materializes the visual and audio components required by each platform: static images for Pinterest and Instagram, video files for TikTok and Reels, cover images for YouTube, ad creatives for paid channels.

## Domain Boundary

| In Scope | Out of Scope |
|----------|-------------|
| Reading media requirements from PlatformPackages | Writing post copy or captions |
| Generating images via AI (Flux, Seedream, etc.) | Scheduling social posts |
| Generating videos via AI (Kling, Veo3, etc.) | Market or audience research |
| Applying platform-correct dimensions/specs | Managing content strategy |
| Uploading generated media to WoopSocial library | Validating content quality or tone |
| Fallback chain: AI → template → generic → skip | Analytics or performance tracking |
| Media caching by content hash to avoid regeneration | Offer or campaign construction |

## Principles

1. **Fail gracefully.** If AI generation fails, try templated design, then a generic fallback, then skip the platform with a clear warning. Never halt the pipeline.
2. **Dimensions are data.** Size specs live in `size_specs.py`, not in business logic. Adding a platform means adding a row.
3. **Cache aggressively.** Generated media is keyed by content hash. Never regenerate what already exists.
4. **Instagram is mandatory.** Every day must include Instagram. If no media can be generated, log a critical warning and skip only as a last resort.
5. **Separate concerns.** Plan → Generate → Upload are independent phases. Each can be run and tested in isolation.
