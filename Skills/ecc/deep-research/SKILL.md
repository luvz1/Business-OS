---
name: deep-research
origin: ECC
source: https://github.com/affaan-m/ecc/tree/main/skills/deep-research
description: Multi-source deep research using firecrawl and web search, synthesizing findings into cited reports
mapped_to: Research-Agent
priority: high
drift_prone: true
---

# Deep Research

> **ECC Skill Reference File** — Points to the canonical ECC deep-research skill.

## Purpose

Conduct multi-source deep research using web search tools, synthesize findings, and deliver cited reports. Covers competitive analysis, market sizing, due diligence, and in-depth investigation.

## When to Activate

- Competitive analysis
- Market sizing
- Due diligence
- Any "in depth" research request
- Keywords: "research", "deep dive", "investigate"

## MCP Requirements

- `firecrawl_search` and `firecrawl_scrape` (from Firecrawl MCP)
- Web Search capabilities

## Workflow (6 Steps)

1. Ask 1-2 clarifying questions about the user's goal (or skip if told "just research it")
2. Break the topic into 3-5 sub-questions
3. Execute multi-source search aiming for 15-30 unique sources
4. Deep-read 3-5 key sources in full
5. Synthesize findings into structured report with executive summary, thematic sections, inline citations, source list, and methodology
6. Deliver the full report

## Quality Rules

1. Every claim needs a source
2. Cross-reference claims across sources
3. Prefer sources under 12 months old
4. Acknowledge research gaps
5. No hallucination
6. Label fact vs. inference (estimates, projections, opinions)

## Drift Warning

This skill references `firecrawl_search`, `firecrawl_scrape`, and `firecrawl_crawl` tools. If these MCP tool names change, update the references accordingly. The ECC source marks this as "drift-prone."

## Canonical Source

Full content: https://github.com/affaan-m/ecc/blob/main/skills/deep-research/SKILL.md
