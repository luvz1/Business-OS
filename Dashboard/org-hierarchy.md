# Digital-Products-Business — Organizational Hierarchy

> **Complete Agent Department Structure**
> **Last Updated:** 2026-06-20 · **Total Agents:** 65

---

```
                                    ╔═══════════════════╗
                                    ║     CEO-AGENT     ║  👑 Executive leadership,
                                    ║   (Strategic Dir) ║  OKRs, resource allocation
                                    ╚═════════╦═════════╝
                                              │
                    ┌─────────────────────────┼─────────────────────────┐
                    │                         │                         │
         ╔══════════╧══════════╗   ╔══════════╧══════════╗   ╔══════════╧══════════╗
         ║    COO-AGENT        ║   ║    CSO-AGENT        ║   ║   STRATEGY-AGENT   ║
         ║  (Ops Management)   ║   ║  (Market Intel)     ║   ║  (Daily Planning)  ║
         ╚══════════╦══════════╝   ╚══════════╦══════════╝   ╚═════════════════════╝
                    │                         │
                    │              ╔══════════╧══════════╗
                    │              ║ DAILY-REPORT-AGENT  ║
                    │              ║  (Daily Briefings)  ║
                    │              ╚═════════════════════╝
                    │
    ┌───────────────┼───────────────┬───────────────────┬───────────────────┐
    │               │               │                   │                   │
┌───┴───┐     ┌────┴────┐    ┌─────┴─────┐       ┌────┴────┐        ┌────┴────┐
│PRODUCT│     │CONTENT  │    │ MARKETING │       │  OPS &  │        │FINANCE &│
│ DEPT  │     │ DEPT    │    │  & SALES  │       │  INFRA  │        │ANALYTICS│
└──┬────┘     └──┬──────┘    └─────┬─────┘       └────┬────┘        └────┬────┘
   │             │                  │                  │                   │
```

---

## 👑 1. EXECUTIVE LEADERSHIP (4 Agents)

```
CEO-AGENT ──┬── COO-AGENT (Operations)
            ├── CSO-AGENT (Market Intelligence)
            └── STRATEGY-AGENT (Daily Planning)

DAILY-REPORT-AGENT — Cross-department reporting
```

| Agent | Role | Status |
|---|---|---|
| **CEO-Agent** | Executive leadership, OKR setting, strategic decisions, resource allocation | 🟢 Ready |
| **COO-Agent** | Operations management, workflow monitoring, bottleneck resolution, SLA tracking | 🟢 Ready |
| **CSO-Agent** | Market intelligence, competitor analysis, trend research, strategic insights | 🟢 Ready |
| **Strategy-Agent** | Daily strategy planning, offer positioning, platform prioritization | 🟢 Ready |
| **Daily-Report-Agent** | Report aggregation, daily briefing, alert escalation | 🟢 Ready |

---

## 🏗️ 2. PRODUCT DEPARTMENT — Pipeline (8 Agents)

```
                  ┌─────────────────────────────┐
                  │     PRODUCT RESEARCH        │
                  │  (What should we build?)    │
                  └─────────────────────────────┘

DEMAND-DISCOVERY-AGENT ──► Finds what people search for
       │
       ▼
COMPETITION-MINING-AGENT ──► Analyzes competitor products
       │
       ▼
COMMENT-MINING-AGENT ──► Monitors audience comments/pain points
       │
       ▼
VOICE-OF-CUSTOMER-AGENT ──► Synthesizes feedback into insights
       │
       ▼
GAP-ANALYSIS-AGENT ──► Identifies gaps in market coverage
       │
       ▼
                  ┌─────────────────────────────┐
                  │   PRODUCT OPPORTUNITY       │
                  │  (What's the right move?)  │
                  └─────────────────────────────┘

PRODUCT-OPPORTUNITY-AGENT ──► Recommends product/content opps
       │
       ▼
                  ┌─────────────────────────────┐
                  │   PRODUCT EXECUTION         │
                  │  (Build & package it)      │
                  └─────────────────────────────┘

PRODUCT-BUILDER-AGENT ──► Creates ebook updates, worksheets, tools
       │
       ▼
OFFER-CREATION-AGENT ──► Creates hooks, messaging, offers

──► Feeds into: Content Department
```

