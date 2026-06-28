# Intelligence Agent — Workflows

> **Purpose:** Standard operating workflows for Intelligence operations.

---

## Workflow 1: Daily Signal Scan

1. Scan target niches for emerging trends (Firecrawl search + WebSearch)
2. Check competitor activity (content, pricing, product changes)
3. Monitor customer pain points on Reddit and forums
4. Log notable signals in Research/daily-insights.md
5. Flag urgent opportunities to Orchestrator-Agent

## Workflow 2: Deep Research Session

1. Identify high-value research question from daily scan
2. Gather source materials (Firecrawl scrape, WebSearch)
3. Create or update NotebookLM notebook with sources
4. Query NotebookLM for analysis and synthesis
5. Generate structured brief (Research/<topic>/brief.md)
6. Deliver brief to relevant agents (Content, Product, Revenue)
