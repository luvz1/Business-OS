# Deliverable 2 — Department Tree

> **Purpose:** Complete 14-department hierarchy with ownership, inputs, outputs, and current state.
> **Deliverable:** 2 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Department Hierarchy

```
Digital-Products-Business
│
├── 01. CEO (Executive)
│   ├── Ownership: Strategy approval, product launch approval, pricing decisions,
│   │   campaign approval, pipeline governance, revenue accountability
│   ├── Receives: strategy_decision.json, executive_report.json, product_spec.json
│   ├── Sends: approved_strategy.json, rejection.json, strategic_direction.json
│   ├── Reports/KPIs: Monthly revenue report, launch success rate, OKR completion
│   ├── Agents: CEO-Agent
│   └── Current State: Agent dir exists but EMPTY scaffold
│
├── 02. Research
│   ├── Ownership: Market intelligence, competitor analysis, buyer psychology,
│   │   evidence stores, topic discovery, audience insights
│   ├── Receives: strategic_direction.json (from CEO)
│   ├── Sends: research_package.json (to Strategy)
│   ├── Reports/KPIs: Intelligence brief freshness, insight quality score
│   ├── Agents: Research-Agent, Comment-Mining-Agent, Competitor-Intelligence-Agent,
│   │   Deep-Research-Agent, Social-Intelligence-Agent, Voice-of-Customer-Agent
│   └── Current State: Agent dir EMPTY. Research sub-agents exist as standalone Python files.
│       Evidence store exists. RIOS documents exist but are bloated (600K+ total).
│
├── 03. Strategy
│   ├── Ownership: Content strategy, product strategy, positioning, roadmap,
│   │   platform strategy, campaign planning, OKR setting
│   ├── Receives: research_package.json (from Research)
│   ├── Sends: strategy_decision.json (to CEO for approval)
│   ├── Reports/KPIs: Strategy execution rate, roadmap adherence
│   ├── Agents: Strategy-Agent, Content-Strategy-Agent
│   └── Current State: No Strategy directory exists. Strategy covered by root-Strategy-Agent.
│
├── 04. Product
│   ├── Ownership: Product definition, product specs, product pipeline,
│   │   pricing recommendations, feature prioritization
│   ├── Receives: approved_strategy.json (from CEO)
│   ├── Sends: product_spec.json (to Design, Marketing)
│   ├── Reports/KPIs: Products in pipeline, time-to-launch, product-market fit score
│   ├── Agents: Product-Agent, Product-Builder-Agent
│   └── Current State: Products/ has 2 files + 8 empty subdirs. 1 planned product.
│       0 launched products. Product-Agent exists at root Agents/.
│
├── 05. Design
│   ├── Ownership: Visual identity, UI/UX design, brand assets, style guides,
│   │   mood boards, design system
│   ├── Receives: product_spec.json (from Product)
│   ├── Sends: design_assets.json (to Marketing, Creative)
│   ├── Reports/KPIs: Design completion rate, brand consistency score
│   ├── Agents: (None currently assigned)
│   └── Current State: No Design directory exists. Brand_style.json at root.
│
├── 06. Marketing
│   ├── Ownership: Campaign planning, audience targeting, platform strategy,
│   │   messaging, hashtag strategy, traffic generation
│   ├── Receives: design_assets.json (from Design), product_spec.json (from Product)
│   ├── Sends: campaign_brief.json (to Creative)
│   ├── Reports/KPIs: Campaign performance, CPM, CTR, conversion rate
│   ├── Agents: Marketing-Agent, Revenue-Agent
│   └── Current State: Marketing/ has overview.md + 12 platform platform dirs.
│       Each platform has 10 empty subdirs (scaffolds only). Revenue-Agent exists.
│
├── 07. Creative
│   ├── Ownership: Hooks, scripts, storyboards, visual concepts, video direction,
│   │   audio direction, retention strategy
│   ├── Receives: campaign_brief.json (from Marketing)
│   ├── Sends: creative_assets.json (to Production)
│   ├── Reports/KPIs: Hook performance, creative output volume, quality score
│   ├── Agents: Content-Agent, Content-Writing-Agent
│   └── Current State: Creative/ has 16 .py files + 2 .md docs. Pipeline.py and bridge.py
│       are documented but MISSING. Hook director, script writer, style system all exist.
│
├── 08. Production
│   ├── Ownership: Content Factory pipeline, video rendering, asset generation,
│   │   quality gating, platform optimization, offer injection
│   ├── Receives: creative_assets.json (from Creative)
│   ├── Sends: production_output.json (to Publishing)
│   ├── Reports/KPIs: Pipeline throughput, quality gate scores, render success rate
│   ├── Agents: (Covered by pipeline code — no dedicated agent dir)
│   └── Current State: Production/Content-Factory/ has 13 .py files — the active pipeline.
│       Production/MoneyPrinterTurbo/ (28 files), Production/ViMax/ (45 files).
│
├── 09. Publishing
│   ├── Ownership: Platform publishing, scheduling, cross-post coordination,
│   │   WoopSocial integration, Playwright automation, post verification
│   ├── Receives: production_output.json (from Production)
│   ├── Sends: publish_result.json (to Sales, Analytics)
│   ├── Reports/KPIs: Published count, publish success rate, platform distribution
│   ├── Agents: Multi-Platform-Publishing-Agent, Daily-Report-Agent
│   └── Current State: Publishing/ has 8 doc files. Publishing bridges exist in both
│       content_package/publisher.py and Content-Factory/publishing_bridge.py.
│
├── 10. Sales
│   ├── Ownership: Conversion optimization, Gumroad management, offer delivery,
│   │   sales analytics, revenue tracking, affiliate management
│   ├── Receives: publish_result.json (from Publishing)
│   ├── Sends: sales_report.json (to Customer)
│   ├── Reports/KPIs: Revenue, conversion rate, AOV, refund rate
│   ├── Agents: Sales-Agent
│   └── Current State: Sales/ has 1 overview.md only. 0 sales. No pipelines, no CRM.
│
├── 11. Customer
│   ├── Ownership: Customer support, onboarding, retention, feedback collection,
│   │   community management, email sequences
│   ├── Receives: sales_report.json (from Sales)
│   ├── Sends: feedback.json (to Analytics)
│   ├── Reports/KPIs: Support response time, CSAT, retention rate, churn
│   ├── Agents: Support-Agent
│   └── Current State: No Customer directory. Support-Agent dir exists but EMPTY.
│       Deploy/capture-email.js has nurture sequences built but not live.
│
├── 12. Analytics
│   ├── Ownership: Performance metrics, attribution modeling, content analytics,
│   │   social analytics, revenue analytics, KPI tracking
│   ├── Receives: feedback.json (from Customer), raw data from dashboards/MCPs
│   ├── Sends: analytics_report.json (to Reporting)
│   ├── Reports/KPIs: Dashboard freshness, data accuracy, alert coverage
│   ├── Agents: Analytics-Agent, Finance-Agent
│   └── Current State: Analytics/ has live-metrics.json, kpi-*.json, revenue data.
│       Analytics-Agent dir exists but EMPTY. Revenue attribution defined but never exercised.
│
├── 13. Reporting
│   ├── Ownership: Daily reports, weekly reviews, executive summaries,
│   │   email reports, audit reports, verification reports
│   ├── Receives: analytics_report.json (from Analytics)
│   ├── Sends: executive_report.json (to CEO)
│   ├── Reports/KPIs: Report delivery rate, data completeness
│   ├── Agents: Daily-Report-Agent
│   └── Current State: Reports/ has 33 files (15 email reports + 10 .md reports + subdirs).
│       Reports are being generated daily. Overview says "not generating" — stale.
│
├── 14. Operations
│   ├── Ownership: Daily automation, queue management, scheduling, script execution,
│   │   cron jobs, deployment, infrastructure management
│   ├── Receives: strategic_direction.json (cross-cutting)
│   ├── Sends: execution_log.json, queue_status.json (cross-cutting)
│   ├── Reports/KPIs: Automation success rate, queue throughput, system uptime
│   ├── Agents: Operations-Agent, Automation-Agent
│   └── Current State: Operations/ has overview.md. Root Python scripts (daily_automation.py,
│       automation-content-publisher.py, etc.) should be IN Operations/.
│
└── 15. Maintenance
    ├── Ownership: Cleanup, stale content removal, log rotation, temp file purge,
    │   content refresh, code health, duplicate detection
    ├── Receives: (system-triggered — periodic)
    ├── Sends: maintenance_report.json (to Operations)
    ├── Reports/KPIs: Storage freed, stale artifacts removed, code health score
    ├── Agents: (None currently — cleanup_agent.py in Content-Factory handles this)
    └── Current State: No Maintenance directory. Cleanup agent exists as step 12 of pipeline.
```

