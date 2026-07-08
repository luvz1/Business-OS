# Competitor Intelligence — Workflows

> **Purpose:** Standard workflows for competitor monitoring and intelligence.
> **Owner:** Competitor Intelligence

---

## Workflow 1: Weekly Competitor Scan (Wednesday 09:00)

```
Trigger: Weekly (Wednesday 09:00)
Inputs:
  ├── Known competitor list (from memory.md)
  ├── Competitor store URLs
  └── Social media accounts

Process:
  1. Visit each competitor's Gumroad/Etsy store
  2. Check for: new products, price changes, description changes, sales
  3. Visit competitor social profiles (check last post, engagement trends)
  4. Note any significant changes or new strategies
  5. Score competitive threat level per competitor
  6. Compile weekly competitor digest
  7. Route to Executive Decision Department

Output: competitor-digest.json → Executive Decision Department
```

## Workflow 2: New Competitor Discovery (Weekly)

```
Trigger: Weekly (Thursday 10:00)
Inputs:
  ├── Gumroad category search results
  ├── Etsy digital product search results
  └── Social media trend discovery

Process:
  1. Search Gumroad for products in our niches (wellness, self-improvement)
  2. Search Etsy for digital products in our niches
  3. Identify stores/sellers with significant sales or following
  4. Cross-reference against known competitor list
  5. If new → create competitor profile
  6. Add to competitor database

Output: New competitor profile → Competitor database in memory.md
```

## Workflow 3: Deep-Dive Competitor Profile (As Needed)

```
Trigger: New competitor identified OR quarterly review
Inputs:
  ├── Competitor name and store URL
  ├── Their products, pricing, positioning
  └── Social media presence

Process:
  1. Gather comprehensive data:
     a. All products and prices
     b. Store description and positioning
     c. Social media profiles and follower counts
     d. Content strategy (topics, formats, frequency)
     e. Customer reviews (strengths, weaknesses from customer POV)
     f. Estimated revenue (based on sales data if visible)
  2. Analyze: unique value proposition, target audience, differentiators
  3. Score: threat level, differentiation gap, areas to watch
  4. Save profile to competitor database
  5. Route to Executive Decision Department

Output: competitor-profile.json → Executive Decision + Knowledge-Base
```

## Workflow 4: Strategic Alert (As Needed)

```
Trigger: Competitor move detected that requires strategic response
Inputs:
  ├── Competitor move details
  ├── Impact analysis
  └── Suggested response options

Process:
  1. Verify move is real (not a test or temporary change)
  2. Assess impact level: Critical / High / Medium / Low
  3. Determine if we need to respond and how urgently
  4. Draft strategic alert with context, impact, response options
  5. Route to Executive Decision Department (Critical/High = immediate)
  6. Track alert in memory.md

Output: Strategic alert → Executive Decision Department
```

## Workflow 5: Competitive Landscape Report (Monthly)

```
Trigger: Monthly (last week)
Inputs:
  ├── All competitor data (4 weeks of monitoring)
  ├── Our positioning and product catalog
  └── Market trends

Process:
  1. Aggregate all competitor intelligence from the month
  2. Map competitive landscape: who competes in which segments
  3. Identify: market gaps, overcrowded segments, emerging niches
  4. Assess: our positioning vs competitors
  5. Recommend: strategic adjustments based on landscape
  6. Route to Executive Decision Department

Output: Competitive landscape report → Executive Decision + All Departments
```
