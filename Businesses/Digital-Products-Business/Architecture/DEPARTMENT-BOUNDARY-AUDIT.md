# Department Boundary Audit — Digital-Products-Business vs. 7-Department Operating Model

> **Purpose:** Comprehensive audit of the current Digital-Products-Business architecture against the strict 7-department operating model. Identifies every boundary violation, recommends restructuring, and provides a phased implementation roadmap.
> **Owner:** Architecture / CEO-Agent
> **Audit Date:** 2026-06-25
> **Audit Version:** 1.0.0
> **Status:** Complete

---

## Executive Summary

The current Digital-Products-Business architecture **structurally violates the 7-department operating model in every department** except Operations and Finance. The most critical failures are:

1. **Marketing has no per-platform divisions** — the target model requires 9 independent divisions (TikTok, Instagram, Pinterest, Reddit, Quora, Medium, Bluesky, YouTube, X), but the current system has a single strategist (Marketing-Agent) and a set of publisher agents that dispatch rather than decide.
2. **No Platform Decision Engine exists** — per-platform format decisions are made by Content-Agent, not marketing divisions.
3. **80+ agents with massive overlap** vs. the target model's clean 7-department structure. Duplicate agents exist across legacy and Phase 9 categories.
4. **WoopSocial MCP is over-exposed** — 4 agents (Content, Video, Sales, Marketing) have direct publishing access.
5. **Research-Agent produces 6+ output types** when the target model mandates exactly `research_package.json`.
6. **Analytics is "D-rated"** — measures API upload success, not engagement. Cannot support data-driven per-platform marketing decisions.

**Overall Restructuring Scope:** The content-engine.md already has per-platform package architecture that structurally aligns with the 9-division model, but ownership must shift from Content-Agent to Marketing Department divisions.

---

## Section 1: Current Architecture

### 1.1 Current Department Assignments

| Department | Assigned Agent(s) | Notes |
|------------|------------------|-------|
| **Research** | Research-Agent | Produces 6+ output types — not standardized |
| **Product Production** | Product-Agent, Content-Agent (partial), Video-Agent (partial), Media-Agent (partial) | Massive scope bleed |
| **Marketing** | Marketing-Agent, Content-Agent (partial), Sales-Agent (as publisher), Video-Agent (publishing) | No per-platform structure |
| **Sales** | Sales-Agent | Acts as de facto publisher for 9 platforms |
| **Analytics** | Analytics-Agent | D-rated, synthetic proxy data only |
| **Operations** | Operations-Agent, Automation-Agent, Publishing-Agent, Orchestrator-Agent | Mostly aligned |
| **Finance** | Finance-Agent | Aligned |

### 1.2 Current Agent Landscape (Numbers)

| Category | Count | Status |
|----------|-------|--------|
| Systems-Based (Legacy) | 14 | Active — overlaps with Phase 9 |
| Phase 9 Domain (Standardized) | 39 | Active — duplicates legacy agents |
| Product Department (Pipeline) | 8 | Populating — incomplete |
| Content Research | 3 | Active |
| Content Creation | 2 | Active |
| Master Intelligence | 1 | Active |
| Content Intelligence | 2 | Active |
| Content Strategy | 1 | Active |
| Video & Visual | 1 | Active |
| Multi-Platform Publishing | 8 | Active — 1 general + 7 per-platform |
| Platform Viral Optimization | 7 | Active |
| **Total** | **86** | Massive overlap vs. 7-department target |

### 1.3 Current Content Pipeline

```
Research-Agent ──────────────────────────────────────────┐
  ├─ Product opportunity brief                           │
  ├─ Competitive analysis                                │  Content-Agent ──────────────────────┐
  ├─ Keyword research                                    │    ├─ Creates master content          │
  ├─ Trend report                                        │    ├─ Creates social content          │
  ├─ Buyer research                                      │    ├─ Creates blog posts             │
  └─ Market research                                     │    ├─ Creates lead magnets            │
                                                         │    ├─ Creates listing copy            │
  Product-Agent ─────────────────────────────────────┐    │    └─ Creates preview/gallery images  │
    ├─ Product specs                                  │    │                                      │
    ├─ Pricing decisions                              │    │   Video-Agent ───────────────────┐   │
    └─ Go-to-market                                   │    │     ├─ Creates videos            │   │
                                                      │    │     └─ Publishes videos          │   │
  Sales-Agent ────────────────────────────────────────┤    │                                  │   │
    ├─ 9-platform publisher (de facto Marketing)      │    │   Marketing-Agent ───────────────┤   │
    └─ Direct sales                                   │    │     ├─ High-level strategy       │   │
                                                      │    │     └─ Campaign management       │   │
  Publishing-Agent ───────────────────────────────────┤    │                                  │   │
    ├─ Platform bundle dispatch                       │    │   Media-Agent ──────────────────┤   │
    ├─ WoopSocial API posting                         │    │     ├─ AI image/video generation │   │
    └─ Browser automation posting                     │    │     └─ WoopSocial media upload   │   │
                                                      ▼    ▼     ▼    ▼    ▼    ▼    ▼    ▼    ▼
                                              ┌─────────────────────────────────────────────┐
                                              │         WoopSocial MCP + Playwright          │
                                              │      (accessed by Content, Video, Sales,     │
                                              │            Marketing, Publishing)            │
                                              └─────────────────────────────────────────────┘
```

### 1.4 content-engine.md Architecture (Already Partially Aligned)

```
One MasterContent ──→ Platform Packages (One per platform)
    schema:               schema:
    ├─ topic               ├─ content_type
    ├─ core_message        ├─ format_rules
    ├─ target_emotion      ├─ media_requirements
    ├─ hooks [platform]    ├─ publishing_format
    ├─ body_copy [platform]├─ cta
    ├─ cta [platform]      ├─ distribution_strategy
    ├─ media_concept       └─ analytics_tags
    └─ publish_configs
```

**Key finding:** content-engine.md already has a per-platform package architecture that structurally aligns with the target model's 9-division Marketing department. **BUT** current ownership is Content-Agent, not Marketing divisions. This is the single biggest opportunity for rapid alignment.

---

## Section 2: Problems Found

### 2.1 Structural Problems

