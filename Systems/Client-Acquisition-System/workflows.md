# 🤝 Client-Acquisition-System — Workflows

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|---|---|---|
| **Outreach Sequence Execution** | Daily | Execute multi-channel outreach sequences across active prospects |
| **Lead Intake & Qualification** | Daily | Process incoming leads, score, and route to appropriate sequence |
| **Cold Email Campaign Management** | Daily | Monitor sending, deliverability, replies; manage rotations |
| **Appointment Pipeline Management** | Daily | Process bookings, send reminders, handle reschedules/no-shows |
| **Partnership Pipeline Review** | Weekly | Review incoming partnership opportunities, outreach status, active partnerships |
| **Referral Program Management** | Weekly | Process referral submissions, send rewards, identify advocates |
| **Prospect Nurture Sequence Review** | Weekly | Audit nurture engagement, adjust sequences, archive inactive |
| **Acquisition Channel Performance** | Weekly | Review CAC, conversion, volume by channel; rebalance allocation |
| **Inbound Acquisition Optimization** | Weekly | Optimize landing pages, lead magnets, content for inbound capture |
| **Channel Scaling Assessment** | Monthly | Evaluate channel capacity, scaling readiness, new channel testing |
| **Outreach Sequence Refresh** | Monthly | Refresh copy, angles, personalization templates based on performance data |
| **Compliance Audit** | Monthly | Verify all sequences comply with anti-spam regulations, opt-out processing |

---

## 2. Trigger Conditions

| Trigger | Action |
|---|---|
| New lead captured from any source | Initiate lead qualification and routing workflow |
| Lead score crosses MQL threshold | Route to appropriate acquisition sequence (outbound/inbound/ partner) |
| Prospect opens email 2+ times without reply | Trigger follow-up sequence with adjusted angle |
| Prospect replies to outreach | Route to appropriate response handler (interested, not now, not interested) |
| Appointment booked | Initiate appointment pipeline (confirmation, reminders, prep) |
| Appointment no-show | Trigger no-show recovery sequence |
| Meeting completed with positive outcome | Route to Sales-System for proposal/close |
| Prospect inactive for 30+ days | Pause active sequence, move to long-term nurture |
| Prospect unsubscribes or complains | Immediate suppression, do-not-contact entry, compliance log |
| New partner identified | Initiate partnership outreach workflow |
| Referral submitted | Process referral, notify referrer, trigger reward |
| Channel CAC exceeds target by >20% | Pause/optimize channel; escalate to operator |
| New acquisition channel identified | Initiate channel test campaign (limited budget, 90-day eval) |

---

## 3. Step-by-Step Execution Processes

### Multi-Channel Outreach Sequence

```
1. PROSPECT IDENTIFICATION
   - Define Ideal Client Profile (ICP) with firmographic, technographic, and behavioral criteria
   - Source prospects from: CRM, Apollo, LinkedIn Sales Navigator, partnerships, events
   - Score prospects by fit (ICP match) and intent (trigger events, engagement signals)
   - Minimum score threshold: 60/100 for outreach inclusion

2. RESEARCH & ENRICHMENT
   - Company: size, industry, funding, tech stack, recent news
   - Contact: role, seniority, tenure, career trajectory, content engagement
   - Trigger event (if applicable): job change, funding raise, product launch, leadership change
   - Personalization hooks: company-specific challenge, recent achievement, shared connection

3. SEQUENCE DESIGN
   - Multi-channel: email + LinkedIn + phone (if appropriate)
   - Sequence length: 5–8 touches over 14–21 days
   - Touch mix: 3–4 emails, 1–2 LinkedIn touches, 0–1 phone call
   - Cadence: every 3–4 days per channel
   - Progression: value > education > social proof > offer > break-up

4. EXECUTION
   - Day 1: Email 1 (personalized value)
   - Day 4: LinkedIn connection request with note
   - Day 7: Email 2 (case study / social proof)
   - Day 10: LinkedIn follow-up (comment on their post or share insight)
   - Day 13: Email 3 (direct value proposition)
   - Day 16: Break-up email or LinkedIn message
   - Day 21: Sequence end -> move to long-term nurture or archive

5. RESPONSE HANDLING
   - "Interested" -> Route to appointment booking within 2 hours
   - "Not now, but later" -> Tag for 90-day re-engagement
   - "Not interested" -> Suppress, log reason, add to exclusion list
   - "Unsubscribe" -> Immediate suppression, compliance log
   - "Negative reaction" -> Suppress, notify operator, compliance review
   - No response -> Complete sequence, move to nurture/inactive pool

6. MEASURE & OPTIMIZE
   - Track: open rate, reply rate, meeting rate, conversion rate per sequence
   - A/B test: subject lines, email body, personalization depth, sequence length
   - Refresh underperforming sequences monthly
```

