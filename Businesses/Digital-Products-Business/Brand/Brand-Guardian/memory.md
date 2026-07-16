# Brand Guardian Agent — Memory & Context

> **Purpose:** Persistent context for brand consistency monitoring.
> **Owner:** Brand Guardian Agent
> **Last Updated:** 2026-07-14

---

## Current State

| Metric | Value | Notes |
|--------|-------|-------|
| Overall brand score | **100/100** | ✅ Both quality gates passing |
| Last full audit date | 2026-07-14T06:39 | Automated via brand_score_tracker.py |
| Brand violations found | 0 | — |
| Violations resolved | 0 | — |
| Platforms monitored | 9 | TikTok, YouTube Short, YouTube Long, Instagram, Pinterest, Facebook, Reddit, Quora, Medium, Bluesky |
| Quality Gate #1 (Color) | 100/100 | 0 violations, 35 files scanned |
| Quality Gate #2 (Compliance) | 100/100 | 0 errors, 0 warnings |
| Automated audit schedule | ✅ Active | Weekly GitHub Action (Saturdays 10AM UTC) |
| Last audit report | 2026-07-13 | Phase 2 Department Audit #5 — 24 findings (many now resolved) |

## Brand Reference Summary

| Element | Primary Value |
|---------|---------------|
| Brand name | The Calm Mind Blueprint |
| Primary color | #4A9E8E (Calm Teal) |
| Secondary | #8CBEB2 (Soft Sage) |
| Accent | #E8A87C (Warm Amber) |
| Heading font | Playfair Display |
| Body font | Inter / system sans-serif |
| Voice personality | Warm, science-literate, direct |

## Known Brand Violations

*(None — both quality gates pass at 100/100)*

## Brand Score History

| Date | Overall | Color Validator | Brand Compliance | Source |
|------|---------|----------------|-----------------|--------|
| 2026-07-14 | 100 | 100 | 100 | Automated brand_score_tracker.py |
| 2026-07-14 | 42 | 0 | 83 | Initial measurement (stale scope) |

## Audit Artifacts

| Date | File | Status |
|------|------|--------|
| 2026-07-13 | `brand-audit-2026-07-13.json` | 24 findings — most critical now fixed |
| 2026-07-12 | `brand-audit-2026-07-12.json` | Prior audit |

## Automation Notes

- Weekly audit runs every Saturday at 10:00 UTC via `.github/workflows/weekly-brand-audit.yml`
- Audit runs: color_validator.py → brand_compliance.py → legacy checks → brand_score_tracker --record
- Results uploaded as GitHub Actions artifacts (30-day retention)
- Manual trigger available via workflow_dispatch
