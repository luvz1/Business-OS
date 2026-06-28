# Medium Articles Skill

> **Purpose:** Write and publish SEO-optimized Medium articles for authority building and traffic.
> **Owner:** Medium-Agent
> **Status:** 🟢 Active

## Behavior

Produces long-form articles (1500-3000 words) across 3 content pillars — mental wellness education, productivity science, and self-improvement frameworks.

## Triggers

- Weekly publishing cycle (2 articles/week)
- Cross-publishing from content pipeline

## Execution

1. Select topic from content calendar
2. Research via Firecrawl and NotebookLM
3. Draft article with SEO structure (title, subtitle, headings, meta)
4. Manual review — publish via Playwright MCP
5. Cross-promote to TikTok/Instagram/Bluesky

## Dependencies

- Playwright MCP — browser-based publishing
- Firecrawl MCP — topic research
- NotebookLM MCP — deep research
- Businesses/Digital-Products-Business/Marketing/Medium/strategy.md

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `article_length` | string | standard | short (1500) or standard (2000-3000) |
| `include_social_promotion` | bool | true | Add cross-promotion links |
