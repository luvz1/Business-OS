# Deliverable 1 — Business Architecture Diagram

> **Purpose:** Complete architectural diagram of the Digital-Products-Business V2 structure.
> **Deliverable:** 1 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Company Hierarchy

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DIGITAL-PRODUCTS-BUSINESS                          │
│                          CEO (Executive / Strategic)                         │
│           Approves: Products, Campaigns, Launches, Pricing, Roadmap          │
└────────────────────────────────────┬────────────────────────────────────────┘
                                     │
            ┌────────────────────────┼────────────────────────────┐
            │                        │                            │
       ┌────▼────────┐         ┌────▼────────┐         ┌─────────▼────────┐
       │  RESEARCH   │         │  STRATEGY   │         │    PRODUCT       │
       │             │         │             │         │                  │
       │ Intelligence│         │ Positioning │         │ Definition       │
       │ Competition │         │ Roadmap     │         │ Design Specs     │
       │ Buyer Study │         │ OKRs        │         │ Product Pipeline │
       └────┬────────┘         └────┬────────┘         └─────────┬────────┘
            │                       │                            │
            └───────────┬───────────┘                            │
                        │                                        │
                   ┌────▼────────┐                               │
                   │    DESIGN   │◄──────────────────────────────┘
                   │             │
                   │ Visual      │
                   │ UI/UX       │
                   │ Brand       │
                   └────┬────────┘
                        │
                   ┌────▼────────┐
                   │  MARKETING  │
                   │             │
                   │ Campaigns   │
                   │ Positioning │
                   │ Audience    │
                   └────┬────────┘
                        │
                   ┌────▼────────┐
                   │  CREATIVE   │
                   │             │
                   │ Hooks       │
                   │ Scripts     │
                   │ Storyboards │
                   └────┬────────┘
                        │
              ┌─────────▼─────────┐
              │    PRODUCTION     │
              │                   │
              │ Content Factory  │
              │ Video Rendering  │
              │ Asset Generation │
              └─────────┬─────────┘
                        │
              ┌─────────▼─────────┐
              │    PUBLISHING     │
              │                   │
              │ WoopSocial        │
              │ Playwright        │
              │ Scheduling        │
              └─────────┬─────────┘
                        │
              ┌─────────▼─────────┐
              │      SALES        │
              │                   │
              │ Gumroad           │
              │ Offers            │
              │ Conversion        │
              └─────────┬─────────┘
                        │
              ┌─────────▼─────────┐
              │    CUSTOMER       │
              │                   │
              │ Support           │
              │ Success           │
              │ Retention         │
              └─────────┬─────────┘
                        │
              ┌─────────▼─────────┐
              │    ANALYTICS      │
              │                   │
              │ Performance       │
              │ Attribution       │
              │ Dashboards        │
              └─────────┬─────────┘
                        │
              ┌─────────▼─────────┐
              │    REPORTING      │
              │                   │
              │ Daily Reports     │
              │ Weekly Reviews    │
              │ Executive Summary │
              └───────────────────┘

    ┌─────────────────────┐     ┌──────────────────────┐
    │     OPERATIONS      │     │     MAINTENANCE      │
    │                     │     │                      │
    │ Scheduling          │     │ Code Health          │
    │ Queue Management    │     │ Cleanup              │
    │ Automation Runner   │     │ Content Refresh      │
    └─────────────────────┘     └──────────────────────┘
```

---

## Data Flow (Top-Down)

```
  RESEARCH ──► research_package.json ──► STRATEGY
  STRATEGY ──► strategy_decision.json ──► CEO (approval)
  CEO ──► approved_strategy.json ──► PRODUCT, DESIGN
  PRODUCT ──► product_spec.json ──► DESIGN
  DESIGN ──► design_assets.json ──► MARKETING
  MARKETING ──► campaign_brief.json ──► CREATIVE
  CREATIVE ──► creative_assets.json ──► PRODUCTION
  PRODUCTION ──► production_output.json ──► PUBLISHING
  PUBLISHING ──► publish_result.json ──► SALES
  SALES ──► sales_report.json ──► CUSTOMER
  CUSTOMER ──► feedback.json ──► ANALYTICS
  ANALYTICS ──► analytics_report.json ──► REPORTING
  REPORTING ──► executive_report.json ──► CEO
  CEO ──► strategic_direction.json ──► (cycle restarts)

  OPERATIONS ──► (cross-cutting: queue management, scheduling)
  MAINTENANCE ──► (cross-cutting: cleanup, refresh)
```

---

## Current State vs Target State

| Aspect | Current State | Target State |
|--------|--------------|--------------|
| Top-level dirs | 28 overlapping directories | 15 clean departments |
| Root files | 74+ files (docs, scripts, screenshots, JSON) | ~5 files max (engine scripts only) |
| Agent dirs | 8 empty scaffold directories | No empty scaffold dirs |
| Codebases | 3 parallel content codebases | 1 canonical pipeline |
| Pipelines | 2 independent pipelines | 1 unified pipeline |
| Products | 0 launched, 1 planned | Active product catalog |
| Revenue | $0.00 | Tracked via Gumroad API |
| SOPs | 6 empty subdirectories | Written SOPs per department |
| Screenshots | 43 PNGs at root | In Reports/screenshots/ |

---

## Infrastructure Dependencies

```
Business Infrastructure:
├── Netlify (blueprintstudios.site)
│   ├── index.html — Lead magnet landing page
│   ├── thank-you.html — Post-capture upsell page
│   └── functions/capture-email.js — Email automation
├── Gumroad (blueprintstudios.gumroad.com)
│   └── /l/the-calm-mind-blueprint — Product page ($19)
├── WoopSocial MCP
│   └── TikTok, Instagram, Pinterest publishing
├── Playwright MCP
│   └── Reddit, Quora, Medium, Bluesky publishing
├── Resend API
│   └── Email delivery for nurture sequences
└── Claude API
    └── LLM calls for content generation
```
