# Deliverable 6 — Department Responsibilities

> **Purpose:** Complete responsibility definitions for all 15 departments (14 + CEO).
> **Deliverable:** 6 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## CEO — Executive

| Field | Definition |
|-------|-----------|
| **Mission** | Provide strategic direction, approve major decisions, enforce governance, drive revenue accountability |
| **Owns** | approval.json, strategic_direction.json, OKR signoff, revenue targets |
| **Receives From** | Strategy (strategy_decision.json), Reporting (executive_report.json) |
| **Sends To** | All departments (approved_strategy.json, rejection.json, strategic_direction.json) |
| **KPIs** | Revenue, profit, team velocity, OKR completion rate |
| **Agents** | CEO-Agent |
| **Current State** | CEO-Agent directory exists but is EMPTY. No CEO approval mechanism exists. |
| **Requires Phase 2** | Approval workflow, executive dashboard, strategic direction engine |

---

## Research

| Field | Definition |
|-------|-----------|
| **Mission** | Gather market intelligence, analyze competitors, understand buyer psychology, provide evidence-based insights |
| **Owns** | research_package.json, evidence stores, intelligence briefs, topic research |
| **Receives From** | CEO (strategic_direction.json — research priorities) |
| **Sends To** | Strategy (research_package.json) |
| **KPIs** | Insight quality, intelligence freshness, research-to-strategy conversion rate |
| **Agents** | Research-Agent, Comment-Mining-Agent, Competitor-Intelligence-Agent, Deep-Research-Agent, Social-Intelligence-Agent, Voice-of-Customer-Agent |
| **Current State** | 6 sub-agents have agent.py code. Evidence store (186K JSON) exists. RIOS documents exist but are bloated (6 files, ~600K total). Research-Agent directory is EMPTY scaffold. |
| **Requires Phase 2** | Consolidate sub-agents, slim RIOS docs, implement research_package.json output |

---

## Strategy

| Field | Definition |
|-------|-----------|
| **Mission** | Translate research into actionable strategy — content strategy, product strategy, positioning, roadmap |
| **Owns** | strategy_decision.json, content calendar strategy, product roadmap, platform strategy |
| **Receives From** | Research (research_package.json), CEO (strategic_direction.json) |
| **Sends To** | CEO (strategy_decision.json — for approval), Product, Marketing |
| **KPIs** | Strategy execution rate, roadmap adherence, content performance vs targets |
| **Agents** | Strategy-Agent, Content-Strategy-Agent |
| **Current State** | No Strategy directory exists at business level. Agents exist at root (memory.md only). Strategy is informally handled in pipeline inline. |
| **Requires Phase 2** | Create Strategy department dir, implement strategy_decision.json output |

---

## Product

| Field | Definition |
|-------|-----------|
| **Mission** | Define and manage product lifecycle — from concept through launch to iteration |
| **Owns** | product_spec.json, product pipeline, product definitions, pricing recommendations |
| **Receives From** | CEO (approved_strategy.json), Strategy |
| **Sends To** | Design (product_spec.json), Marketing |
| **KPIs** | Products in pipeline, time-to-launch, product-market fit, revenue per product |
| **Agents** | Product-Agent, Product-Builder-Agent |
| **Current State** | Products/ has 2 files (overview.md, calm-mind-blueprint.md). 8 subdirectories ALL EMPTY. 1 product (pre-launch, $19). 0 products launched. Product-Agent exists at root (memory.md only). |
| **Requires Phase 2** | Populate Active/ with launched products, implement product_spec.json output, fill product pipeline |

---

## Design

| Field | Definition |
|-------|-----------|
| **Mission** | Create and maintain visual identity, brand assets, design system, product designs |
| **Owns** | design_assets.json, brand style guide, visual identity, design system |
| **Receives From** | Product (product_spec.json), CEO (approved_strategy.json) |
| **Sends To** | Marketing (design_assets.json), Creative |
| **KPIs** | Design completion rate, brand consistency score, asset reuse rate |
| **Agents** | *(None — new agent required)* |
| **Current State** | ❌ MISSING DEPARTMENT. No Design directory exists. brand_style.json exists at root (13KB) — should be under Design. No design agent assigned. |
| **Requires Phase 2** | Create Design department dir, create Design agent, move brand_style.json, implement design_assets.json |

---

## Marketing

