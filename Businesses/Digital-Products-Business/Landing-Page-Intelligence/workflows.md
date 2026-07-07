# Landing Page Intelligence — Workflows

> **Purpose:** Standard workflows for landing page performance intelligence.
> **Owner:** Landing Page Intelligence

---

## Workflow 1: Weekly SEO Performance Review (Monday 09:00)

```
Trigger: Weekly (Monday 09:00)
Inputs:
  ├── GSC data for landing pages (past 28 days)
  ├── Landing page URLs inventory
  └── Prior period comparison data

Process:
  1. Collect GSC data for all landing pages
     a. Total clicks, impressions, CTR, avg position
     b. Top 10 queries driving impressions
     c. Top 5 pages by clicks
  2. Compare vs prior period (week-over-week)
  3. Identify alerts:
     a. Positions dropping >5 spots → flag
     b. CTR dropping >30% → flag
     c. Impressions dropping >50% → flag
  4. Run quick wins analysis (positions 4-15, high impressions)
  5. Run content gap analysis (impressions but position >20)
  6. Compile report with findings and recommendations
  7. Route to Executive Decision Department

Output: Landing page SEO report → Executive Decision Department
```

## Workflow 2: SEO Quick Win Identification (Weekly)

```
Trigger: Weekly (Monday, after SEO review)
Inputs:
  ├── GSC query data
  ├── Landing page content inventory
  └── Current page titles and meta descriptions

Process:
  1. Find queries at positions 4-15 with ≥100 impressions
  2. For each: assess whether title/meta optimization could improve CTR
  3. Prioritize by: (potential CTR gain × impressions)
  4. Create specific title/meta description recommendations
  5. Route to Design Department for implementation

Output: SEO quick wins list → Executive Decision + Design
```

## Workflow 3: Content Gap Analysis (Weekly)

```
Trigger: Weekly (Tuesday 10:00)
Inputs:
  ├── GSC query data (impressions, position >20)
  ├── Current landing page content map
  └── Competitor landing page structure

Process:
  1. Identify queries with impressions where position >20
  2. Determine if page exists that could rank for each query
  3. If no page exists → create content gap recommendation
  4. Prioritize gaps by: impressions × estimated conversion value
  5. Suggest content type, structure, and target keywords
  6. Route to Content Factory for production

Output: Content gap recommendations → Content Factory + Executive Decision
```

## Workflow 4: Index & Crawl Monitoring (Daily)

```
Trigger: Daily (08:00)
Inputs:
  ├── Landing page URLs
  └── GSC index coverage data

Process:
  1. Verify all landing pages are indexed
  2. For any non-indexed page → inspect URL with GSC
  3. Identify crawl errors or index coverage issues
  4. Flag any critical index drops
  5. Report index health to Executive Decision + Maintenance
  6. Submit sitemap updates if needed

Output: Index health status → Executive Decision + Maintenance Department
```

## Workflow 5: Competitor Landing Page Analysis (Monthly)

```
Trigger: Monthly (first week)
Inputs:
  ├── Known competitor URLs
  └── Web fetch/scrape of competitor pages

Process:
  1. Visit competitor landing pages
  2. Analyze: structure, content, CTA placement, messaging, SEO
  3. Compare against our landing pages
  4. Identify: what they do better, what we do better, gaps
  5. Produce competitive analysis report
  6. Route to Executive Decision + Marketing

Output: Competitive analysis report → Executive Decision + Marketing
```
