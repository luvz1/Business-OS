# Landing Page Intelligence — Tools & Capabilities

> **Purpose:** Data sources, analysis tools, and outputs for landing page intelligence.
> **Owner:** Landing Page Intelligence

---

## Data Inputs

| Source | Type | Access Method | Purpose |
|--------|------|---------------|---------|
| Google Search Console | Search performance | MCP `gsc` | Track impressions, clicks, position, CTR |
| Landing page HTML | Page content | Local filesystem | Analyze page structure, meta tags, content |
| Gumroad product pages | Sales pages | Web fetch/scrape | Product page SEO analysis |
| Web analytics | Traffic data | To be connected | Visit data, bounce rates, conversion paths |
| Competitor landing pages | Competitive intel | Web fetch/scrape | Benchmarking and gap analysis |

## Analysis Tools

| Tool | Purpose | Access |
|------|---------|--------|
| GSC MCP | Search analytics | `gsc.site_snapshot`, `gsc.quick_wins`, `gsc.content_gaps` |
| Firecrawl | Competitor page analysis | MCP `firecrawl` |
| Web fetch | Page content inspection | `WebFetch` |
| GSC URL inspection | Index status check | MCP `gsc.inspect_url` |

## Outputs

| Output | Format | Recipient |
|--------|--------|-----------|
| Landing Page SEO Report | JSON | Executive Decision |
| SEO Quick Wins | JSON | Executive Decision + Design |
| Content Gap Recommendations | JSON | Content Factory |
| Competitive Analysis | JSON | Executive Decision + Marketing |
| Index/Crawl Status | JSON | Executive Decision + Maintenance |

## Installed Skills

### Claude SEO (AgriciDaniel/claude-seo)

| Field | Value |
|-------|-------|
| **Type** | SEO analysis plugin — 25 sub-skills, 18 specialist agents |
| **Source** | https://github.com/AgriciDaniel/claude-seo |
| **Purpose** | Comprehensive SEO audits: technical SEO, content quality (E-E-A-T), schema.org, AI search optimization (GEO), local SEO, backlink analysis |
| **Status** | ✅ Installed (`.claude/skills/seo/` + `.claude/agents/`) |

**Key Sub-Skills for Landing Page Intelligence:**
- `seo-page` — Deep single-page SEO analysis
- `seo-technical` — Technical SEO audit (9 categories)
- `seo-content` — E-E-A-T and content quality assessment
- `seo-schema` — Schema.org markup detection and generation
- `seo-geo` — AI search / GEO optimization
- `seo-sitemap` — XML sitemap analysis and generation
- `seo-audit` — Full site audit with parallel agents

## Schema References

| Schema | Location |
|--------|----------|
| Landing Page Report | `schemas/landing-page-report.json` |