| Agent | Role | Status |
|---|---|---|
| **Demand-Discovery-Agent** | Identifies high-demand topics and search trends | 🟡 Populating |
| **Competition-Mining-Agent** | Analyzes competitor products and strategies | 🟡 Populating |
| **Comment-Mining-Agent** | Monitors Reddit/Bluesky/Quora comments for pain points | 🟡 Populating |
| **Voice-of-Customer-Agent** | Synthesizes feedback into actionable insights | 🟡 Populating |
| **Gap-Analysis-Agent** | Identifies content/product gaps vs competitors | 🟡 Populating |
| **Product-Opportunity-Agent** | Recommends product/content opportunities | 🟡 Populating |
| **Product-Builder-Agent** | Creates product content, ebook updates, worksheets | 🟡 Populating |
| **Offer-Creation-Agent** | Creates compelling offers and messaging | 🟡 Populating |

---

## 📝 3. CONTENT DEPARTMENT (16 Agents)

### 3a. Content Research (3 Agents)

```
                  ┌───────────────────────────────────────┐
                  │         CONTENT RESEARCH              │
                  │  (What content should we make?)       │
                  └───────────────────────────────────────┘

CONTENT-TEMPLATE-MINING-AGENT ──► Identifies winning templates
VIRAL-PATTERN-RESEARCH-AGENT  ──► Analyzes viral content patterns
TREND-MONITORING-AGENT        ──► Monitors emerging trends

──► Feeds into: Content Creation
```

| Agent | Role | Status |
|---|---|---|
| **Content-Template-Mining-Agent** | Finds proven content formats and templates | 🟡 Populating |
| **Viral-Pattern-Research-Agent** | Analyzes hooks, structures, emotional triggers | 🟡 Populating |
| **Trend-Monitoring-Agent** | Tracks emerging trends in anxiety/digital wellness | 🟡 Populating |

### 3b. Content Ideation & Planning (3 Agents)

```
IDEAS-AGENT          ──► Content ideas, concept validation
HOOKS-SCRIPTS-AGENT  ──► Hook formulas, script templates
PLANNER-ANALYST-AGENT──► Content calendar, pipeline management
```

### 3c. Content Creation (8 Agents)

```
                  ┌───────────────────────────────────────┐
                  │         CONTENT CREATION              │
                  │  (Write, record, generate)            │
                  └───────────────────────────────────────┘

  WRITERS                           VISUAL / VIDEO
╔═══════════════════════╗    ╔══════════════════════════════╗
║ Content-Agent         ║    ║ Viral-Content-Generator-Agent║
║ (Editorial calendar)  ║    ║ (Short-form viral content)   ║
║                       ║    ║                              ║
║ Content-Writing-Agent ║    ║ YouTube-Script-Agent         ║
║ (Articles, blogs)     ║    ║ (Long-form YouTube scripts)  ║
║                       ║    ║                              ║
║ Copywriting-Agent     ║    ║ Video-Agent                  ║
║ (Sales copy, VSL)     ║    ║ (Video production, scripting)║
║                       ║    ║                              ║
║ SEO-Agent             ║    ║ KIE-Agent                    ║
║ (Keyword optimization)║    ║ (AI image/video generation)  ║
║                       ║    ║                              ║
║ GEO-Agent             ║    ║ [Removed — MPT Content       ║
║ (AI search visibility)║    ║  Factory]                    ║
╚═══════════════════════╝    ║ Creative-Agent               ║
                              ║ (Visual media generation)    ║
                              ╚══════════════════════════════╝
```

| Agent | Role | Status |
|---|---|---|
| **Content-Agent** | Editorial calendar, brand voice, content operations | 🟢 Ready |
| **Content-Writing-Agent** | Articles, blogs, newsletters | 🟢 Ready |
| **Copywriting-Agent** | Sales copy, VSL scripts, direct response | 🟢 Ready |
| **SEO-Agent** | Keyword research, on-page optimization | 🟢 Ready |
| **GEO-Agent** | Generative engine optimization, AI search | 🟢 Ready |
| **Viral-Content-Generator-Agent** | Short-form viral content (TikTok, Reels) | 🟡 Populating |
| **YouTube-Script-Agent** | Long-form YouTube scripts | 🟡 Populating |
| **Video-Agent** | Video production, scripting, frame analysis | 🟢 Ready |
| **KIE-Agent** | 45+ image models, 70+ video models, music, speech | 🟢 Ready |
| **Remotion-Agent** | ❌ Removed — superseded by MPT Content Factory | 🔴 Gone |
| **Creative-Agent** | Visual media generation | 🟢 Ready |

### 3d. Content Quality (1 Agent)

```
CONTENT-AUDITOR ──► Brand voice compliance, quality review
```

---

