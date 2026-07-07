# Reports Department — Report Types

> **Purpose:** Complete specification of all 17 report types across the Digital-Products-Business.
> **Owner:** Reports Department
> **Status:** ✅ Framework defined

---

## Report Inventory

| # | Report | Status | Department | Files Location |
|---|--------|--------|------------|----------------|
| 1 | Research Report | 📋 Defined | Research | `Reports/Research-Reports/` |
| 2 | Strategy Report | 📋 Defined | Strategy | `Reports/Strategy-Reports/` |
| 3 | Product Factory Report | 📋 Defined | Product | `Reports/Product-Reports/` |
| 4 | Design Report | 📋 Defined | Design | `Reports/Content-Reports/` |
| 5 | Brand Report | 📋 Defined | Brand | `Reports/Marketing-Reports/` |
| 6 | Production Report | 📋 Defined | Production | `Reports/Performance-Reports/` |
| 7 | Publishing Report | 📋 Defined | Publishing | `Reports/Platform-Reports/` |
| 8 | Website Report | 📋 Defined | Operations | `Reports/Engineering-Reports/` |
| 9 | SEO Report | 📋 Defined | Marketing | `Reports/Marketing-Reports/` |
| 10 | Sales Report | 📋 Defined | Sales | `Reports/Sales-Reports/` |
| 11 | Customer Report | 📋 Defined | Customer | `Reports/Customer-Success-Reports/` |
| 12 | Competitor Report | 📋 Defined | Sales | `Reports/Sales-Reports/` |
| 13 | Maintenance Report | 📋 Defined | Operations | `Reports/Engineering-Reports/` |
| 14 | Operations Report | 📋 Defined | Operations | `Reports/Business-Reports/` |
| 15 | Finance Report | 📋 Defined | Finance | `Reports/Finance-Reports/` |
| 16 | Revenue Report | 🟡 Partial | Finance | `Analytics/revenue/` |
| 17 | CEO Daily Report | 🟡 Partial | CEO | `Reports/Executive-Reports/` |

---

## Report Template

Every report MUST include:

```markdown
# {Report Type} Report
> Date: YYYY-MM-DD
> Period: {Start} → {End}

## Health
{Green/Yellow/Red status indicator with key metric}

## KPIs
| Metric | Value | Change | Target |
|--------|-------|--------|--------|
| {KPI} | {Value} | {Δ} | {Target} |

## Problems
1. {Problem} — {Severity: HIGH/MED/LOW} — {Recommended action}

## Recommendations
1. {Action} — {Rationale} — {Priority: P0-P3}

## Actions Taken
- [ ] {Action} — {Owner}
- [ ] {Action} — {Owner}

## Evidence
{Data sources, file references, API snapshots}
```

---

## Report Specifications

### 1. Research Report
**Department:** Research | **Frequency:** Weekly
**Contents:** Market trends, keyword opportunities, audience insights
**Sources:** `Research/Trends/`, `Research/Keywords/`, `Research/audience-insights/`
**Key Outputs:** Trending topics, content opportunities, audience language shifts

### 2. Strategy Report
**Department:** Strategy | **Frequency:** Weekly
**Contents:** Strategic direction, goal progress, pivot recommendations
**Sources:** `Strategy/Goals/`, `Strategy/Docs/`
**Key Outputs:** Strategic initiatives, resource allocation recommendations

### 3. Product Factory Report
**Department:** Product | **Frequency:** Weekly
**Contents:** Pipeline status, new product decisions, quality gate results
**Sources:** `Products/Decisions/`, `Products/Factory/`, `Products/Reports/`
**Key Outputs:** Product creation decisions, quality scores, launch status

### 4. Design Report
**Department:** Design | **Frequency:** As needed
**Contents:** Asset creation, brand consistency checks, design updates
**Sources:** `Design/Department/`, `Brand/guidelines/`
**Key Outputs:** New design assets, brand compliance score

### 5. Brand Report
**Department:** Brand | **Frequency:** Monthly
**Contents:** Brand consistency audit, guideline compliance, gaps
**Sources:** `Brand/memory.md`, cross-platform brand spot-check
**Key Outputs:** Brand consistency score, gap remediation plan