---

## File Mapping: Current Dirs → New Departments

| Current Directory | Target Department | Action |
|-------------------|-------------------|--------|
| `Agents/` (8 subdirs) | Per department | Move agents files INTO their respective department |
| `Content/` | Marketing | Content templates, editorial calendar, generated content |
| `Creative/` | Creative | Keep — direct mapping |
| `Production/Content-Factory/` | Production | Keep — active pipeline |
| `Production/MoneyPrinterTurbo/` | Production | Keep — video production tool |
| `Production/ViMax/` | Production | Keep — production tool |
| `Publishing/` | Publishing | Keep — direct mapping |
| `Marketing/` | Marketing | Keep — currently has 12 platform scaffold dirs |
| `Sales/` | Sales | Keep — currently has 1 overview.md |
| `Revenue/` | Sales | Merge into Sales — revenue is a sales function |
| `Offer/` | Sales | Merge into Sales — offers are sales assets |
| `Products/` | Product | Keep — product definitions |
| `Deploy/` | Operations | Move — deployment is an operations function |
| `Intelligence/` | Research | Merge — intelligence is research output |
| `Queue/` | Operations | Keep — queue management |
| `Scripts/` (business-level) | Operations | Move — scripts are operational |
| `Research/` | Research | Keep — research output and evidence stores |
| `Memory/` | Operations | Move — business memory is operational state |
| `SOPs/` | Operations | Keep — SOPs are cross-cutting operational docs |
| `Reports/` | Reporting | Keep — direct mapping |
| `Analytics/` | Analytics | Keep — direct mapping |
| `content_package/` | Production | Merge into Content-Factory |
| `content_pipeline/` | Production | Merge into Content-Factory |
| `content_pool/` | Production | Merge into Content-Factory data |
| `Landing-Page/` | Marketing | Create for landing page assets |
| `Gumroad/` | Sales | Create for Gumroad integration |
| `Customer/` | Customer | Create — currently missing |
| `Design/` | Design | Create — currently missing |
| `Strategy/` | Strategy | Create — currently missing |
| `Maintenance/` | Maintenance | Create — currently missing |
