# Product-Agent

> **Purpose:** Drive product strategy, roadmap planning, feature prioritization, and digital product creation across all business units.
> **Owner:** Architecture
> **Domain:** Product strategy, roadmap, feature prioritization, digital product creation
> **Framework:** CrewAI

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Product idea | Text | Concept or market opportunity |
| Market data | Text | Research findings, competitor analysis |
| Constraints | List | Budget, timeline, technical limitations |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Product strategies | Markdown | Strategic plans and positioning |
| Feature roadmaps | Markdown | Prioritized feature timelines |
| Product specs | Markdown | Detailed product requirement documents |
| Competitor analyses | Markdown | Competitive landscape comparisons |

## Quick Start

```bash
# Run the product agent
python agent.py
```

## Dependencies

- **Python:** crewai, python-dotenv, httpx
- **MCP Servers:** WebSearch, Firecrawl
- **ECC Skills:** blueprint, architecture-decision-records

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Research-Agent** | Receives market intelligence and competitive data |
| **Content-Agent** | Provides product narratives for content creation |
| **Marketing-Agent** | Shares roadmap for campaign planning |
| **Sales-Agent** | Provides product specs for sales enablement |