| # | Problem | Severity | Department |
|---|---------|----------|------------|
| P1 | 86 agents with massive role overlap | Critical | All |
| P2 | No per-platform Marketing divisions | Critical | Marketing |
| P3 | No Platform Decision Engine | Critical | Marketing |
| P4 | Research produces 6+ output types | High | Research |
| P5 | Content-Agent does Product AND Marketing work | Critical | Product, Marketing |
| P6 | Video-Agent creates AND publishes content | High | Product, Marketing |
| P7 | Sales-Agent is de facto publisher for 9 platforms | High | Sales, Marketing |
| P8 | WoopSocial MCP accessible by 4 agents | High | Marketing |
| P9 | Analytics is D-rated — no engagement data | Critical | Analytics |
| P10 | content-engine.md architecture owned by wrong department | High | Marketing |
| P11 | Duplicate agents across legacy and Phase 9 | High | All |
| P12 | YouTube and X missing from per-platform agents | Medium | Marketing |
| P13 | No centralized orchestrator running | High | Operations |
| P14 | Orchestrator-Agent defined but inactive | High | Operations |

### 2.2 Data Flow Problems

| # | Problem | Impact |
|---|---------|--------|
| D1 | Analytics measures API upload success, not engagement | Cannot optimize per-platform content strategy |
| D2 | Research has no standardized output format | Product Production cannot consume research programmatically |
| D3 | Marketing divisions make decisions without per-platform analytics | Content quality optimizable only by guesswork |
| D4 | No feedback loop from Marketing divisions back to Product Production | Products created without distribution feedback |
| D5 | Revenue data is all zeros — Finance cannot track | No ROI feedback to Product Production |

### 2.3 Workflow Problems

| # | Problem | Source |
|---|---------|--------|
| W1 | Product Creation Pipeline (W1) calls Content-Agent for design + listing + gallery — mixing Product Production and Marketing | workflows.md |
| W2 | Sales Boost (W2) calls Content-Agent for promotional graphics — Product Production doing Marketing work | workflows.md |
| W3 | Product Launch SOP calls Content-Agent for both product creation AND promotion | business-model.md |
| W4 | Weekly Acquisition Review calls Research-Agent to "pull sales data" — Analytics should handle this | acquisition.md |
| W5 | No workflow for per-platform Marketing decision-making | Missing entirely |

---

## Section 3: Department Boundary Violations

### 3.1 Research Department

**Target model rule:** Research produces exactly one output type: `research_package.json`. No publishing, no content creation, no sales.

**Current state violations:**

| Violation | Location | Current Behavior | Required Fix |
|-----------|----------|-----------------|--------------|
| R1: Multiple output types | Research-Agent tools.md, workflows.md | Produces product opportunity brief, competitive analysis, keyword research, trend reports, buyer research, market research | Standardize to single `research_package.json` with structured fields |
| R2: Involved in product creation | workflows.md (W1), business-model.md (SOP: Product Launch) | Research-Agent "identifies trending needs" and "analyzes top 10 competing products" as step 1 of product pipeline | Research produces research package, Product Production consumes it independently |
| R3: Pulls sales data | acquisition.md (SOP: Weekly Acquisition Review) | "Research-Agent: Pull sales data from all platforms" | Analytics-Agent pulls data. Research-Agent consumes analytics output, not raw data |
| R4: Monitors marketplace TOS | automations.md | "Research-Agent: Monitor marketplace TOS changes" | Operations-Agent or Legal should monitor TOS |

**Severity:** HIGH — Research is meant to be a clean upstream supplier, not an operational participant.

### 3.2 Product Production Department

**Target model rules:**
- Creates products, assets, and offers
- NO publishing or distribution
- NO social content creation
- Output is a finished product (file + listing + assets)

**Current state violations:**

| Violation | Location | Current Behavior | Required Fix |
|-----------|----------|-----------------|--------------|
| P1: Creates social content | Content-Agent role.md, workflows.md | Content-Agent creates blog posts, social media content | Social content creation → Marketing Department per-platform divisions |
| P2: Creates lead magnets | Content-Agent tools.md | Content-Agent creates lead magnets — this is Product Production | Lead magnets ARE products — keep in Product Production but formalize |
| P3: Creates promotional graphics | workflows.md (W2: Sales Boost) | "Content-Agent: Create promotional graphics (discount badge + social)" for discount campaigns | Promotional graphics → Marketing Department |
| P4: Video-Agent publishes directly | Video-Agent role.md, tools.md | Video-Agent both creates AND publishes videos | Video creation stays, publishing moves to Marketing → Publishing-Agent |
| P5: Product quality checks by Operations | workflows.md (W1) | "Operations-Agent: Quality check" | Product Production should have own QA step before handoff |
| P6: Listing creation by Content-Agent | workflows.md (W1 step 6-7) | "Content-Agent: Write listing copy" and "Create preview/gallery images" | Listing creation is Product Production (valid), but gallery images for social promotion cross into Marketing |

**Severity:** CRITICAL — Content-Agent is the most boundary-violated agent in the system.

### 3.3 Marketing Department

**Target model rules:**
- 9 independent platform divisions: TikTok, Instagram, Pinterest, Reddit, Quora, Medium, Bluesky, YouTube, X
- Each division receives the same `research_package.json`
- Each division runs Platform Decision Engine independently to decide format BEFORE content creation
- Platform Decision Engine determines: content_type, format, media_type, publishing_format, cta, distribution_strategy
- Marketing owns all content distribution
- Marketing Operations handles publishing infrastructure

**Current state violations:**

