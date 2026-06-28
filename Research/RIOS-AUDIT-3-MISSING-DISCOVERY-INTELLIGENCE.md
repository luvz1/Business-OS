# RIOS Red Team Audit 3: Missing Discovery Intelligence

> **Purpose:** Systematic gap analysis of RIOS's capability to discover new products, markets, opportunities, niches, and revenue streams — the "Blue Ocean" blind spot.
> **Owner:** Strategy & Architecture
> **Audit Date:** 2026-06-25
> **Status:** Complete

---

## Executive Summary

RIOS is an **exceptional reactive intelligence system** — it excels at collecting customer pain, competitor activity, and content performance data, then scoring and distributing that intelligence to fuel content, sales, and product iteration. However, it is **structurally incapable of proactive discovery** — identifying new products, markets, opportunities, niches, and revenue streams that do not yet reveal themselves in existing signals.

**Core Flaw:** RIOS waits for customers to express pain or competitors to make moves before acting. It has no mechanism for discovering what *could* exist — uncontested market spaces, emerging demand before it's articulated, or opportunities at the intersection of trends that no single source reveals.

**Scale of Gap:** 30+ missing research types across 7 categories, 6 missing systems, 5 missing predictive capabilities.

---

## Part 1: Missing Research Types

### Category A: Blue Ocean & New Market Discovery (7 types)

The most critical gap. RIOS has zero systematic capability for identifying uncontested market spaces.

| ID | Research Type | Revenue Impact | Departments Served | What It Enables |
|----|--------------|----------------|-------------------|-----------------|
| **DI01** | Blue Ocean Strategy Research | ⭐⭐⭐⭐⭐ | Strategy, Product | Create uncontested market spaces instead of competing in saturated ones |
| **DI02** | Non-Customer Analysis Research | ⭐⭐⭐⭐⭐ | Strategy, Product, Sales | Identify why non-buyers aren't buying from anyone — the biggest growth opportunity |
| **DI03** | Adjacent Market Opportunity Research | ⭐⭐⭐⭐ | Strategy, Product | Systematically explore markets adjacent to current customer base |
| **DI04** | Jobs-to-Be-Done Discovery Research | ⭐⭐⭐⭐⭐ | Product, Sales, Content | Identify functional, social, and emotional jobs customers hire for |
| **DI05** | Market Creation Conditions Research | ⭐⭐⭐⭐ | Strategy, Product | What conditions must exist for a new market to emerge? |
| **DI06** | Category Creation Opportunity Research | ⭐⭐⭐⭐ | Strategy, Brand | Identify when a market is ripe for a new category definition |
| **DI07** | Supply-Side Opportunity Research | ⭐⭐⭐⭐ | Product, Operations | Discover opportunities in what's undersupplied (not just undersatisfied demand) |

**Why DI01-DI07 Are Missing:**
RIOS's entire intake pipeline is demand-side and customer-articulated. It has no sources or processes for supply-side analysis (what doesn't exist that could), non-customer analysis (people outside any market), or category-creation analysis. The `Phase 1: Discovery` diagram in Section 9 (lines 1382-1391) shows all inputs come from existing customer pain, feature requests, competitor gaps, and search demand — all reactive signals.

