# Gumroad Store Audit & Product Roadmap

> **Purpose:** Audit of Blueprint Studios Gumroad store with actionable optimization steps.
> **Owner:** Revenue-Agent
> **Date:** 2026-07-07

---

## Executive Summary

**Store status:** 🟡 Pre-revenue — 3 products listed, 0 sales across all.

The products are well-constructed but the store has no organic traffic, no cross-promotion between products, and no post-purchase automation from the Gumroad side. Zero sales is not a product problem — it's a **traffic and conversion pipeline problem**.

---

## Products & Issues

### 1. The Calm Mind Blueprint ($25)
**Permalink:** `the-calm-mind-blueprint`
**Status:** ✅ Correct permalink, proper pricing

| Issue | Severity | Fix |
|-------|----------|-----|
| No sales (0) | 🔴 Critical | Needs traffic — deploy landing pages |
| Product description may be outdated | 🟡 Medium | Apply `gumroad-optimized-description.md` in Gumroad dashboard |
| No Gumroad posts/updates | 🟡 Medium | Create product update posts on Gumroad |
| No email integration | 🟡 Medium | Gumroad sends receipt emails but no post-purchase sequence |

### 2. Calm Mind Blueprint Toolkit ($17)
**Permalink:** `tookit` ⚠️ **TYPO** — missing the "l" in "toolkit"
**Status:** 🔴 Critical typo

| Issue | Severity | Fix |
|-------|----------|-----|
| Typo in permalink (`tookit`) | 🔴 **Critical** | Fix in Gumroad dashboard → Product → Custom permalink → `calm-mind-blueprint-toolkit` |
| 0 sales | 🔴 Critical | Needs traffic |
| Product positioning unclear | 🟡 Medium | Toolkit is listed as separate product — should either be upsold as a bundle or merged |
| No description optimization | 🟡 Medium | Rewrite description to directly support the Blueprint |

### 3. Professional Wellness Report Canva Template ($10)
**Permalink:** `wellness-report-template`
**Status:** 🟡 Off-brand

| Issue | Severity | Fix |
|-------|----------|-----|
| Doesn't fit Calm Mind brand | 🟡 Medium | A Canva template for wellness reports targets a different audience (professionals/coaches vs. anxiety sufferers) |
| 0 sales | 🟡 Medium | Either promote separately or remove |
| No clear marketing path | 🟢 Low | Decide: keep as separate product line or remove |

### 4. Draft: "pic" ($15)
**Status:** 🟢 Draft, no action needed unless intended to publish

---

## Critical Action Items

### 🔴 Priority 1: Fix Toolkit Permalink (Do Now)
```diff
- Permalink: tookit
+ Permalink: calm-mind-blueprint-toolkit
```
**How:** Go to Gumroad Dashboard → Products → Calm Mind Blueprint Toolkit → Edit → Custom permalink → change to `calm-mind-blueprint-toolkit`

### 🔴 Priority 2: Update Product Descriptions
Apply the optimized description from `Sales/gumroad-optimized-description.md` to the main Blueprint product page on Gumroad. This description uses:
- Pain-point opening (identifies with reader's struggle)
- Evidence-based positioning (CBT, ACT, Stanford research)
- Specific technique breakdown
- Risk reversal (30-day guarantee)
- Clear features/benefits

### 🟡 Priority 3: Apply Optimized Product Photos
The current products have minimal visual branding. Add:
- Clean, professional mockup of the PDF on a device
- "What's inside" visual summary
- Author credentials/trust elements

### 🟡 Priority 4: Set Up Price Anchoring
Position the Blueprint at $25 as the premium product:
```
The Calm Mind Blueprint ($25)        ← Premium
├── Calm Mind Blueprint Toolkit ($17) ← Add-on / Companion
└── Free: 7-Day Anxiety Relief Guide  ← Lead magnet
```

---

## Product Roadmap

### Phase 1 (Now — This Week)
| Action | Who | Impact |
|--------|-----|--------|
| Fix toolkit permalink | Revenue-Agent | Prevents broken links |
| Apply optimized descriptions | Content-Agent | Better conversion when traffic arrives |
| Deploy landing pages | Operations | Drives traffic to Gumroad |
| Set up email queue worker | Operations | Converts leads → customers |

### Phase 2 (Next 2 Weeks)
| Action | Impact |
|--------|--------|
| Create Gumroad "Updates" page (product changelog/tips) | Increases product stickiness |
| Add before/after testimonials | Social proof |
| Create PDF preview (first 10 pages) | Reduces purchase friction |
| Bundle Blueprint + Toolkit at $37 ($5 savings) | Increases AOV |

### Phase 3 (Month 2)
| Action | Impact |
|--------|--------|
| Launch Gumroad Affiliate program | External traffic |
| Create post-purchase email sequence (Production pipeline) | Upsell + retention |
| Add TikTok → Gumroad funnel | Social traffic |
| Add Medium article → Gumroad funnel | SEO traffic |

---

## Revenue Model

| Product | Price | Revenue per 100 Sales |
|---------|-------|----------------------|
| The Calm Mind Blueprint | $25.00 | $2,500 |
| Calm Mind Blueprint Toolkit | $17.00 | $1,700 |
| Wellness Report Canva Template | $10.00 | $1,000 |
| **Bundle (Blueprint + Toolkit)** | **$37.00** | **$3,700** |

With a 1% conversion rate on 1,000 landing page visitors/month → 10 sales of Blueprint = $250/month.

**First revenue target:** 1 sale of the Blueprint ($25) to validate the funnel works, then optimize from there.

---

## Gumroad Settings Check

| Setting | Current | Recommended |
|---------|---------|-------------|
| Customizable price | Unknown | Enable — let users pay more to support |
| Customer email receipts | Default | Customize with Calm Mind branding |
| Affiliate program | Disabled | Enable after 10 sales |
| Gumroad Discover | Unknown | Enable — Gumroad marketplace can send free traffic |
| License keys | No | Not needed for PDF |
| Discount codes | None | Create launch code: `CALM10` for 10% off |
