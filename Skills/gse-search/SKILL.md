---
name: gse-search
source: native
reference: Skills/gse-search/SKILL.md
purpose: Advanced Google-powered search operations for market research, competitive intelligence, SEO analysis, and content discovery.
---

# GSE Search

> **Purpose:** Leverage Google's search index through available tools (Firecrawl Web Search, Google Search Console, WebFetch) for comprehensive web research, competitive analysis, SEO opportunity discovery, and content gap identification.

## Overview

GSE (Google Search Engine) Search enables agents to execute advanced, structured web research using Google's index as the primary data source. Unlike basic web search, GSE Search incorporates search operators, domain filtering, result-depth analysis, and cross-referencing with Google Search Console performance data to produce actionable research output.

The skill follows a three-tier search methodology:
- **Tier 1 — Discovery:** Broad queries to map the landscape of a topic, competitor, or market
- **Tier 2 — Extraction:** Targeted queries with operators to extract specific data points
- **Tier 3 — Validation:** Cross-reference findings across sources and verify against GSC performance data

## Workflow

### Phase 1 — Define Research Objective
1. Identify the research goal (market sizing, competitor intel, content gaps, trend detection)
2. Select search tier(s) based on objective depth
3. Formulate seed queries with relevant keywords and operators
4. Define scope parameters (date range, domains, content type)

### Phase 2 — Execute Search
5. Run primary search via Firecrawl Web Search or equivalent web search tool
6. Apply domain filters to isolate high-authority sources (e.g., `site:.edu`, `site:competitor.com`)
7. Execute deep extraction via WebFetch on top-ranking results
8. For content research: cross-reference against GSC data to identify high-impression/low-CTR pages

### Phase 3 — Analyze & Validate
9. Evaluate source authority and recency
10. Cross-reference findings across 3+ independent sources for critical claims
11. Identify patterns, outliers, and data gaps
12. Document search methodology for reproducibility

### Phase 4 — Synthesize
13. Aggregate findings into structured output (brief, report, data table)
14. Include source URLs, confidence ratings, and date of retrieval
15. Flag unresolved questions for follow-up research

## Dependencies

### Required Tools
- **Firecrawl Web Search** — Primary search execution across Google's index
- **WebFetch** — Deep content extraction from specific URLs
- **WebSearch** — Fallback/broad search capability

### Optional Tools
- **GSC (Google Search Console)** — Site-specific search performance data, content gap analysis
- **Browser** — Visual inspection of search results and competitor pages when structure matters

### Agent-Specific Integrations

| Agent | Primary Use Case | Additional Tools |
|-------|-----------------|------------------|
| Research-Agent | Market research, competitor monitoring, trend detection | NotebookLM, Firecrawl |
| Content-Agent | Content gap analysis, SEO keyword discovery, hook research | GSC for CTR analysis |
| Marketing-Agent | Campaign research, audience insights, competitive ad analysis | Chrome DevTools, Browser |
| Analytics-Agent | Trend velocity tracking, benchmark comparison, performance validation | GSC for position tracking |

## Example Queries by Agent

### Research-Agent
```
site:competitor.com "pricing" after:2025-01-01
intitle:"market report" "creator economy" 2026
```
### Content-Agent
```
"how to" + "content creation" + "AI tools" site:medium.com
"best practices" + "social media marketing" after:2025-06-01
```
### Marketing-Agent
```
site:facebook.com "ad library" "creator" + campaign
"influencer marketing" + "ROI" + "case study" after:2025-01-01
```
### Analytics-Agent
```
site:similarweb.com "traffic sources" + "content sites" 2026
"benchmark" + "engagement rate" + "social media" after:2025-06-01
```
