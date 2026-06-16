---
name: automation-audit-ops
origin: ECC
source: https://github.com/affaan-m/ecc/tree/main/skills/automation-audit-ops
description: Evidence-first automation inventory and overlap audit workflow
mapped_to: Operations-Agent
priority: medium
---

# Automation Audit Ops

> **ECC Skill Reference File** — Points to the canonical ECC automation-audit-ops skill.

## Purpose

Evidence-first automation inventory and overlap audit. Finds duplicate, broken, or redundant automations and produces a keep/merge/cut/fix-next recommendation.

## When to Use

- "What automations are live?"
- "Something broke"
- "We have multiple ways to do the same thing"
- Porting systems and checking what exists

## Workflow (4 Steps)

1. **Inventory the real surface** — hooks, GitHub Actions, MCP configs, connectors, wrapper scripts
2. **Classify each item by live state** — configured/authenticated/verified/stale/missing
3. **Trace the proof path** — file path, workflow run, hook log, or failure signature
4. **End with recommendation** — keep / merge / cut / fix-next

## Guardrails

- Read-only entry — no modifications during audit
- Don't conflate config presence with functionality

## Canonical Source

Full content: https://github.com/affaan-m/ecc/blob/main/skills/automation-audit-ops/SKILL.md
