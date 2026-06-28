# Pinterest Content Skill

> **Purpose:** Create and publish Pinterest Pins with SEO-optimized descriptions.
> **Owner:** Pinterest-Agent
> **Status:** 🟢 Active

## Behavior

Generates vertical Pins optimized for the mental wellness niche across 4 boards, targeting 3-5 pins/day.

## Triggers

- Daily batch creation (3-5 pins)
- Content repurposing from other platforms

## Execution

1. Select board and content topic
2. Generate Pin image via kie.ai (Seedream, vertical aspect ratio)
3. Write SEO-optimized Pin title and description
4. Attach destination link (Gumroad product or Medium article)
5. Publish via WoopSocial MCP (PINTEREST type)

## Dependencies

- WoopSocial MCP — publishing
- kie.ai MCP — image generation
- Businesses/Digital-Products-Business/Publishing/Schedule/daily-post-schedule.md

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `board` | string | — | Target board ID |
| `link_url` | string | — | Destination URL for Pin |
| `pin_count` | int | 3 | Pins per batch (3-5) |
