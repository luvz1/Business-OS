# Corporate Operating System — Weekly & Monthly Rhythm

> **Purpose:** Weekly and monthly operating rhythm for the Digital Products Business.
> **Owner:** Master Orchestrator (CEO)
> **Version:** 1.0.0
> **Status:** ACTIVE

---

## 1. Weekly Rhythm

Each day has a **primary focus area** that guides Executive Decision priorities, Continuous Learning analysis, and department objectives. All daily operating schedules (publishing, research, production) continue regardless — the focus area adjusts what decisions are made and what data is analyzed.

### Monday — Company Planning

| Aspect | Detail |
|--------|--------|
| **Trigger** | 00:00 Monday — Heavy AI window processes weekend data |
| **Decision Executive** | Set weekly goals, allocate resources, review pipeline |
| **Continuous Learning** | Weekend catch-up analysis (Sat+Sun combined) |
| **Analytics** | Weekly snapshot: 7-day trends, top/bottom performers |
| **CEO Briefing** | Standard 06:00 briefing + weekly preview |
| **Key Activities** | Review all campaign performance from prior week, adjust budgets, review bottlenecks, set weekly revenue target |

### Tuesday — Product Expansion

| Aspect | Detail |
|--------|--------|
| **Trigger** | 05:00 Tuesday — Executive Decision |
| **Decision Executive** | New product approval, product improvements, bundling, pricing changes |
| **Product Factory** | Higher priority for new product generation and existing product iteration |
| **Research** | Deep-dive into product-specific opportunity gaps |
| **Key Activities** | Launch new products from validated research, create bundles, A/B test pricing, iterate on underperformers |

### Wednesday — Content Optimization

| Aspect | Detail |
|--------|--------|
| **Trigger** | 05:00 Wednesday — Executive Decision |
| **Decision Executive** | Content strategy adjustments, topic prioritization, SEO focus |
| **Content Factory** | Review best/worst performing content, fill topic gaps |
| **Continuous Learning** | Content-specific pattern detection |
| **Key Activities** | Update underperforming content, publish SEO-optimized articles, refresh old content, test new content formats |

### Thursday — Marketing Optimization

| Aspect | Detail |
|--------|--------|
| **Trigger** | 05:00 Thursday — Executive Decision |
| **Decision Executive** | Campaign performance review, ad spend adjustments, targeting refinement |
| **Marketing** | Higher priority for campaign management and optimization |
| **Analytics** | Deep-dive: conversion funnels, channel attribution |
| **Key Activities** | Adjust ad campaigns, refine audience targeting, test new channels, optimize landing pages |

### Friday — Revenue Optimization

| Aspect | Detail |
|--------|--------|
| **Trigger** | 05:00 Friday — Executive Decision |
| **Decision Executive** | Sales analysis, upsell/cross-sell opportunities, revenue gap closure |
| **Sales** | Review pricing strategy, bundle performance, discount experiments |
| **Analytics** | Revenue deep-dive: MRR, LTV, churn, cohort analysis |
| **Key Activities** | Optimize pricing, create upsell sequences, test offers, analyze revenue by product/channel |

### Saturday — Competitor Intelligence

| Aspect | Detail |
|--------|--------|
| **Trigger** | 05:00 Saturday — Executive Decision |
| **Decision Executive** | Competitive positioning, market gap identification |
| **Research** | Extended competitor analysis, market sweep across all niches |
| **Continuous Learning** | Competitive pattern detection, threat/opportunity assessment |
| **Key Activities** | Deep competitive research, market positioning analysis, identify new opportunities, monitor competitor moves |

### Sunday — Executive Review

| Aspect | Detail |
|--------|--------|
| **Trigger** | 05:00 Sunday — Executive Decision |
| **Decision Executive** | Department health review, strategy assessment, next week planning |
| **All Departments** | Submit weekly summary to Continuous Learning |
| **Continuous Learning** | Weekly improvement synthesis |
| **CEO Briefing** | Standard briefing + weekly summary (more detailed) |
| **Key Activities** | Review all department KPIs, assess progress toward weekly targets, identify systemic issues, plan Monday's kick-off |

---

## 2. Weekly Schedule — Orchestrator Behavior

