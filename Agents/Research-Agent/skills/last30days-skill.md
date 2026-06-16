---
name: last30days-skill
origin: External — Community
source: https://github.com/mvanhorn/last30days-skill
reference: npx skills add mvanhorn/last30days-skill -g
purpose: Cross-platform topic discovery, trend detection, competitor monitoring, and market intelligence gathering across 14+ social and content platforms — Reddit, X/Twitter, YouTube, Hacker News, Polymarket, GitHub, TikTok, Instagram, Threads, Bluesky, Pinterest, Digg, Perplexity, and web search
agent: Research-Agent
priority: high
---

# last30days-skill

> **Agent-Local Skill Definition** — last30days-skill mapped for Research-Agent operations.

## Purpose

As the Research-Agent, use last30days-skill to discover emerging topics, detect trends before they peak, monitor competitor activity across social platforms, and gather market intelligence. The skill's multi-source parallel search with entity resolution enables deep, signal-ranked research that traditional search alone cannot provide.

## Workflow

1. **Identify target topic** — person, company, product, technology, trend, or comparison from Research-Agent's research brief
2. **Identity resolution** — let last30days-skill resolve X handles, subreddits, YouTube channels, GitHub repos, Bluesky accounts
3. **Run parallel search** — execute with `npx skills invoke last30days-skill "<topic>"` across all sources
4. **Extract depth** — review full YouTube transcripts, Reddit comments with upvote counts, GitHub commit velocity, Polymarket odds
5. **Cross-source synthesis** — merge overlapping stories across platforms into unified clusters
6. **Document findings** — log key signals, trending topics, and competitor intelligence into Research-Agent memory.md
7. **Hand off** — pass synthesized briefs to Content-Agent, Marketing-Agent, and Product-Agent as relevant

## Dependencies

- Brave Search API key (`BRAVE_API_KEY`)
- yt-dlp for YouTube transcripts (`brew install yt-dlp`)
- Optional: ScrapeCreators API key for TikTok/Instagram/Threads depth

## Related Skills

- ECC: deep-research (complementary deep-dive research for topics surfaced by last30days-skill)
- ECC: data-scraper-agent (persistent data scraping when scheduled monitoring needed)
