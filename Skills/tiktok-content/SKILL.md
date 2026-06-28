# TikTok Content Skill

> **Purpose:** Generate and schedule TikTok content — Reels, posts, and optimized captions.
> **Owner:** TikTok-Agent
> **Status:** 🟢 Active

## Behavior

This skill generates TikTok-native content optimized for the mental wellness niche (@blueprintstudios).

## Triggers

- Daily posting cycle (4 posts/day: 7AM, 12PM, 6PM, 9PM UTC)
- Trend research via Firecrawl
- Content repurposing from long-form

## Execution

1. Research trending audio/formats (Firecrawl)
2. Select content pillar (tips 40%, product 20%, trends 20%, testimonials/educational 20%)
3. Write script/caption
4. Generate media via kie.ai (Kling video generation)
5. Validate against Content/Templates/short-form-tips.md
6. Publish via WoopSocial MCP (REEL or POST type)

## Dependencies

- WoopSocial MCP — publishing
- kie.ai MCP — media generation (Kling)
- Firecrawl MCP — trend research

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `platform` | string | TikTok | Target platform |
| `content_type` | string | REEL | REEL or POST |
| `audience` | string | mental_wellness | Audience segment |
