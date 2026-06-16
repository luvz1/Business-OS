# 📊 Newsletter Business — Metrics

## Key Performance Indicators

### Growth Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Total Subscribers | 1,000 → 100,000+ | Active subscriber count | Daily | < 500 growth/month |
| Subscriber Growth Rate | 5-15%/month | New subs - unsubs / total | Weekly | < 2% |
| New Subscribers/Week | 50-2,000 | Weekly sign-ups | Weekly | < 20/week |
| Unsubscribe Rate | < 0.5%/send | Unsubscribes / delivered | Per send | > 1% |
| Paid Subscribers (Premium) | 5-20% of total | Paying / total subscribers | Weekly | < 2% |
| Free→Paid Conversion | 3-10% | Paid subs / free subs | Monthly | < 2% |
| Referral Rate | 10-30% | Referred / new subscribers | Monthly | < 5% |

### Engagement Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Open Rate | 30-50% | Unique opens / delivered | Per send | < 20% |
| Click-Through Rate | 3-10% | Unique clicks / delivered | Per send | < 2% |
| Click-to-Open Rate | 10-30% | Clicks / opens | Per send | < 8% |
| Reply Rate | 1-5% | Replies / delivered | Per send | < 0.5% |
| Read Rate (estimated) | 30-60% | Time spent reading / content length | Per issue | < 20% |
| Forward/Share Rate | 5-15% | Shares / delivered | Per send | < 2% |
| Bounce Rate | < 2% | Bounced / sent | Per send | > 3% |
| Spam Complaint Rate | < 0.1% | Complaints / delivered | Per send | > 0.1% |

### Monetization Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Monthly Revenue | $1,000 → $50,000+ | Sponsorships + subscriptions | Monthly | < $500 |
| Subscription Revenue | $500 → $30,000+/mo | Paid subs × avg price | Monthly | < $200 |
| Sponsorship Revenue | $500 → $20,000+/mo | Sponsorships booked | Monthly | < $300 |
| Revenue Per Subscriber | $0.50-5.00/mo | Total revenue / total subs | Monthly | < $0.25 |
| Sponsorship CPM | $15-50 per send | Sponsor price / subscribers (× 1,000) | Per sponsor | < $10 |
| Premium LTV | $100-500 | Avg premium tenure × monthly price | Quarterly | < $50 |
| Ad Inventory Fill Rate | 60-90% | Sponsorships sold / available | Monthly | < 40% |

### Content & SEO Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Blog Traffic | 5,000-50,000+/mo | Monthly blog visitors | Weekly | < 2,000/month |
| SEO Keyword Rankings | 50+ in top 10 | Keywords ranking page 1-2 | Weekly | < 10 |
| Blog→Subscriber Conv. | 1-5% | Subscriptions / blog visitors | Weekly | < 0.5% |
| Best Issue Performance | Top 20% of average | Compare each issue vs 30-day avg | Per send | N/A |
| Archive Views | 10-30% of sends | Archive page views / issue | Monthly | < 5% |

## Dashboard Structure

```
┌─────────────────────────────────────────────────────────┐
│             Newsletter Business Dashboard                │
├─────────────────────────────────────────────────────────┤
│ ┌─────────── Subscriber Growth ──────────────────────┐  │
│ │  Total Subs: X,XXX    Growth: X%/mo                │  │
│ │  New This Week: XX    Unsubs: XX    Net: +XX       │  │
│ │  Free: X,XXX    Paid: XXX (X%)                     │  │
│ │  Top Source: Referral X%  SEO X%  Social X%        │  │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Issue Performance (Last Send) ─────────┐   │
│ │  Open Rate: XX%    CTR: X%    CTOR: XX%           │   │
│ │  Replies: XX    Shares: X%    Unsubs: X (X%)      │   │
│ │  Best Link: URL (XX clicks)                        │  │
│ │  vs Avg: Open ±X%    CTR ±X%                      │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Revenue ───────────────────────────────┐   │
│ │  MTD Revenue: $X,XXX                             │   │
│ │  Premium Subs: XXX @ $X/mo = $X,XXX/mo            │   │
│ │  Sponsorships: X booked = $X,XXX this month      │   │
│ │  RPM (Rev Per 1K Subs): $XXX                      │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Deliverability ────────────────────────┐   │
│ │  Delivery Rate: XX%    Bounce: X%                  │   │
│ │  Spam Complaints: X (X%)    List Health: Good     │   │
│ │  Inactive Subs (30d): XX%    (60d): XX%           │   │
│ └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Reporting Schedule

| Report | Frequency | Stakeholders | Format | Automation |
|--------|-----------|-------------|--------|------------|
| Issue Performance | Per send | Founder | Email/Slack | Automated |
| Subscriber Growth | Daily | Founder | Dashboard | Automated |
| Weekly Review | Weekly (Sat) | Founder | Notion | Semi-auto |
| Revenue Report | Monthly | Founder | Sheet | Semi-auto |
| Deliverability | Monthly | Founder | Dashboard | Automated |
| Quarterly Strategy | Quarterly | Founder | Presentation | Manual |

## OKR Framework

### Phase 1: Launch & Validate (Months 1-6)
- **O1**: Build subscriber base to 1,000
  - KR1: 1,000 free subscribers
  - KR2: 40%+ open rate
  - KR3: < 0.3% unsubscribe rate
- **O2**: Validate monetization model
  - KR1: First 10 paid subscribers
  - KR2: First sponsor booked
  - KR3: $500/month revenue

### Phase 2: Growth (Months 7-18)
- **O1**: Scale to 10,000 subscribers
  - KR1: 10,000 free subscribers
  - KR2: SEO-driven growth (30% of new subs)
  - KR3: 5% monthly growth rate
- **O2**: Build sustainable revenue
  - KR1: $5,000/month revenue
  - KR2: 500+ paid subscribers (5%)
  - KR3: 50% sponsor fill rate

### Phase 3: Scale (Months 19-36)
- **O1**: Build premium revenue engine
  - KR1: $50,000+/month revenue
  - KR2: 100,000+ subscribers
  - KR3: 20%+ paid conversion
- **O2**: Become category authority
  - KR1: 100+ ranking keywords
  - KR2: 50,000+ monthly blog traffic
  - KR3: NPS 50+ from subscriber survey

## Governance Rules

1. **Per-Issue Analysis** — Every issue's metrics reviewed within 2 hours of send. Trends noted for optimization.
2. **Growth Over Vanity** — Subscriber quality over quantity. Engagement metrics prioritized over raw count.
3. **Deliverability First** — List health monitored daily. Bounce rate > 3% triggers immediate list cleaning.
4. **Benchmark Against Self** — Each issue compared to sender's 30-day average. External benchmarks secondary.
5. **Monetization Efficiency** — RPM (revenue per 1,000 subscribers) tracked as primary monetization metric.
6. **Cohort Tracking** — Subscriber cohorts tracked by sign-up source. Source effectiveness guides acquisition spend.
7. **Feedback Loops** — Reply rate monitored as engagement quality signal. Low reply rates trigger content review.
8. **Transparent Reporting** — All metrics reported honestly. No cherry-picking or selective timeframe reporting.
