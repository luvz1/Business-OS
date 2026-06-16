# Content-Agent

> **Purpose:** Create magnetic, high-value content that attracts, educates, converts, and retains customers.
> **Owner:** Architecture
> **Domain:** Content creation, strategy, and distribution across all channels
> **Framework:** PydanticAI

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Content brief | Text | Topic, angle, target audience |
| Channel | Text | Platform (blog, social, email, video) |
| Voice profile | Reference | Brand voice guidelines from brand-voice skill |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Social posts | Text | Platform-native social content |
| Blog articles | Markdown | SEO-optimized long-form content |
| Email sequences | Markdown | Drip campaigns and newsletters |
| Video scripts | Markdown | Scripts for video content |
| Content strategies | Markdown | Editorial plans and channel strategies |

## Quick Start

```bash
# Run the content agent
python agent.py --brief "Write a Twitter thread about AI productivity"
```

## Dependencies

- **Python:** pydantic-ai, python-dotenv, httpx
- **MCP Servers:** WebSearch, Firecrawl, GSC
- **ECC Skills:** content-engine, article-writing, brand-voice, crosspost

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Research-Agent** | Receives trending topics and keyword data |
| **Marketing-Agent** | Delivers channel-native content for campaigns |
| **Content-Auditor** | Submits content for QA review |
