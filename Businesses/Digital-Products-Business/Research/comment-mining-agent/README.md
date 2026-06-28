# Comment-Mining-Agent

**Agent 4 of 5 — Research Department, Phase 1**

> Mines comment sections, discussion threads, and social media replies for actionable audience insights. Extracts recurring questions, objections, engagement patterns, and high-value content opportunities from real user conversations.

## Architecture

```
PydanticAI 2.0 + MCPToolset
├── MCP Servers: Playwright (browser), Firecrawl (web scraping)
├── LLM: OpenRouter (openrouter/free) with OpenAI API auth fallback
└── Evidence: Outputs to evidence-store.json (dedup by raw_quote)
```

## 4-Phase Pipeline

| Phase | Name | Description |
|-------|------|-------------|
| 1 | **Seed Discussions** | Find most active comment-rich threads across platforms |
| 2 | **Comment Extraction** | Mine and categorize comments by type (questions, objections, testimonials, debates) |
| 3 | **Pattern Recognition** | Deep analysis of language patterns, engagement dynamics, content gaps |
| 4 | **Opportunity Synthesis** | Turn insights into hooks, FAQ items, and objection handlers |

Phase 3 can be skipped with `--quick` for faster runs.

## Usage

```bash
# Full depth analysis
python agent.py --topic "Nervous System Regulation"

# Quick run (skip Phase 3)
python agent.py --topic "Stress Relief" --quick

# Skip MCP tools (LLM-only, faster startup)
python agent.py --topic "Anxiety" --skip-mcp

# Force run even if evidence store data is fresh
python agent.py --topic "Burnout" --force
```

## CLI Arguments

| Argument | Short | Default | Description |
|----------|-------|---------|-------------|
| `--topic` | `-t` | Nervous System Regulation | Research topic |
| `--force` | `-f` | false | Run even if evidence data is fresh |
| `--quick` | `-q` | false | Skip Phase 3 (pattern recognition) |
| `--skip-mcp` | — | false | Skip MCP tool setup (LLM only) |

## Output Files

All generated in the agent's directory:
- `seed-discussions-YYYY-MM-DD.md` — Phase 1: active threads map
- `comment-categories-YYYY-MM-DD.md` — Phase 2: categorized comments
- `comment-patterns-YYYY-MM-DD.md` — Phase 3: deep patterns (skipped with --quick)
- `comment-opportunity-brief-YYYY-MM-DD.md` — Phase 4: actionable brief

## Evidence Store

Observations are stored in:
`Businesses/Digital-Products-Business/Research/evidence-store.json`

Deduplication by `raw_quote` field. Each observation tagged with `source: "comment-mining-agent"`.

## Dependencies

```
pydantic-ai
python-dotenv
openai
```

## Rate Limiting

Uses OpenRouter free tier (50 requests/day). On 429 rate-limit, agent exits cleanly with exit code 0. Rerun after UTC midnight when the limit resets.