## 📣 4. MARKETING & GROWTH DEPARTMENT (14 Agents)

```
                  ┌───────────────────────────────────────┐
                  │    MARKETING & GROWTH                │
                  │  (Distribution, acquisition, sales)  │
                  └───────────────────────────────────────┘
```

### 4a. Platform Distribution (6 Agents)

```
SOCIAL-MEDIA-AGENT          ──► Multi-platform content posting
REDDIT-AGENT                ──► Reddit posting & engagement
INTERNET-PROSPECTING-AGENT  ──► Forum scanning, marketplace listings
PARTNERSHIPS-AGENT          ──► Affiliate programs, outreach
DM-MANAGER-AGENT            ──► DM campaigns, lead outreach
EMAIL-AGENT                 ──► Email sequences, deliverability
```

### 4b. Paid Acquisition (1 Agent)

```
ADS-AGENT ──► Meta Ads, Google Ads, ROAS optimization
```

### 4c. Sales & Conversion (4 Agents)

```
FUNNEL-AGENT  ──► Sales pages, landing pages, checkout optimization
SALES-AGENT   ──► Pipeline management, client acquisition
REVENUE-AGENT ──► Revenue pipeline orchestration
ECOMMERCE-AGENT──► Product listings, Gumroad/Creative Market
```

### 4d. Community & Retention (4 Agents)

```
COMMUNITY-MANAGER-AGENT ──► Facebook Groups, Discord, Telegram
ONBOARDING-AGENT        ──► Welcome sequences, customer activation
LOYALTY-AGENT           ──► Referrals, win-back, NPS
EDUCATION-AGENT         ──► Course creation, curriculum design
```

---

## 🛠️ 5. OPERATIONS & INFRASTRUCTURE DEPARTMENT (9 Agents)

```
                  ┌───────────────────────────────────────┐
                  │    OPS & INFRASTRUCTURE              │
                  │  (Systems, automation, analytics)    │
                  └───────────────────────────────────────┘
```

| Agent | Role | Status |
|---|---|---|
| **Operations-Agent** | Process management, compliance, task routing | 🟢 Ready |
| **Automation-Agent** | Workflow automation, MCP config, error monitoring | 🟢 Ready |
| **Dev-Agent** | Website dev, API integrations, Python scripts | 🟢 Ready |
| **Security-Agent** | Data protection, access control, compliance | 🟢 Ready |
| **UX-Agent** | Ebook layout, readability, template design | 🟢 Ready |
| **Infrastructure-Agent** | System architecture, MCP registries | 🟢 Ready |
| **Product-Agent** | Product management, roadmap, versioning | 🟢 Ready |
| **HR-Agent** | Internal processes, performance tracking | 🟢 Ready |

---

## 📊 6. FINANCE, ANALYTICS & INTELLIGENCE DEPARTMENT (8 Agents)

```
                  ┌───────────────────────────────────────┐
                  │   FINANCE & INTELLIGENCE             │
                  │  (Money, data, research)             │
                  └───────────────────────────────────────┘
```

### 6a. Finance (1 Agent)

```
FINANCE-AGENT ──► P&L, revenue tracking, expenses, tax prep
```

### 6b. Analytics & Auditing (4 Agents)

```
ANALYTICS-AGENT         ──► Dashboards, performance tracking
SOCIAL-INTELLIGENCE-AGENT──► Engagement scoring, hashtag research
SOCIAL-AUDIT-AGENT      ──► Posting optimization, algorithm health
LAUNCH-AGENT            ──► Product/campaign launch coordination
```

### 6c. Research & Intelligence (3 Agents)

```
RESEARCH-AGENT              ──► Market/competitor research
DEEP-RESEARCH-AGENT         ──► Academic research, trend forecasting
COMPETITOR-INTELLIGENCE-AGENT──► Social monitoring, ad library scanning
TREND-RESEARCH-AGENT        ──► Google Trends, Reddit, TikTok monitoring
```

---

## 👥 7. CUSTOMER SUPPORT DEPARTMENT (1 Agent)

```
SUPPORT-AGENT           ──► Ticket resolution, refund handling
CUSTOMER-SUPPORT-AGENT  ──► Etsy/Gumroad/Creative Market support
```

---

## 📊 PIPELINE FLOW — How Data Moves

