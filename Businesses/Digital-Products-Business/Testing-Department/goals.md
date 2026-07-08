# Testing Department — Goals

> **Purpose:** Strategic and operational goals for quality assurance and testing.
> **Owner:** Testing Department

---

## Strategic Goals

### Goal 1: Pre-Publish Quality Gate
- **Target:** Every published output passes basic quality checks before going live
- **Success Criteria:** Zero customer-facing errors found after publish
- **Measurement:** Post-publish error rate

| Metric | Current | Target | Notes |
|--------|---------|--------|-------|
| Pre-publish checks performed | 0/0 | 100% | Every output tested before publish |
| Post-publish errors | — | 0 | Count of errors discovered by customers |
| Test-to-publish ratio | — | ≥1:1 | At least 1 test per publish |

### Goal 2: Landing Page Integrity
- **Target:** Landing pages are continuously monitored for broken links, form failures, and rendering issues
- **Success Criteria:** Weekly scan with zero critical failures
- **Measurement:** Scan pass rate, time-to-detect failures

| Metric | Current | Target | Notes |
|--------|---------|--------|-------|
| Page scan coverage | 0% | 100% | All landing pages scanned weekly |
| Critical failures detected | — | 0 | Broken links, form failures, 404s |
| Mean time to detect | — | <24h | For critical failures |

### Goal 3: Content Accuracy
- **Target:** All customer-facing content is accurate and consistent
- **Success Criteria:** Zero pricing errors, date errors, or factual claims that cannot be substantiated
- **Measurement:** Accuracy audit pass rate

| Metric | Current | Target | Notes |
|--------|---------|--------|-------|
| Content accuracy score | — | ≥95% | Per monthly audit |
| Pricing consistency | — | 100% | Price matches across all platforms |
| Cross-platform consistency | Not checked | 100% | Same offer reads same everywhere |

### Goal 4: Automated Test Coverage
- **Target:** Repetitive testing tasks are automated where feasible
- **Success Criteria:** Automated checks running on a regular schedule
- **Measurement:** Automated vs. manual test ratio

| Metric | Current | Target | Notes |
|--------|---------|--------|-------|
| Automated checks | 0 | ≥5 | Link checker, form tester, etc. |
| Automated test frequency | Never | Daily/weekly | Per test type |
| Manual test reduction | 0% | 50% | Manual effort reduced by automation |

---

## Operational Goals

| Goal | Frequency | Owner | Success Metric |
|------|-----------|-------|----------------|
| Landing page integrity scan | Weekly | Testing Dept | All pages scanned, results documented |
| Content accuracy audit | Monthly | Testing Dept | ≥95% accuracy score |
| Pre-publish checklist run | Per publish | Testing Dept | Checklist completed before go-live |
| Broken link check | Weekly | Testing Dept | All external links verified |
| Cross-platform consistency check | Monthly | Testing Dept | Same offer consistent everywhere |
| Test script review | Quarterly | Testing Dept | All scripts up to date |