| Day | ScheduleEngine Mode | Priority Adjustments |
|-----|-------------------|---------------------|
| Monday | Standard | Planning priority boosted for Executive/Decision/CL |
| Tuesday | Standard | Product Factory priority boosted |
| Wednesday | Standard | Content Factory priority boosted |
| Thursday | Standard | Marketing priority boosted |
| Friday | Standard | Sales priority boosted |
| Saturday | Standard | Research priority boosted |
| Sunday | Standard | CEO Intelligence priority boosted (weekly summary) |

The ScheduleEngine reads `timetable.json` for daily timing. Day-of-week focus is applied via the Executive Decision engine at 05:00.

---

## 3. Monthly Rhythm

### Beginning of Month — Revenue Forecast

| Aspect | Detail |
|--------|--------|
| **When** | 1st of month, 05:00 |
| **Owner** | Executive Decision + Analytics |
| **Activity** | Forecast monthly revenue based on: prior month trends, current momentum, seasonality, pipeline, product launches |
| **Output** | Monthly revenue target, daily profit targets for each day |
| **Integration** | Daily Profit Target mechanism uses this forecast |

### Middle of Month — Business Audit

| Aspect | Detail |
|--------|--------|
| **When** | 15th of month, 05:00 |
| **Owner** | All Departments + Analytics |
| **Activity** | Mid-month health check: department performance, pipeline status, metric trends, budget vs actual |
| **Output** | Mid-month audit report with recommendations |
| **Integration** | Continuous Learning updates business memory with mid-month findings. Executive Decision may adjust strategy. |

### End of Month — Executive Review

| Aspect | Detail |
|--------|--------|
| **When** | Last day of month, 05:00-23:30 |
| **Owner** | All Departments |
| **Activity** | Full review cycle: department reviews, budget review, growth review, strategy updates, next month planning |
| **Outputs** | Monthly department reports, monthly financial summary, growth assessment, strategy update, next month's plan |
| **Integration** | All reports feed into Business Memory. Next month's forecast set. |

---

## 4. Month-end Department Review Process

1. **22:30 (last day)** — Analytics generates month-end KPIs
2. **23:00** — CEO Intelligence generates monthly summary
3. **23:30** — Master Orchestrator finalizes month, triggers month-end processing
4. **00:00-04:00** — Heavy AI processes monthly data: trend analysis, Knowledge Graph updates, embedding regeneration, vector DB optimization
5. **05:00 (1st)** — Executive Decision sets new monthly forecast and daily targets

---

## 5. Quarterly Rhythm

| Period | Focus | Details |
|--------|-------|---------|
| Quarter Start | Strategy Session | Set quarterly goals, major initiatives, resource allocation |
| Mid-Quarter | Progress Check | Review quarter-to-date, adjust trajectory |
| Quarter End | Full Review | Department reviews, financial review, strategic review, next quarter planning |

---

## 6. Holiday & Special Day Handling

| Condition | Behavior |
|-----------|----------|
| Major holiday (Christmas, New Year) | Reduced publishing (maintain 50% schedule). Heavy AI continues. |
| Platform outage | Publishing batch skipped, logged, re-tried at next available slot |
| Revenue spike (2x normal) | EventEngine triggers executive review, may accelerate production |
| Revenue drop (50%+ below target) | EventEngine triggers emergency executive session, reallocates resources |
| Multiple department failures | Escalate to Recovery Engine, reduce publishing load, focus on stabilization |

---

## 7. Orchestrator Integration

The ScheduleEngine reads day-of-week from the system clock to determine weekly focus.

For monthly events, the orchestrator checks:
- `day_of_month == 1` → Monthly forecast mode
- `day_of_month == 15` → Mid-month audit mode
- `is_last_day_of_month()` → Month-end review mode

The daily timetable executes every day regardless of week/month rhythm. The focus areas are **decision-layer adjustments** — what the Executive Decision engine prioritizes, not what runs.

---

## 8. Document Changelog

| Date | Version | Author | Change |
|------|---------|--------|--------|
| 2026-07-21 | 1.0.0 | COS Implementation | Initial Corporate OS weekly/monthly rhythm |

---

*This document integrates with the 24-hour timetable defined in Business-Operating-System.md and the ScheduleEngine in orchestrator.py.*