### 6. Production Report
**Department:** Production | **Frequency:** Daily
**Contents:** Content production output, quality scores, pipeline health
**Sources:** `Production/Content-Factory/output/`, `Production/Production-Reporting/`
**Key Outputs:** Assets produced, quality scores, error log

### 7. Publishing Report
**Department:** Publishing | **Frequency:** Daily
**Contents:** Published content, platform delivery status, errors
**Sources:** `Publishing/Logs/`, WoopSocial API
**Key Outputs:** Posts published by platform, delivery failures

### 8. Website Report
**Department:** Operations | **Frequency:** Weekly
**Contents:** Landing page performance, uptime, traffic analytics
**Sources:** Netlify analytics, `Operations/Deploy/`
**Key Outputs:** Visitor stats, page speed, conversion rate

### 9. SEO Report
**Department:** Marketing | **Frequency:** Monthly
**Contents:** Search visibility, keyword rankings, backlinks
**Sources:** GSC (Google Search Console), `Analytics/GSC/`
**Key Outputs:** Impressions, clicks, CTR, position by query

### 10. Sales Report
**Department:** Sales | **Frequency:** Weekly
**Contents:** Sales performance, channel attribution, conversion metrics
**Sources:** `Sales/Revenue/`, `Analytics/revenue/`
**Key Outputs:** Revenue by channel, conversion rate, AOV

### 11. Customer Report
**Department:** Customer | **Frequency:** Weekly
**Contents:** Support tickets, feedback, satisfaction, retention
**Sources:** `Customer/Tickets/`, `Customer/Feedback/`
**Key Outputs:** Ticket volume, response time, common issues

### 12. Competitor Report
**Department:** Sales | **Frequency:** Weekly
**Contents:** Competitor moves, pricing changes, new entrants
**Sources:** `Sales/Competitor-Intelligence/`, `Research/Competitors/`
**Key Outputs:** Competitive threats, opportunities, pricing analysis

### 13. Maintenance Report
**Department:** Operations | **Frequency:** Monthly
**Contents:** System health, dependency updates, technical debt
**Sources:** `Operations/Monitoring/`, `Operations/Logs/`
**Key Outputs:** System status, pending updates, incidents

### 14. Operations Report
**Department:** Operations | **Frequency:** Daily
**Contents:** Daily operations summary, task completion, issues
**Sources:** `Operations/Output/`, `Operations/Reports/`
**Key Outputs:** Tasks completed, operations health, issues log

### 15. Finance Report
**Department:** Finance | **Frequency:** Weekly
**Contents:** Revenue, expenses, profitability, cash flow
**Sources:** `Analytics/revenue/`, Gumroad API
**Key Outputs:** Revenue, refunds, net income, run rate

### 16. Revenue Report
**Department:** Finance | **Frequency:** Daily
**Contents:** Daily revenue, sales by product, trends
**Sources:** `Analytics/revenue/latest-revenue.json`, Gumroad API
**Key Outputs:** Revenue by product, daily trend, AOV

### 17. CEO Daily Report
**Department:** CEO | **Frequency:** Daily
**Contents:** Executive summary — key metrics, alerts, recommendations
**Sources:** All other reports synthesized
**Key Outputs:** One-page summary, key decisions needed

---

## Generation Schedule

| # | Report | Automation | Current Mechanism |
|---|--------|-----------|-------------------|
| 1-5 | Strategic reports | Manual | Documentation |
| 6 | Production Report | 🟡 Partial | Production Reporter generates files |
| 7 | Publishing Report | 🔴 Manual | Log files only |
| 8 | Website Report | 🔴 Manual | Netlify dashboard |
| 9 | SEO Report | ✅ Automated | GSC MCP tools available |
| 10-12 | Sales reports | 🔴 Manual | Awaiting sales data |
| 13-14 | Ops reports | 🟡 Partial | Orchestrator logs |
| 15 | Finance Report | 🔴 Manual | No revenue yet |
| 16 | Revenue Report | 🟡 Partial | Stub files generated |
| 17 | CEO Daily | 🟡 Partial | `Analytics/live-metrics.json` |
