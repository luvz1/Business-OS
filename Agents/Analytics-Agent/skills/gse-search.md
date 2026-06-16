---
name: gse-search
source: native
reference: Skills/gse-search/SKILL.md
purpose: Google-powered search for trend velocity tracking, benchmark comparison, and performance validation.
---

# GSE Search

> **Purpose:** Leverage Google's search index to validate performance trends, research industry benchmarks, and cross-reference analytics findings against public data.

## Workflow
1. Identify the metric or trend to validate
2. Formulate research queries for industry benchmarks and comparative data
3. Execute search via Firecrawl Web Search
4. Cross-reference search findings against internal analytics data
5. Identify discrepancies between internal and external data
6. Document validated benchmarks with source references

## Dependencies
- Firecrawl Web Search (primary search)
- WebFetch (data source extraction)
- WebSearch (fallback search)
- Optional: GSC (position and impression data correlation)
