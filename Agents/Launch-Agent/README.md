# Launch-Agent

> **Purpose:** Orchestrate product launches with sales pages, posting schedules, and distribution checklists.
> **Owner:** Architecture
> **Domain:** Product launch orchestration, go-to-market planning, distribution strategy
> **Framework:** OpenAI Agents SDK

---

## Inputs

| Input | Type | Default | Description |
|-------|------|---------|-------------|
| `--product` | String | Required | Product name to launch |
| `--price` | String | 17 | Product price |
| `--type` | String | template | Product type (template, ebook, course) |
| `--niche` | String | AI productivity | Market niche |
| `--audience` | String | digital creators | Target audience |
| `--platforms` | String | twitter,instagram,email | Promotion platforms |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Launch plan | Markdown | `Launch/{product-name}-launch-plan.md` |
| Selling strategy | Markdown | Pricing and positioning strategy |
| Posting schedule | Markdown | Content calendar for launch period |
| Distribution checklist | Markdown | Platform-by-platform distribution plan |

## Quick Start

```bash
# Generate a launch plan
python agent.py --product "10 AI Prompts for Content Creators" --price 17

# With full options
python agent.py --product "Twitter Growth Kit" --price 27 --platforms twitter,email
```

## Dependencies

- **Python:** openai-agents, python-dotenv
- **MCP Servers:** WebSearch, Firecrawl
- **ECC Skills:** crosspost, content-engine
- **Environment:** OPENAI_API_KEY

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Product-Agent** | Receives product specs and positioning |
| **Content-Agent** | Coordinates launch content creation |
| **Marketing-Agent** | Aligns with campaign strategy |
| **Sales-Agent** | Coordinates pricing and offer strategy |
