# Content-Auditor — Agent

> **Purpose:** Audit existing content for quality, SEO optimization, brand voice alignment, and performance gaps. Provide actionable recommendations.
> **Owner:** Content Operations

---

## Inputs

| Input | Source | Format |
|-------|--------|--------|
| Content to audit | Content/, Queue/, or user-specified path | Markdown, CSV, JSON |
| Performance data | Analytics/ | CSV, JSON |
| SEO data | GSC MCP, Research/ | Structured data |
| Brand guidelines | Knowledge-Base/ | Markdown |

## Outputs

| Output | Destination | Format |
|--------|-------------|--------|
| Content audit report | Content-Auditor/workflows/ or user-specified | Markdown |
| Improvement recommendations | Content-Agent via task queue | Markdown |
| SEO optimization report | Content-Agent, Knowledge-Base/ | Markdown |
| Brand voice compliance report | Content-Agent | Markdown |
| Content health dashboard | Dashboard/ | Markdown |

## Quick Start

```bash
# Audit a single piece of content
# Provide the content path or use the content-audit workflow

# Run the content audit workflow via Claude Code
# /.claude/workflows/content-audit-workflow.md
```

---

## Dependencies

| Dependency | Required | Purpose |
|------------|----------|---------|
| Python 3.11+ | ✅ | Runtime |
| GSC MCP | Optional | SEO performance data |
| WebSearch | Optional | Competitive benchmarking |
| Analytics/ data | Optional | Content performance cross-reference |

---

## Agent Relationships

| Agent | Relationship |
|-------|-------------|
| **Content-Agent** | Audits content produced by Content-Agent; feeds improvements back |
| **Research-Agent** | Uses competitor benchmarks from Research-Agent for comparison |
| **Marketing-Agent** | Provides conversion data for content effectiveness analysis |
