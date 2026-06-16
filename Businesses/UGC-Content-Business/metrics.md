# 📊 UGC Content Business — Metrics

## Key Performance Indicators

### Revenue & Client Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Monthly Revenue | $5,000 → $50,000+ | Sum of all retainers + one-off | Monthly | < $2,000 |
| Active Clients | 3-15+ | Current paying clients | Weekly | < 2 |
| Average Client Value | $1,000-5,000/mo | Total revenue / active clients | Monthly | < $500/client |
| Client Churn Rate | < 10%/month | Clients lost / total clients | Monthly | > 15% |
| Revenue Per Video | $30-100 | Client package price / videos delivered | Monthly | < $20/video |
| Video Package Value | $500-3,000/mo | Per-client monthly package | Monthly | < $300 |
| Contract Length | 3-12 months | Average client contract term | Quarterly | < 2 months |

### Production & Operations Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Videos Produced/Week | 20-50+ | Total videos delivered | Weekly | < 10/week |
| Production Capacity | 3-5 videos/hour | Videos filmed per production hour | Weekly | < 2/hr |
| Turnaround Time | < 48 hours | Brief → delivery | Per batch | > 72 hours |
| Client Approval Rate | > 90% | Approved / total delivered | Weekly | < 80% |
| Revision Rate | < 1 revision/video | Revisions / videos | Weekly | > 2 |
| Re-shoot Rate | < 5% | Re-shoots / total filmed | Monthly | > 10% |
| QC Pass Rate | > 95% | Pass QC / total | Weekly | < 85% |
| Trend Response Time | < 72 hours | Trend detected → video delivered | Per trend | > 96 hours |

### Content Performance Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Avg Views Per Video | 5,000-50,000+ | (Platform varies) | Weekly | < 1,000 |
| Engagement Rate | 5-15% | (Likes + comments + shares) / views | Weekly | < 3% |
| Completion Rate | 30-60% | Full views / total views | Weekly | < 20% |
| Hook Retention (0-3s) | > 70% | Viewers through first 3 seconds | Per video | < 50% |
| Best Performing Hook | Identified | Hook variant with highest retention | Monthly | N/A |
| Platform Distribution | Balanced | Videos performing across 2+ platforms | Monthly | Single platform > 80% |

### Client Satisfaction Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Client Satisfaction (CSAT) | 4.5/5.0+ | Monthly client survey | Monthly | < 4.0 |
| Client Retention Rate | > 80% | Clients renewing / total | Quarterly | < 60% |
| Referral Rate | 20-40% | New from referrals / total | Quarterly | < 10% |
| Response Time to Client | < 2 hours | First response | Daily | > 4 hours |
| Deliverable On-Time | > 95% | On-time / total scheduled | Weekly | < 85% |

## Dashboard Structure

```
┌─────────────────────────────────────────────────────────┐
│            UGC Content Business Dashboard                │
├─────────────────────────────────────────────────────────┤
│ ┌─────────── Revenue & Clients ──────────────────────┐  │
│ │  MTD Revenue: $X,XXX    Active Clients: X          │  │
│ │  Avg Client Value: $X,XXX    Churn: X%            │  │
│ │  Pipeline: $XX,XXX    Needs Renewal: X clients    │  │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Production ────────────────────────────┐   │
│ │  Videos This Week: XX    On-Time: XX%             │   │
│ │  Client Approved: XX%    Revisions/Video: X.X     │   │
│ │  QC Pass: XX%  Trend Turnaround: XX hrs           │   │
│ │  Capacity Used: XX%   Available: XX videos/wk     │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Content Performance ───────────────────┐   │
│ │  Avg Views: X,XXX    Avg Engagement: X%            │   │
│ │  Top Platform: TikTok (XX% of views)               │   │
│ │  Best Video This Week: Client X — XX,XXX views    │   │
│ │  Top Hook Style: Problem/Solve (X% higher CTR)    │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Client Health ────────────────────────┐    │
│ │  Client A: CSAT X.X  Renewal: XX days            │    │
│ │  Client B: CSAT X.X  Renewal: XX days            │    │
│ │  Client C: CSAT X.X  Renewal: XX days            │    │
│ │  At Risk: X     Happy: X     Neutral: X          │   │
│ └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Reporting Schedule

| Report | Frequency | Stakeholders | Format | Automation |
|--------|-----------|-------------|--------|------------|
| Production Status | Daily | Operations | Notion/Slack | Semi-auto |
| Client Reports | Weekly | Per client | Dashboard | Automated |
| Internal Weekly | Weekly (Fri) | Full team | Notion | Semi-auto |
| Revenue Review | Monthly | Founder | Sheet | Semi-auto |
| Content Performance | Monthly | Founder + Content | Dashboard | Automated |
| Client Feedback | Monthly | Founder | Survey | Automated |
| Quarterly Strategy | Quarterly | Founder | Presentation | Manual |

## OKR Framework

### Phase 1: Launch & Validate (Months 1-3)
- **O1**: Land first 3 clients
  - KR1: 3 clients at $1,500+ avg monthly
  - KR2: 100 videos delivered with 90%+ approval
  - KR3: Client CSAT 4.5+
- **O2**: Build production system
  - KR1: 20+ videos/week production capacity
  - KR2: < 48 hour turnaround
  - KR3: SOPs documented for all processes

### Phase 2: Growth (Months 4-12)
- **O1**: Scale production volume
  - KR1: 8+ active clients
  - KR2: 40+ videos/week production
  - KR3: $20,000+ MRR
- **O2**: Deliver measurable results
  - KR1: Videos averaging 10K+ views
  - KR2: Client engagement rate 5%+ above their prior content
  - KR3: Referral rate 30%+

### Phase 3: Scale (Months 13-24)
- **O1**: Scale agency
  - KR1: $50,000+ MRR
  - KR2: 15+ clients with 95% retention
  - KR3: Team of 3-5 (AI-augmented)
- **O2**: Become category leader
  - KR1: 500+ videos/month production
  - KR2: Industry authority (case studies, speaking)
  - KR3: Multiple content verticals

## Governance Rules

1. **Daily Production Check** — Video output vs target reviewed daily. Bottlenecks identified and resolved within 2 hours.
2. **Per-Client Performance** — Each client's content performance tracked and reported weekly. Data guides content strategy.
3. **Quality Over Volume** — Client approval rate < 85% triggers process review. Volume never prioritized over quality.
4. **Trend Responsiveness** — Trend turnaround time tracked. > 72 hours triggers trend-watching process review.
5. **Client Health Dashboard** — At-risk clients identified proactively. Retention actions taken within 48 hours of warning signals.
6. **Capacity Management** — Production utilization kept at 80% (buffer for urgent/trend content). No overbooking.
7. **Transparent Client Reporting** — All metrics shared with clients. Good and bad performance reported honestly.
8. **Continuous Improvement** — Revision patterns analyzed monthly. Root causes addressed in production process.
