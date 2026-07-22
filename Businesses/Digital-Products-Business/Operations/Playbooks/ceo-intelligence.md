# CEO Intelligence — Department Playbook

> **Purpose:** Operating playbook for CEO Intelligence.
> **Owner:** CEO Dashboard
> **Version:** 1.0.0

## 1. Mission
Generate the CEO Daily Briefing with 30+ metrics every day at 06:00. Provide executive summaries, health dashboards, milestone tracking, and action recommendations to the CEO.

## 2. Responsibilities
- Generate CEO Daily Briefing at 06:00 (mandatory, 30+ metrics)
- Generate CEO Evening Briefing at 23:00
- Produce executive summaries and health dashboards
- Track business milestones and goals
- Generate quarterly business reviews
- Aggregate department reports for executive consumption
- Alert on critical business issues

## 3. Inputs
- Orchestrator status and health data
- Department reports from all 14 departments
- Timeline data (all actions logged)
- Revenue data from Sales
- Analytics data from Analytics
- Learning data from Continuous Learning
- Market intelligence from Research

## 4. Outputs
- CEO Daily Briefing (06:00 mandatory)
- CEO Evening Briefing (23:00)
- Executive dashboards (health, revenue, milestones)
- Alert notifications for critical issues
- Quarterly Business Health Reviews
- Executive recommendations

## 5. Internal Workflows
1. **Daily Briefing Generation** → collect metrics (30+) → format report → validate completeness → publish
2. **Evening Briefing Generation** → end-of-day data → summary → format → publish
3. **Health Dashboard** → aggregate department health → calculate business health → visualize → publish
4. **Milestone Tracking** → load goals → check progress → calculate completion → report

## 6. External Workflows
- Receives data from Orchestrator, Analytics, Sales, and all departments
- Reports to CEO (via dashboard files and CLI)
- Feeds briefing content to Continuous Learning
- Provides business intelligence to Executive Decision

## 7. KPIs
- CEO Briefing delivery time (target: 06:00 daily, never late)
- Metrics per briefing (target: 30+)
- Briefing completeness (target: 100% of required metrics)
- Alert response time
- Report accuracy (validated against source data)

## 8. Agents
- Briefing Generator Agent
- Health Dashboard Agent
- Milestone Tracker Agent
- Alert Dispatcher Agent

## 9. Skills
- Executive reporting
- KPI aggregation and visualization
- Business health scoring
- Milestone and goal tracking
- Alert generation and prioritization
- Data synthesis from distributed sources

## 10. Tools
- `Master-Orchestrator/state.json` (orchestrator state)
- `Master-Orchestrator/departments.json` (department registry)
- `Master-Orchestrator/timeline.json` (action log)
- Report generator (`Production/Business-Reporting/report_generator.py`)
- Analytics data stores

## 11. Memory
- CEO briefing archive (`CEO-Dashboard/`)
- Goal and milestone registry
- Alert history
- KPI trend history
- Executive decision record

## 12. Learning
- Track which metrics drive CEO attention and action
- Identify patterns in business health trends
- Improve briefing format based on feedback
- Learn which alerts predict critical issues
- Report intelligence impact to Continuous Learning

## 13. Reports
- CEO Daily Briefing (06:00 — 30+ metrics)
- CEO Evening Briefing (23:00 — day summary)
- Health Dashboard (per cycle)
- Milestone Tracking Report (weekly)
- Quarterly Business Review
- Ad-hoc executive reports

## 14. Automation Rules
- CEO Daily Briefing generated at 06:00 — NEVER SKIP
- CEO Evening Briefing generated at 23:00
- Briefing must include 30+ metrics minimum
- Missing data sources use last available data (flagged as "estimated")
- Alerts for critical failures generated immediately
- Briefings saved to `CEO-Dashboard/` directory

## 15. Escalation Rules
- Briefing generation failure → retry → use cached data → alert after 3 failures
- Critical metric unavailable → flag as missing → alert
- Health score catastrophic drop → immediate CEO alert
- Multiple department failures → fire immediate CEO alert

## 16. Recovery Rules
- Generation engine failure → retry → use previous day's briefing as fallback
- Data source unavailable → use cached data → flag as estimated
- Report file write error → retry → save to alternate location → alert
- Template corruption → regenerate from default template

## 17. Success Criteria
- CEO Daily Briefing delivered at 06:00 every day
- 30+ metrics in every briefing
- Briefings include revenue, products, content, publishing, health, and recommendations
- All data validated against source systems
- Alerts fire within minutes of critical failures
- Briefings archived and accessible
