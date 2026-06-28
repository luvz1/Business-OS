# Reddit Engagement Skill

> **Purpose:** Drive targeted Reddit engagement — value posts, comments, subreddit monitoring.
> **Owner:** Reddit-Agent
> **Status:** 🟢 Active

## Behavior

Executes Reddit community strategy with 90/10 value-to-promotion ratio across 5 target subreddits focused on mental wellness, anxiety, meditation, productivity, and self-improvement.

## Triggers

- Daily engagement cycle
- Trend/opportunity detection via Firecrawl

## Execution

1. Monitor target subreddits via Firecrawl (hot/rising)
2. Identify questions and discussion opportunities
3. Draft value-first comment or post
4. Manual review — publish via Playwright MCP
5. Track engagement for performance analysis

## Dependencies

- Playwright MCP — browser-based posting
- Firecrawl MCP — subreddit monitoring
- Businesses/Digital-Products-Business/Marketing/Reddit/strategy.md

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `action` | string | comment | post or comment |
| `subreddit` | string | — | Target subreddit |
| `value_ratio` | float | 0.9 | Value vs promotion split |
