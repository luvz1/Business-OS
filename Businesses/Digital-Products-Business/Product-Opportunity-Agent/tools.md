# Product Opportunity Agent — Tools & Capabilities

> **Purpose:** Data sources, analysis tools, and outputs for product opportunity identification.
> **Owner:** Product Opportunity Agent

---

## Data Inputs

| Source | Type | Access Method | Purpose |
|--------|------|---------------|---------|
| Gumroad | Marketplace trends | Web search / scrape | Discover top-selling products, pricing, categories |
| Etsy | Marketplace trends | Web search / scrape | Discover trending digital products |
| Creative Market | Marketplace trends | Web search / scrape | Discover design product trends |
| Amazon Books | Book market trends | Web search / scrape | Identify content gaps that could become products |
| Reddit | Audience signals | Social search | Find pain points, requests, questions |
| TikTok | Trend signals | Social search | Identify viral content categories |
| Google Trends | Search trend data | Web search | Validate demand direction |
| Google Search Console | Search performance | MCP `gsc` | Identify what people search for |
| Business Intelligence | Market data | Internal reports | Cross-reference with other data |

## Analysis Tools

| Tool | Purpose | Access |
|------|---------|--------|
| Firecrawl | Scrape marketplaces for product data | MCP `firecrawl` |
| Web search | Research trends and competitors | `firecrawl_search` |
| Web fetch | Deep-dive into specific products | `WebFetch` |
| Google Search Console | Search demand validation | MCP `gsc` |

## Opportunity Scoring Rubric

| Dimension | Weight | Score (1-5) |
|-----------|--------|-------------|
| Market Demand | 30% | Evidence of search volume, competitor sales |
| Audience Fit | 25% | Alignment with existing audience/personas |
| Production Feasibility | 20% | Can we produce this with our tools? |
| Revenue Potential | 15% | Estimated monthly revenue at target price |
| Strategic Alignment | 10% | Fits brand, product line, long-term goals |

## Outputs

| Output | Format | Recipient |
|--------|--------|-----------|
| Product Opportunity Signal | JSON (schema) | Product Factory Decision Engine |
| Market Scan Report | JSON (schema) | Executive Decision Department |
| Improvement Recommendation | JSON (schema) | Product Factory |
| Bundle Opportunity | JSON (schema) | Product Factory |
| Weekly Opportunity Digest | Summary | Executive Decision Department |

## Schema References

| Schema | Location |
|--------|----------|
| Product Opportunity | `schemas/product-opportunity.json` |
| Market Scan | `schemas/market-scan.json` |
