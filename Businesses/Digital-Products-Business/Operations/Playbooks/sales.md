# Sales — Department Playbook

> **Purpose:** Operating playbook for the Sales Department.
> **Owner:** Sales System
> **Version:** 1.0.0

## 1. Mission
Drive revenue through Gumroad product sales, track all revenue streams, manage product catalog, and provide revenue data to the entire business.

## 2. Responsibilities
- Manage Gumroad product catalog
- Track sales, refunds, and revenue data
- Calculate daily revenue health and profit targets
- Lead tracking and pipeline management
- Customer acquisition metrics
- Daily revenue reporting to Executive Decision
- Product pricing and bundling execution

## 3. Inputs
- Orchestrator dispatch (schedule trigger)
- Products from Product Factory
- Marketing leads from Marketing department
- Pricing decisions from Executive Decision
- Gumroad API data (sales, refunds, customers)

## 4. Outputs
- Sales reports (daily, weekly, monthly)
- Revenue data for Analytics and CEO Briefing
- Revenue health scores
- Product performance metrics
- Customer acquisition cost data
- Pipeline metrics

## 5. Internal Workflows
1. **Revenue Tracking** → query Gumroad → process sales → calculate revenue → update metrics → report
2. **Catalog Management** → receive products → register on Gumroad → set pricing → maintain
3. **Daily Revenue Health** → fetch today's sales → compare to target → calculate health → report
4. **Profit Target Calculation** → load monthly target → calculate daily target → track progress → report gap

## 6. External Workflows
- Receives products from Product Factory
- Receives leads from Marketing
- Reports revenue data to Analytics
- Feeds into CEO Daily Briefing revenue metrics
- Provides revenue data to Executive Decision for profit target
- Passes customer data to Customer Service

## 7. KPIs
- Daily revenue (target: varies by profit target)
- Conversion rate (target: >3%)
- Refund rate (target: <5%)
- Average order value (target: trending up)
- Revenue health score (target: >80)
- Month-to-date revenue vs target

## 8. Agents
- Revenue Tracker Agent
- Gumroad Catalog Manager
- Sales Pipeline Agent
- Profit Target Calculator

## 9. Skills
- Gumroad API integration
- Revenue tracking and reporting
- Product catalog management
- Sales analytics
- Pricing strategy execution
- Customer data management

## 10. Tools
- Gumroad API (sales data, product management)
- Revenue database (`Analytics/revenue/`)
- Sales pipeline tracking
- Profit target calculator

## 11. Memory
- `Sales/` — sales assets and pipeline data
- Product catalog registry (Gumroad mapping)
- Revenue history
- Daily profit target records
- Customer acquisition data

## 12. Learning
- Track which products sell best at which price points
- Identify optimal bundling strategies
- Learn seasonal revenue patterns
- Monitor refund reasons to improve products
- Report sales insights to Continuous Learning

## 13. Reports
- Daily Revenue Report
- Product Performance Report (weekly)
- Revenue Health Report (daily in CEO Briefing)
- Monthly Revenue Summary
- Profit Target Progress Report (daily)

## 14. Automation Rules
- Revenue tracking runs on every cycle
- Gumroad sync runs at 04:30, 13:00, 22:30
- Price changes executed immediately when approved by Executive Decision
- Refund rate threshold alerts at >5%
- Revenue health calculated from real Gumroad data — never hardcoded

## 15. Escalation Rules
- Gumroad API failure → retry with backoff (5s, 15s, 30s) → log → continue
- Revenue tracking mismatch → audit → reconcile → alert
- Catalog sync failure → retry → queue → alert
- Profit target deviation >20% → alert Executive Decision

## 16. Recovery Rules
- API failure → retry 3x → use last known good data → continue
- Data inconsistency → run reconciliation → alert
- Catalog error → revert to previous state → alert
- Sales data loss → reconstruct from Gumroad → alert

## 17. Success Criteria
- Revenue tracked from real Gumroad data every cycle
- Daily profit target calculated and reported
- Revenue health score computed from actual sales
- Product catalog synchronized with Gumroad
- Sales data feeds into CEO Daily Briefing
- Refund rate below 5%
