---
name: continuous-agent-loop
origin: ECC
source: https://github.com/affaan-m/ecc/tree/main/skills/continuous-agent-loop
description: Patterns for autonomous agent loops with quality gates and evals
mapped_to: Automation-Agent
priority: medium
---

# Continuous Agent Loop

> **ECC Skill Reference File** — Points to the canonical ECC continuous-agent-loop skill.

## Purpose

Patterns for building autonomous agent loops — continuous execution cycles with quality gates, evaluation checkpoints, and recovery mechanisms.

## Loop Selection Flow

1. **Strict CI/PR control?** → `continuous-pr` pattern
2. **RFC decomposition needed?** → `rfc-dag` pattern
3. **Exploratory parallel generation?** → `infinite` pattern
4. **Default** → `sequential` pipeline

## Production Stack

Recommended layered approach:
- **RFC decomposition** for task breakdown
- **Quality gates** for output validation
- **Evaluation harness** for scoring
- **Session persistence** for continuity

## Failure Modes

- Loop churn without measurable progress
- Repeated retries sharing the same root cause
- Cost drift from unbounded escalation

## Canonical Source

Full content: https://github.com/affaan-m/ecc/blob/main/skills/continuous-agent-loop/SKILL.md
