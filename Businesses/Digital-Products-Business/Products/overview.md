# Products

> **Purpose:** Product definitions, lifecycle management, and performance tracking for all digital products.
> **Owner:** Product Agent
> **Status:** ✅ Operational

---

## Product Pipeline

| Phase | Product | Type | Price | Status | Quality Gate |
|-------|---------|------|-------|--------|-------------|
| P0 (Published) | The Calm Mind Blueprint | 329-page PDF Guide | $25+ PWYW | ✅ Published | N/A |
| P1 (Published) | The Calm Mind Blueprint Toolkit | 40-page Workbook | $17.00 | ✅ Published | N/A |
| P2 (Published) | Wellness Report Canva Template | Canva Template | $10.00 | ✅ Published | N/A |
| P3 (Planned) | Calm Mind Bundle (Ebook + Toolkit) | Bundle | $29.00 | ⏳ Planned | N/A |

---

## Product Factory Output

The autonomous Product Factory (`Products/Factory/product_factory.py`) generates products for all 16 product types. Generated products are stored as JSON in `Products/Factory/output/` and can be manufactured with automatic dispatch to downstream departments.

| # | Product | Type | Price | Status | Factory |
|---|---------|------|-------|--------|---------|
| 1 | The CBT Anxiety Relief Workbook | workbook | $17.00 | ✅ draft | Factory v1.0 |
| 2 | The 90-Day Anxiety Journal | journal | $22.00 | ✅ draft | Factory v1.0 |
| 3 | Nervous System Regulation Tracker | tracker | $7.00 | ✅ draft | Factory v1.0 |
| 4 | 5-Minute Anxiety Reset: Quick Start Guide (Free) | lead_magnet | $0.00 | ✅ draft | Factory v1.0 |
| 5 | Daily Calm Routine: The Ultimate Step-by-Step Checklist | checklist | $7.00 | ✅ draft | Factory v1.0 |

**Factory Status:** ✅ Operational — 16 product types available, all pass quality gate.

### Product Factory CLI Usage

```bash
# List all product types
python Products/Factory/product_factory.py --list-types

# Generate a product
python Products/Factory/product_factory.py --product-type workbook --topic "Anxiety Management" --title "My Workbook"

# Manufacture (generate + dispatch to departments)
python Products/Factory/product_factory.py --product-type journal --topic "Daily Reflection" --manufacture

# List generated products
python Products/Factory/product_factory.py --list

# Show factory stats
python Products/Factory/product_factory.py --stats

# Output as JSON
python Products/Factory/product_factory.py --product-type tracker --topic "Habit Tracking" --json
```

### Available Product Types

| Type | Label | Suggested Price | Formats |
|------|-------|----------------|---------|
| workbook | Workbook | $17.00 | PDF |
| planner | Planner | $12.00 | PDF, Canva |
| checklist | Checklist | $7.00 | PDF, Canva |
| journal | Journal | $22.00 | PDF |
| prompt_pack | Prompt Pack | $7.00 | PDF, TXT |
| printable | Printable | $5.00 | PDF, PNG |
| canva_template | Canva Template | $10.00 | Canva |
| notion_template | Notion Template | $15.00 | Notion |
| business_template | Business Template | $12.00 | PDF, DOCX, Canva |
| tracker | Tracker | $7.00 | PDF, Canva, Notion |
| cheat_sheet | Cheat Sheet | $5.00 | PDF, PNG |
| mini_guide | Mini Guide | $10.00 | PDF, EPUB |
| digital_toolkit | Digital Toolkit | $27.00 | PDF, ZIP |
| swipe_file | Swipe File | $10.00 | PDF, DOCX |
| lead_magnet | Lead Magnet | $0.00 | PDF |
| course_outline | Course Outline | $12.00 | PDF, Notion |

---

## Key Gaps (Identified)
| **Store URL** | https://blueprintstudios.gumroad.com/l/toolkit |
| **Launch Date** | 2026-07-06 |
| **Sales** | 0 |
| **Status** | ✅ Published |

### 3. Professional Wellness Report Canva Template

| Field | Value |
|-------|-------|
| **Type** | Canva Template |
| **Price** | $10.00 |
| **Platform** | Gumroad |
| **Store URL** | https://blueprintstudios.gumroad.com/l/canva-wellness-report-template |
| **Launch Date** | 2026-07-06 |
| **Sales** | 0 |
| **Status** | ✅ Published |

---

## Product Pipeline

| Product | Status | Target | Priority |
|---------|--------|--------|----------|
| The Calm Mind Blueprint | ✅ Published | $25+ Pay-What-You-Want | P0 |
| The Calm Mind Blueprint Toolkit | ✅ Published | $17 PDF | P1 |
| Wellness Report Canva Template | ✅ Published | $10 Template | P2 |
| Bundle (Ebook + Toolkit) | 📋 Planned | $29 Bundle | P1 |

---

## Gumroad Manager V2

The autonomous Gumroad Manager (`Products/Gumroad/`) provides full API integration for product management and analytics:

| Capability | Status | Tool |
|------------|--------|------|
| API Client | 🟢 Operational | `gumroad_client.py` |
| Product Manager | 🟢 Operational | `gumroad_manager.py` |
| Daily Reports | 🟢 Operational | `--mode report` → `Analytics/revenue/gumroad-*.json` |
| Catalog Sync | 🟢 Operational | `--mode sync` → `Products/Gumroad/reports/catalog-*.json` |
| Stats Dashboard | 🟢 Operational | `--mode stats` |

```bash
# Daily report
python Products/Gumroad/gumroad_manager.py --mode report

# Full sync
python Products/Gumroad/gumroad_manager.py --mode sync

# Quick stats
python Products/Gumroad/gumroad_manager.py --mode stats

# API health
python Products/Gumroad/gumroad_client.py --mode health
```

---

## Key Gaps

| Gap | Impact | Priority |
|-----|--------|----------|
| No pricing variants | Single price per product, no bundle discount | P1 |
| No affiliate program | Lost zero-cost distribution channel | P1 |
| No post-purchase email sequence | No upsell or review requests | P1 |
| Lead magnet not on Gumroad | Missed email capture on Gumroad | P0 |
| No cross-product linking | Products don't promote each other | P2 |
| Brand identity incomplete | Default avatar on Gumroad | P0 |
| ~~No product factory automation~~ | ✅ Solved — Product Factory v1.0 operational | P2 ✅ |

---

## Product Standards

- Every product MUST have a product.md file in this directory
- Pricing MUST be documented with rationale
- Launch checklist MUST be completed before publishing
- Post-launch, performance MUST be tracked in `Analytics/`
