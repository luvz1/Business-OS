# Bluesky Posts Skill

> **Purpose:** Create and publish Bluesky micro-content and threads for brand building.
> **Owner:** Bluesky-Agent
> **Status:** 🟢 Active

## Behavior

Generates short-form posts for Bluesky (3-5/day) focused on mental wellness, plus occasional thread content for deeper engagement.

## Triggers

- Daily posting cycle (3-5 posts)
- Content repurposing from longer formats

## Execution

1. Draft short-form content (300 character limit per post)
2. Prepare threads for deeper topics
3. Manual review — publish via Playwright MCP
4. Engage with replies and mentions

## Dependencies

- Playwright MCP — browser-based publishing
- App password authentication (manual setup)
- Businesses/Digital-Products-Business/Marketing/Bluesky/strategy.md

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `post_type` | string | single | single or thread |
| `thread_length` | int | 3 | Number of posts in thread |