### Cold Email Infrastructure

```
1. DOMAIN SETUP
   - Primary domain: establish positive sending reputation
   - Secondary domains (2–5): for outreach volume scaling
   - Per domain:
     - SPF record -> authorize sending IPs
     - DKIM -> sign all outbound email
     - DMARC -> p=reject or p=quarantine
     - Custom tracking domain -> avoid link domain penalties
     - MX record -> handle replies and bounces
     - rDNS -> match sending IP to domain

2. DOMAIN WARMING
   - Week 1: 5 emails/day, personal replies only
   - Week 2: 10 emails/day, introduce simple sequences
   - Week 3: 25 emails/day, standard sequences
   - Week 4: 50 emails/day, full sequences
   - Week 5+: Scale to target volume based on reputation metrics
   - Monitor: inbox placement, spam rate, bounce rate, reply rate

3. SENDING INFRASTRUCTURE
   - Dedicated sending IPs (not shared pools for high volume)
   - Multiple sending platforms (for redundancy and reputation splitting)
   - Send volume limits: max 50 emails/day per warm domain, scale to 100–200 after 4 weeks
   - Ramp: never increase daily volume by more than 20% day-over-day
   - Throttling: spread sends across the day, not burst

4. LIST MANAGEMENT
   - Verify all emails before sending (ZeroBounce or similar)
   - Segment by: domain quality score, engagement history, lead source
   - Remove: role-based addresses (info@, sales@, support@), competitors, existing customers
   - Suppression: current clients, recent unsubscribes, do-not-contact list, competitor domains
   - List freshness: re-verify every 30 days, remove stale addresses

5. MONITORING
   - Daily: delivery rate, inbox placement, spam rate, bounce rate, unsubscribe rate
   - Weekly: domain reputation (Google Postmaster, Microsoft SNDS), engagement trends
   - Alerts: bounce rate >5%, spam rate >0.1%, inbox placement <90%, blacklist detection
   - Response: drop sending, investigate root cause, remediate before resuming

6. RECOVERY
   - If blacklisted: stop sending, identify cause, submit delisting request, warm replacement domain
   - If inbox placement drops: reduce volume, increase engagement signals, review content
   - If spam complaints spike: review list quality, refresh content, tighten targeting
   - Escalate: if spam rate exceeds 0.3%, pause all sending for that domain immediately
```

### Partnership Pipeline

```
1. PARTNER IDENTIFICATION
   - Criteria: complementary audience, brand alignment, non-competing, mutual benefit potential
   - Sources: existing relationships, competitor partnerships, industry events, affiliate networks
   - Tiers:
     - Strategic: revenue share, co-marketing, integrated product
     - Growth: cross-promotion, content collaboration, webinar co-hosting
     - Affiliate: commission-based referrals, tracking links
   - Shortlist: 10–15 candidates per quarter

2. OUTREACH
   - Research: partnership history, current partnerships, audience overlap
   - Personalize: specific collaboration concept, not generic
   - Sequencing: email intro -> call -> proposal -> agreement
   - Cadence: 3–5 touches over 2–3 weeks

3. STRUCTURE
   - Define: commission %, attribution window, cookie duration, payment terms
   - Set tracking: UTM parameters, referral links, promo codes, affiliate dashboard
   - Document: partnership agreement, responsibilities, communication cadence

4. LAUNCH
   - Coordinate: joint timing, creative assets, tracking setup
   - Brief: sales/marketing teams on partnership terms
   - Monitor: first 30 days closely (tracking accuracy, partner engagement)

5. OPTIMIZE & SCALE
   - Review at: 30, 60, 90 days
   - Scale: increase commission for top performers, exclusive offers
   - Sunset: clear criteria (low volume, low quality, low engagement)
   - Quarterly: partner summit or review

6. DOCUMENT
   - Per partner: terms, performance metrics, contact, notes
   - Partner playbook: onboarding materials, best practices, FAQ
```

