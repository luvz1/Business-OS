---
name: brand-voice
origin: ECC
source: https://github.com/affaan-m/ecc/tree/main/skills/brand-voice
description: Build a source-derived writing style profile from real posts, essays, launch notes, docs, or site copy
mapped_to: Content-Agent, Content-Auditor
priority: high
---

# Brand Voice

> **ECC Skill Reference File** — Points to the canonical ECC brand-voice skill.

## Purpose

Build a reusable writing style profile from real source materials so voice can be applied consistently across content, outreach, and social workflows. This is the canonical voice skill — all other content skills depend on it.

## When to Activate

- User wants content in a specific voice
- Writing for platforms like X or LinkedIn
- Adapting an author's tone
- Need a reusable style system
- Content-Auditor needs a voice baseline for compliance checking

## Source Priority (strongest first)

1. Recent X posts/threads
2. Articles/essays/launch materials
3. Real outbound emails/DMs
4. Product docs and site copy

## What to Extract

Rhythm, sentence length, compression vs. explanation, capitalization norms, parenthetical use, question frequency and purpose, how sharply claims are made, how often numbers appear, transitions, and what the author never does.

## Output

A reusable `VOICE PROFILE` block following the schema in `references/voice-profile-schema.md`, structured for operational reuse.

## Hard Bans

Fake curiosity hooks, "not X, just Y", "no fluff", forced lowercase, LinkedIn thought-leader cadence, bait questions, "Excited to share", generic founder-journey filler, corny parentheticals.

## Mapped Business-OS Usage

| Agent | Usage |
|-------|-------|
| **Content-Agent** | Build and apply voice profiles during content creation |
| **Content-Auditor** | Compare content against established voice profiles for compliance |

## Canonical Source

Full content: https://github.com/affaan-m/ecc/blob/main/skills/brand-voice/SKILL.md