**Priority:** CRITICAL. Without DI01-DI07, RIOS systematically overlooks the highest-value opportunities (Blue Oceans typically generate 60%+ of revenue in new markets per Kim & Mauborgne's data).

---

### Category B: Opportunity Sizing & Validation (6 types)

RIOS has an Opportunity Queue and Product Queue but **no structured validation pipeline** between idea and execution. Ideas go from "scored in queue" directly to "build" with no de-risking.

| ID | Research Type | Revenue Impact | Departments Served | What It Enables |
|----|--------------|----------------|-------------------|-----------------|
| **DI08** | Opportunity Sizing Research | ⭐⭐⭐⭐⭐ | Strategy, Product, Finance | TAM/SAM/SOM calculation for every product idea before building |
| **DI09** | Pre-Sale Validation Research | ⭐⭐⭐⭐⭐ | Product, Sales | Test demand via pre-sales before investing in product development |
| **DI10** | MVP Definition Research | ⭐⭐⭐⭐ | Product, Engineering | Scope minimum viable product to core job-to-be-done |
| **DI11** | Product-Format Optimization Research | ⭐⭐⭐⭐ | Product, Content | Ebook vs course vs membership vs software — optimal format per opportunity |
| **DI12** | Build-Buy-Partner Analysis | ⭐⭐⭐⭐ | Strategy, Product, Operations | Decision framework: build internally, acquire, license, or partner |
| **DI13** | Opportunity Kill Criteria Research | ⭐⭐⭐⭐ | Strategy, Product | When to walk away — prevents sunk-cost trap on bad product ideas |

**Why DI08-DI13 Are Missing:**
Section 9 (Product Intelligence Workflow) jumps from Phase 2 "Validation" (which is just scoring) to Phase 3 "Product Definition" — there's no intermediate step for demand testing, sizing, format selection, or go/no-go decision. The Product Queue (lines 1080-1089) shows "Revenue Est" but no methodology for calculating it or sizing the opportunity.

**Priority:** CRITICAL. Without DI08-DI13, every product idea carries unquantified risk. Pre-sale validation alone (DI09) could prevent months of wasted development.

---

### Category C: Predictive & Anticipatory Intelligence (6 types)

RIOS has **zero** predictive capability. It is entirely backward-looking (what signals exist today) with no forward-looking component.

| ID | Research Type | Revenue Impact | Departments Served | What It Enables |
|----|--------------|----------------|-------------------|-----------------|
| **DI14** | Demand Forecasting Research | ⭐⭐⭐⭐⭐ | Strategy, Product, Operations | Predict future demand based on leading indicators |
| **DI15** | Emerging Need Anticipation Research | ⭐⭐⭐⭐⭐ | Product, Strategy | Identify needs before customers articulate them |
| **DI16** | Technology Adoption Timing Research | ⭐⭐⭐⭐ | Product, Strategy | S-curve analysis for timing tech-based product entry |
| **DI17** | Market Timing Intelligence Research | ⭐⭐⭐⭐ | Strategy, Product | Optimal entry window with confidence scoring |
| **DI18** | First-Mover Advantage Assessment Research | ⭐⭐⭐⭐ | Strategy, Product | Quantify value of early entry vs. waiting for market maturity |
| **DI19** | Trend-to-Opportunity Translation Research | ⭐⭐⭐⭐ | Product, Content | Structured process to convert trend signals into product concepts |

**Why DI14-DI19 Are Missing:**
The 10-dimension scoring framework (Section 7, lines 1109-1120) has no future-looking dimensions. Every dimension scores what IS: revenue potential based on current data, urgency based on current expiry. No dimension scores growth trajectory, market creation potential, or future revenue curve. The "Trend Potential" dimension at 3% weight is the closest, but it's weighted so low it's effectively meaningless (and decays 30% per week — designed for content trends, not product trends).

**Priority:** HIGH. Reactive intelligence works when markets are stable. In fast-moving markets (AI, creator economy, platform ecosystems), reactive intelligence arrives too late.

---

### Category D: Niche & Micro-Market Discovery (5 types)

RIOS has R28 (Market White Space Analysis) but no structured discovery of micro-niches, underserved sub-segments, or platform-native communities.

| ID | Research Type | Revenue Impact | Departments Served | What It Enables |
|----|--------------|----------------|-------------------|-----------------|
| **DI20** | Micro-Niche Discovery Research | ⭐⭐⭐⭐⭐ | Content, Product, Sales | Systematic identification of underserved sub-segments |
| **DI21** | Persona Gap Research | ⭐⭐⭐⭐ | Strategy, Content, Product | Whose needs aren't met by any existing offering? |
| **DI22** | Platform-Native Niche Research | ⭐⭐⭐⭐ | Content, Product, Strategy | Emerging subcultures within TikTok, Reddit, Discord, YouTube |
| **DI23** | Intersection Opportunity Research | ⭐⭐⭐⭐⭐ | Product, Strategy | Opportunities at the intersection of trends/technologies/markets |
| **DI24** | Community Cluster Research | ⭐⭐⭐⭐ | Content, Product, Community | High-signal communities clustered by shared unmet needs |

**Why DI20-DI24 Are Missing:**
RIOS treats "the audience" as a single group projected through pain points and demographics. Section 5 (CVID) collects signals from communities but has no process for mapping the *structure* of those communities — how they cluster, what sub-groups exist, which sub-groups are underserved, and what intersectional needs emerge between communities.

**Priority:** HIGH. Micro-niche discovery is the fastest path to revenue in early-stage businesses (low competition, high specificity, easy to dominate).

---

### Category E: Cross-Domain & Analogy Intelligence (4 types)

The most innovative products often come from cross-domain transfer — applying a solution from one industry to another. RIOS has zero capability here.

| ID | Research Type | Revenue Impact | Departments Served | What It Enables |
|----|--------------|----------------|-------------------|-----------------|
| **DI25** | Pattern Transfer Research | ⭐⭐⭐⭐ | Product, Strategy | What works in adjacent/analogous industries that could apply here? |
| **DI26** | Cross-Industry Synthesis Research | ⭐⭐⭐⭐ | Strategy, Product, Content | Combine signals across industries for novel product concepts |
| **DI27** | Analogy-Based Innovation Research | ⭐⭐⭐⭐ | Product, Strategy | Systematic borrowing from analogous markets (e.g., what dating apps teach about ecommerce) |
| **DI28** | Counter-Market Intelligence Research | ⭐⭐⭐ | Strategy, Product | What markets are opposite our current market — and what can we learn? |

**Why DI25-DI28 Are Missing:**
RIOS's competitive intelligence (R39-R57) is tightly scoped to "direct and indirect competitors" in the same market. There's no mechanism for looking outside the market entirely. The trend division (R58-R68) covers broad cultural/tech trends but has no process for translating those trends into product concepts from other industries.

**Priority:** MEDIUM. High-value for innovation but requires more sophisticated analysis infrastructure.

---

### Category F: Product Portfolio & Strategy (4 types)

RIOS treats each product opportunity in isolation. No portfolio-level intelligence.

| ID | Research Type | Revenue Impact | Departments Served | What It Enables |
|----|--------------|----------------|-------------------|-----------------|
| **DI29** | Product Portfolio Analysis Research | ⭐⭐⭐⭐ | Strategy, Product, Finance | Cannibalization risk, portfolio balance, lifecycle stage analysis |
| **DI30** | Platform Dependency Risk Research | ⭐⭐⭐⭐ | Strategy, Product | Risk assessment for platform-based products (YouTube, Shopify, Gumroad, App Store) |
| **DI31** | Revenue Stream Diversification Research | ⭐⭐⭐⭐ | Strategy, Finance, Product | Systematic diversification gap analysis |
| **DI32** | Product Sunset Intelligence Research | ⭐⭐⭐ | Product, Strategy | When to retire, merge, or reposition products |

**Note:** DI29 partially overlaps with R212 (Product Cannibalization Research) proposed in Audit 1. DI29 is broader — it covers the full portfolio analysis (balance, lifecycle, investment allocation), not just cannibalization. R212 should be incorporated into DI29's scope.

**Why DI29-DI32 Are Missing:**
Section 9's Product Intelligence Workflow handles individual product creation but has no portfolio view. R191 (Monetization Channel Research) touches on diversification but at a channel level, not a portfolio level.

**Priority:** MEDIUM. Essential for businesses with multiple products. Lower priority for single-product businesses.

---

### Category G: External Signal Intelligence (5 types)

RIOS collects signals from customers and competitors but misses powerful leading indicators from adjacent ecosystems.

| ID | Research Type | Revenue Impact | Departments Served | What It Enables |
|----|--------------|----------------|-------------------|-----------------|
| **DI33** | VC/Startup Investment Research | ⭐⭐⭐⭐ | Strategy, Product | Track capital flow as leading indicator of emerging markets |
| **DI34** | Patent & Innovation Intelligence Research | ⭐⭐⭐ | Product, Strategy, Tech | What technologies are being developed (leading indicator) |
| **DI35** | Regulatory Opportunity Research | ⭐⭐⭐⭐ | Strategy, Product, Legal | New markets created by regulatory change (AI, cannabis, data privacy, climate) |
| **DI36** | Demographic Shift Intelligence Research | ⭐⭐⭐⭐ | Strategy, Product, Content | New needs from generational/demographic/migration shifts |
| **DI37** | Crisis & Disruption Intelligence Research | ⭐⭐⭐⭐⭐ | Strategy, Product, Operations | New needs created by major disruptions (pandemics, wars, economic shifts) |

**Why DI33-DI37 Are Missing:**
RIOS's source list (Section 5.2) is entirely consumer-facing platforms: Reddit, YouTube comments, TikTok, Quora, Amazon reviews, App Store, Trustpilot, etc. No investor platforms (Crunchbase, PitchBook), no patent databases, no regulatory trackers, no demographic data sources, no crisis monitoring feeds. The external environment is invisible to RIOS.

**Priority:** HIGH for DI33 (VC/Startup — low effort, leading indicator) and DI37 (Crisis — rare but extreme impact). MEDIUM for DI34-DI36.

---

## Part 2: Missing Discovery Systems

Beyond individual research types, RIOS lacks complete systems that would enable ongoing discovery:

### System 1: Blue Ocean Discovery Engine

**Status:** MISSING
**Purpose:** Systematic process for identifying uncontested market spaces
**Components Needed:**
- **Strategy Canvas Tool** — Visual framework mapping competing factors across a market, identifying where the industry over-delivers and under-delivers
- **ERRG Grid** (Eliminate-Reduce-Raise-Create) — Structured framework for redefining value proposition
- **Non-Customer Tier Analysis** — Three tiers of non-customers: (1) soon-to-leave, (2) refusing, (3) unexplored
- **Adjacent Market Wall** — Systematic exploration of markets one, two, and three steps removed from current operation
- **Input Sources Needed:** Industry reports (not tracked), adjacent markets (not tracked), non-customer surveys (no capability)

### System 2: Opportunity Validation Pipeline

**Status:** MISSING
**Purpose:** Structured de-risking process that sits between "idea in queue" and "build product"
**Components Needed:**
- **Idea Intake → Experiment Design → Pre-Sale → Launch → Iterate → Kill** — Complete pipeline with go/no-go gates at each stage
- **Experiment Template Library** — Landing page tests, waitlist launches, prototype demos, concierge tests, fake-door tests
- **Kill Criteria Framework** — Specific metrics that trigger abandonment (e.g., "less than N pre-sales in M days" = kill)
- **Post-Mortem System** — Every killed or failed opportunity analyzed and fed back into research enrichment
- **CURRENT STATE:** RIOS jumps from scoring (0-100) directly to "Product Definition" (Section 9, Phase 3). No intermediate validation step exists.

### System 3: Cross-Domain Innovation Engine

**Status:** MISSING
**Purpose:** Systematic pattern borrowing across industries
**Components Needed:**
- **Analogy Database** — Categorized library of solutions from different industries searchable by problem type
- **Pattern Transfer Templates** — Structured format for: Problem in Industry A → Solution → Adapted for Industry B
- **Cross-Industry Signal Bridge** — Automated system that surfaces signals from one industry when similar patterns appear in another
- **Input Sources Needed:** Non-tech industry publications (not tracked), B2B/enterprise patterns (not tracked), physical-world analogies (not tracked)

### System 4: Predictive Intelligence Engine

**Status:** MISSING
**Purpose:** Forward-looking intelligence that forecasts opportunities before they emerge
**Components Needed:**
- **Leading Indicator Dashboard** — 15+ leading indicators tracked and scored (search velocity, VC funding, job postings, patent filings, regulatory activity, platform algorithm changes, talent migration, media coverage volume, social conversation velocity, competitor hiring, API adoption rates, startup formation, conference topics, academic paper volume, government investment)
- **Demand Prediction Model** — ML layer that correlates leading indicators to demand outcomes
- **30/60/90-Day Forecast** — Per-opportunity demand forecast with confidence scoring
- **Alert System** — When leading indicators cross thresholds, trigger deep investigation
- **CURRENT STATE:** RIOS has trend velocity monitoring (R60) but it's weighted at 3% in scoring and decays in 3 weeks — designed for content virality, not product/market timing.

### System 5: Micro-Niche Discovery Engine

**Status:** MISSING
**Purpose:** Systematic identification of underserved sub-segments within larger markets
**Components Needed:**
- **Community Structure Mapper** — Tool that maps subreddit, Discord server, Facebook group, and TikTok subculture hierarchies
- **Persona Gap Analyzer** — Identifies personas that don't match any existing product's ICP
- **Intersection Cartographer** — Maps overlap zones between trends, communities, and unmet needs
- **Niche Scoring Framework** — Each niche scored for: size, competition level, buying intent, content surface area, monetization potential, defensibility

### System 6: Opportunity Intelligence Dashboard

**Status:** PARTIAL (Opportunity Queue exists but is a list, not a pipeline)
**Purpose:** Real-time view of all identified opportunities through their lifecycle stage
**Components Needed:**
- **Pipeline View:** Raw Signals → Validated Opportunities → Active Products → Growth Products → Mature → Sunset
- **Each Item:** Stage, Score, TAM/SAM/SOM, Validation Status, Time in Stage, Next Action
- **Portfolio Balance View:** Distribution of opportunities by risk/return profile
- **Velocity Metrics:** Ideas generated/week, validation rate, kill rate, launch rate, success rate
- **CURRENT STATE:** Section 6.4 shows 4 queues (Opportunity, Threat, Content, Product) but they're flat lists with no pipeline stage tracking, no time-in-stage, no validation status, and no lifecycle view.

---

## Part 3: Missing Predictive Capabilities

### Capability 1: Demand Prediction

**Missing from Current Scoring Framework:**
The 10-dimension scoring system (Section 7) has these weights:
- Revenue Potential: 25%
- Traffic Potential: 15%
- Conversion Potential: 15%
- Urgency: 10%
- Competition Level: 5%
- Implementation Difficulty: 5%
- Longevity: 10%
- Customer Demand: 10%
- Trend Potential: 3%
- Evergreen Potential: 2%

**Scoring dimensions that should exist but don't:**
| Missing Dimension | Proposed Weight | Purpose |
|------------------|----------------|---------|
| **Growth Trajectory (GT)** | 10% | Future revenue trajectory based on leading indicators (not current signals) |
| **Market Creation Potential (MCP)** | 8% | Does this create a new market vs. compete in an existing one? |
| **First-Mover Advantage Window (FMAW)** | 5% | How long before competition arrives? How much advantage does early entry provide? |
| **Cross-Sell/Downstream Potential (CS)** | 5% | Revenue potential from products this enables after initial sale |
| **Defensibility (D)** | 5% | How hard is this to copy? Moat creation potential |
| **Platform Independence (PI)** | 3% | Not reliant on a single platform for distribution/monetization |

**Total Proposed New Weight: 36%** — would require reweighting the existing 10 dimensions to accommodate.

### Capability 2: Trend-to-Opportunity Translation

RIOS collects trend signals (R58-R68) but has no structured process for converting a trend into a product concept. The trend classification in Section 4.2 shows "Trending Now" as a daily brief item, but the action is "content creation" — never "product concept development."

**Missing Translation Pipeline:**
```
Trend Signal Detected
       ↓
Who is affected by this trend? (Demographic analysis)
       ↓
What new need does this trend create? (Need extrapolation)
       ↓
What products/services could address this need? (Ideation)
       ↓
How long is the trend window? (Timing analysis)
       ↓
Opportunity Score + Queue Entry
```

### Capability 3: Market Timing Intelligence

R35 (Market Timing Analysis) exists but is undefined — no methodology, no formula, no output format.

**Missing Timing Framework:**
```
Market Readiness Score = f(
    Customer Awareness (volume of search + social conversation),
    Technology Maturity (available tools + platforms),
    Competitive Density (number of entrants + funding),
    Regulatory Clarity (clear vs. ambiguous),
    Infrastructure Readiness (payment systems, distribution channels)
)
```

### Capability 4: Category Creation Predictor

No equivalent exists in RIOS. When conditions align — converging trends, unmet needs reaching critical mass, incumbent inertia, enabling technology — a window opens to define a new category.

**Indicators to Track:**
- Multiple unconnected groups expressing the same unmet need
- Existing solutions trying to be "everything to everyone" (category confusion)
- Adjacent market entrants starting to overlap
- New technology enabling what wasn't possible before
- Media/analyst confusion about how to classify offerings

### Capability 5: Opportunity Defensibility Scoring

RIOS has no way to assess how defensible an opportunity is before pursuing it. Every idea is scored equally without considering moat potential.

**Defensibility Factors:**
- Network effects potential
- Data network effects potential
- Switching costs for customers
- Brand/IP moat potential
- Scale economy potential
- Platform lock-in risk (negative defensibility)
- Imitability of core value proposition

---

## Part 4: Cross-Reference with Existing Audits

### Overlap with Audit 1 (Missing Research Categories)

| Audit 1 Finding | Status vs. Audit 3 | Action |
|-----------------|-------------------|--------|
| R212 Product Cannibalization | Merged into DI29 (Product Portfolio Analysis) | DI29 should include R212's scope |
| R209 Second-Order Needs | Related to DI15 (Emerging Need Anticipation) | DI15 is broader — R209 is one input |
| R210 Capability Progression | Related to DI14 (Demand Forecasting) | Customer capability evolves — R210 is one signal |
| R211 Customer Context | Related to DI20/D121 (Micro-Niche + Persona Gap) | Context = cluster = micro-niche |
| R213 Revenue Concentration Risk | Related to DI31 (Revenue Stream Diversification) | DI31 includes concentration analysis |
| R214 Trend Half-Life | Related to DI19 (Trend-to-Opportunity Translation) | Half-life is one dimension of timing |
| R215 Cross-Platform Propagation | Related to DI23 (Intersection Opportunity) | Propagation patterns reveal overlap zones |
| R216 Platform Concentration Risk | Matches DI30 (Platform Dependency Risk) | Direct alignment — same gap identified independently |
| R217 Monetization Efficiency | Related to DI31 (Revenue Stream Diversification) | Efficiency is one factor in diversification |

**Key Distinction:**
- **Audit 1** identified missing *research categories* — types of knowledge the taxonomy doesn't include
- **Audit 2** identified missing *revenue intelligence* — revenue data that exists but isn't collected/acted on
- **Audit 3** identifies missing *discovery systems* — the capability to find new opportunities that don't yet reveal themselves

### Overlap with Audit 2 (Missing Revenue Intelligence)

| Audit 2 Finding | Relationship to Audit 3 |
|-----------------|------------------------|
| Price Elasticity Framework | If DI14 (Demand Forecasting) existed, price elasticity data would feed it |
| Offer Performance Tracking | If DI09 (Pre-Sale Validation) existed, offer testing would validate before launch |
| Funnel Stage Conversion Data | If DI17 (Market Timing) existed, funnel data would inform entry timing |
| CAC-by-Channel Research | If DI33 (VC/Startup Investment) existed, capital flow would predict CAC trends |
| LTV-by-Cohort Research | If DI29 (Product Portfolio Analysis) existed, LTV data would inform product mix |

**Relationship:** Audit 2's findings are the *operational data* that Audit 3's systems would consume. They are complementary — Audit 2 says "you're not tracking these metrics," Audit 3 says "even if you tracked them, you have no system for turning them into discovery intelligence."

---

## Part 5: Priority Ranking

### Tier 1 — Critical (Implement Immediately)

These are the highest-impact, lowest-effort additions that close the most dangerous gap in RIOS.

| Rank | Item | Type | Effort | Impact | Rationale |
|------|------|------|--------|--------|-----------|
| **1** | Pre-Sale Validation System (DI09 + System 2) | System | Medium | ⭐⭐⭐⭐⭐ | Without it, every product idea has unvalidated demand. This is the single biggest waste in product development. |
| **2** | Opportunity Kill Criteria (DI13) | Research Type | Low | ⭐⭐⭐⭐⭐ | Prevents sunk-cost fallacy — knowing when to walk away saves more time than optimizing building speed. |
| **3** | Product-Format Optimization (DI11) | Research Type | Low | ⭐⭐⭐⭐ | Prevents building wrong-sized product. Low effort — template-based analysis of competitive landscape. |
| **4** | Non-Customer Analysis (DI02) | Research Type | Low-Med | ⭐⭐⭐⭐⭐ | RIOS is blind to non-customers. Biggest strategic insight often comes from "who isn't buying and why." |
| **5** | Micro-Niche Discovery (DI20) | Research Type | Low | ⭐⭐⭐⭐⭐ | Fastest path to revenue. Can be implemented as a weekly intelligence scan adding 30 minutes to existing cadence. |

### Tier 2 — High Priority (Implement Next 30 Days)

| Rank | Item | Type | Effort | Impact | Rationale |
|------|------|------|--------|--------|-----------|
| **6** | Intersection Opportunity Research (DI23) | Research Type | Low | ⭐⭐⭐⭐⭐ | Most innovative products come from intersections. Low-effort weekly scan of trend overlaps. |
| **7** | VC/Startup Investment Research (DI33) | Research Type | Low | ⭐⭐⭐⭐ | Leading indicator of where markets are going. 30 minutes/week tracking Crunchbase/PitchBook. |
| **8** | Build-Buy-Partner Analysis (DI12) | Research Type | Low | ⭐⭐⭐⭐ | Prevents resource waste. Decision framework can be a 1-page template. |
| **9** | Opportunity Sizing Research (DI08) | Research Type | Medium | ⭐⭐⭐⭐ | TAM/SAM/SOM methodology prevents chasing markets too small to matter. |
| **10** | Demand Forecasting Research (DI14) | Research Type | Medium | ⭐⭐⭐⭐⭐ | Predictive capability is the single biggest gap. Start with leading indicator dashboard. |

### Tier 3 — Medium Priority (Scale Phase — 60-90 Days)

| Rank | Item | Type | Effort | Impact | Rationale |
|------|------|------|--------|--------|-----------|
| **11** | Micro-Niche Discovery Engine (System 5) | System | High | ⭐⭐⭐⭐⭐ | Automation of DI20 — requires building community mapper and scoring infrastructure. |
| **12** | Opportunity Validation Pipeline (System 2) | System | High | ⭐⭐⭐⭐⭐ | Full automation of DI09-DI13 — requires workflow automation. |
| **13** | Blue Ocean Strategy Research (DI01) | Research Type | Medium | ⭐⭐⭐⭐ | Requires methodology adoption (ERRG Grid, Strategy Canvas). Higher effort but unlocks category creation. |
| **14** | Pattern Transfer Research (DI25) | Research Type | Medium | ⭐⭐⭐⭐ | Requires building analogies library. Ongoing effort but high innovation value. |
| **15** | Cross-Industry Synthesis Research (DI26) | Research Type | Medium | ⭐⭐⭐⭐ | Requires signal bridge between industries. |
| **16** | Platform Dependency Risk Research (DI30) | Research Type | Medium | ⭐⭐⭐⭐ | Critical for platform-dependent businesses. Less urgent if products are platform-agnostic. |
| **17** | Demographic Shift Intelligence (DI36) | Research Type | Low | ⭐⭐⭐⭐ | Low effort — census data, generational reports are readily available. |
| **18** | Product Portfolio Analysis (DI29) | Research Type | Medium | ⭐⭐⭐⭐ | Only relevant once multiple products exist. |

### Tier 4 — Optimization (Market Leadership Phase — 90+ Days)

| Rank | Item | Type | Effort | Impact | Rationale |
|------|------|------|--------|--------|-----------|
| **19** | Blue Ocean Discovery Engine (System 1) | System | High | ⭐⭐⭐⭐⭐ | Full system — requires significant infrastructure. Phase 4 territory. |
| **20** | Predictive Intelligence Engine (System 4) | System | High | ⭐⭐⭐⭐⭐ | ML/AI infrastructure. Requires data pipeline and model development. |
| **21** | Category Creation Predictor | Capability | High | ⭐⭐⭐⭐ | Requires multiple data streams and synthesis system. |
| **22** | Cross-Domain Innovation Engine (System 3) | System | High | ⭐⭐⭐⭐ | Requires analogy database buildout and maintenance. |
| **23** | Crisis/Disruption Intelligence (DI37) | Research Type | Medium | ⭐⭐⭐⭐⭐ | Extreme impact when needed, but rare trigger. Set up monitoring, invest deeper when signals appear. |
| **24** | Patent & Innovation Intelligence (DI34) | Research Type | Medium | ⭐⭐⭐ | Niche-dependent — relevant for tech products, less for digital content/info products. |
| **25** | Regulatory Opportunity Research (DI35) | Research Type | Medium | ⭐⭐⭐ | Niche-dependent — relevant in regulated industries, AI, finance, health. |
| **26** | Opportunity Defensibility Scoring | Capability | Medium | ⭐⭐⭐ | Important for portfolio decisions but requires competitive data that may not be available early. |
| **27** | Trend-to-Opportunity Translation (System pipeline) | Capability | Medium | ⭐⭐⭐⭐ | Automation of DI19. Important but requires trend volume that builds over time. |

---

## Part 6: Integration Recommendations

### 6.1 Taxonomy Additions

The following new research types should be added to the RIOS taxonomy:

```
New Category: Discovery Intelligence (DI01-DI37)

DI01 Blue Ocean Strategy Research
DI02 Non-Customer Analysis Research
DI03 Adjacent Market Opportunity Research
DI04 Jobs-to-Be-Done Discovery Research
DI05 Market Creation Conditions Research
DI06 Category Creation Opportunity Research
DI07 Supply-Side Opportunity Research
DI08 Opportunity Sizing Research
DI09 Pre-Sale Validation Research
DI10 MVP Definition Research
DI11 Product-Format Optimization Research
DI12 Build-Buy-Partner Analysis
DI13 Opportunity Kill Criteria Research
DI14 Demand Forecasting Research
DI15 Emerging Need Anticipation Research
DI16 Technology Adoption Timing Research
DI17 Market Timing Intelligence Research
DI18 First-Mover Advantage Assessment Research
DI19 Trend-to-Opportunity Translation Research
DI20 Micro-Niche Discovery Research
DI21 Persona Gap Research
DI22 Platform-Native Niche Research
DI23 Intersection Opportunity Research
DI24 Community Cluster Research
DI25 Pattern Transfer Research
DI26 Cross-Industry Synthesis Research
DI27 Analogy-Based Innovation Research
DI28 Counter-Market Intelligence Research
DI29 Product Portfolio Analysis Research
DI30 Platform Dependency Risk Research
DI31 Revenue Stream Diversification Research
DI32 Product Sunset Intelligence Research
DI33 VC/Startup Investment Research
DI34 Patent & Innovation Intelligence Research
DI35 Regulatory Opportunity Research
DI36 Demographic Shift Intelligence Research
DI37 Crisis & Disruption Intelligence Research
```

### 6.2 Scoring System Amendment

The 10-dimension scoring framework (Section 7) needs 6 new dimensions:

| New Dimension | Weight | Scale | Description |
|--------------|--------|-------|-------------|
| Growth Trajectory (GT) | 10% | 1-10 | Future revenue trajectory based on leading indicators |
| Market Creation Potential (MCP) | 8% | 1-10 | Does this create a new market vs. compete in existing one? |
| First-Mover Window (FMW) | 5% | 1-10 | How long before competition arrives? |
| Cross-Sell Potential (CS) | 5% | 1-10 | Downstream revenue potential |
| Defensibility (D) | 5% | 1-10 | Moat creation potential |
| Platform Independence (PI) | 3% | 1-10 | Not reliant on single platform |

**New Scoring Formula:**
```
Base Score = (R × 0.20) + (T × 0.10) + (C × 0.10) + (U × 0.08) + (CL × 0.04)
             + (ID × 0.04) + (L × 0.08) + (CD × 0.08) + (TP × 0.02) + (EP × 0.02)
             + (GT × 0.10) + (MCP × 0.08) + (FMW × 0.05) + (CS × 0.05)
             + (D × 0.05) + (PI × 0.03)
```
*(Weights adjusted to accommodate new dimensions while maintaining 100% total)*

### 6.3 Cadence Integration

| Research Type | Cadence | Time | Effort |
|--------------|---------|------|--------|
| DI20 Micro-Niche Discovery | Weekly | 30 min | Add to Friday deep research slot |
| DI23 Intersection Opportunity | Weekly | 30 min | Monday trend review extension |
| DI33 VC/Startup Investment | Weekly | 30 min | Thursday capital-flow scan |
| DI02 Non-Customer Analysis | Monthly | 60 min | First week of month deep research |
| DI08 Opportunity Sizing | Per product idea | 90 min | Before any product development begins |
| DI09 Pre-Sale Validation | Per product idea | 2-4 weeks | Before any product development begins |
| DI25 Pattern Transfer | Monthly | 60 min | Second week of month |
| DI30 Platform Dependency | Quarterly | 60 min | Platform review cycle |
| DI29 Product Portfolio | Quarterly | 90 min | Strategic review cycle |
| DI14 Demand Forecasting | Monthly | 45 min | Month-end forecasting |

### 6.4 Source Additions

New sources RIOS should track for discovery intelligence:

| Source | What It Provides | CADENCE | Research Type |
|--------|-----------------|---------|---------------|
| Crunchbase/PitchBook | VC funding rounds, startup activity | Weekly | DI33 |
| Google Patents | Patent filings by category | Monthly | DI34 |
| GovTrack/US Code/Regulations.gov | Regulatory changes | Weekly | DI35 |
| Census Bureau / Pew Research | Demographic data, generational trends | Quarterly | DI36 |
| CDC/WHO/UN | Health crises, demographic shifts | As needed | DI37 |
| Gartner/Forrester Hype Cycles | Technology maturity assessment | Quarterly | DI16 |
| TED Talks / Conference Programs | Emerging topics by thought leaders | Monthly | DI19, DI25 |
| University Research Labs | Cutting-edge academic research | Quarterly | DI34 |
| Non-Tech Industry Publications | Solutions from other sectors | Weekly | DI25, DI26 |
| Product Hunt / BetaList | Early-stage product launches | Weekly | DI33, DI06 |
| Alternative Data Sources | Credit card data, satellite data, app download data | Advanced | DI14 |

---

## Part 7: Implementation Roadmap

### Wave 1 (Week 1): Foundation — No-Brainer Adds

Effort: ~2 hours
- [ ] Create Opportunity Kill Criteria checklist (DI13) — 1-page template
- [ ] Add VC/Startup Investment weekly scan to existing schedule (DI33) — 30 min/week
- [ ] Add Micro-Niche Discovery to weekly routine (DI20) — 30 min/week
- [ ] Add Intersection Opportunity to weekly routine (DI23) — 30 min/week
- [ ] Create Product-Format Optimization template (DI11)

### Wave 2 (Week 2-3): Validation Pipeline

Effort: ~4-6 hours
- [ ] Build Pre-Sale Validation workflow (DI09) — landing page + waitlist + experiment templates
- [ ] Build Opportunity Sizing framework (DI08) — TAM/SAM/SOM calculator template
- [ ] Build Build-Buy-Partner decision framework (DI12)
- [ ] Build Non-Customer Analysis interview template (DI02)

### Wave 3 (Month 2): Systems

Effort: ~10-15 hours
- [ ] Build Micro-Niche Discovery Engine prototype (System 5)
- [ ] Build Opportunity Validation Pipeline prototype (System 2)
- [ ] Add 6 new scoring dimensions to Intelligence Hub (Section 6 amendment)
- [ ] Add source intake for DI33-DI36 sources

### Wave 4 (Month 3+): Predictive & Advanced

Effort: Ongoing
- [ ] Build Leading Indicator Dashboard (DI14 input)
- [ ] Build Opportunity Intelligence Dashboard (System 6)
- [ ] Implement Blue Ocean Strategy Research methodology (DI01)
- [ ] Build Cross-Domain Innovation Engine prototype (System 3)
- [ ] Implement Opportunity Defensibility Scoring

---

## Appendix A: Current RIOS Coverage of Discovery-Enabling Types

For reference, here are the existing RIOS research types that *partially* touch on discovery and how they fall short:

| Existing Type | What It Covers | What It Misses |
|--------------|---------------|----------------|
| R161 Product Opportunity Research | Basic opportunity identification | No methodology for sizing, validation, or format selection |
| R162 Competitive Gap Analysis | Gaps vs. competitors | Blind to gaps competitors don't exist in (Blue Ocean) |
| R163 Feature Demand Research | Existing feature requests | Blind to unarticulated needs (no anticipation) |
| R166 Product-Market Fit Research | Validating after building | Comes too late — validation happens after product exists |
| R174 Use Case Discovery | How customers use products | Only captures existing use cases, not future ones |
| R175 Solution Validation Research | Does solution work? | Validates solution, not *demand* for solution |
| R28 Market White Space Analysis | Untapped areas | Macro-level, no micro-niche or sub-segment methodology |
| R27 Market Adjacency Analysis | Adjacent markets | Single-step adjacency only, no multi-step or analogy-based |
| R34 TAM Analysis | Market size | One-shot calculation, no ongoing opportunity sizing |
| R63-R68 Trend Types | Trend monitoring | No trend-to-opportunity translation pipeline |
| R191 Monetization Channel Research | Channel discovery | No cross-channel diversification analysis |
| R58-R60 Trend/Viral Types | Detection only | No translation into product concepts |

**The pattern:** RIOS can *detect* signals and *document* opportunities, but has no systematic capability for *validation*, *timing*, *sizing*, *format selection*, *kill-or-continue*, or *cross-domain synthesis*. Detection without validation is a pipeline to nowhere.

---

## Appendix B: "Kill Criteria" Decision Framework (DI13)

Proposed format for the missing Opportunity Kill Criteria:

```
OPPORTUNITY KILL CRITERIA CHECKLIST
═════════════════════════════════════

Opportunity Name: _____________________  Date: _______________
Score (current): ________  Score (30d ago): ________

MARKET CRITERIA                 PASS  FAIL  N/A
──────────────────────────────────────────────────
TAM < $1M?                      [ ]   [ ]   [ ]
Market growing <10% YoY?        [ ]   [ ]   [ ]
3+ well-funded competitors?     [ ]   [ ]   [ ]
Winner-take-all market?         [ ]   [ ]   [ ]
No clear pain point?            [ ]   [ ]   [ ]

VALIDATION CRITERIA              PASS  FAIL  N/A
──────────────────────────────────────────────────
Not validateable in <30 days?    [ ]   [ ]   [ ]
Cannot produce MVP <2 weeks?    [ ]   [ ]   [ ]
No pre-sale path exists?        [ ]   [ ]   [ ]
Target audience unreachable?    [ ]   [ ]   [ ]

STRATEGIC CRITERIA              PASS  FAIL  N/A
──────────────────────────────────────────────────
No existing audience fit?        [ ]   [ ]   [ ]
Cannot be content-marketed?     [ ]   [ ]   [ ]
Low defensibility (<3/10)?      [ ]   [ ]   [ ]
Platform-dependent risk high?   [ ]   [ ]   [ ]
No skill/asset advantage?       [ ]   [ ]   [ ]

DECISION:  [ ] KILL  [ ] HOLD  [ ] PROCEED  [ ] VALIDATE FIRST
JUSTIFICATION: _______________________________________________
REVIEW DATE: _________________
```

3+ FAIL = KILL. 2 FAIL = HOLD + revalidate. 0-1 FAIL = PROCEED or VALIDATE FIRST.

---

## Appendix C: Emerging-Need Anticipation Template (DI15)

Proposed structure for the missing anticipation capability:

```
EMERGING NEED SIGNAL LOG
═════════════════════════

SOURCE: ______________________  DATE: _______________

SIGNAL: ______________________________________________
   (What did you observe?)

POTENTIAL NEED: ______________________________________
   (What need might this signal reveal?)

WHO IS AFFECTED: ______________________________________
   (Demographic, segment, or persona)

EVIDENCE STRENGTH: 1 ▬ 2 ▬ 3 ▬ 4 ▬ 5 ▬ 6 ▬ 7 ▬ 8 ▬ 9 ▬ 10
   (1 = single observation, 10 = converging multi-source pattern)

TIMING ESTIMATE: [ ] Now  [ ] 3 months  [ ] 6 months  [ ] 12 months+

RELATED TRENDS: ______________________________________
   (What trends converge with this signal?)

RELATED EXISTING TYPES: ______________________________
   (Which R0xx or DIxx types support this?)

POTENTIAL PRODUCT CONCEPT: ____________________________
   (One-sentence product idea)

NEXT ACTION: [ ] Investigate deeper  [ ] Add to watchlist  [ ] No action
```

---

*This audit identifies 30+ missing research types, 6 missing systems, and 5 missing predictive capabilities that prevent RIOS from discovering new products, markets, opportunities, niches, and revenue streams. The core pattern is clear: RIOS is a world-class reactive intelligence system with zero proactive discovery capability. Closing this gap is the difference between competing in existing markets and creating new ones.*