### Referral System

```
1. PROGRAM DESIGN
   - Incentive structure: dual-sided (referrer + referred), fixed or tiered
   - Reward types: cash, credit, discount, gift, charitable donation
   - Eligibility: customer tenure, account status, past referral behavior
   - Restrictions: competitors, employees, fraud prevention

2. ADVOCATE IDENTIFICATION
   - Source: NPS promoters (score 9-10), longest-tenured clients, highest-value clients
   - Qualify: engagement level, relationship strength, industry influence
   - Personal outreach: ask with specific framing, make it easy

3. REFERRAL FLOW
   - Referrer submits: name, email of prospect (or shareable link)
   - System checks: duplicate, existing contact, suppression list
   - Prospect receives: referral landing page, personalized message
   - Referrer receives: tracking link, reward progress dashboard

4. TRACKING & FULFILLMENT
   - Track: referral sent -> prospect engaged -> prospect converted -> reward earned -> reward fulfilled
   - Attribution window: 90 days from referral submission
   - Reward delivery: automated on conversion, with email notification
   - Fraud detection: pattern analysis, IP/device checks, manual review flags

5. AMPLIFY
   - Nudge emails: post-purchase, NPS survey response, milestone moments
   - Advocate content: case studies, testimonials from successful referrers
   - Referral contests: time-limited, bonus rewards for top referrers
```

### Inbound Acquisition

```
1. CONTENT-DRIVEN ACQUISITION
   - Identify high-intent topics (search volume, buyer intent keywords)
   - Create content: case studies, comparison guides, ROI calculators, solution briefs
   - Optimize: SEO for buyer keywords, CTAs with meeting booking links
   - Gate: high-value content behind form (company email + role)
   - Route: form submission -> lead qualification -> sales sequence

2. LANDING PAGE ACQUISITION
   - Design: clear value proposition, social proof, form, CTA
   - Traffic sources: paid ads, organic, email, social, partners
   - Optimize: A/B test headline, CTA, form length, offer
   - Capture: name, email, company, role (progressive profiling for repeat visitors)

3. EVENT-DRIVEN ACQUISITION
   - Webinar: registration -> attendance -> follow-up -> meeting booking
   - Virtual event: session sign-up -> content delivery -> 1:1 scheduling
   - In-person event: scan/collect -> enrichment -> sequence -> meeting booking
   - Post-event: follow-up within 24 hours, personalized content, booking CTA
```

### Prospect Nurturing & Lead Scoring

