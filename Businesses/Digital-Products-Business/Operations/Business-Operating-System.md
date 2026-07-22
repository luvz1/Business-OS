# Business Operating System (BOS) — Digital Products Business

> **Purpose:** Master operating document for the autonomous Digital Products Business.
> **Owner:** Master Orchestrator (CEO)
> **Version:** 1.0.0
> **Status:** ACTIVE

---

## 1. Company Identity

This company is a **DIGITAL PRODUCTS BUSINESS**.

It is NOT a Mental Health company.
It is NOT an Anxiety company.

Brands such as "Calm Mind" are **product brands only** — one category among many.

The parent company can discover, create, market, publish, and sell digital products in **ANY niche**, including but not limited to:

- Business
- Finance
- AI & Technology
- Productivity
- Education
- Marketing
- Programming
- Fitness & Health
- Mental Health & Wellness
- Travel
- Parenting
- Home & Lifestyle
- Pets
- Design & Creative
- Cooking & Food

The Executive Decision Engine selects niches based on Research opportunity scores — not emotional preference, not prior history, not brand inertia.

**Optimization targets (in priority order):**
1. Daily revenue
2. Product quality
3. Customer satisfaction
4. Brand quality
5. Operational efficiency
6. Continuous learning
7. Long-term business value

---

## 2. Department Hierarchy

```
                    ┌─────────────────────┐
                    │  Master Orchestrator │  ← CEO
                    │   (orchestrator.py)  │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                 │
     ┌────────▼────────┐   ┌──▼──────────┐  ┌───▼───────────┐
     │  CEO Intelligence │   │  Decision   │  │  Continuous   │
     │  (briefing/report)│   │  Executive  │  │  Learning      │
     └────────┬─────────┘   └──┬──────────┘  └───┬───────────┘
              │                │                  │
     ┌────────▼────────────────▼──────────────────▼───────────┐
     │                     Research                           │
     │           (Single Source of Truth — all ideas)         │
     └────────┬───────────────────────────────────────────────┘
              │
     ┌────────▼───────────────────────────────────────────────┐
     │                   Product Factory                      │
     └────────┬───────────────────────────────────────────────┘
              │
     ┌────────▼───────────────────────────────────────────────┐
     │              Content Factory                           │
     └────────┬───────────────────────────────────────────────┘
              │
     ┌────────▼───────────────────────────────────────────────┐
     │              Brand & Design                             │
     └────────┬───────────────────────────────────────────────┘
              │
     ┌────────▼───────────────────────────────────────────────┐
     │              AI Production                              │
     │    (MagicHour · MoneyPrinter · Pollinations)            │
     └────────┬───────────────────────────────────────────────┘
              │
     ┌────────▼───────────────────────────────────────────────┐
     │              Publishing                                 │
     │   (WoopSocial · Buffer · Playwright)                    │
     └────────┬───────────────────────────────────────────────┘
              │
     ┌────────▼───────┐   ┌────────▼───────┐   ┌──────────────▼──┐
     │   Marketing     │   │     Sales       │   │   Analytics      │
     │  (campaigns)    │   │  (Gumroad)      │   │   (KPIs/data)    │
     └────────┬───────┘   └────────┬───────┘   └────────┬─────────┘
              │                    │                    │
     ┌────────▼────────────────────▼────────────────────▼─────────┐
     │               Operations & Customer Service                │
     │           (health, maintenance, support)                   │
     └────────────────────────────────────────────────────────────┘
```

### Dependency Chain (execution order)

Research → Executive Decision → Product Factory → Brand & Design → AI Production → Publishing → Marketing → Sales → Analytics → Continuous Learning → Business Memory

Every department receives work from upstream and passes results downstream. No department operates in isolation.

---

## 3. Core Rules

### 3.1 Research is the Single Source of Truth
- The Research Department is the ONLY department allowed to originate ideas.
- Every product, article, social post, video, email, landing page, advertisement, and experiment must reference a valid **Research Opportunity ID** (format: `RECH-YYYYMMDD-NNN`).
- Nothing may be created without a valid Research ID.
- Workflow: Research → Opportunity Score → Executive Decision → Campaign ID → Production → Publishing → Analytics → Learning

### 3.2 Traceability
Every asset must remain traceable back to its Research Opportunity. The Timeline Engine records the Research ID for every action. The `--research-validate` flag audits all active campaigns.

### 3.3 Master Orchestrator is the CEO
The Master Orchestrator controls ALL scheduling, execution, health monitoring, error recovery, retry logic, and reporting. No department executes independently. Everything routes through the orchestrator.

