---
name: content-engine
origin: ECC
source: https://github.com/affaan-m/ecc/tree/main/skills/content-engine
description: Build platform-native content systems across X, LinkedIn, TikTok, YouTube, newsletters
mapped_to: Content-Agent
priority: high
---

# Content Engine

> **ECC Skill Reference File** — Points to the canonical ECC content-engine skill.

## Purpose

Create platform-native content without flattening the author's real voice into generic platform slop. This skill covers writing X posts/threads, LinkedIn posts, short-form video/YouTube scripts, repurposing existing material, and building launch sequences or ongoing content systems.

## When to Activate

- Writing X posts or threads
- Writing LinkedIn posts
- Writing short-form video or YouTube scripts
- Repurposing existing content
- Building launch sequences or ongoing content systems

## Key Rules

1. Start from source material, not generic formulas
2. Adapt for the platform, not the persona
3. One post carries one claim
4. Specificity beats adjectives
5. No engagement bait unless explicitly requested

## Platform Rules

| Platform | Key Directive |
|----------|---------------|
| **X** | Open with the strongest claim, artifact, or tension |
| **LinkedIn** | Expand enough for outsiders; no fake lesson posts |
| **Short Video** | Script around visuals and proof; first seconds show the result |
| **YouTube** | Show result/tension early; organize by argument |
| **Newsletter** | Open with the point or conflict; no warm-up paragraphs |

## Dependencies

- `brand-voice` — run first for voice profile when needed
- `crosspost` — for distribution across platforms

## Canonical Source

Full content: https://github.com/affaan-m/ecc/blob/main/skills/content-engine/SKILL.md
