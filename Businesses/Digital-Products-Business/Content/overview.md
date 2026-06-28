# Content

> **Purpose:** Content production pipeline, templates, and queue management.
> **Owner:** Content Agent
> **Status:** 🟡 Initialized

---

## Content Pipeline

```
Research → Outline → Draft → Review → Format → Queue → Publish → Analyze
```

## Directory Structure

| Directory | Purpose |
|-----------|---------|
| `Pipeline/` | Content pipeline configuration and workflow definitions |
| `Templates/` | Reusable content templates per platform |
| `Queue/` | Content queue — items ready for publishing |

## Current State

- Content pipeline is broken — engine.py (primary content generator) is disabled
- Queue exists at root `Queue/` with 661+ items but inconsistent naming
- No automated content generation pipeline operational
- All content would need to be generated via direct MCP tool calls

## Content Types

| Type | Volume | Platforms |
|------|--------|-----------|
| Short-form tips | 3/day | TikTok, Instagram, Bluesky |
| Value posts | 1/day | Reddit, Quora |
| Long-form articles | 2/week | Medium |
| Pins | 2/day | Pinterest |
