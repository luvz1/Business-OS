---
name: last30days-skill
origin: External — Community
source: https://github.com/mvanhorn/last30days-skill
reference: npx skills add mvanhorn/last30days-skill -g
description: Cross-platform time-bounded research and trend detection — searches 14+ sources (Reddit, X/Twitter, YouTube, Hacker News, Polymarket, GitHub, TikTok, Instagram, Threads, Bluesky, Pinterest, Digg, Perplexity, web) with entity resolution, cross-source cluster merging, and synthesized briefs ranked by social engagement signals
version: v3.3.0 (MIT, 42.5k stars)
mapped_to: Research-Agent, Analytics-Agent, Marketing-Agent, Content-Agent
priority: high
auth_dependencies: Brave Search API key (free 2k queries/mo); optional: ScrapeCreators, OpenRouter
---

# last30days-skill

> **External Skill Reference File** — Points to the canonical last30days-skill from github.com/mvanhorn/last30days-skill.

## Purpose

Cross-platform time-bounded research engine. Researches any topic across 14+ social and content platforms simultaneously, then generates a synthesized, grounded summary ranked by social engagement signals (upvotes, likes, real-money bets). Designed to surface fast-moving developments that communities surface before traditional search indexes.

The core philosophy: social engagement signals are more valuable than traditional SEO-weighted editorial content for tracking what matters *right now*.

## When to Use

- **Research-Agent**: Topic discovery, trend detection, competitor monitoring, market intelligence gathering, buyer psychology research
- **Analytics-Agent**: Trend analysis against social engagement signals, cross-platform sentiment aggregation, topic velocity tracking
- **Marketing-Agent**: Campaign research, audience sentiment monitoring, competitive positioning intelligence, trend-jacking opportunities
- **Content-Agent**: Content ideation from social signals, hook discovery from high-engagement posts, real-world examples for content, trending topic briefs

## Workflow (7-Step Pipeline)

1. **Identity Resolution** — Agent resolves relevant identities before searching: X handles, GitHub repos, subreddits, TikTok hashtags, YouTube channels, Bluesky profiles for the target topic
2. **Parallel Multi-Source Search** — All 14+ sources queried simultaneously with multi-query expansion per source
3. **Depth Extraction** — Full YouTube transcripts, Reddit comments with upvote counts, TikTok captions, Polymarket odds, GitHub commit velocity
4. **Cross-Source Cluster Merging** — Same story appearing across multiple platforms merged into a single cluster via entity-based overlap detection
5. **Synthesis** — One grounded brief sourced by platform, ranked by engagement, with "Best Takes" section from humor/virality judge
6. **ELI5 Mode** — Post-run plain-language rewrite for non-technical stakeholders
7. **Trend Persistence** — `--store` flag persists to SQLite for trend accumulation; companion scripts support scheduled runs and daily digests

## Key Features

| Feature | Description |
|---------|-------------|
| Intelligent Search (v3) | Pre-research brain resolves entities before searching |
| Best Takes | Secondary judge scores results for humor and virality |
| Cross-Source Merging | Duplicate stories across platforms merged automatically |
| Single-Pass Comparisons | "X vs Y" queries in one pass instead of three serial |
| Auto-Discovered Competitors | `--competitors` flag discovers top peers and runs parallel pipelines |
| GitHub Person Mode | Author-scoped queries show PR velocity, merge rates, releases |
| ELI5 Mode | Plain-language rewrite of any brief |
| Shareable HTML Briefs | `--emit=html` saves self-contained dark-mode file (no JS, no network) |
| Trend Monitoring | `--store` persists to SQLite; scheduled runs via cron |
| Trending Repos (v3.3) | GitHub trending repos analysis added in latest release |

## Sources & Auth Required

| Source | Auth | Cost |
|--------|------|------|
| Reddit (w/ comments) | None | Free |
| Hacker News | None | Free |
| Polymarket | None | Free |
| GitHub | None | Free |
| X/Twitter | Browser login to x.com | Free |
| YouTube | `yt-dlp` | Free |
| Bluesky | App password | Free |
| TikTok, Instagram, Threads, Pinterest | ScrapeCreators API key | 100 free credits then PAYG |
| Perplexity Sonar | OpenRouter key | PAYG |
| Web search | Brave Search API key | 2,000 free queries/month |

## Dependencies

- **Python 3.12+** — primary runtime (98.3% of repo)
- **yt-dlp** — YouTube transcript extraction (`brew install yt-dlp`)
- **Node.js** — vendored Bird client for X/Twitter search
- **Brave Search API** — general web search (sign up at brave.com/search)
- **Optional: ScrapeCreators API** — TikTok, Instagram, Threads, Pinterest, YouTube comments
- **Optional: OpenRouter API** — Perplexity Sonar backend
- **uv** — Python package manager

## Configuration

| Env Var | Default | Required |
|---------|---------|:--------:|
| `LAST30DAYS_MEMORY_DIR` | `~/Documents/Last30Days/` | No |
| `BRAVE_API_KEY` | — | Yes (for web search) |
| `SCRAPECREATORS_API_KEY` | — | No (for TikTok/IG/Threads) |
| `OPENROUTER_API_KEY` | — | No (for Perplexity Sonar) |
| `INCLUDE_SOURCES` | all | No |
| `EXCLUDE_SOURCES` | — | No |

## Sample Usage

```bash
# Basic research
npx skills invoke last30days-skill "Claude Code MCP development trends"

# With competitor discovery
npx skills invoke last30days-skill "OpenAI" --competitors

# Save to HTML brief
npx skills invoke last30days-skill "AI video generation" --emit=html

# Trend persistence
npx skills invoke last30days-skill "LangChain updates" --store

# ELI5 rewrite
npx skills invoke last30days-skill "transformer architecture" --eli5

# Per-source toggle
INCLUDE_SOURCES=reddit,news,youtube npx skills invoke last30days-skill "YC startups"
```

## Canonical Source

Full content: https://github.com/mvanhorn/last30days-skill/blob/main/skills/last30days/SKILL.md
Install: `npx skills add mvanhorn/last30days-skill -g`
