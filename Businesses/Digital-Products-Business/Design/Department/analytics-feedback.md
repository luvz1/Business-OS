# Design → Analytics Feedback

> **Purpose:** Bridge document connecting Design Department output metrics to the Analytics system.
> **Owner:** Design Department
> **Last Updated:** 2026-07-16

---

## Overview

This document defines how Design Department outputs feed metrics into the `Businesses/Digital-Products-Business/Analytics/` pipeline. The feedback loop ensures that design quality, coverage, and consistency are measured and improved over time.

## Design Output Dimensions

### 1. Asset Coverage

| Asset Type | Engine | Output Path | Metric |
|-----------|--------|-------------|--------|
| Product Covers | Cover Engine | `Design/output/images/covers/` | Count of covers generated |
| Interior PDFs | Template Engine | `Design/output/interiors/` | Count of interiors generated |
| Email Templates | Email Engine | `Design/output/emails/` | 5 email types available |
| Social Graphics | Social Engine | `Design/output/social-images/` | 8 platform templates available |
| Template Docs | Template Engine | `Design/output/templates/` | Count per template type |
| Mockups | Mockup Engine | `Design/output/mockups/` | Count of mockup variants |

### 2. Brand Consistency Signals

Measured by the **Brand Score Tracker** at `Brand/Continuous-Learning/brand_score_tracker.py`:
- Color palette adherence (vs `brand_style.json`)
- Font usage consistency
- Tone/voice match in generated text
- Output file naming convention compliance

### 3. Quality Gate Checks

Each Design engine runs built-in quality checks:

| Engine | Quality Check | Pass Condition |
|--------|--------------|----------------|
| Cover Engine | File exists, dimensions correct | ≥1 cover at standard size |
| Template Engine | PDF renders without errors | File size > 1KB |
| Email Engine | HTML is valid, links resolve | All CTA URLs present |
| Social Engine | Dimensions match platform spec | Width & height match PLATFORMS dict |

## Feedback Flow

```
Design Engine Output
       ↓
Output Saved to Disk (Design/output/*)
       ↓
Coverage Count Written to Analytics Metadata
       ↓
Brand Score Tracker Records Consistency Score
       ↓
Weekly Brand Audit (GHA) Reports Score
       ↓
Analytics Reports Consume Metrics
```

### Automation

The weekly brand audit workflow (`.github/workflows/weekly-brand-audit.yml`) runs every Monday at 09:07 UTC:
1. Executes `brand_score_tracker.py --record`
2. Records scores to `Analytics/brand-score-history.json`
3. Creates GitHub issue if overall score < 70

## Current Status (2026-07-16)

| Metric | Value | Status |
|--------|-------|--------|
| Brand style source | `brand_style.json` | 🟢 Single source of truth |
| Cover Engine | Operational | 🟢 Generates product covers |
| Template Engine | Operational | 🟢 10 template types |
| Email Engine | Operational | 🟢 5 email types (welcome, newsletter, freebie, content, product_launch) |
| Social Engine | Operational | 🟢 8 platform sizes |
| Email Templates Generated | 5/5 | 🟢 Complete |
| Social Templates Generated | 8/8 | 🟢 Complete |
| Brand color loading | Centralized `brand.py` | 🟢 Shared loader |

## Adding New Design Metrics

To add a new Design → Analytics metric:
1. Add the metric to the table in **Section 1** above
2. Update `Brand/Continuous-Learning/brand_score_tracker.py` if it needs a new scoring dimension
3. Add a data collector or script in `Analytics/feedback/` if automated collection is needed
4. Document the data format (JSON schema) in this file

## Related Documents

- `Design/Department/goals.md` — Department goals and KPIs
- `Brand/Continuous-Learning/brand_score_tracker.py` — Brand scoring automation
- `Analytics/overview.md` — Analytics system overview
- `.github/workflows/weekly-brand-audit.yml` — Weekly scoring workflow
