# Decision Executive — Department Playbook

> **Purpose:** Operating playbook for the Decision Executive.
> **Owner:** Decision System
> **Version:** 1.0.0

## 1. Mission
Make all strategic company decisions based on data. Select niches, products, content, campaigns, pricing, and experiments. Drive the company toward daily revenue targets.

## 2. Responsibilities
- Select products to create from Research opportunities
- Approve pricing changes and bundle decisions
- Choose campaigns and marketing strategies
- Decide content priorities for the day/week
- Set daily profit targets based on revenue forecast
- Approve experiments and A/B tests
- Adjust department priorities based on performance
- Make cross-department resource allocation decisions

## 3. Inputs
- Orchestrator dispatch (schedule trigger)
- Research opportunity reports from Research
- Continuous Learning reports and improvement recommendations
- Department signals and performance data
- Revenue data and profit target status from Sales
- Analytics reports and trend data

## 4. Outputs
- Decision dispatches (product selections, campaign approvals, pricing changes)
- Priority updates for all departments
- Strategic directives for the day/week
- Daily profit target and revenue gap analysis
- Experiment approvals
- Department communication messages (05:30 sync)

## 5. Internal Workflows
1. **Daily Product Selection** → review Research IDs → assess market fit → select products → dispatch
2. **Daily Profit Target** → load monthly forecast → calculate daily target → compare current revenue → assign gap-closing work
3. **Campaign Approval** → review campaign proposal → evaluate ROI → approve/modify/reject → dispatch
4. **Priority Adjustment** → analyze department performance → adjust priorities → dispatch to Orchestrator
5. **Cross-Department Communication** → compile messages → send at 05:30 sync → confirm receipt

## 6. External Workflows
- Receives opportunities from Research
- Sends decisions to Product Factory, Content Factory, Marketing, Publishing
- Receives improvement recommendations from Continuous Learning
- Reports decisions to CEO Intelligence for briefings
- Feeds decision outcomes to Continuous Learning

## 7. KPIs
- Decision accuracy (revenue impact of decisions)
- Decision turnaround time (target: <1 hour from data receipt)
- Daily profit target attainment rate
- Experiment initiation rate (target: 3+ weekly)
- Cross-department communication delivery (target: 05:30 daily)

## 8. Agents
- Product Selection Agent
- Campaign Approver Agent
- Pricing Optimizer Agent
- Priority Manager Agent
- Communication Coordinator Agent
- Daily Profit Target Calculator

## 9. Skills
- Strategic decision-making
- Data-driven prioritization
- Revenue gap analysis
- Campaign ROI evaluation
- Pricing optimization
- Cross-department communication

## 10. Tools
- Research opportunity database
- Revenue data and profit target calculator
- Department priority matrix
- Communication templates

## 11. Memory
- Decision history registry
- Priority adjustment log
- Daily profit target records
- Experiment catalog
- Cross-department communication archive

## 12. Learning
- Track decision outcomes against revenue impact
- Identify which product types generate best ROI
- Learn optimal pricing patterns per category
- Improve campaign approval criteria
- Refine profit target calculation based on historical accuracy
- Report decision outcomes to Continuous Learning

## 13. Reports
- Daily Decision Report (05:00)
- Profit Target Status Report (daily)
- Weekly Decision Outcomes Summary
- Experiment Results Report (per experiment)
- Monthly Strategy Report

## 14. Automation Rules
- Executive decisions made at 05:00 daily
- Product selection based on Research opportunity scores
- Daily profit target calculated at 05:00 from real revenue data
- Campaign proposals reviewed within 1 hour
- Communication sync at 05:30 — never skipped
- Decisions logged with reasoning for audit trail

## 15. Escalation Rules
- Decision engine failure → use previous day's decisions as fallback → alert
- Revenue data unavailable → use forecast → flag decisions → alert
- Critical business opportunity → immediate decision (EventEngine trigger)
- Conflict between department priorities → Orchestrator escalation

## 16. Recovery Rules
- Decision logic error → revert to last good decision state → alert
- Priority matrix corruption → reset to defaults → alert
- Communication sync failure → retry → escalate if persistent
- Profit target calculation error → use fallback algorithm → alert

## 17. Success Criteria
- Daily decisions made by 05:00
- Profit target calculated and gap-closing work assigned
- All departments receive clear directives daily
- 05:30 communication sync completes with all departments
- Decision outcomes improve revenue over time
- Experiments running continuously
