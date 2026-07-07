# Reports

> **Purpose:** Business reporting — daily, weekly, and monthly performance reports.
> **Owner:** Operations Agent / Analytics Agent
> **Status:** 🟡 Initialized
> **Last Standardized:** 2026-07-05

---

## Directory Structure

| Directory | Contents | Status |
|-----------|----------|--------|
| `Analytics-Reports/` | Analytics performance reports | Empty — no reports generated yet |
| `Audit-Reports/` | Architecture audits, phase reports, restructure reports | Active (6 reports) |
| `Business-Reports/` | Index (README only) — pointer to specialized report dirs | Index only |
| `Content-Reports/` | Content performance reports | Empty — no reports generated yet |
| `Customer-Success-Reports/` | Daily customer success reports | Active (17 reports) |
| `Daily-Reports/` | Daily operational reports | Active (17 reports) |
| `Engineering-Reports/` | Migration and implementation reports | Active (2 reports) |
| `Executive-Reports/` | Executive daily summaries | Active (2 reports) |
| `Finance-Reports/` | Finance and revenue reports | Active (2 reports) |
| `Marketing-Reports/` | Marketing reports and email reports | Active (Email-Reports sub-dir + files) |
| `Performance-Reports/` | Daily performance reviews (MD + JSON) | Active (17 MD + 1 JSON) |
| `Platform-Reports/` | Platform-specific performance | Empty — no reports generated yet |
| `Product-Reports/` | Weekly product reviews | Active (3 reports) |
| `Research-Reports/` | Daily research briefs | Active (17 reports) |
| `Sales-Reports/` | Daily sales reports | Active (17 reports) |
| `Strategy-Reports/` | Daily strategy briefs | Active (17 reports) |
| `Verification-Reports/` | Pipeline and system verification reports | Active (2 reports + screenshots) |

## Report Format

Every report should include:
1. Period covered
2. Key metrics with comparison to prior period
3. Wins and losses
4. Blockers and risks
5. Action items for next period

## Report Schema

All structured JSON reports SHOULD conform to `schemas/report_schema_v1.json` which defines 14 report types across 15 departments.
