---
name: last30days-skill
origin: External — Community
source: https://github.com/mvanhorn/last30days-skill
reference: npx skills add mvanhorn/last30days-skill -g
purpose: Trend analysis against social engagement signals, cross-platform sentiment aggregation, topic velocity tracking, and quantitative trend monitoring via SQLite persistence
agent: Analytics-Agent
priority: high
---

# last30days-skill

> **Agent-Local Skill Definition** — last30days-skill mapped for Analytics-Agent operations.

## Purpose

As the Analytics-Agent, use last30days-skill to measure topic velocity across platforms, aggregate sentiment signals from social engagement data, track trend decay and growth curves over time via the `--store` SQLite persistence, and produce quantitative cross-platform trend reports.

## Workflow

1. **Define measurement parameters** — topic, platforms to include, time window (default: last 30 days)
2. **Establish baseline** — run first pass with `--store` to populate SQLite trend database
3. **Daily/weekly monitoring** — scheduled runs append engagement data to persistent store
4. **Cross-platform comparison** — compare signal strength (upvotes, likes, comments, shares, Polymarket odds) across platforms
5. **Trend velocity analysis** — measure growth rate, decay curve, and cross-platform spread velocity
6. **Sentiment extraction** — aggregate positive/negative/neutral signal ratios from Reddit comments and X posts
7. **Report production** — generate trend analytics briefs with engagement metric comparisons for Dashboard and other agents

## Dependencies

- Brave Search API key (`BRAVE_API_KEY`)
- SQLite (built-in with Python) for `--store` persistence
- Optional: OpenRouter API key for Perplexity Sonar depth

## Related Skills

- ECC: benchmark (compare trend metrics against historical baselines)
- ECC: continuous-agent-loop (scheduled trend monitoring runs)
