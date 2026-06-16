---
name: gse-search
source: native
reference: Skills/gse-search/SKILL.md
purpose: Advanced Google-powered search operations for market research, competitor intelligence, and trend detection.
---

# GSE Search

> **Purpose:** Conduct structured, multi-tier web research using Google's search index via Firecrawl and WebFetch for competitive intelligence, market analysis, and trend discovery.

## Workflow
1. Define research objective and formulate seed queries with search operators
2. Execute Tier 1 (Discovery) — broad landscape mapping via Firecrawl Web Search
3. Execute Tier 2 (Extraction) — targeted queries with operators for specific data
4. Execute Tier 3 (Validation) — cross-reference findings across 3+ independent sources
5. Apply domain filters for high-authority sources
6. Extract deep content from top-ranking pages via WebFetch
7. Synthesize findings into structured brief with source URLs and confidence ratings
8. Document search methodology for reproducibility

## Dependencies
- Firecrawl Web Search (primary search execution)
- WebFetch (deep page content extraction)
- WebSearch (fallback search)
- Optional: NotebookLM (research synthesis)
