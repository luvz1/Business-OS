# Executive Decision Framework

> **Purpose:** Standard 6-option decision framework for all product and business decisions.
> **Owner:** Executive Decision Department

---

## Overview

Every decision in the Digital-Products-Business is evaluated against 6 possible outcomes. The framework ensures consistency, traceability, and data-driven reasoning regardless of who (or what) makes the decision.

---

## The 6 Options

| # | Option | When to Use | Evidence Required |
|---|--------|-------------|-------------------|
| 1 | **CREATE** | New product opportunity with validated demand | Market demand ≥3 sources, audience fit confirmed, revenue estimate ≥$X |
| 2 | **IMPROVE** | Existing product underperforming or has clear upgrade path | Performance data, competitor comparison, user feedback |
| 3 | **BUNDLE** | Multiple products with cross-sell potential, combined value > sum of parts | Usage correlation, cross-sell data, pricing analysis |
| 4 | **DISCONTINUE** | Product costs more to maintain than it generates, or is strategically obsolete | Cost analysis, revenue trend (declining), strategic alignment check |
| 5 | **UPDATE** | Product needs refresh (content, design, pricing) but core is sound | Time since last update, performance trend, market changes |
| 6 | **WAIT** | Insufficient evidence, wrong timing, higher priorities exist | Evidence gaps list, priority ranking, review date |

---

## Decision Flow

```
Signal Received (from any source)
         │
         ▼
  ┌──────────────┐
  │ Gather       │ ← Minimum 3 evidence sources
  │ Evidence     │
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐
  │ Answer 13    │ ← Market (4), Audience (3), Business (4), Risk (2)
  │ Questions    │
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐
  │ Score &      │ ← Score each dimension, weigh by confidence
  │ Evaluate     │
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐
  │ Assign       │ ← Pick 1 of 6 options with rationale
  │ Decision     │
  └──────┬───────┘
         │
         ▼
  ┌──────────────┐
  │ Document &   │ ← Write decision-record.json + decisions-log.md
  │ Route        │
  └──────────────┘
```

---

## The 13 Decision Questions

### Market (4 Questions)

| # | Question | Data Sources |
|---|----------|--------------|
| M1 | Is there verified demand for this product type? | SEO volume, competitor sales, social signals |
| M2 | How many comparable products exist and how are they priced? | Gumroad search, Etsy search, competitor listings |
| M3 | Is the market growing, stable, or declining? | Trend data, category analysis |
| M4 | What is the revenue potential (estimated monthly)? | Price × estimated demand × conversion rate |

### Audience (3 Questions)

| # | Question | Data Sources |
|---|----------|--------------|
| A1 | Does this product serve our existing audience? | Persona mapping, content engagement data |
| A2 | What problem does it solve and how urgent is that problem? | User research, support queries, social listening |
| A3 | Is the audience willing to pay for this solution? | Price validation, competitor pricing, willingness-to-pay signals |

### Business (4 Questions)

| # | Question | Data Sources |
|---|----------|--------------|
| B1 | Can we produce this with our current resources (AI agents, tools)? | Capability inventory, production pipeline |
| B2 | What is the estimated production effort? | Time estimate, complexity assessment |
| B3 | Does this fit our product strategy and brand? | Strategic alignment check, brand guidelines |
| B4 | What is the expected margin after platform fees? | Cost analysis, pricing strategy |

### Risk (2 Questions)

| # | Question | Data Sources |
|---|----------|--------------|
| R1 | What is the downside if this fails? | Failure cost analysis, opportunity cost |
| R2 | Can we test this with minimal investment before committing? | MVP scope, test design options |

---

## Scoring Matrix

| Dimension | Weight | Score (1-5) | Weighted |
|-----------|--------|-------------|----------|
| Market Demand | 30% | — | — |
| Audience Fit | 25% | — | — |
| Business Fit | 25% | — | — |
| Risk Level | 20% | — | — |
| **Total** | **100%** | | **—** |

### Score Interpretation

| Total Score | Recommendation |
|-------------|---------------|
| 4.0 - 5.0 | Strong CREATE/IMPROVE signal |
| 3.0 - 3.9 | Proceed with caution — validate further |
| 2.0 - 2.9 | WAIT or UPDATE only |
| Below 2.0 | DISCONTINUE or reject |

---

## Evidence Quality Standards

| Confidence | Criteria |
|------------|----------|
| **High** | Direct data: actual sales, search volume, user feedback |
| **Medium** | Inferred data: competitive analysis, trend extrapolation |
| **Low** | Assumption: educated guess, analogical reasoning |

**Minimum evidence for any decision:** 3 sources, at least 1 high-confidence.

---

## Decision Types & Recipients

| Decision Type | Typical Recipient |
|---------------|-------------------|
| `product_create` | Product Factory |
| `product_improve` | Product Factory |
| `product_bundle` | Product Factory |
| `product_discontinue` | Product Factory + Maintenance |
| `product_update` | Product Factory + Design |
| `content_priority` | Content Factory |
| `content_topic` | Content Factory |
| `publishing_priority` | Multi-Platform Publishing |
| `budget_allocation` | Finance / Operations |
| `experiment_authorization` | Experiment Department |
| `experiment_result_apply` | Product Factory |
| `strategic_direction` | All Departments |
| `go_no_go` | Proposing Department |
| `exception_response` | Affected Departments |
| `department_priority` | Specific Department |
| `daily_goal` | All Departments |
