---
name: data-scraper-agent
origin: ECC
source: https://github.com/affaan-m/ecc/tree/main/skills/data-scraper-agent
description: Fully automated AI-powered data collection agent for any public source, runs 100% free on GitHub Actions
mapped_to: Research-Agent
priority: high
---

# Data Scraper Agent

> **ECC Skill Reference File** — Points to the canonical ECC data-scraper-agent skill.

## Purpose

Build automated data collection agents that scrape public sources (job boards, prices, news, GitHub, sports, etc.) and run 100% free on GitHub Actions.

## Architecture

```
COLLECT → ENRICH → STORE
scraper → AI/LLM → database
```

## Free Stack

| Component | Technology | Cost |
|-----------|-----------|------|
| Scraping | `requests` + `BeautifulSoup` | Free |
| JS-rendered sites | Playwright | Free |
| AI enrichment | Gemini Flash REST API | Free (500 req/day) |
| Storage | Notion API | Free tier |
| Schedule | GitHub Actions cron | Free for public repos |

## Workflow (10 Steps)

1. Understand the goal (data source, fields, destination, enrichment, frequency)
2. Design the agent architecture
3. Build the scraper source module
4. Build the Gemini AI client with model fallback chain
5. Build the AI pipeline with batch processing (batch size 5)
6. Build the feedback learning system
7. Build storage (Notion/Sheets/Supabase)
8. Orchestrate in main.py
9. Create GitHub Actions workflow
10. Configure config.yaml

## Key Features

- AI model fallback chain (4 Gemini models)
- Batch API calls (never call LLM once per item)
- Feedback learning via JSON file in repo
- Deduplication by URL
- Rate limiting built in

## Canonical Source

Full content: https://github.com/affaan-m/ecc/blob/main/skills/data-scraper-agent/SKILL.md