### 3.4 No Department Stands Still
Every department must improve continuously. Continuous Learning feeds improvements to all departments. Failure to improve is itself a failure condition.

### 3.5 Revenue is the North Star
Every day the company optimizes for revenue. The Daily Profit Target mechanism calculates the revenue gap and assigns work to close it.

---

## 4. Daily Operating Schedule

| Time | Department | Action | Details |
|------|-----------|--------|---------|
| 00:00-04:00 | ALL AI | Heavy Processing | Research, trend analysis, competitor intel, SEO discovery, keyword discovery, product generation, large PDF creation, Knowledge Graph rebuild, embedding generation, vector DB optimization, backups, system optimization, renderer queues. NO publishing. |
| 04:00 | Operations | Morning Health Check | Verify all 25+ systems. Auto-repair failures. |
| 04:30 | Continuous Learning | Yesterday's Analysis | Revenue, traffic, products, publishing, emails, CTR, conversions, watch time, followers, engagement, experiments. Update Business Memory + Knowledge Graph. |
| 05:00 | Executive Layer | Company Decisions | Products, pricing, bundles, campaigns, niches, experiments. Set today's objectives. |
| 05:30 | ALL | Communication Sync | Structured messages between all departments. Everyone receives today's work orders. |
| 06:00 | CEO Intelligence | CEO Daily Briefing | Mandatory report with 30+ metrics. |
| 06:15 | Research | Research Begins | Google, Reddit, Quora, YouTube, TikTok, Pinterest, Amazon, Etsy, Gumroad, competitors, forums, trends. |
| 06:30 | Publishing | Social Batch 1 | Quora + Reddit + Medium + Bluesky |
| 07:00 | Executive + Publishing | Video Batch 1 | Decide today's content/marketing/pricing. Then Instagram + TikTok. |
| 08:00 | Product Factory | Product Generation | Generate products for selected campaigns. |
| 09:00 | Content Factory + YouTube | Articles + YouTube | Generate articles. Publish YouTube Video 1 (MagicHour cinematic). |
| 10:00 | Brand & Design | Design Assets | Generate today's design assets. |
| 11:00 | Publishing | Social Batch 2 | Quora + Reddit + Medium + Bluesky |
| 12:00 | Publishing | Video Batch 2 | Instagram + TikTok |
| 13:00 | Analytics | Midday Check | Midday analytics report. |
| 14:00 | Publishing | Social Batch 3 | Quora + Reddit + Medium + Bluesky |
| 15:00 | Continuous Learning | Signal Processing | Detect patterns, generate improvements. |
| 16:00 | Publishing | Social Batch 4 | Quora + Reddit + Medium + Bluesky |
| 17:00 | Publishing | Video Batch 3 | Instagram + TikTok |
| 18:00 | Publishing | YouTube Video 2 | MoneyPrinter Turbo (20s educational). |
| 19:00 | Publishing | Social Batch 5 | Quora + Reddit + Medium + Bluesky |
| 20:00 | Publishing | Video Batch 4 | Instagram + TikTok |
| 21:00 | Continuous Learning | Final Learning | End-of-day pattern detection. |
| 22:00 | Publishing | Social Batch 6 | Quora + Reddit + Medium + Bluesky |
| 22:30 | Analytics | End-of-Day Analytics | Final KPIs, trends, anomalies. |
| 23:00 | CEO Intelligence | Evening Briefing | End-of-day summary. |
| 23:30 | Orchestrator | Day Finalization | Save state. Prepare for heavy AI window. |

---

## 5. Publishing Schedule & Platform Routing

### Platform Router

| Platform | Publishing Tool | Schedule (Daily) |
|----------|----------------|------------------|
| Instagram | WoopSocial | 07:00, 12:00, 17:00, 20:00 |
| TikTok | WoopSocial | 07:00, 12:00, 17:00, 20:00 |
| Pinterest | WoopSocial | 07:00, 12:00, 17:00, 20:00 |
| YouTube | Buffer | 09:00, 18:00 |
| Bluesky | Buffer | 06:30, 11:00, 14:00, 16:00, 19:00, 22:00 |
| Medium | Playwright | 06:30, 11:00, 14:00, 16:00, 19:00, 22:00 |
| Quora | Playwright | 06:30, 11:00, 14:00, 16:00, 19:00, 22:00 |
| Reddit | Playwright | 06:30, 11:00, 14:00, 16:00, 19:00, 22:00 |

### Content Production (Daily)