| Violation | Location | Current Behavior | Required Fix |
|-----------|----------|-----------------|--------------|
| M1: NO per-platform divisions | Marketing-Agent role.md, Stack/Installed-Agents.md | Single Marketing-Agent as "high-level strategist" | Create 9 Marketing Division agents |
| M2: NO Platform Decision Engine | content-engine.md | Content-Agent decides format, not per-platform divisions | Build Platform Decision Engine — each division makes independent format decisions |
| M3: Sales-Agent publishers 9 platforms | Sales-Agent role.md, tools.md | Sales-Agent has WoopSocial MCP access and publishes content | Sales should not publish. Publishing → Marketing Operations → Publishing-Agent |
| M4: Content-Agent owns content pipeline | content-engine.md | MasterContent → PlatformPackage pipeline owned by Content-Agent | Ownership transfers to Marketing Department. Content-Agent becomes Product Production resource |
| M5: WoopSocial MCP over-exposed | 4 agents' tools.md | Content, Video, Sales, Marketing all have direct WoopSocial access | Only Publishing-Agent (Marketing Operations) should have WoopSocial access |
| M6: YouTube and X missing | Stack/Installed-Agents.md | Per-platform publisher/viral agents exist for 7 platforms but NOT YouTube or X | Create YouTube-Marketing and X-Marketing divisions |
| M7: Marketing-Agent does no distribution | Marketing-Agent role.md, tools.md | Strategist only — no operational distribution capability | Marketing-Agent becomes Department Head for 9 divisions |
| M8: content-engine packages exist but wrong owner | content-engine.md | Architecture is correct (One Master → N packages) but Content-Agent owns it | Transfer package derivation to Marketing divisions |
| M9: No per-platform analytics feedback | Analytics-Agent | Analytics measures API upload success, not engagement per platform | Per-platform engagement analytics required for each division |
| M10: Marketing creates promotion graphics (W2) uses Content-Agent | workflows.md | "Content-Agent: Create promotional graphics" | Each Marketing division creates own promotional content |

**Severity:** CRITICAL — This is the single largest gap between current and target architecture.

### 3.4 Sales Department

**Target model rules:**
- Direct sales and conversions
- NO content publishing
- Uses analytics data, does not collect it
- Customer-facing (sales conversations, offers, objections)

**Current state violations:**

| Violation | Location | Current Behavior | Required Fix |
|-----------|----------|-----------------|--------------|
| S1: Sales-Agent handles 9-platform publishing | Sales-Agent role.md, tools.md | WoopSocial MCP access. Agent lists publishing as core responsibility. | Remove publishing from Sales. Transfer to Marketing Operations. |
| S2: Sales-Agent listed in duplicate | Stack/Installed-Agents.md | Sales-Agent appears in BOTH Systems-Based (Legacy) AND Phase 9 categories | Consolidate to single Sales-Agent under Phase 9 |
| S3: No clear sales pipeline | Sales-Agent workflows.md | Sales workflow exists but crosses into Marketing territory | Formalize sales-only pipeline (direct sales, offers, CRM) |

**Severity:** MEDIUM — primarily a publishing boundary violation, not a sales competency problem.

### 3.5 Analytics Department

**Target model rules:**
- Measures performance only
- Sends feedback to other departments
- Does NOT create content, publish, or sell
- Must provide actionable data for per-platform decision-making

**Current state violations:**

| Violation | Location | Current Behavior | Required Fix |
|-----------|----------|-----------------|--------------|
| A1: D-rated — no engagement data | analytics-memory.md, content_scorer.py | Measures API upload success, labels it as "content quality" | Build real engagement data pipeline per platform |
| A2: Cannot support per-platform decisions | All analytics outputs | No engagement_score, no content_type tracking | Per-platform analytics required for 9 Marketing divisions |
| A3: content_type always "unknown" | content_scorer.py, publishing logs | Individual posts tagged with "unknown" content_type | Tag content with platform + content_type in publishing pipeline |
| A4: Analytics pulls data vs. receiving it | Agent design | Analytics reads from files rather than receiving structured data from departments | Implement feedback channel for Analytics to receive → process → return recommendations |
| A5: No per-platform performance tracking | Analytics dashboard | Performance tracked by data source, not by marketing division | Add per-Marketing-division analytics view |

**Severity:** CRITICAL — Without real engagement data, Marketing divisions cannot make data-driven format decisions.

### 3.6 Operations Department

**Target model rules:**
- Infrastructure, automation, system health
- Runs workflows, does not create content
- Owns technical infrastructure

**Current state violations:**

| Violation | Location | Current Behavior | Required Fix |
|-----------|----------|-----------------|--------------|
| O1: Operations-Agent does quality checks | workflows.md (W1 step 4) | "Operations-Agent: Quality check" on product drafts | Quality assurance belongs in Product Production. Operations handles infrastructure QA only. |
| O2: Operations-Agent handles customer refunds | workflows.md (W3 step 7-8) | "Operations-Agent: Process or decline refund" | Refunds are Finance/Ops shared — acceptable but should be documented as cross-department |
| O3: Orchestrator-Agent defined but inactive | Orchestrator-Agent role.md | Comprehensive role definition exists but agent is not actively running | Either activate Orchestrator-Agent or formalize that it exists as a capability, not a runtime agent |

**Severity:** LOW — Operations is the cleanest department in the current architecture.

### 3.7 Finance Department

**Target model rules:**
- Financial tracking, revenue reporting
- P&L by product and platform
- NO content, publishing, or sales activity

**Current state violations:**

| Violation | Location | Current Behavior | Required Fix |
|-----------|----------|-----------------|--------------|
| F1: Revenue data is $0 | Dashboard/system-overview.json, Finance-Agent memory.md | Revenue tracking correctly wired but no revenue exists | Not a violation — infrastructure is correct, just no revenue yet |
| F2: No per-product ROI tracking | Finance-Agent | Monthly P&L by product is planned but not implemented | Implement per-product ROI as Finance Department priority |
| F3: Finance-Agent listed but tools minimal | Finance-Agent tools.md | Few dedicated financial tools in the current stack | Add financial tooling (revenue reconciliation, expense tracking) |

**Severity:** LOW — Finance is correctly designed but under-implemented due to early stage.

### 3.8 Cross-Department Boundary Violations

| Violation | Impact | Severity |
|-----------|--------|----------|
| C1: WoopSocial MCP accessible by 4 agents (Content, Video, Sales, Marketing) | Publishing has no gatekeeper. Any agent can push content live. | Critical |
| C2: 86 agents with massive overlap vs. 7-department target | No department has clean agent boundaries. Duplicate agents waste context. | Critical |
| C3: Content-Agent is the most overloaded agent — does Product, Marketing, AND Sales work | Single point of failure. Every department depends on Content-Agent. | Critical |
| C4: No centralized orchestrator running despite Orchestrator-Agent existing | No cross-department coordination. Agents operate independently. | High |
| C5: content-engine.md architecture correct but owned by wrong department | 60% of the structural work for Marketing restructuring is already done — just needs ownership transfer | High |
| C6: Duplicate agents across legacy and Phase 9 categories | Research-Agent, Content-Agent, Product-Agent, Marketing-Agent all listed twice | High |
| C7: CEO-Agent exists but no evidence of active executive oversight | No top-down governance, OKR tracking, or go/no-go decisions observed | Medium |

