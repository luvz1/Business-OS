# Quora Answers Skill

> **Purpose:** Create in-depth, authority-building Quora answers with subtle product seeding.
> **Owner:** Quora-Agent
> **Status:** 🟢 Active

## Behavior

Generates comprehensive Quora answers following the 4-part structure (Hook → Credibility → Solution → CTA) targeting mental wellness questions.

## Triggers

- Weekly answer cycle (2-3 answers/week)
- Firecrawl question monitoring

## Execution

1. Search Quora via Firecrawl for relevant questions
2. Prioritize questions with high views, low answers
3. Draft 4-part answer with research-backed content
4. Manual review — publish via Playwright MCP
5. Monitor upvotes and comments

## Dependencies

- Playwright MCP — browser-based posting
- Firecrawl MCP — question research
- Businesses/Digital-Products-Business/Marketing/Quora/strategy.md

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `answer_length` | string | full | short (300-500) or full (800-1500) |
| `include_promotion` | bool | false | Whether to include product mention |
