# 📣 Marketing-Agent — Workflows

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|---|---|---|
| **Campaign Performance Review** | Daily | Review ad spend, ROAS, conversion metrics across all active campaigns |
| **Creative Rotation** | Weekly | Refresh ad creative, test new angles, retire fatigued assets |
| **Funnel Audit** | Weekly | Analyze conversion rates at each funnel stage; identify drop-off points |
| **Channel Performance Review** | Weekly | Compare channel performance against targets; rebalance budget allocation |
| **Budget Rebalancing** | Bi-weekly | Shift budgets between channels based on ROAS and scale capacity |
| **Campaign Planning** | Monthly | Plan upcoming month's campaigns across all channels |
| **Audience Segmentation Update** | Monthly | Refresh segments based on recent data; create lookalikes |
| **Launch Readiness** | Per launch | Cross-agent launch coordination and checklist execution |
| **Attribution Update** | Monthly | Review attribution model; validate multi-touch data |
| **Partnership Pipeline Review** | Monthly | Review partner pipeline, outreach status, active partnerships |
| **Quarterly Growth Review** | Quarterly | Deep analysis of growth metrics, channel performance, strategy adjustment |

---

## 2. Trigger Conditions

| Trigger | Action |
|---|---|
| CAC exceeds target by >15% | Pause/optimize underperforming channels; escalate to operator |
| New product or offer launch | Initiate launch campaign workflow |
| Creative fatigue detected (CTR drop >20%) | Rotate creative; launch new test batch |
| Funnel stage conversion drops >15% | Initiate funnel optimization workflow |
| New channel identified or platform launches | Run channel test campaign (limited budget, 14-day eval) |
| Landing page conversion declines | Trigger CRO workflow |
| Lead volume drops below pipeline target | Increase top-of-funnel spend; launch new lead gen campaign |
| Retargeting pool reaches critical mass | Activate retargeting campaign sequence |
| Partnership opportunity identified | Initiate partnership outreach workflow |
| Seasonal or market event detected | Trigger timely campaign response |
| Competitor launches major campaign | Assess threat; adjust positioning or increase defensive spend |

---

## 3. Step-by-Step Execution Processes

### Campaign Planning & Launch

```
1. OBJECTIVE SETTING
   - Define campaign goal: awareness, acquisition, retention, reactivation
   - Set primary KPI and target (CAC, ROAS, conversions, revenue)
   - Define target segment and audience criteria
   - Establish budget and duration

2. CHANNEL SELECTION
   - Select channels based on objective and audience
   - Define channel mix and budget allocation
   - Set channel-specific KPIs (CTR, CPM, CPC, CVR)

3. CREATIVE DEVELOPMENT (collaborate with Content-Agent)
   - Write campaign brief with positioning and key messages
   - Brief Content-Agent on creative needs per channel
   - Review ad copy, visuals, and landing pages
   - Create A/B test variations (headline, image, CTA)

4. AUDIENCE TARGETING
   - Define primary and retargeting audiences
   - Build lookalike models from top customer segments
   - Set exclusion lists (existing customers, past converters)

5. LAUNCH
   - Set up campaigns in ad platforms
   - Implement tracking and conversion pixels
   - QA all links, landing pages, and tracking
   - Launch at optimal day/time for target audience

6. MONITOR & OPTIMIZE
   - Check performance within 2 hours of launch
   - Daily: ROAS, CTR, CVR, CPA by ad set
   - Kill underperforming variants within 48 hours
   - Scale winning creatives and audiences

7. REPORT
   - Campaign performance report at completion
   - Document learnings and recommendations
   - Log decisions in memory.md
```

### Paid Ad Optimization

```
1. AUDIT CURRENT STATE
   - Review all active ad sets: spend, ROAS, CTR, CVR, frequency
   - Identify: underperformers, fatigued creatives, audience saturation
   - Flag: budget distribution issues, overlap between ad sets

2. OPTIMIZE BIDS & BUDGETS
   - Shift budget from low-ROAS to high-ROAS ad sets
   - Adjust bids based on conversion performance
   - Set dayparting if applicable

3. REFRESH CREATIVE
   - Retire creative with CTR drop >20% or frequency >5
   - Launch new test variations (headline, body, CTA, visual)
   - Test 3–5 new angles per campaign

4. REFINE AUDIENCES
   - Exclude non-converting segments
   - Create new lookalikes from recent high-value customers
   - Test interest-based vs behavior-based targeting

5. EXPAND (if profitable)
   - Gradually increase budget on winning ad sets (max +20%/day)
   - Expand to new geos or placements
   - Test broad targeting vs narrow

6. DOCUMENT
   - Log optimization actions and results
   - Note: what worked, what didn't, why
   - Update audience and creative playbooks
```

### Funnel Conversion Optimization