---

## Section 4: Recommended Architecture

### 4.1 Target 7-Department Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        CEO-Agent (Executive Oversight)                    │
│              OKRs · Go/No-Go · Resource Allocation · Risk               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌──────────────────┐    ┌──────────────────────────────────────────┐   │
│  │   Research Dept   │    │         Product Production Dept          │   │
│  │   Research-Agent  │    │   Product-Agent · Content-Agent          │   │
│  │                   │    │   Video-Agent · Media-Agent              │   │
│  │  Output:          │    │   Customer-Support-Agent                 │   │
│  │  research_package │───▶│                                          │   │
│  │  .json (only)     │    │  Output: Finished products, assets,      │   │
│  └──────────────────┘    │  offers, listing copy, gallery images     │   │
│                          └──────────┬───────────────────────────────┘   │
│                                     │                                    │
│                                     ▼                                    │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │              Marketing Department (Marketing-Agent → Head)        │   │
│  │                                                                   │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────┐  │   │
│  │  │  TikTok  │ │Instagram │ │Pinterest │ │  Reddit  │ │Quora │  │   │
│  │  │Division  │ │Division  │ │Division  │ │Division  │ │Div.  │  │   │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────┘  │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐           │   │
│  │  │  Medium  │ │  Bluesky │ │ YouTube  │ │    X     │           │   │
│  │  │Division  │ │Division  │ │Division  │ │Division  │           │   │
│  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘           │   │
│  │                                                                   │   │
│  │  Each Division:                                                    │   │
│  │  1. Receives research_package.json                                │   │
│  │  2. Runs Platform Decision Engine → format decisions              │   │
│  │  3. Requests content from Content-Agent (Production)              │   │
│  │  4. Passes final package to Marketing Operations                  │   │
│  │                                                                   │   │
│  │  Marketing Operations (Publishing-Agent):                         │   │
│  │  └─ Sole WoopSocial MCP access · Dispatch · Schedule · Monitor    │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                          │                                               │
│                          ▼                                               │
│  ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐   │
│  │   Sales Dept     │    │  Analytics Dept   │    │ Operations Dept  │   │
│  │   Sales-Agent    │    │  Analytics-Agent  │    │  Operations-Agent│   │
│  │                  │    │                   │    │  Automation-Agent│   │
│  │  Direct sales    │◀──▶│  Perf. metrics    │    │  Orchestrator-   │   │
│  │  Conversions     │    │  Engagement data  │    │  Agent (active)  │   │
│  │  Offers          │    │  Per-platform     │    │                  │   │
│  │  Objections      │    │  analytics        │    │  Infrastructure  │   │
│  └──────────────────┘    └──────────────────┘    │  Workflow eng.   │   │
│                                                   └──────────────────┘   │
│                          ┌──────────────────────────────────────────┐   │
│                          │           Finance Dept                    │   │
│                          │           Finance-Agent                   │   │
│                          │  P&L · Revenue tracking · Cost analysis   │   │
│                          │  Per-platform ROI · Per-product ROI       │   │
│                          └──────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Platform Decision Engine (New Component)

Each Marketing Division runs this engine independently:

```
                   research_package.json
                           │
                           ▼
            ┌─────────────────────────────┐
            │  PLATFORM DECISION ENGINE    │
            │                              │
            │  Inputs:                     │
            │  ├─ research_package.json    │
            │  ├─ Platform-specific KPIs   │
            │  ├─ Historical engagement    │
            │  └─ Platform constraints     │
            │                              │
            │  Decisions:                  │
            │  1. content_type:            │
            │     (education | product     │
            │      | trust | discovery)    │
            │  2. format:                  │
            │     (video | image | carousel│
            │      | text | link)          │
            │  3. media_type:              │
            │     (tutorial | showcase     │
            │      | testimonial | behind  │
            │      | the_scenes | hook)    │
            │  4. publishing_format:       │
            │     (reel | story | post     │
            │      | pin | thread)         │
            │  5. cta:                     │
            │     (link_in_bio | swipe_up  │
            │      | comment | save)       │
            │  6. distribution_strategy:   │
            │     (timing | frequency      │
            │      | promotion)            │
            │                              │
            │  Output: PlatformDecision     │
            └──────────┬──────────────────┘
                       │
                       ▼
          ┌──────────────────────────┐
          │  Content Request to      │
          │  Product Production      │
          │  (production_requirements│
          │   .json)                 │
          └──────────────────────────┘
                       │
                       ▼
          ┌──────────────────────────┐
          │  PlatformPackage         │
          │  (content + media +      │
          │   format + CTA +         │
          │   schedule)              │
          └──────────┬───────────────┘
                     │
                     ▼
          ┌──────────────────────────┐
          │  Marketing Operations    │
          │  → Publishing-Agent     │
          │  → WoopSocial           │
          └──────────────────────────┘
```

### 4.3 Department Information Flow

```
Research                    Product Production                 Marketing
────────                    ─────────────────                 ────────
research_package.json ────▶ Product-Agent:        research_package.json ────▶
  (to Product +                  specs + pricing                     TikTok Division  
   Marketing)                                                        Instagram Division
                    Content-Agent:         ◀────────────────────     Pinterest Division
                     creates product       PlatformDecision          Reddit Division
                     files + listing        (content_type,           Quora Division
                     + gallery assets        format, media,           Medium Division
                                             CTA, strategy)          Bluesky Division
                    Media-Agent:                                      YouTube Division
                     generates media                                  X Division
                     (AI images/video)
                                           PlatformPackage ────────▶
                    Video-Agent:            (content + media +         Publishing-Agent
                     creates video           format + CTA)              → WoopSocial
                                                                        → Platforms

                    Customer-Support-Agent
                     handles post-purchase

         ▲                    ▲                          ▲
         │                    │                          │
         └────────────────────┼──────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │   Analytics Dept   │
                    │   Analytics-Agent  │
                    │  Measures, sends   │
                    │  feedback to all   │
                    │  departments       │
                    └───────────────────┘
```

