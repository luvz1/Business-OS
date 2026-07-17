# Business Intelligence — Tools & Capabilities

> **Purpose:** Data sources, analysis tools, reporting capabilities, and data outputs.
> **Owner:** Business Intelligence Department

---

## Data Inputs

| Source | Type | Access Method | Frequency |
|--------|------|---------------|-----------|
| Gumroad API | Sales & revenue data | API (token) | Daily |
| Google Search Console | Search performance | MCP `gsc` | Daily |
| Social Media Accounts | Engagement & reach | WoopSocial (IG/TikTok/Pinterest) + Buffer (YouTube/Bluesky) | Daily |
| Content analytics | Content performance | Reports/Content- | Daily |
| Product performance | Product metrics | Products/ directory | Daily |
| Market research | Trends & competition | Web search, scraping | Weekly |
| Experiment results | Test outcomes | Experiments/ directory | Per experiment |

## Analysis Tools

| Tool | Purpose | Access |
|------|---------|--------|
| Firecrawl | Web scraping & market research | MCP `firecrawl` |
| Google Search Console | SEO & search analytics | MCP `gsc` |
| Web fetcher | On-demand URL analysis | `WebFetch` |
| Web search | Market & trend research | `WebSearch` / `firecrawl_search` |
| Analytics filesystem | Local data storage | `Analytics/` directory |

## Capabilities

| Capability | Description |
|------------|-------------|
| **Revenue Analysis** | Track daily/weekly/monthly revenue, compare to targets |
| **Content Performance** | Analyze content engagement by platform, topic, format |
| **Search Analytics** | Track impressions, clicks, CTR, position trends |
| **Social Analytics** | Monitor follower growth, engagement rates, posting impact |
| **Trend Detection** | Identify upward/downward trends across metrics |
| **Anomaly Detection** | Flag unexpected drops or spikes in data |
| **Cross-Source Correlation** | Combine data from multiple sources for deeper insights |
| **Competitor Monitoring** | Track competitor product launches, pricing, positioning |
| **Opportunity Scoring** | Score and rank business opportunities by potential impact |

## Reports & Outputs

| Output | Format | Frequency | Recipient |
|--------|--------|-----------|-----------|
| Daily Intelligence Report | JSON | Daily | Executive Decision |
| Weekly Performance Review | JSON | Weekly | Executive Decision |
| Anomaly Alert | JSON | As needed | Executive Decision |
| Opportunity Signal | JSON | As needed | Executive Decision + Product Factory |
| Trend Analysis | JSON | Weekly | Executive Decision |
| Data Source Health | JSON | Daily | Executive Decision |
| Competitor Brief | JSON | Weekly | Executive Decision + Brand Guardian |

## Schema References

| Schema | Location |
|--------|----------|
| Intelligence Report | `schemas/intelligence-report.json` |
| Opportunity Signal | `schemas/opportunity-signal.json` |
| Anomaly Alert | `schemas/anomaly-alert.json` |
| Trend Report | `schemas/trend-report.json` |