| Field | Definition |
|-------|-----------|
| **Mission** | Plan and execute marketing campaigns, manage platform presence, drive traffic, optimize conversion |
| **Owns** | campaign_brief.json, platform strategy, audience targeting, hashtag strategy, traffic metrics |
| **Receives From** | Design (design_assets.json), Product (product_spec.json) |
| **Sends To** | Creative (campaign_brief.json) |
| **KPIs** | Campaign reach, CPM, CTR, conversion rate, follower growth, traffic by source |
| **Agents** | Marketing-Agent, Revenue-Agent |
| **Current State** | Marketing/ has overview.md + 12 platform subdirs. Each platform has 10 EMPTY subdirs (Analytics, Audience, Content, Hooks, Media, Memory, Publisher, Research, Scripts, SOPs). Only 1 strategy.md per platform. Revenue-Agent exists at root (memory.md). No campaign management system exists. |
| **Requires Phase 2** | Consolidate platform structure, implement campaign_brief.json, populate platform configs, build Marketing dashboard |

---

## Creative

| Field | Definition |
|-------|-----------|
| **Mission** | Generate high-impact hooks, scripts, storyboards, visual concepts, and retention-optimized creative |
| **Owns** | creative_assets.json, hook library, script library, storyboard library, visual styles |
| **Receives From** | Marketing (campaign_brief.json) |
| **Sends To** | Production (creative_assets.json) |
| **KPIs** | Hook performance score, script quality (quality gate), creative output volume, retention score |
| **Agents** | Content-Agent, Content-Writing-Agent |
| **Current State** | ✅ Most complete department. Creative/ has 16 .py files + 2 .md docs. Hook director, script writing, style system, storyboarding all exist. BUT Creative/pipeline.py and bridge.py are MISSING (documented but not created). 16 files actively used by Content-Factory. |
| **Requires Phase 2** | Implement Creative/pipeline.py and bridge.py (or remove docs), implement creative_assets.json output |

---

## Production

| Field | Definition |
|-------|-----------|
| **Mission** | Execute the Content Factory pipeline — transform creative briefs into production-ready, quality-gated, platform-optimized content |
| **Owns** | Content Factory pipeline, production_output.json, video rendering, asset generation, quality gate |
| **Receives From** | Creative (creative_assets.json) |
| **Sends To** | Publishing (production_output.json) |
| **KPIs** | Pipeline throughput, quality gate pass rate (target ≥8.0), render success rate, time-to-production |
| **Agents** | *(Covered by pipeline code — no dedicated agent dir)* |
| **Current State** | ✅ Most operational. Content-Factory has 13 .py files. 12-step pipeline verified end-to-end (8.60/10 quality). MoneyPrinterTurbo (28 files), ViMax (45 files) available as render tools. BUT: content_package (16 files), content_pipeline (7 files) are parallel codebases needing consolidation. content_pools duplicated. |
| **Requires Phase 2** | Consolidate content_package/ and content_pipeline/ into Content-Factory, unify content_pools, merge renderers, clean up codebase |

---

## Publishing

| Field | Definition |
|-------|-----------|
| **Mission** | Publish content to all platforms via WoopSocial and Playwright, manage scheduling, verify publishes |
| **Owns** | publish_result.json, cross-platform schedule, posting logs, platform account configs |
| **Receives From** | Production (production_output.json) |
| **Sends To** | Sales (publish_result.json), Analytics |
| **KPIs** | Published count, publish success rate, platform distribution, schedule adherence |
| **Agents** | Multi-Platform-Publishing-Agent, Daily-Report-Agent |
| **Current State** | Publishing/ has 8 doc files. WoopSocial connected for TikTok/IG/Pinterest. Playwright scripts for Reddit/Quora/Bluesky/Medium. Publishing bridges in content_package/publisher.py and Content-Factory/publishing_bridge.py. Publishing logs exist. BUT: actual LIVE publishing has NOT happened (verified by live-posting-verification.md). |
| **Requires Phase 2** | Implement first live publishes, consolidate publisher code, implement publish_result.json |

---

## Sales

| Field | Definition |
|-------|-----------|
| **Mission** | Drive conversions, manage Gumroad presence, track revenue, optimize sales funnel |
| **Owns** | sales_report.json, Gumroad integration, offer delivery, revenue analytics, conversion optimization |
| **Receives From** | Publishing (publish_result.json) |
| **Sends To** | Customer (sales_report.json) |
| **KPIs** | Revenue ($3K/mo target), conversion rate (2-5%), AOV ($19), refund rate (<5%), CPA ($17.10 breakeven) |
| **Agents** | Sales-Agent |
| **Current State** | ❌ NO IMPLEMENTATION. Sales/ has 1 overview.md only. 0 sales. Revenue/ has attribution model and forecasts but $0 actual. Gumroad API not integrated. Offer/ has strong messaging (OFFER.md, hooks.json, messaging.md, objections.md) — most solid sales asset. |
| **Requires Phase 2** | Merge Revenue/ and Offer/ into Sales, implement Gumroad API integration, implement sales_report.json, build sales dashboard |

---

## Customer