---

## Section 5: Future Information Flow

### 5.1 Research → All Departments

```
Research-Agent
  └─ research_package.json
       ├─ market_insights: {...}
       ├─ target_audience: {...}
       ├─ trend_analysis: {...}
       ├─ keyword_opportunities: [...]
       ├─ competitor_intelligence: {...}
       ├─ platform_opportunities: {        ← NEW: per-platform opportunity assessment
       │    tiktok: {content_gaps: [...], trending_formats: [...]},
       │    instagram: {...},
       │    pinterest: {...},
       │    reddit: {...},
       │    quora: {...},
       │    medium: {...},
       │    bluesky: {...},
       │    youtube: {...},
       │    x: {...}
       │  }
       └─ recommended_actions: [...]
```

### 5.2 Product Production → Marketing

```
Product Production (Content-Agent + Media-Agent + Video-Agent)
  └─ Production Outputs (to Marketing):
       ├─ Finished product files
       ├─ Listing copy + gallery images
       ├─ Media assets (images, video)
       └─ MasterContent (topic, core_message, hooks body_copy situs, media_concept)
```

### 5.3 Marketing Division → Platform Decision → Publishing

```
Each Marketing Division (TikTok, Instagram, ...):
  └─ PlatformDecision
       ├─ content_type: "education"
       ├─ format: "video"
       ├─ media_type: "tutorial"
       ├─ publishing_format: "reel"
       ├─ cta: "link_in_bio"
       └─ distribution_strategy: {timing: "Tue 10am", frequency: "3x/week"}

  └─ PlatformPackage (to Publishing-Agent)
       ├─ derived_from: MasterContent
       ├─ platform_specific_content: {text, media_refs, format_spec}
       ├─ schedule: {datetime, timezone}
       └─ analytics_tags: {campaign_id, content_type, format}
```

### 5.4 Analytics → All Departments (Feedback Loop)

```
Analytics-Agent
  └─ Per-Platform Engagement Report (to each Marketing Division)
       ├─ impressions, clicks, shares, saves, comments
       ├─ engagement_rate
       └─ content_type performance breakdown

  └─ Product Performance Report (to Product Production)
       ├─ top-performing content types
       ├─ top-performing formats
       └─ audience retention by platform

  └─ Revenue Report (to Finance + CEO)
       ├─ revenue by product, platform, campaign
       ├─ ROI by marketing division
       └─ trend analysis
```

### 5.5 Feedback Loop (Forbidden: No loops in data flow)

The target model specifies "no loops" — analytics sends feedback, but the feedback is advisory, not controlling. Each department processes feedback independently:

```
Analytics ──feedback──▶ Research (adjust research priorities)
Analytics ──feedback──▶ Product Production (adjust product features)
Analytics ──feedback──▶ Marketing (adjust format decisions)
Analytics ──feedback──▶ Sales (adjust offers)
Analytics ──feedback──▶ Operations (adjust infrastructure)
Analytics ──feedback──▶ Finance (adjust projections)

Feedback is INFORMATION, not COMMANDS. Each department decides independently
whether and how to act on analytics feedback.
```

---

## Section 6: Agent Moves

### 6.1 Agents Moving to Marketing Department

| Agent | Current Location | New Role | New Name |
|-------|-----------------|----------|----------|
| TikTok-Publisher | Multi-Platform Publishing | TikTok Division Head | TikTok-Marketing-Agent |
| Instagram-Publisher | Multi-Platform Publishing | Instagram Division Head | Instagram-Marketing-Agent |
| Pinterest-Publisher | Multi-Platform Publishing | Pinterest Division Head | Pinterest-Marketing-Agent |
| Reddit-Publisher | Multi-Platform Publishing | Reddit Division Head | Reddit-Marketing-Agent |
| Quora-Publisher | Multi-Platform Publishing | Quora Division Head | Quora-Marketing-Agent |
| Medium-Publisher | Multi-Platform Publishing | Medium Division Head | Medium-Marketing-Agent |
| Bluesky-Publisher | Multi-Platform Publishing | Bluesky Division Head | Bluesky-Marketing-Agent |
| YouTube (NEW) | Missing | YouTube Division Head | YouTube-Marketing-Agent |
| X (NEW) | Missing | X Division Head | X-Marketing-Agent |
| TikTok-Viral | Platform Viral Optimization | Deprecated — absorbed into TikTok-Marketing | (Eliminated) |
| Instagram-Viral | Platform Viral Optimization | Deprecated — absorbed into Instagram-Marketing | (Eliminated) |
| Pinterest-Viral | Platform Viral Optimization | Deprecated — absorbed into Pinterest-Marketing | (Eliminated) |
| Reddit-Viral | Platform Viral Optimization | Deprecated — absorbed into Reddit-Marketing | (Eliminated) |
| Quora-Viral | Platform Viral Optimization | Deprecated — absorbed into Quora-Marketing | (Eliminated) |
| Medium-Viral | Platform Viral Optimization | Deprecated — absorbed into Medium-Marketing | (Eliminated) |
| Bluesky-Viral | Platform Viral Optimization | Deprecated — absorbed into Bluesky-Marketing | (Eliminated) |

### 6.2 Agents with Modified Scope

| Agent | Current Scope | Modified Scope | Department |
|-------|--------------|----------------|------------|
| Content-Agent | Product creation + social content + blog + lead magnets + listing copy | Product creation + listing + lead magnets only. NO social content, NO blog. | Product Production |
| Video-Agent | Video creation + publishing | Video creation only. Publishing removed. | Product Production |
| Media-Agent | AI media generation + WoopSocial upload | AI media generation only. WoopSocial upload removed (now via Publishing-Agent). | Product Production |
| Marketing-Agent | High-level strategist | Department Head for 9 Marketing Divisions. Coordinating role. | Marketing |
| Sales-Agent | Sales + 9-platform publishing | Sales only. Publishing removed. | Sales |
| Publishing-Agent | Dispatch + schedule + dedup + 4-cycle schedule | Remains same BUT now exclusive gatekeeper. Only agent with WoopSocial MCP. | Marketing Operations |
| Research-Agent | 6+ output types | Single output: `research_package.json` | Research |
| Orchestrator-Agent | Defined but inactive | ACTIVE — cross-department coordination | Operations |
| Analytics-Agent | API success measurement | Per-platform engagement analytics + feedback loop | Analytics |