```
1. PROSPECT SCORING MODEL
   - Fit Score (0–100): How well does the prospect match ICP?
     - Industry match: 25 points
     - Company size: 20 points
     - Role/seniority: 25 points
     - Tech stack compatibility: 15 points
     - Geographic fit: 15 points
   - Intent Score (0–100): How engaged is the prospect?
     - Email opens: +5 per unique open (max 20)
     - Email clicks: +10 per unique click (max 30)
     - Content downloads: +15 per asset (max 30)
     - Meeting CTA click: +20 (binary)
     - Recency multiplier: 1.0 (last 7 days), 0.7 (8–30 days), 0.4 (31–90 days)
   - Composite Score = (Fit × 0.6) + (Intent × 0.4)
   - Thresholds:
     - Hot (80+): Route to Sales for immediate contact
     - Warm (60–79): Enter accelerated outreach sequence
     - Tepid (40–59): Enter standard nurture sequence
     - Cold (< 40): Long-term nurture pool (monthly touch)

2. BEHAVIOR-BASED NURTURE SEQUENCING
   - Entry: prospect enters nurture with score 40–59 or after outreach sequence completes without reply
   - Cadence: 1 touch per week (email or LinkedIn), rotating value types
   - Touch types (rotate):
     - Educational: industry insight, best practice guide, research report
     - Social proof: case study, testimonial, customer story
     - Trigger-based: relevant news, product update, event invitation
     - Check-in: "Haven't heard from you" + low-friction CTA
   - Progression rules:
     - Opens 2+ consecutive emails -> escalate to higher-value content
     - Clicks booking link -> immediate move to appointment sequence
     - Downloads content -> trigger follow-up call/email from SDR
     - Replies with interest -> reclassify as active, move to outreach

3. RE-ENGAGEMENT & WIN-BACK
   - Monitor: prospect inactive for 30+ days since last touch
   - T-30: Send re-engagement email ("Thought you might find this relevant")
   - T-45: Send break-up email ("Closing your file unless I hear back")
   - T-60: Pause all sequences, archive to dormant pool
   - Dormant Pool:
     - Quarterly touch: major update, new case study, industry shift
     - Reactivation trigger: job change detected, funding event, new content engagement
   - Re-activated prospects:
     - Enter re-engagement sequence (3 touches over 10 days)
     - If no engagement: return to dormant for another quarter
     - If engagement: resume standard outreach at current stage

4. NURTURE CONTENT LIBRARY
   - Maintain categorized library of nurture assets:
     - Top-of-funnel: industry reports, trend analysis, checklists
     - Middle-of-funnel: case studies, comparison guides, ROI calculators
     - Bottom-of-funnel: product demos, pricing guides, implementation stories
   - Content freshness: audit library quarterly, retire underperforming assets
   - Personalization hooks: map content to prospect segment (industry, role, company size)

5. PERFORMANCE TRACKING
   - Per sequence: open rate, click rate, reply rate, meeting rate, conversion rate
   - Per asset: download rate, engaged time, forward/sharing rate
   - Re-engagement rate: % of dormant prospects re-activated
   - Nurture-to-opportunity conversion rate
   - Benchmark targets: nurture open rate ≥ 20%, re-engagement rate ≥ 8%
```

### Sales Handoff

```
1. HANDOFF TRIGGER
   - Conditions that trigger handoff to Sales-System:
     - Prospect books appointment AND meeting occurs (no-show is NOT a handoff trigger)
     - Prospect explicitly requests pricing or proposal
     - Prospect scores ≥ 80 (hot) and has shown direct intent signal
   - Handoff is NEVER triggered by:
     - A reply alone (must pass classification or scoring threshold)
     - An appointment that was no-showed
     - A prospect who has not met minimum qualification score (60)

2. CONTEXT PACKAGE
   - For each handoff, create a context package containing:
     - Prospect profile: name, email, company, role, LinkedIn, phone
     - Enrichment data: company size, industry, funding, tech stack, revenue
     - Engagement history: sequence name, touches sent, touches engaged, reply timeline
     - Meeting details: time, date, type (phone/video), agenda, meeting notes (if available)
     - Qualification data: fit score, intent score, source channel, trigger event
     - Personalization notes: specific pain points discussed, objections raised, competitor mentions
     - Next best action: recommended first step for Sales

3. HANDOFF MECHANICS
   - Automated handoff flow:
```
     1. Appointment outcome registered as positive (or prospect requests pricing)
     2. System gathers context package from CRM + enrichment + sequence data
     3. System creates opportunity record in Sales-System pipeline
     4. System populates opportunity fields: source, score, notes, next steps
     5. System assigns opportunity to appropriate sales rep (by territory/segment/round-robin)
     6. System triggers Sales handoff notification (Slack + CRM alert + email)
     7. System logs handoff in acquisition database (prospect status → "handed off")
     8. System starts Sales follow-up timer: if no activity within 48 hours, escalate
```

4. SALES FEEDBACK LOOP
   - Sales-System reports back to Client-Acquisition for each handoff:
     - Opportunity created: yes/no (with CRM link)
     - Outcome: won / lost / stalled / disqualified
     - Win/loss reason (if applicable): pricing, timing, competitor, no decision
     - Cycle time: days from handoff to close
     - Feedback on prospect quality: accurate fit score? Missing context?
   - Feedback is ingested to refine:
     - ICP scoring model (adjust fit weightings based on win rates by segment)
     - Source channel quality scoring
     - Nurture sequence content (what messaging resonated)

5. ESCALATION PATHS
   - No Sales activity within 48 hours -> Escalate to Operations-Agent
   - Prospect complains about sales approach -> Escalate to Client-Acquisition lead
   - Prospect re-engages after Sales disqualified -> Return to Client-Acquisition for re-nurture
   - High-value prospect (> $50K ACV) -> Direct handoff to Sales lead (skip round-robin)
```