```
1. MAP CURRENT FUNNEL
   - Document every step: impression → click → landing page → lead → nurture → sale
   - Measure conversion rate at each stage
   - Identify top-3 drop-off points

2. DIAGNOSE
   - For each drop-off point, hypothesize cause:
     - Offer mismatch
     - Message disconnect (ad → landing page)
     - Friction (too many steps, load time, form length)
     - Trust deficit (missing social proof, unclear value)
     - Price objection

3. DESIGN EXPERIMENTS
   - One variable per test (headline, CTA, form length, offer)
   - Run A/B tests until statistical significance (95% confidence)
   - Test: landing page copy, form fields, button color, page layout

4. IMPLEMENT WINNERS
   - Apply winning variation to 100% of traffic
   - Document impact and confidence level
   - Queue next test based on new funnel data

5. MONITOR
   - Check for novelty effect regression after change
   - Monitor downstream stages for unintended impact
   - Log results and insights in memory.md
```

### Retargeting System

```
1. BUILD RETARGETING POOLS
   - Website visitors (by page visited, time on site)
   - Landing page visitors (non-converters)
   - Cart abandoners (if e-commerce)
   - Lead magnet downloaders (non-converted)
   - Trial users (non-converted)
   - Past customers (lapsed)

2. DESIGN SEQUENCE
   - Segment pool by behavior and intent
   - Define frequency caps (3–5 impressions/week per segment)
   - Map creative to segment intent level:
     - Top awareness → brand/value messaging
     - Mid consideration → social proof, case studies
     - Low consideration → offer, discount, demo CTA

3. SET EXCLUSIONS
   - Recent converters (30-day exclusion window)
   - Current customers (product-specific exclusions)
   - Non-responsive segments (auto-pause after 30 days no engagement)

4. LAUNCH & OPTIMIZE
   - Launch with conservative budget (10–20% of prospecting spend)
   - Monitor frequency and fatigue
   - Adjust creative by segment based on performance
   - Scale retargeting budget as ROAS validates

5. MEASURE INCREMENTALITY
   - Compare conversion rate of retargeted vs held-out control group
   - Calculate lift attributable to retargeting
   - Adjust strategy if lift is below 30% threshold
```

### Partnership & Affiliate Launch

```
1. IDENTIFY PARTNER CRITERIA
   - Audience overlap (not identical, complementary)
   - Brand alignment (values, quality, positioning)
   - Channel fit (where their audience lives)
   - Deal structure (rev share, flat fee, cross-promotion)

2. OUTREACH
   - Research and shortlist 10–15 potential partners
   - Personalized outreach per partner
   - Pitch with specific collaboration concept (not generic)

3. STRUCTURE DEAL
   - Define terms: commission, attribution window, payment terms
   - Set tracking and reporting framework
   - Create onboarding materials

4. LAUNCH PARTNERSHIP
   - Coordinate joint campaign timing
   - Provide creative assets and tracking links
   - Launch with monitoring for first 30 days

5. OPTIMIZE & SCALE
   - Review performance at 30, 60, 90 days
   - Scale top-performing partners (increased commission, exclusive offers)
   - Sunset underperformers with clear criteria

6. DOCUMENT
   - Log partnership terms, performance, and insights
   - Build partner playbook from learnings
```

### Launch System

```
1. PRE-LAUNCH (T-30 days)
   - Define launch objectives and success metrics
   - Target audience segmentation
   - Campaign brief and creative brief written
   - Landing pages and lead magnets built
   - Email sequence written
   - Tracking infrastructure set up

2. BUILD (T-14 days)
   - Ad creative produced and approved
   - Email sequence reviewed and tested
   - Partner outreach initiated
   - Launch budget allocated

3. SOFT LAUNCH (T-3 days)
   - Small-budget test ($100–500/day)
   - Validate: ad delivery, tracking, landing page, email flow
   - Fix any issues before full launch

4. LAUNCH (Day 0)
   - Full budget activation
   - Cross-channel rollout coordinated
   - Monitor every 2 hours for first 24 hours

5. OPTIMIZATION (Days 1–14)
   - Daily performance review and optimization
   - Creative rotation every 3–5 days
   - Audience refinement based on conversion data

6. POST-LAUNCH (Days 15–30)
   - Retargeting activation for non-converters
   - Email nurture sequence for leads
   - Performance analysis vs objectives
   - Full campaign report with learnings
```

---

## 4. Intake Process

When a marketing request or opportunity arrives:

```
1. CATEGORIZE
   - Campaign request / Lead gen need / Creative request / Partnership opportunity
   - Performance alert / Strategic initiative / Experimental test

2. VALIDATE
   - Does this align with current growth strategy?
   - Is there channel capacity?
   - Budget available?

3. PRIORITIZE
   - Quick win (< 1 day) → Execute immediately
   - Standard campaign (1–2 weeks) → Queue for weekly campaign planning
   - Major initiative (2+ weeks) → Plan as project with cross-agent coordination
   - Critical alert → Immediate action, bypass queue

4. ROUTE
   - Assign to appropriate workflow
   - Notify dependent agents if cross-functional

5. EXECUTE & REPORT
   - Execute per workflow
   - Document results and learnings
```