### 6.3 Agents with Unchanged Scope

| Agent | Department | Notes |
|-------|------------|-------|
| CEO-Agent | Executive | Keep — add active OKR tracking and go/no-go governance |
| Product-Agent | Product Production | Keep — product specs, pricing, go-to-market |
| Operations-Agent | Operations | Keep — infrastructure, system health |
| Automation-Agent | Operations | Keep — workflow orchestration |
| Finance-Agent | Finance | Keep — add per-product ROI tracking |
| Customer-Support-Agent | Product Production | Keep — post-purchase support |
| HR-Agent | Operations | Keep — HR functions |
| Partnerships-Agent | Sales | Keep — partnerships |
| Launch-Agent | Product Production | Keep — product launches |

---

## Section 7: Agent Eliminations

### 7.1 Eliminated Agents (Consolidated into Marketing Divisions)

| Agent | Reason for Elimination | Absorbed By |
|-------|----------------------|-------------|
| Multi-Platform-Publishing-Agent | Redundant with per-platform publishing agents. Publishing-Agent handles cross-platform dispatch. | Publishing-Agent |
| TikTok-Viral-Agent | Viral optimization is a capability of the TikTok division, not a separate agent | TikTok-Marketing-Agent |
| Instagram-Viral-Agent | Same as above | Instagram-Marketing-Agent |
| Pinterest-Viral-Agent | Same as above | Pinterest-Marketing-Agent |
| Reddit-Viral-Agent | Same as above | Reddit-Marketing-Agent |
| Quora-Viral-Agent | Same as above | Quora-Marketing-Agent |
| Medium-Viral-Agent | Same as above | Medium-Marketing-Agent |
| Bluesky-Viral-Agent | Same as above | Bluesky-Marketing-Agent |
| Competitor-Account-Scanner-Agent | Research intelligence — absorbed into Research-Agent capabilities | Research-Agent |
| Platform-Viral-Analyzer-Agent | Platform-specific analytics — absorbed into Analytics-Agent | Analytics-Agent |
| Content-Template-Mining-Agent | Research function — absorbed into Research-Agent | Research-Agent |
| Viral-Pattern-Research-Agent | Research function — absorbed into Research-Agent | Research-Agent |
| Trend-Monitoring-Agent | Research function — absorbed into Research-Agent | Research-Agent |
| Content-Strategy-Agent | Marketing strategy — absorbed into Marketing-Agent (Department Head) | Marketing-Agent |
| Thumbnail-Agent | Media production — absorbed into Media-Agent | Media-Agent |
| Viral-Content-Generator-Agent | Content creation — absorbed into Content-Agent | Content-Agent |
| YouTube-Script-Agent | Content creation — absorbed into Content-Agent | Content-Agent |
| Master-Intelligence-Agent | Central brain — role unclear. Absorbed into Orchestrator-Agent + CEO-Agent | Orchestrator-Agent / CEO-Agent |

### 7.2 Duplicate Agent Consolidations

| Duplicate Pair | Action | Target Agent |
|----------------|--------|--------------|
| Research-Agent (Systems) + Research-Agent (Phase 9) | Merge | Research-Agent (Phase 9 standard) |
| Content-Agent (Systems) + Content-Agent (Phase 9) | Merge | Content-Agent (Phase 9, Product Production scope) |
| Product-Agent (Systems) + Product-Agent (Phase 9) | Merge | Product-Agent (Phase 9 standard) |
| Marketing-Agent (Systems) + Marketing-Agent (Phase 9) | Merge | Marketing-Agent (Department Head) |

### 7.3 Elimination Summary

| Category | Before | Eliminated | After |
|----------|--------|-----------|-------|
| Systems-Based (Legacy) | 14 | 14 (all deprecated) | 0 |
| Phase 9 Domain | 39 | 18 (consolidated into divisions) | 21 |
| Product Department (Pipeline) | 8 | 0 | 8 |
| Content Research | 3 | 3 | 0 |
| Content Creation | 2 | 2 | 0 |
| Master Intelligence | 1 | 1 | 0 |
| Content Intelligence | 2 | 2 | 0 |
| Content Strategy | 1 | 1 | 0 |
| Video & Visual | 1 | 1 | 0 |
| Multi-Platform Publishing | 8 | 8 | 0 |
| Platform Viral Optimization | 7 | 7 | 0 |
| **New Marketing Divisions** | 0 | N/A | **+9** |
| **Total** | **86** | **-59** | **~27 clean agents** |

---

## Section 8: Workflow Changes

### 8.1 New Workflows Required

| Workflow | Department | Description |
|----------|------------|-------------|
| W-PDE: Platform Decision Engine | Marketing | Each division runs independently to decide format before content creation |
| W-RP: Research Package Production | Research | Standardized workflow producing `research_package.json` only |
| W-MD: Marketing Division Operations | Marketing | Per-division workflow: receive research → PDE → request content → build PlatformPackage → handoff to Publishing |
| W-PF: Per-Platform Analytics | Analytics | Collect engagement data per platform, produce per-division analytics reports |
| W-CL: Closed-Loop Feedback | Analytics → All | Structured feedback delivery to each department (advisory, not controlling) |
| W-CO: CEO Operational Review | Executive | Daily KPI review, OKR tracking, go/no-go decisions |

### 8.2 Workflows Requiring Modification

| Workflow | Current | Modified |
|----------|---------|----------|
| W1: Product Creation Pipeline | Research-Agent + Content-Agent + Product-Agent | Research-Agent produces `research_package.json`. Product Production (Content-Agent + Product-Agent + Media-Agent + Video-Agent) creates product independently. Marketing receives product + research_package and runs PDE. |
| W2: Sales Boost — Discount Campaign | Calls Content-Agent for promotional graphics | Marketing divisions create promotional content. Content-Agent not called. |
| Product Launch SOP | Calls Content-Agent for both creation AND promotion | Content-Agent does creation only. Marketing divisions handle promotion. |
| Weekly Acquisition Review | Calls Research-Agent to "pull sales data" | Analytics-Agent pulls data. Research-Agent consumes analytics output. |

### 8.3 Workflows to Deprecate

