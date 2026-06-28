# Instagram Content Skill

> **Purpose:** Create and publish Instagram content — Reels, carousels, static posts, stories.
> **Owner:** Instagram-Agent
> **Status:** 🟢 Active

## Behavior

Generates Instagram-native content for @blueprintstudios (mental wellness niche) following the 35% reels / 25% carousels / 20% static / 20% stories content mix.

## Triggers

- Daily posting cycle (1 post + 3 stories/day)
- Trend/hashtag research via Firecrawl

## Execution

1. Research trending formats/hashtags (Firecrawl)
2. Select content type per strategy mix
3. Generate copy and media
4. Publish via WoopSocial MCP (REEL, POST, or STORY type)

## Dependencies

- WoopSocial MCP — publishing
- kie.ai MCP — image generation (Seedream/Flux2), video (Kling)
- Firecrawl MCP — hashtag research

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `post_type` | string | REEL | REEL, CAROUSEL, STATIC, STORY |
| `caption_length` | string | medium | short (50-100), medium (100-200), long (200+) |