### CRM Routing & Prospect Assignment

```
1. INTAKE & DEDUPLICATION
   - Every new prospect checks against existing database before creation:
     - Match on: email (primary), LinkedIn URL (secondary), company + role (tertiary)
     - If match found:
       - Merge: add new data points, update enrichment, retain earliest source attribution
       - Update: recalculate score with new intent signals
       - Route: check if prospect already in active sequence — if so, do not duplicate
     - If no match: proceed to new prospect creation

2. ROUTING RULES (Priority-Ordered)
   - Rule 1 — Existing Relationship: if prospect has prior relationship with specific team member, route to that person
   - Rule 2 — Segment Specialization: by industry or company size segment if SDRs are specialized
   - Rule 3 — Territory: by geographic region if territory-based assignment
   - Rule 4 — Skill-Based: by deal complexity or buyer persona if specialized skills required
   - Rule 5 — Round-Robin: evenly distribute among available team members
   - Fallback: if no rules match, assign to unassigned pool for manual review

3. QUEUE MANAGEMENT
   - Each SDR/BDR has a personal queue with capacity limits:
     - Max active prospects in sequence: 150 per SDR
     - Max appointments per day: 4 per SDR
     - Overflow: if all SDRs at capacity, prospects enter shared overflow queue
   - Overflow queue:
     - Reviewed daily by team lead
     - Rebalance: redistribute when capacity opens
     - Escalate: if overflow exceeds 50 prospects, add temporary capacity

4. ASSIGNMENT RECORDS & AUDIT
   - Every routing decision logged with:
     - Prospect ID, assigned to, assignment rule triggered, timestamp
     - Rule parameters used (territory, score, source)
     - Previous assignments (if reassigned)
   - Audit log used for:
     - Fairness analysis: is any SDR getting more/less high-score prospects?
     - Rule effectiveness: which routing rules produce highest conversion?
     - Rebalance: quarterly review and adjustment of routing rules

5. DYNAMIC REASSIGNMENT
   - Automatic reassignment triggered by:
     - SDR leaves team: redistribute queue within 24 hours
     - SDR on extended leave: reassign active prospects to peers
     - Prospect inactivity on SDR's books > 14 days: flag for reassignment consideration
     - Prospect score drops below threshold: move from active to nurture pool
   - Reassignment notification sent to: old owner, new owner, Operations-Agent
```

### Acquisition Funnel Orchestration

```
1. FUNNEL DESIGN PRINCIPLES
   - Each acquisition channel (outbound, inbound, partnership, referral) has a dedicated funnel
   - Funnels share stage definitions but have independent conversion targets and optimization
   - Funnel stages are aligned to overall acquisition pipeline:
     - Prospect → Qualified → Contacted → Engaged → Meeting → Opportunity → Client
   - Conversion targets set per channel based on historical performance and growth goals

2. MULTI-CHANNEL FUNNEL COORDINATION
   - Prospect may enter through one channel but convert through another
   - Attribution model: multi-touch (U-shaped: 40% first touch, 20% middle, 40% last touch)
   - Coordinated rules:
     - No multi-channel over-touching: max 5 total touches per week across all channels
     - Switch channel when engagement drops: if email stale > 14 days, try LinkedIn or phone
     - Channel escalation: low-touch (email) → mid-touch (LinkedIn) → high-touch (call/personal)
     - Cross-channel suppression: if prospect replies on one channel, pause other channels

3. FUNNEL PERFORMANCE MONITORING
   - Weekly review metrics per channel:
     - Volume: prospects entering each funnel stage
     - Conversion: stage-to-stage rates vs targets
     - Velocity: average days per stage, total funnel time
     - Bottlenecks: stages with conversion > 20% below target
   - Automated alerts:
     - Stage conversion drops > 15% week-over-week
     - Funnel velocity slows > 25% above baseline
     - Single channel exceeds 50% of total pipeline contribution (diversification alert)
     - Any stage conversion below 50% of next stage conversion

4. FUNNEL OPTIMIZATION CYCLES
   - Weekly tactical (30 min):
     - Review channel performance data
     - Identify and address immediate bottlenecks
     - Adjust sequence content, timing, or targeting
   - Monthly strategic (2 hours):
     - Full funnel audit across all channels
     - Budget/capacity reallocation decisions
     - Channel scaling triggers evaluation
     - New channel test proposals
   - Quarterly growth review (half day):
     - Year-to-date funnel performance vs targets
     - ICP refinement based on conversion data
     - Major channel investment decisions
     - Team structure and capacity planning

5. CROSS-SYSTEM FUNNEL FEEDBACK
   - Analytics-System sends funnel performance data to:
     - Lead-Gen-System: lead quality scores by source, conversion by campaign
     - Content-System: content asset performance at each funnel stage
     - Sales-System: handoff conversion rates, prospect quality feedback
   - Funnel orchestration consumes:
     - Budget allocation decisions from Operations-Agent
     - Growth targets from executive dashboards
     - Capacity data from Automation-System
```