| Workflow | Reason | Replacement |
|----------|--------|-------------|
| Any workflow calling Research-Agent for non-research tasks | Research produces exactly one output | All research consumption → read `research_package.json` |
| Any workflow calling Content-Agent for social content | Marketing creates social content | Marketing division workflows |
| Any workflow calling Sales-Agent for publishing | Sales does not publish | Publishing-Agent (Marketing Operations) |
| Any workflow calling Video-Agent for publishing | Video-Agent does not publish | Publishing-Agent (Marketing Operations) |

### 8.4 Workflow: Platform Decision Engine (New — CRITICAL)

```
┌──────────────────────────────────────────────────────────────────┐
│  W-PDE: Platform Decision Engine                                  │
│  Run by each Marketing Division independently                     │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  Input: research_package.json                                     │
│  Input: Product (from Product Production)                         │
│  Input: Per-platform analytics (from Analytics Dept)              │
│                                                                   │
│  Steps:                                                           │
│                                                                   │
│  1. RECEIVE research_package.json                                 │
│     └─ Extract platform-specific insights from                    │
│        platform_opportunities section                             │
│                                                                   │
│  2. ANALYZE platform context                                      │
│     └─ Platform-specific: trending formats, top content types,    │
│        audience behavior, peak engagement times                   │
│                                                                   │
│  3. DECIDE content_type                                           │
│     └─ Options: education | product | trust | discovery           │
│     └─ Based on: platform strength, audience intent, product type │
│                                                                   │
│  4. DECIDE format                                                 │
│     └─ Options vary by platform:                                  │
│        TikTok: video (reel) only                                  │
│        Instagram: video (reel) | image (carousel) | story         │
│        Pinterest: image (pin) | video                             │
│        Reddit: text | link | image                                │
│        Quora: text (answer) | link                                │
│        Medium: text (article)                                     │
│        Bluesky: text | link | image                               │
│        YouTube: video (short | longform)                          │
│        X: text | image | link                                     │
│                                                                   │
│  5. DECIDE media_type                                             │
│     └─ Options: tutorial | showcase | testimonial | behind_scenes │
│        | hook | comparison | thought_leadership                   │
│                                                                   │
│  6. DECIDE publishing_format                                      │
│     └─ Platform-specific delivery format                          │
│                                                                   │
│  7. DECIDE CTA                                                    │
│     └─ Options: link_in_bio | swipe_up | comment | save | share  │
│        | visit_shop | download                                    │
│                                                                   │
│  8. DECIDE distribution_strategy                                  │
│     └─ Timing, frequency, promotion type                          │
│                                                                   │
│  9. OUTPUT PlatformDecision                                       │
│     └─ production_requirements.json (to Product Production)       │
│     └─ PlatformPackage (to Publishing-Agent)                     │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

---

## Section 9: Implementation Roadmap

### Phase 1: Foundation (Days 1-7) — No code changes, structural only

| # | Action | Owner | Dependencies |
|---|--------|-------|-------------|
| 1.1 | Create 9 Marketing Division agent definitions (role.md, goals.md, tools.md, workflows.md) | Architecture | None |
| 1.2 | Define Platform Decision Engine schema (PlatformDecision, production_requirements.json, PlatformPackage) | Architecture | 1.1 |
| 1.3 | Standardize `research_package.json` schema | Research + Architecture | None |
| 1.4 | Deprecate Systems-Based (Legacy) agents in documentation | Architecture | None |
| 1.5 | Document scope modifications for Content-Agent, Video-Agent, Media-Agent, Sales-Agent | Architecture | None |
| 1.6 | Update Stack/Installed-Agents.md with new department structure | Architecture | 1.1-1.5 |
| 1.7 | Update content-engine.md to reflect Marketing Department ownership of PlatformPackage derivation | Architecture + Marketing | 1.1 |

### Phase 2: Data Pipeline (Days 8-21) — Analytics infrastructure

| # | Action | Owner | Dependencies |
|---|--------|-------|-------------|
| 2.1 | Add engagement data collection to Analytics-Agent (platform API → analytics pipeline) | Engineering | None |
| 2.2 | Add `content_type` field to publishing log formats | Engineering | None |
| 2.3 | Fix per-platform analytics tracking (engagement_score population) | Engineering | 2.1 |
| 2.4 | Build per-Marketing-division analytics view | Engineering | 2.2, 2.3 |
| 2.5 | Add data quality assertions (fail fast when engagement scores are all zeros) | Engineering | 2.1 |
| 2.6 | Wire content-memory technique tracking to actual performance data | Engineering | 2.1 |

### Phase 3: Publishing Gatekeeping (Days 15-28) — MCP consolidation

| # | Action | Owner | Dependencies |
|---|--------|-------|-------------|
| 3.1 | Remove WoopSocial MCP from Content-Agent, Video-Agent, Sales-Agent | Engineering | None |
| 3.2 | Remove WoopSocial MCP from Marketing-Agent | Engineering | 3.1 |
| 3.3 | Verify only Publishing-Agent has WoopSocial MCP access | Engineering | 3.2 |
| 3.4 | Update Publishing-Agent workflows to accept PlatformPackages from Marketing divisions | Engineering | Phase 1 |
| 3.5 | Implement PlatformPackage → WoopSocial post mapping | Engineering | 3.4 |

### Phase 4: Workflow Migration (Days 22-42) — Behavioral changes

| # | Action | Owner | Dependencies |
|---|--------|-------|-------------|
| 4.1 | Modify Product Creation Pipeline (W1) to separate Product Production from Marketing | Architecture | Phase 1 |
| 4.2 | Modify Sales Boost workflow (W2) — Content-Agent no longer creates promotional content | Architecture | Phase 1, 3.1 |
| 4.3 | Implement Platform Decision Engine workflow (W-PDE) | Engineering + Marketing | Phase 1 |
| 4.4 | Implement Research Package workflow (W-RP) | Engineering + Research | 1.3 |
| 4.5 | Modify Weekly Acquisition Review — Analytics pulls data | Architecture | Phase 2 |
| 4.6 | Activate Orchestrator-Agent for cross-department coordination | Operations | None |
| 4.7 | Implement CEO-Agent daily KPI review and go/no-go process | Executive | Phase 2 |

### Phase 5: Agent Consolidation (Days 35-56) — Cleanup

| # | Action | Owner | Dependencies |
|---|--------|-------|-------------|
| 5.1 | Merge duplicate Research-Agent, Content-Agent, Product-Agent, Marketing-Agent | Architecture | Phase 1 |
| 5.2 | Eliminate 7 Platform Viral Optimization agents (absorbed into divisions) | Architecture | Phase 1 |
| 5.3 | Eliminate Content Research agents (absorbed into Research-Agent) | Architecture | 1.3 |
| 5.4 | Eliminate Content Strategy, Content Intelligence, Master Intelligence agents | Architecture | Phase 1 |
| 5.5 | Remove deprecated Systems-Based (Legacy) agents | Architecture | 1.4 |
| 5.6 | Final agent count: 86 → ~27 | Architecture | All |

### Phase 6: Optimization (Days 50-70) — Perfection

| # | Action | Owner | Dependencies |
|---|--------|-------|-------------|
| 6.1 | Build per-platform engagement analytics for each Marketing Division | Engineering | Phase 2 |
| 6.2 | Build feedback loop (Analytics → Department recommendations) | Engineering | Phase 2 |
| 6.3 | Add YouTube-Marketing and X-Marketing divisions (currently missing) | Architecture | Phase 1 |
| 6.4 | Implement per-product ROI tracking (Finance Department) | Engineering | Phase 2 |
| 6.5 | Audit agent documentation for boundary compliance | Architecture | Phase 5 |
| 6.6 | Final governance rules enforcement | Architecture | All |

### Implementation Timeline

```
Phase 1: Foundation        ████████████░░░░░░░░░░░░░░░░   Day 1-7
Phase 2: Data Pipeline     ░░░░████████████████░░░░░░░░   Day 8-21
Phase 3: Publishing Gate   ░░░░░░░░░░██████████░░░░░░░░   Day 15-28
Phase 4: Workflow Changes  ░░░░░░░░░░░░████████████████   Day 22-42
Phase 5: Agent Cleanup     ░░░░░░░░░░░░░░░░████████████   Day 35-56
Phase 6: Optimization      ░░░░░░░░░░░░░░░░░░░░████████   Day 50-70

