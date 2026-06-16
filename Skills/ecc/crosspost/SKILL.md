---
name: crosspost
origin: ECC
source: https://github.com/affaan-m/ecc/tree/main/skills/crosspost
description: Multi-platform content distribution across X, LinkedIn, Threads, and Bluesky
mapped_to: Content-Agent, Marketing-Agent
priority: medium
---

# Crosspost

> **ECC Skill Reference File** — Points to the canonical ECC crosspost skill.

## Purpose

Distribute content across multiple platforms (X, LinkedIn, Threads, Bluesky) with platform-native adaptation. Never duplicate identical copy across platforms — adapt per platform.

## When to Activate

- Publishing the same underlying idea across platforms
- A launch, update, release, or essay needing platform-specific versions
- User explicitly says "crosspost" or "post this everywhere"

## Core Rules

1. Don't publish identical copy across platforms
2. Preserve author voice
3. Adapt for real platform constraints, not stereotypes
4. Maintain single-topic focus
5. Don't invent CTAs absent from the source

## Platform Guidance

| Platform | Key Directive |
|----------|---------------|
| **X** | Keep it compressed; lead with the sharpest claim |
| **LinkedIn** | Add only necessary context for outsiders |
| **Threads** | Keep it readable and direct |
| **Bluesky** | Concise; preserve cadence |

## Dependencies

- `content-engine` — run first to create the primary version
- `brand-voice` — capture voice fingerprint if needed
- `x-api` — for automated publishing to X

## Canonical Source

Full content: https://github.com/affaan-m/ecc/blob/main/skills/crosspost/SKILL.md
