# Testing Department — Tools & Capabilities

> **Purpose:** Testing methods, automation scripts, and quality validation tools.
> **Owner:** Testing Department

---

## Testing Capabilities

| Capability | Description | Tool/Method |
|------------|-------------|-------------|
| **Link Validation** | Check all external and internal links for 404s, redirects, and broken anchors | Web fetch, browser automation |
| **Form Testing** | Submit forms with valid/invalid data, verify success/error states | Browser automation |
| **CTA Verification** | Verify CTAs link to correct destinations and display correct text | Page snapshot, browser |
| **Page Rendering Check** | Verify key page elements load (hero, CTA, sections, footer) | Browser snapshot |
| **Content Accuracy** | Cross-check prices, dates, claims against source data | Manual + automated comparison |
| **Cross-Platform Consistency** | Compare same offer across different platforms | Content comparison |
| **Spelling & Grammar** | Basic text quality checks | Automated text scanning |
| **Email Rendering** | Verify email formatting, links, and deliverability | Email testing (future) |

## Data Inputs

| Source | Data Provided | Frequency | Department |
|--------|--------------|-----------|------------|
| Landing Page Intelligence | Page URLs, traffic data | Weekly | Landing-Page-Intelligence |
| Gumroad Intelligence | Product page URLs | Weekly | Gumroad-Intelligence |
| Design Department | Expected page structure, component specs | On demand | Design |
| Content-Agent | Published content for accuracy checks | Per publish | Content-Agent |
| Multi-Platform-Publishing-Agent | Cross-platform content | Per publish | Multi-Platform-Publishing-Agent |

## Test Types

| Test Type | When Run | Duration | Pass Criteria |
|-----------|----------|----------|---------------|
| **Pre-Publish Quick Check** | Before any output goes live | <5 min | All critical checks pass |
| **Weekly Integrity Scan** | Every Monday | <30 min | Zero critical failures |
| **Monthly Content Audit** | First week of month | <2 hours | ≥95% accuracy score |
| **Cross-Platform Sync Check** | Monthly | <1 hour | All platforms consistent |

## Outputs

| Output | Format | Recipient | Trigger |
|--------|--------|-----------|---------|
| Pre-Publish Test Report | JSON | Publishing department + Executive Decision | Per publish |
| Weekly Integrity Report | JSON | Business Intelligence + Executive Decision | Weekly |
| Content Accuracy Report | JSON | Business Intelligence + Content-Agent | Monthly |
| Test Failure Alert | JSON | Relevant department + Executive Decision | On failure |

## Schema References

| Schema | Location |
|--------|----------|
| Test Report | `schemas/test-report.json` |
| Integrity Scan | `schemas/integrity-scan.json` |