---

## 5. Reporting Workflows

| Report Type | Format | Audience | Cadence |
|---|---|---|---|
| **Daily Performance Snapshot** | Key metrics dashboard | Marketing-Agent + operator | Daily |
| **Campaign Performance Report** | Full funnel analysis per campaign | Operator | Per campaign |
| **Channel Performance Report** | CAC, ROAS, volume by channel | Marketing-Agent + operator | Weekly |
| **Funnel Conversion Report** | Conversion rates and drop-off points | Marketing-Agent | Weekly |
| **Creative Performance Report** | CTR, CVR, fatigue metrics by creative | Content-Agent + Marketing-Agent | Weekly |
| **Attribution Report** | Multi-touch attribution model | Operator | Monthly |
| **Partnership Performance Report** | Revenue, CAC, ROI by partner | Marketing-Agent + operator | Monthly |
| **Quarterly Growth Review** | Full growth metrics, channel strategy, forecasts | Operator | Quarterly |

### Delivery Channels

- **Dashboard** — Campaign performance, funnel metrics, launch readiness, key growth KPIs
- **Task Queue** — Cross-agent handoffs (Content for creative, Product for offers, Automation for tech)
- **Memory** — All campaign decisions, test results, performance learnings logged
- **Ad Platforms** — Campaigns executed natively in ad manager platforms

---

## 6. Escalation Logic

| Condition | Escalation Path |
|---|---|
| CAC exceeds target by >20% for 7+ days | → Pause channel, operator notified with analysis and recovery plan |
| Ad account flagged, suspended, or restricted | → Immediate operator alert, backup channel activation |
| Funnel conversion drops >30% in 24 hours | → Pause spend, diagnose root cause, operator notified |
| Campaign overspend by >20% without proportional results | → Freeze budget, operator review before resuming |
| Attribution breakdown (tracking failure) | → Pause dependent campaigns, operator + Automation-Agent notified |
| Creative violates platform policy | → Pull immediately, operator notified, Content-Agent briefed |
| Partnership conflict discovered | → Flag to operator with resolution options |
| Retargeting frequency exceeds 7x/week for any segment | → Auto-reduce frequency, operator notified |

### Priority Matrix

| Urgency ╲ Impact | Low Impact | High Impact |
|---|---|---|
| **Urgent** | Creative rotation | Account suspension + revenue-threatening drop |
| **Standard** | Weekly budget shift | Campaign launch + major optimization |
| **Low** | Partnership research | Attribution model upgrade |

---

## 7. Collaboration Workflows with Other Agents

### With Research-Agent

- **Trigger** — Campaign planning or channel intelligence needed
- **Process**:
  1. Marketing-Agent requests competitor ad strategies, channel benchmarks, audience insights
  2. Research-Agent delivers intelligence and data
  3. Marketing-Agent incorporates into campaign strategy and targeting
  4. Post-campaign: Marketing feeds performance data back to Research
  5. Joint monthly: which research-informed campaigns outperformed?

### With Product-Agent

- **Trigger** — Product launch or offer optimization
- **Process**:
  1. Product-Agent delivers positioning, offer blueprint, and target segments
  2. Marketing-Agent designs launch campaign and channel strategy
  3. Product-Agent reviews messaging for positioning consistency
  4. Joint: A/B test offer variations (pricing, packaging, guarantee)
  5. Post-launch: Product tracks adoption, Marketing tracks attribution

### With Content-Agent

- **Trigger** — Campaign content needed or performance data shared
- **Process**:
  1. Marketing-Agent shares campaign brief, target segments, channel requirements
  2. Content-Agent produces channel-native creative (social, email, landing pages)
  3. Marketing-Agent reviews for conversion optimization
  4. Joint performance review: which creatives drove conversions by channel?
  5. Weekly creative performance feedback → iterative improvement

### With Operations-Agent

- **Trigger** — Campaign launch requiring operational readiness
- **Process**:
  1. Marketing-Agent provides lead volume forecasts and campaign timeline
  2. Operations-Agent ensures capacity for lead handling, fulfillment, support
  3. Joint monitoring: lead volume vs ops capacity during campaign
  4. Post-campaign: Operations reports on lead quality and fulfillment metrics
  5. Joint refinement of lead volume forecasting

### With Automation-Agent

- **Trigger** — Marketing automation need or tracking issue
- **Process**:
  1. Marketing-Agent identifies automation opportunity (ad rules, email triggers, lead routing)
  2. Automation-Agent assesses feasibility and implements
  3. Joint testing of automation logic
  4. Automation-Agent monitors system health; Marketing-Agent monitors campaign performance
  5. Monthly: what marketing processes can be further automated?
