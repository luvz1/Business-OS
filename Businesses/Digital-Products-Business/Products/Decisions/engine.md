# Decision Engine

> **Purpose:** Data-driven decision framework for all product actions. No guessing.
> **Owner:** Product Agent
> **Status:** ✅ Framework defined

---

## Decision Options

| Action | When to Use | Evidence Required |
|--------|-------------|-------------------|
| **CREATE** | New product idea with validated demand | ≥3 comparable products, growing search trend, audience reachable |
| **IMPROVE** | Existing product underperforming | Performance data showing <2% conversion, or customer feedback requesting specific changes |
| **BUNDLE** | Multiple products that complement each other | Cross-sell data or user requests for combined offering |
| **DISCONTINUE** | Product with zero sales after 90 days, or negative feedback | 0 sales in 90 days OR refund rate >20% OR consistent negative reviews |
| **UPDATE** | Product content requires refresh | New research contradicts existing content, or platform changes |
| **WAIT** | Insufficient evidence to decide | Any decision where evidence is inconclusive |

---

## Decision Flow

```
Product Idea / Signal
        │
        ▼
┌───────────────────┐
│ Gather Evidence   │ ← Research stage output
│ (min 3 sources)   │
└───────────────────┘
        │
        ▼
┌───────────────────┐
│ Run Decision      │
│ Questions         │
└───────────────────┘
        │
        ▼
┌───────────────────┐
│ Assign Decision   │ ← CREATE | IMPROVE | BUNDLE | DISCONTINUE | UPDATE | WAIT
└───────────────────┘
        │
        ▼
┌───────────────────┐
│ Document          │
│ Rationale +       │
│ Evidence Sources  │
└───────────────────┘
        │
        ▼
┌───────────────────┐
│ Execute or Wait   │
└───────────────────┘
```

---

## Decision Questions

For every product action, answer ALL questions with evidence:

### Market Questions
1. Is there demand for this product type? (Evidence: search volume, comparable products)
2. How many comparable products exist on Gumroad / Etsy / Creative Market?
3. What price range do comparable products use?
4. Is the market growing or shrinking? (Evidence: Google Trends, social chatter)

### Audience Questions
5. Can we reach the target audience through existing channels? (7 social platforms)
6. Does this product align with existing content strategy?
7. Will the audience understand the value proposition quickly?

### Business Questions
8. What is the estimated production time vs. expected revenue?
9. Does this product complement existing products (bundle potential)?
10. Does this product reinforce brand credibility?

### Risk Questions
11. What happens if this product fails? (Cost: time only for digital products)
12. Can this product be updated easily?
13. Is there any risk of negative brand association?

---

## Evidence Requirements

| Evidence Type | Minimum Standard | Source |
|--------------|------------------|--------|
| Comparable Products | ≥3 products with similar scope | Gumroad, Etsy, Creative Market search |
| Search Demand | Measurable search volume | Google Trends, keyword research |
| Social Signal | Posts/comments asking for this type of solution | TikTok, Reddit, Pinterest |
| Price Validation | Clear market price range | Competitor analysis |
| Audience Fit | Reaches same persona as existing products | Buyer personas in `Research/` |

---

## Decision Records

Every decision is recorded in `Products/Decisions/` with:

```json
{
  "product": "Product Name",
  "date": "YYYY-MM-DD",
  "decision": "CREATE | IMPROVE | BUNDLE | DISCONTINUE | UPDATE | WAIT",
  "evidence": [
    {"type": "comparable_products", "count": 5, "source": "Gumroad search"},
    {"type": "search_trend", "direction": "growing", "source": "Google Trends"},
    {"type": "social_signal", "posts_count": 12, "source": "Reddit search"}
  ],
  "rationale": "Summary of why this decision was made",
  "decision_maker": "Decision Engine"
}
```

---

## Current Status (2026-07-06)

| Product | Status | Last Decision | Next Action |
|---------|--------|---------------|-------------|
| Calm Mind Blueprint | ✅ Live | CREATE (2026-06-28) | Monitor + optimize pricing |
| Calm Mind Toolkit | ✅ Live | CREATE (2026-07-02) | Monitor + bundle with Blueprint |
| Wellness Canva Template | ✅ Live | CREATE (2026-07-04) | Monitor + improve discoverability |
| Blueprint + Toolkit Bundle | 📋 Planned | BUNDLE (2026-07-06) | Needs execution (create bundle on Gumroad) |