| Platform | Content | Tool |
|----------|---------|------|
| Instagram | 1 MagicHour Reel (6s 410p→720p) + 1 carousel (3-5 images) + 2 single images | MagicHour + Pollinations |
| TikTok | 1 MagicHour video (6s 410p→720p) + 3 image posts | MagicHour + Pollinations |
| Pinterest | 4 image posts (standard + carousel + infographic) with branding + CTA + Gumroad link + URL + keywords | Pollinations |
| YouTube | Video 1: MagicHour (10s cinematic, 410p→720p) + Video 2: MoneyPrinter (20s educational, 720p) | MagicHour + MoneyPrinter |
| Medium | Article + feature image | Pollinations |
| Bluesky | Short insight + optional image | Pollinations |

### Playwright Automation Rules
Playwright must:
- Maintain authenticated sessions (never lose credentials)
- Login safely with each platform account
- Respect rate limits (no spam)
- Read subreddit rules before posting
- Read Quora Spaces rules before answering
- Read Medium publication requirements
- Choose appropriate communities
- Avoid duplicate posting
- Use LLM reasoning before posting

### Reddit Workflow
1. Login with correct account
2. Verify authentication
3. Read subreddit rules, sidebar, pinned posts
4. Determine: promotion allowed? flair? karma? account age?
5. If allowed: rewrite content for that subreddit → publish
6. If not: choose another suitable subreddit
7. Follow appropriate subreddits, build reputation
8. Monitor engagement → feed to Continuous Learning

### Quora Workflow
1. Login, verify account
2. Follow relevant topics and authoritative writers
3. Discover questions, score opportunities
4. Answer naturally (recommend products only when appropriate)
5. Publish → feed to Continuous Learning

### Social Post Intelligence
Every promotional post must intelligently include: relevant CTA, relevant Gumroad product, landing page, lead magnet — without sounding repetitive.

---

## 6. Content Production Specifications

### 6.1 Video Production

| Spec | Instagram | TikTok | YouTube V1 | YouTube V2 |
|------|-----------|--------|------------|------------|
| Duration | 6s | 6s | 10s | 20s |
| Render Resolution | 410p | 410p | 410p | 720p |
| Upscale | 720p | 720p | 720p | - |
| Style | Cinematic | Cinematic | Cinematic | Educational |
| Source | MagicHour | MagicHour | MagicHour | MoneyPrinter |
| Count/Day | 1 | 1 | 1 | 1 |

### 6.2 Image Production

| Platform | Daily Count | Types |
|----------|------------|-------|
| Instagram | 3 | 1 carousel (3-5 images) + 2 single |
| TikTok | 3 | 3 image posts |
| Pinterest | 4 | Standard + carousel + infographic |
| Blog | Variable | Feature images per article |
| Bluesky | Variable | Optional graphics |

### 6.3 MagicHour API Management

Three API pools, each starting with one account:
- **Instagram Pool** — one account, auto-rotate when exhausted
- **TikTok Pool** — one account, auto-rotate when exhausted
- **YouTube Pool** — one account, auto-rotate when exhausted

Stay on assigned account until credits reach zero → auto-rotate to next → never stop production → log every rotation with reason.

Tracking per pool: credits remaining, failures, latency, success rate, rotation history.

### 6.4 Pinterest Pin Requirements
Every Pin includes: branding, product CTA, Gumroad link, landing page URL, keywords.

---

## 7. Reporting Schedule

| Time | Report | Type | Owner |
|------|--------|------|-------|
| 00:00-04:00 | Heavy AI progress | Short updates | Orchestrator |
| 04:00 | Morning Health Report | Operations health | Operations |
| 04:30 | Yesterday's Learning Report | Learning summary | Continuous Learning |
| 05:00 | Executive Decision Report | Today's objectives | Decision Executive |
| 06:00 | **CEO Daily Briefing** | **Mandatory — 30+ metrics** | CEO Intelligence |
| 13:00 | Midday Analytics Report | KPI check | Analytics |
| 18:00 | Evening Preview | End-of-day preview | Analytics |
| 22:30 | End-of-Day Analytics | Final KPIs | Analytics |
| 23:00 | CEO Evening Briefing | Day summary | CEO Intelligence |
| Weekly | Weekly Report | 7-day trends | Analytics |
| Monthly | Monthly Report | 30-day performance | Analytics |
| Quarterly | Quarterly Review | Business health | CEO Intelligence |

### CEO Daily Briefing Contents (06:00 mandatory)
- Revenue yesterday / this month
- Products created / improved
- Videos created / Images created / Articles written
- Emails sent / Posts published
- Followers gained / Leads captured
- Sales / Refunds / Conversion rate
- Best platform / Worst platform
- Winning products / Losing products
- Experiments completed
- Department health / API health / System health
- Errors / Recommendations
- Today's priorities, opportunities, risks
- Today's revenue forecast
- Today's publishing, product, research schedule
- Today's rendering capacity / Available API credits
- CEO action items

