# Research Agent

Finds profitable digital product opportunities using PydanticAI and MCP tools.

## What It Does

1. **Market Trend Research** - Scans marketplaces, social media, and web for trending opportunities
2. **Competitor Analysis** - Analyzes competitor products, pricing, and gaps
3. **SEO Keyword Extraction** - Identifies keyword opportunities for content and product pages
4. **Market Validation** - Synthesizes findings into actionable product recommendations

## Prerequisites

- OPENAI_API_KEY or ANTHROPIC_API_KEY set in .env
- PydanticAI venv activated (or install dependencies)
- Optional: FIRECRAWL_API_KEY for deeper web scraping

## Usage

```bash
# Run with default settings (niche: AI tools for creators)
python agent.py

# Research a specific niche
python agent.py --niche "Notion templates for freelancers"

# Use a specific model
python agent.py --niche "SEO tools for small business" --model "openai:gpt-4o"

# Quick scan (faster, fewer sources)
python agent.py --niche "digital planners" --quick

# Custom output path
python agent.py --output "Products/my-research.md"
```

## Output

```
Products/
├── research-report.md       # Main findings with product opportunities
├── research-competitors.md  # Detailed competitor analysis
├── research-keywords.md     # SEO keyword opportunities
└── research-summary.md      # Validation and next steps
```

## Framework

Built with **PydanticAI** - supports Playwright MCP (browser automation),
Firecrawl MCP (web scraping), and direct LLM research.
