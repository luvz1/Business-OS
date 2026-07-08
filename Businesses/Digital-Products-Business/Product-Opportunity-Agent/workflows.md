# Product Opportunity Agent — Workflows

> **Purpose:** Standard operating workflows for product opportunity identification and evaluation.
> **Owner:** Product Opportunity Agent

---

## Workflow 1: Marketplace Scan (Every 3 Days)

```
Trigger: Every 3 days at 10:00
Inputs:
  ├── Gumroad bestseller categories
  ├── Etsy digital product trends
  ├── Creative Market trending products
  └── Google Trends for product categories

Process:
  1. Scan each marketplace for new/trending products in our niches
  2. Identify product categories with growing activity
  3. Record pricing ranges, formats, and descriptions
  4. Note any product types absent from our catalog
  5. Compile market scan report
  6. Highlight top 3 potential opportunities
  7. Route to Executive Decision Department

Output: market-scan.json → Executive Decision Department
```

## Workflow 2: Audience Signal Detection (Every 2 Days)

```
Trigger: Every 2 days at 14:00
Inputs:
  ├── Reddit search for pain points in our niches
  ├── TikTok trending content in wellness/self-improvement
  ├── Social media comments/questions
  └── Content engagement data (which topics resonate)

Process:
  1. Search target communities for questions and pain points
  2. Identify recurring themes and requests
  3. Match themes against existing product catalog
  4. If gap found → create product opportunity signal
  5. If existing product could address → create improvement signal

Output: product-opportunity.json → Product Factory Decision Engine
```

## Workflow 3: Opportunity Deep-Dive (On Demand)

```
Trigger: Potential opportunity identified OR request from Executive Decision
Inputs:
  ├── Opportunity signal (from scan, audience, or manual)
  ├── Market data (competitors, pricing, demand)
  └── Product catalog context

Process:
  1. Gather minimum 3 evidence sources
  2. Score on all 5 dimensions (demand, audience, feasibility, revenue, strategy)
  3. Calculate weighted total score
  4. If score ≥ 3.5 → recommend pursue
  5. If score 2.5 - 3.4 → flag for further validation
  6. If score < 2.5 → recommend wait/reject
  7. Package complete opportunity with evidence
  8. Route to Product Factory Decision Engine

Output: product-opportunity.json → Product Factory Decision Engine
```

## Workflow 4: Product Improvement Scan (Weekly)

```
Trigger: Weekly (Monday 09:00)
Inputs:
  ├── Existing product performance data
  ├── Competitor product analysis
  ├── Customer feedback (if any)
  └── Market positioning changes

Process:
  1. Review each existing product's market position
  2. Compare pricing, features, quality vs competitors
  3. Identify improvement opportunities (content, design, pricing, bundling)
  4. Score each improvement by impact vs effort
  5. Route improvement recommendations

Output: product-opportunity.json (type: improve) → Product Factory Decision Engine
```

## Workflow 5: Competitor Product Tracking (Weekly)

```
Trigger: Weekly (Tuesday 10:00)
Inputs:
  ├── Known competitor store URLs
  ├── New product listings
  └── Pricing changes

Process:
  1. Visit competitor stores
  2. Record new product launches
  3. Note pricing changes
  4. Identify product gaps vs our catalog
  5. Surface any critical competitor moves
  6. Add findings to memory.md competitor list

Output: Competitive intelligence section in weekly market scan
```
