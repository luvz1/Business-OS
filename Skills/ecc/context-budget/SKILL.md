---
name: context-budget
origin: ECC
source: https://github.com/affaan-m/ecc/tree/main/skills/context-budget
description: Audit Claude Code context window consumption across agents, skills, MCP servers, and rules
mapped_to: All Agents (shared)
priority: medium
---

# Context Budget

> **ECC Skill Reference File** — Points to the canonical ECC context-budget skill.

## Purpose

Audit Claude Code context window consumption to diagnose performance issues, check headroom, and plan expansions.

## When to Use

- Performance degradation
- After adding many MCP servers or skills
- Checking headroom before expansion
- Planning a large-scale addition

## Workflow (4 Phases)

1. **Inventory** — Scan agents, skills, rules, MCP servers, and CLAUDE.md files with token-counting heuristics
2. **Classify** — Three buckets: Always needed, Sometimes needed, Rarely needed
3. **Detect Issues** — Bloated descriptions, heavy agents, redundancy, MCP over-subscription, CLAUDE.md bloat
4. **Report** — Total overhead, component breakdown, warnings, top 3 optimizations, potential savings

## Key Insight

MCP servers are the largest context cost lever — audit them first.

## Canonical Source

Full content: https://github.com/affaan-m/ecc/blob/main/skills/context-budget/SKILL.md