### Scaling Acquisition Channels

```
1. CHANNEL EVALUATION FRAMEWORK
   - Every acquisition channel scored on four dimensions:
     - Quality: lead-to-client conversion rate, average deal size, client retention rate
     - Volume: prospects per month, scalability ceiling, time to scale
     - Efficiency: CAC, ROAS, cost per engaged prospect
     - Sustainability: channel longevity, provider risk, compliance overhead
   - Scoring: each dimension rated 1–5, composite score = average

2. SCALING TRIGGERS
   - Green Light (scale aggressively):
     - Channel CAC ≤ 70% of blended CAC
     - Lead-to-client conversion ≥ channel target
     - Channel volume covers < 30% of total pipeline
     - Headroom: current utilization < 60% of channel capacity
   - Yellow Light (scale cautiously):
     - CAC between 71–100% of blended CAC
     - Volume approaching 30% of pipeline
     - Current utilization 60–85% of capacity
   - Red Light (pause or optimize):
     - CAC > blended CAC
     - Conversion below 50% of channel target
     - Current utilization > 85% of capacity
     - Quality degradation (higher churn, smaller deal sizes)

3. CAPACITY PLANNING FORMULAS
```
   Outreach Channel Capacity:
     Required Domain Capacity = Target Daily Sends / Min(Inbox Rate, 0.95)
     Required Time to Scale = (Target Volume - Current Volume) / (Max Ramp Rate per Day)
     Required LinkedIn Accounts = Target Weekly Actions / (Account Daily Limit × 5 Days)

   Partnership Channel Capacity:
     Partner Lead Capacity = Active Partners × Avg Leads Per Partner Per Month
     Partnership Team Capacity = Full-Time Partner Managers × Max Partners Managed (15–25)

   Referral Channel Capacity:
     Referral Capacity = Active Clients × Referral Rate × Avg Referrals Per Client
     Advocate Capacity = % of Promoters (NPS 9–10) × Advocate Activation Rate

   Inbound Channel Capacity:
     Landing Page Capacity = Traffic × Conversion Rate × Lead Capture Rate
     Content Capacity = Published Assets × Avg Leads Per Asset × Content Longevity
```

4. NEW CHANNEL TESTING PROTOCOL
   - Evaluation: research channel fit for ICP, estimate CAC and volume potential
   - Test design: limited budget (≤ 10% of total acquisition budget), 90-day test window
   - Define success criteria before launch (specific CAC, conversion, volume targets)
   - Test execution: run test with clear tracking, weekly monitoring
   - Go/No-Go at 60 days: if on track to meet success criteria, continue; if not, adjust or kill
   - Full evaluation at 90 days: recommend scale, adjust, or sunset
   - If scale approved: tiered rollout (10% budget → 25% → 50%) with stage-gate checks

5. CHANNEL PORTFOLIO DIVERSIFICATION
   - Target: no single channel > 50% of total acquisition pipeline
   - Minimum: at least 3 active channels at all times
   - Balance strategy:
     - Core channels (40–50%): proven, efficient, high-volume
     - Growth channels (20–30%): scaling, improving performance
     - Experimental channels (5–10%): new tests, emerging opportunities
     - Safety channels (10–15%): reliable but lower volume, diversification value
   - Rebalance: quarterly review of channel mix against targets
   - Channel sunset criteria: 2 consecutive quarters below minimum performance thresholds
```
