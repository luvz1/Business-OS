# Voice-of-Customer-Agent

**Agent 5 of 5 — Research Department, Phase 1**

> Synthesizes raw research into deep audience intelligence: customer personas, pain points, desire signals, emotional drivers, and content positioning opportunities. Transforms scattered observations into a unified understanding of who the audience is and what they truly need.

## Architecture

```
PydanticAI 2.0 + MCPToolset
├── MCP Servers: Playwright (browser), Firecrawl (web scraping)
├── LLM: Provider chain — OpenRouter (openrouter/free) -> Gemini (gemini-2.5-flash)
└── Evidence: Outputs to evidence-store.json (dedup by raw_quote)
```

## 4-Phase Pipeline

| Phase | Name | Description |
|-------|------|-------------|
| 1 | **Persona Discovery** | Build detailed audience personas from web research and LLM synthesis |
| 2 | **Pain Point Extraction** | Map pain hierarchy: surface-level -> intermediate -> root cause |
| 3 | **Desire Signal Mapping** | Analyze desire signals, emotional drivers, and audience motivations |
| 4 | **Content Positioning Brief** | Generate actionable content positioning brief with hooks, angles, and objections |

Phase 3 can be skipped with `--quick` for faster runs.

## Output Files

All generated in the agent's directory:
- `audience-personas-YYYY-MM-DD.md` — Phase 1: persona table
- `pain-point-analysis-YYYY-MM-DD.md` — Phase 2: pain hierarchy map
- `desire-signal-map-YYYY-MM-DD.md` — Phase 3: desire landscape (skipped with `--quick`)
- `positioning-brief-YYYY-MM-DD.md` — Phase 4: content positioning brief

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
| `--quick` | `-q` | false | Skip Phase 3 (desire signal mapping) |
| `--skip-mcp` | — | false | Skip MCP tool setup (LLM only) |

## Provider Fallback

The agent uses a provider chain for LLM inference:
1. **OpenRouter** — Primary provider (`openrouter/free` model, uses OPENROUTER_API_KEY)
2. **Gemini** — Fallback provider (`gemini-2.5-flash`, uses GEMINI_API_KEY)

When OpenRouter returns a 429 rate-limit error, the agent automatically falls back to Gemini without losing phase progress. Provider state is tracked across phases, so a fallback in Phase 3 continues on the fallback provider for Phase 4.

## Evidence Store

Observations are stored in:
`Businesses/Digital-Products-Business/Research/evidence-store.json`

Deduplication by `raw_quote` field. Each observation tagged with `source: "voice-of-customer-agent"`.

## Dependencies

```
pydantic-ai
python-dotenv
openai
```

## Rate Limiting

Uses OpenRouter free tier (50 requests/day). On 429 rate-limit, falls back to Gemini. If both are exhausted, the agent exits with an error. Re-run after UTC midnight or when API quotas reset.
