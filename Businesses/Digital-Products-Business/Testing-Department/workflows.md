# Testing Department — Workflows

> **Purpose:** Standard operating workflows for quality assurance and system testing.
> **Owner:** Testing Department

---

## Workflow 1: Pre-Publish Quality Check (On Demand)

```
Trigger: Any department requests pre-publish test before an output goes live
Inputs:
  ├── Output type (landing page, product page, content, social post, email)
  ├── URL or content to test
  └── Any specific test requirements

Process:
  1. Identify output type and critical elements
  2. Run applicable checks from the test checklist:
     a. Link validation — all links resolve correctly
     b. CTA verification — buttons link to correct destinations
     c. Pricing accuracy — prices match Gumroad/product catalog
     d. Spelling and grammar — basic text quality
     e. Brand elements — colors, logo, fonts present (collaborate with Brand Guardian)
     f. Form functionality — forms submit correctly (if applicable)
     g. Mobile rendering — check key elements visible (if applicable)
  3. Document results: pass/fail per check
  4. If all critical checks pass → approve for publishing
  5. If any critical check fails → report to requesting department + Executive Decision
  6. Generate test report (schema)

Output: test-report.json → Requesting department + Executive Decision
```

## Workflow 2: Weekly Integrity Scan (Monday 08:00)

```
Trigger: Time-based (08:00 Monday)
Inputs:
  ├── All landing page URLs (from Landing Page Intelligence)
  ├── All product page URLs (from Gumroad Intelligence)
  └── Any other active URLs

Process:
  1. Compile full URL inventory (landing pages + product pages)
  2. For each URL, check:
     a. Page loads (200 status, not 404/500)
     b. All internal links resolve
     c. All external links resolve
     d. Key elements present (hero, CTA, footer)
     e. No major rendering issues
  3. Identify any new broken links or failing pages
  4. Log any failures with severity rating
  5. If critical failures found → alert relevant department immediately
  6. Generate integrity scan report (schema)
  7. Route to Business Intelligence + Executive Decision

Output: integrity-scan.json → Business Intelligence + Executive Decision
```

## Workflow 3: Monthly Content Accuracy Audit (First Week)

```
Trigger: Time-based (first week of month)
Inputs:
  ├── All published content URLs
  ├── Gumroad product data (prices, descriptions)
  ├── Landing page content
  └── Any social content that references pricing/offers

Process:
  1. Compile all content that makes verifiable claims:
     a. Prices and pricing tiers
     b. Dates and availability windows
     c. Feature claims ("includes X worksheets")
     d. Offer descriptions
  2. Cross-check each claim against source of truth:
     a. Prices → Gumroad product settings
     b. Features → Product catalog
     c. Dates → Content schedule
  3. Flag any discrepancies
  4. Score overall accuracy (percentage of correct claims)
  5. If accuracy < 95% → report discrepancies to relevant departments
  6. Generate accuracy report (schema or inline)
  7. Route to Business Intelligence + Content-Agent

Output: accuracy report → Business Intelligence + Content-Agent
```

## Workflow 4: Cross-Platform Consistency Check (Monthly)

```
Trigger: Time-based (second week of month)
Inputs:
  ├── Current offer/promotion details
  ├── Content on each platform (TikTok, Instagram, Pinterest)
  ├── Landing page content
  └── Gumroad product descriptions

Process:
  1. Identify current active offers and promotions
  2. Check each platform for consistent messaging:
     a. Offer description matches everywhere
     b. Price is the same everywhere
     c. CTA links point to the same destination
     d. Brand tone and style are consistent
  3. Flag any inconsistency
  4. Rate overall consistency (percentage of consistent elements)
  5. If inconsistencies found → report to Content-Agent + Executive Decision
  6. Generate consistency report

Output: consistency report → Content-Agent + Executive Decision
```