```
                             ┌──────────┐
                             │   CEO    │
                             │  Agent   │
                             └────┬─────┘
                                  │ Strategy / OKRs
                                  ▼
                             ┌──────────┐
                             │   COO    │
                             │  Agent   │
                             └────┬─────┘
                                  │ Orchestration
                                  ▼
    ┌──────────────────────────────────────────────────────────────────┐
    │                     DAILY OPERATIONS PIPELINE                    │
    └──────────────────────────────────────────────────────────────────┘

    STEP 1: PRODUCT RESEARCH
    ──────────────────────────────────────────────────────────────────
    Demand-Discovery ──► Competition-Mining ──► Voice-of-Customer
         │                    │                        │
         ▼                    ▼                        ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  Gap-Analysis ──► Product-Opportunity ──► Offer-Creation    │
    └──────────────────────────────────────────────────────────────┘
                              │
    STEP 2: CONTENT RESEARCH  ▼
    ──────────────────────────────────────────────────────────────────
    Content-Template-Mining ──► Viral-Pattern-Research ──► Trend-Monitoring
                              │
    STEP 3: CONTENT CREATION  ▼
    ──────────────────────────────────────────────────────────────────
    Ideas-Agent ──► Hooks-Scripts-Agent ──► Content-Writing-Agent
         │                    │                        │
         ▼                    ▼                        ▼
    Viral-Content-Generator ──► YouTube-Script-Agent ──► Video-Agent
         │                    │                        │
         ▼                    ▼                        ▼
    KIE-Agent ──► [Removed: Remotion-Agent] ──► Creative-Agent (Visual Assets)
                              │
    STEP 4: CONTENT AUDIT     ▼
    ──────────────────────────────────────────────────────────────────
    Content-Auditor ──► SEO-Agent ──► GEO-Agent
                              │
    STEP 5: DISTRIBUTION      ▼
    ──────────────────────────────────────────────────────────────────
    ┌─────────────────────────────────────────────────────────────┐
    │  WoopSocial (Auto)         Browser Automation              │
    │  ────────────────────      ────────────────────────         │
    │  TikTok                    Reddit                           │
    │  Pinterest                 Bluesky                          │
    │  Instagram Stories         Quora                            │
    └─────────────────────────────────────────────────────────────┘
                              │
    STEP 6: AUDIENCE FEEDBACK  ▼
    ──────────────────────────────────────────────────────────────────
    Comment-Mining-Agent (Monitors Reddit/Bluesky/Quora)
         │
         ▼
    Feedback Loop (comment_monitor.py + feedback_loop.py)
         │
         ├──► Voice-of-Customer-Agent (pain points, objections)
         ├──► Demand-Discovery-Agent (new questions)
         ├──► Gap-Analysis-Agent (content gaps)
         └──► Product-Opportunity-Agent (new opportunities)
                              │
                              ▼
                  ┌─────────────────────┐
                  │  START NEXT CYCLE   │ ◄──── Continuous Loop
                  └─────────────────────┘
```

---

## ⚡ SCRIPTS & AUTOMATIONS (Supporting Engine)

| Script | Purpose | Run Via |
|---|---|---|
| `run.py` | Orchestrator — `--all`, `--post`, `--feedback`, `--loop` | Daily / Manual |
| `woopsocial_post.py` | TikTok, Pinterest, Instagram Stories API posting | run.py / Manual |
| `daily_poster.py` | Reads Queue/ manifest, posts to all 6 platforms | run.py --post |
| `comment_monitor.py` | Checks Reddit/Bluesky/Quora for new comments | run.py --monitor |
| `feedback_loop.py` | Analyzes → routes insights → updates agent memory | run.py --feedback |
| `engine.py` | Generates content queue from Research/ | run.py --day N |
| `setup_scheduler.py` | Registers Windows Task Scheduler jobs | Elevate + run once |

---

## 🎯 SKILLS LIBRARY

| Skill | Purpose | Used By |
|---|---|---|
| `problem_agitation.md` | Pain-point driven YouTube scripts | YouTube-Script-Agent |
| `review_jacking.md` | Competitor review + positioning scripts | YouTube-Script-Agent |
| `authority_jacking.md` | Authority figure leverage scripts | YouTube-Script-Agent |
| 3 Content Creation skills | Short-form viral, video, YouTube | Viral-Content-Generator, Video |

---

## 📌 LEGEND

```
🟢 Ready     = Fully documented and operational
🟡 Populating = Directory exists, docs being created
🟡 Idle      = Documented but not actively processing
──►          = Data flow direction
┌──┴──┐      = Department grouping
```

*See also: `Dashboard/active-agents.md`, `Stack/Installed-Agents.md`, `Scripts/run.py`*