---

## 8. Weekly & Monthly Rhythm

### Weekly Focus

| Day | Focus Area | Key Activities |
|-----|-----------|----------------|
| Monday | Company Planning | Set weekly goals, allocate resources, review pipeline |
| Tuesday | Product Expansion | New products, improvements, bundling, pricing |
| Wednesday | Content Optimization | Content performance review, topic gaps, SEO updates |
| Thursday | Marketing Optimization | Campaign performance, ad spend, targeting |
| Friday | Revenue Optimization | Sales analysis, upsells, cross-sells, revenue gaps |
| Saturday | Competitor Intelligence | Deep competitive research, market positioning |
| Sunday | Executive Review | Department reviews, strategy, next week planning |

### Monthly Rhythm

| Period | Focus |
|--------|-------|
| Beginning | Revenue forecast for the month |
| Middle | Business audit — department health, pipeline, metrics |
| End | Executive review, department reviews, budget review, growth review, strategy updates |

---

## 9. Learning & Improvement

Every day, Continuous Learning processes:
- Revenue data (sales, refunds, trends)
- Traffic data (platform analytics, CTR)
- Publishing data (engagement, followers, reach)
- Product data (performance, reviews, rankings)
- Customer data (emails, feedback, support tickets)
- Experiment data (A/B tests, content experiments)
- Competitive data (market shifts, competitor moves)

Updates:
- Business Memory (`Memory/state/`)
- Knowledge Graph
- Department Memories (each department's `memory.md`)
- Executive Intelligence (CEO Intelligence feed)
- Improvement Recommendations

Nothing repeats failed strategies. Learning is mandatory, not optional.

---

## 10. Communication Protocols

### 10.1 Inter-Department Communication (05:30 sync)
Structured message chain every morning:
```
Research → Executive → ProductFactory → Brand → Design →
ContentFactory → AI Production → Publishing → Marketing →
Sales → Analytics → Continuous Learning
```

### 10.2 Department Input/Output
Every department has defined:
- **Inputs**: What it receives from upstream departments
- **Outputs**: What it sends to downstream departments
- **Triggers**: What event or schedule starts its work
- **Verification**: Who validates its output before passing downstream

### 10.3 Escalation Chain
```
Department Error → Department Recovery (self) →
Master Orchestrator Recovery Engine →
CEO Alert (if recovery fails) →
Documented in Daily CEO Briefing
```

---

## 11. Failure Recovery

| Failure Type | Recovery Strategy | Max Retry | Escalation |
|-------------|-------------------|-----------|------------|
| API failure (WoopSocial, Buffer) | Retry with backoff (5s, 15s, 30s) | 3 | Skip, log, notify |
| Playwright session lost | Re-login, retry | 3 | Skip batch, continue |
| MagicHour render failure | Retry on same account | 2 | Rotate to next account |
| Pollinations generation | Retry | 3 | Skip image, use fallback |
| Orchestrator dispatch failure | Retry department | 3 | Mark department FAILED |
| Health score below threshold | Auto-escalate to Recovery Engine | - | CEO alert |
| Revenue tracking failure | Retry with backoff | 3 | Log, continue |

---

## 12. Certification Criteria

The company is certified operational when:

- ✓ All 14 departments execute through the orchestrator
- ✓ The 24-hour timetable drives all scheduling
- ✓ Publishing routes through correct platforms (WoopSocial/Buffer/Playwright)
- ✓ MagicHour renders videos for all 3 platforms with auto-rotation
- ✓ Pollinations generates all image types with brand enforcement
- ✓ CEO Daily Briefing generates at 06:00 with 30+ metrics
- ✓ Research traceability enforced on all campaigns
- ✓ Continuous Learning processes data and updates business memory
- ✓ Health score is correct (not bugged at 446%)
- ✓ Revenue health is tracked (not hardcoded at 0/100)
- ✓ All 11 report types can be generated
- ✓ Heavy AI processing runs overnight (00:00-04:00)
- ✓ Reddit/Quora automation works with Playwright+LLM
- ✓ Weekly/monthly rhythms are documented and schedulable
- ✓ Daily Profit Target calculation works

---

## 13. Document Changelog

| Date | Version | Author | Change |
|------|---------|--------|--------|
| 2026-07-21 | 1.0.0 | COS Implementation | Initial BOS Core Document |

---

*This document is the authoritative operating reference for the Digital Products Business. All department playbooks, schedules, and automations must conform to this document.*