Total: ~70 days to full target architecture compliance
```

---

## Appendix A: Violation Severity Matrix

| Violation ID | Description | Department | Severity | Effort to Fix | Priority |
|-------------|-------------|-----------|----------|--------------|----------|
| M1 | No per-platform Marketing divisions | Marketing | Critical | Medium | P0 |
| M2 | No Platform Decision Engine | Marketing | Critical | High | P0 |
| M6 | YouTube/Missing per-platform agents | Marketing | Medium | Low | P1 |
| M8 | content-engine owned by wrong dept | Marketing | High | Low | P1 |
| P1 | Content-Agent creates social content | Product/Marketing | Critical | Low | P1 |
| M3 | Sales-Agent publishes 9 platforms | Sales/Marketing | High | Low | P1 |
| M5 | WoopSocial over-exposed | Marketing | High | Low | P1 |
| R1 | Research produces 6+ outputs | Research | High | Medium | P2 |
| A1 | Analytics D-rated | Analytics | Critical | High | P0 |
| P4 | Video-Agent publishes | Product/Marketing | High | Low | P1 |
| S1 | Sales-Agent publishes | Sales/Marketing | High | Low | P1 |
| C2 | 86 agents with massive overlap | All | Critical | High | P1 |
| O3 | Orchestrator-Agent inactive | Operations | High | Low | P2 |
| C4 | No cross-dept coordination | All | High | Medium | P2 |

**Priority Guide:**
- **P0** — Blocking. Must fix before any meaningful progress.
- **P1** — Required for Phase 1. Structural changes needed before workflows can be migrated.
- **P2** — Phase 2-3. Data/analytics improvements needed for full compliance.

---

## Appendix B: Current Agent → Target Department Mapping

| Current Agent | Count | Target Department | Status |
|--------------|-------|-------------------|--------|
| Research-Agent | 1 | Research | Scope reduce |
| Product-Agent | 1 | Product Production | Keep |
| Content-Agent | 1 | Product Production | Scope reduce |
| Video-Agent | 1 | Product Production | Remove publishing |
| Media-Agent | 1 | Product Production | Remove WoopSocial |
| Customer-Support-Agent | 1 | Product Production | Keep |
| Launch-Agent | 1 | Product Production | Keep |
| Marketing-Agent | 1 | Marketing (Dept Head) | Repurpose |
| TikTok-Marketing-Agent (new) | 1 | Marketing (TikTok Div) | CREATE |
| Instagram-Marketing-Agent (new) | 1 | Marketing (Instagram Div) | CREATE |
| Pinterest-Marketing-Agent (new) | 1 | Marketing (Pinterest Div) | CREATE |
| Reddit-Marketing-Agent (new) | 1 | Marketing (Reddit Div) | CREATE |
| Quora-Marketing-Agent (new) | 1 | Marketing (Quora Div) | CREATE |
| Medium-Marketing-Agent (new) | 1 | Marketing (Medium Div) | CREATE |
| Bluesky-Marketing-Agent (new) | 1 | Marketing (Bluesky Div) | CREATE |
| YouTube-Marketing-Agent (new) | 1 | Marketing (YouTube Div) | CREATE |
| X-Marketing-Agent (new) | 1 | Marketing (X Div) | CREATE |
| Publishing-Agent | 1 | Marketing Operations | Keep, exclusive gatekeeper |
| Sales-Agent | 1 | Sales | Scope reduce |
| Partnerships-Agent | 1 | Sales | Keep |
| Analytics-Agent | 1 | Analytics | Rebuild engagement pipeline |
| Operations-Agent | 1 | Operations | Minor scope adjust |
| Automation-Agent | 1 | Operations | Keep |
| Orchestrator-Agent | 1 | Operations | ACTIVATE |
| HR-Agent | 1 | Operations | Keep |
| Finance-Agent | 1 | Finance | Add per-product ROI |
| CEO-Agent | 1 | Executive | ACTIVATE |
| **TARGET AGENT COUNT** | **~27** | | **From 86 → ~27** |

---

*Audit performed 2026-06-25. All findings verified against current agent documentation, business files, and content-engine architecture.*