| Field | Definition |
|-------|-----------|
| **Mission** | Support customers, onboard new buyers, drive retention, collect feedback, manage community |
| **Owns** | feedback.json, support responses, customer data, retention sequences, community |
| **Receives From** | Sales (sales_report.json — customer details) |
| **Sends To** | Analytics (feedback.json) |
| **KPIs** | Support response time, CSAT score, retention rate, churn rate, upsell rate |
| **Agents** | Support-Agent |
| **Current State** | ❌ MISSING DEPARTMENT. No Customer directory exists. Support-Agent dir exists but is EMPTY scaffold. Deploy/capture-email.js has email nurture sequences (welcome at 24h, nurture at 72h, sales at 168h) but are NOT live (no subscribers). Resend API configured. |
| **Requires Phase 2** | Create Customer department dir, populate Support-Agent, implement feedback.json, activate email sequences |

---

## Analytics

| Field | Definition |
|-------|-----------|
| **Mission** | Track performance, measure attribution, maintain dashboards, provide data-driven insights |
| **Owns** | analytics_report.json, KPI dashboards, attribution modeling, performance data, revenue analytics |
| **Receives From** | Customer (feedback.json), Publishing (publish_result.json), automated data sources |
| **Sends To** | Reporting (analytics_report.json) |
| **KPIs** | Dashboard freshness, data accuracy, alert coverage, report generation reliability |
| **Agents** | Analytics-Agent, Finance-Agent |
| **Current State** | Analytics/ has live-metrics.json, kpi-*.json, revenue/latest-revenue.json. Finance-Agent exists (memory.md only). Analytics-Agent dir exists but EMPTY. D-rated per DEPARTMENT-BOUNDARY-AUDIT (measures API upload success, not engagement). GSC 401 error. |
| **Requires Phase 2** | Fix GSC auth, populate Analytics-Agent, implement analytics_report.json, build proper KPI dashboards |

---

## Reporting

| Field | Definition |
|-------|-----------|
| **Mission** | Generate daily, weekly, monthly reports for all stakeholders |
| **Owns** | executive_report.json, daily email reports, weekly reviews, audit reports, verification reports |
| **Receives From** | Analytics (analytics_report.json), Operations (execution_log.json) |
| **Sends To** | CEO (executive_report.json) |
| **KPIs** | Report delivery rate, report freshness, data completeness |
| **Agents** | Daily-Report-Agent |
| **Current State** | ✅ ACTIVE. Reports/ has 33 files — 15 daily email reports (Jun 20-Jul 4), 10 markdown reports. Reports are generated daily. Overview says "not generating" — STALE (dated Jun 22). Reports include detailed audits (full-system-audit-34KB, revenue-acceleration-audit-29KB, phase-8-report, verification-reports). |
| **Requires Phase 2** | Update overview.md, implement executive_report.json, standardize report format |

---

## Operations

| Field | Definition |
|-------|-----------|
| **Mission** | Run daily automations, manage queues, deploy infrastructure, execute scripts, coordinate operations |
| **Owns** | execution_log.json, queue_status.json, automation schedules, deployments, system health |
| **Receives From** | CEO (strategic_direction.json — priorities) |
| **Sends To** | All departments (queue_status.json, execution_log.json) |
| **KPIs** | Automation success rate, queue throughput, deployment success, system uptime |
| **Agents** | Operations-Agent, Automation-Agent |
| **Current State** | Operations/ has overview.md only. Root Python scripts (daily_automation.py 528 lines, automation-content-publisher.py 524 lines, daily_content.py, automation-playwright.py) should be IN Operations. Queue/ has 48 day dirs with 3,443 files — naming chaos (3 naming conventions). Deploy/ has Netlify deployed. Operations-Agent dir exists (memory.md only). |
| **Requires Phase 2** | Move root scripts into Operations, implement queue_status.json, fix queue naming, implement execution_log.json |

---

## Maintenance

| Field | Definition |
|-------|-----------|
| **Mission** | Periodic cleanup, stale content removal, log rotation, temp file purge, code health, duplicate detection |
| **Owns** | maintenance_report.json, cleanup schedules, code health metrics, storage optimization |
| **Receives From** | System-triggered (periodic sweeps, on-demand requests) |
| **Sends To** | Operations (maintenance_report.json) |
| **KPIs** | Storage freed per run, stale artifacts removed, code health score, duplicate count |
| **Agents** | *(None — cleanup_agent.py in Content-Factory pipeline)* |
| **Current State** | ❌ MISSING DEPARTMENT. No Maintenance directory exists. Pipeline step 12 (cleanup_agent.py) handles some cleanup but is inside Production pipeline, not a standalone department function. Nested duplicate business (Businesses/Digital-Products-Business/Businesses/) is a maintenance issue. 43 PNG screenshots at root need cleanup. |
| **Requires Phase 2** | Create Maintenance department dir, implement maintenance_report.json, expand cleanup scope beyond pipeline step 12 |
