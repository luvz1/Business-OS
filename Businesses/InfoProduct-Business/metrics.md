# 📊 InfoProduct Business — Metrics

## Key Performance Indicators

### Revenue & Sales Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Monthly Revenue | $3,000 → $100,000+ | Course sales + subscriptions | Daily | < $500/week |
| Course-Specific Revenue | $1,000-50,000/mo | Per-course breakdown | Weekly | < $200/course |
| Average Course Price | $50-500 | Total revenue / courses sold | Monthly | < $30 |
| Bundle/Program Revenue | 20-40% of total | Bundle sales / total | Monthly | < 10% |
| Conversion Rate (Visit→Buy) | 3-10% | Purchases / sales page visitors | Weekly | < 2% |
| Revenue Per Student | $50-500 | Total revenue / total students | Quarterly | < $30 |
| Payment Plan Adoption | 20-40% | Payment plan / total purchases | Monthly | < 10% |

### Student & Engagement Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Total Students | 100 → 10,000+ | Cumulative enrollments | Weekly | < 10 new/week |
| Active Students | 50%+ enrolled | Currently active in course | Weekly | < 30% |
| Course Completion Rate | 30-60% | Completed / total enrolled | Monthly | < 20% |
| Module Completion Rate | 60-80% | Completed module 1 / total enrolled | Monthly | < 50% |
| Lesson Drop-off Rate | < 20%/lesson | % leaving before lesson end | Per module | > 30% |
| Time to Complete | 4-8 weeks | Average course completion time | Monthly | > 12 weeks |
| Student Satisfaction | 4.5/5.0+ | Avg post-course survey | Monthly | < 4.0 |
| Net Promoter Score | 40-60+ | Promoters - Detractors | Quarterly | < 20 |

### Marketing & Acquisition Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Email List Growth | 500-5,000+/mo | New email subscribers | Weekly | < 100/month |
| Lead-to-Student Rate | 5-20% | Purchases / leads (email subs) | Monthly | < 3% |
| Free Content Conv. | 2-5% | Course signups from free content | Monthly | < 1% |
| Webinar-to-Student | 10-30% | Purchases / webinar attendees | Per webinar | < 5% |
| Affiliate Revenue % | 20-40% | Affiliate sales / total | Monthly | < 10% |
| Student Referral Rate | 10-25% | Referred / total new students | Monthly | < 5% |
| Ad Spend Efficiency | 3.0-5.0x ROAS | Course revenue / ad spend | Monthly | < 2.0x |
| Student Acquisition Cost | $20-100 | Marketing / new students | Monthly | > $150 |

### Course Operations Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Student Support Tickets | < 0.5/student | Total tickets / active students | Monthly | > 1.0 |
| Support Response Time | < 4 hours | First response | Daily | > 12 hours |
| Refund Rate | < 5% | Refunds / purchases | Monthly | > 8% |
| Course Updates | Quarterly min | Last content update | Monthly | > 6 months |
| Student Q&A Response | < 24 hours | Time to answer | Weekly | > 48 hours |
| Coaching Utilization | 60-80% | Coaching sessions booked / available | Monthly | < 40% |

## Dashboard Structure

```
┌─────────────────────────────────────────────────────────┐
│           InfoProduct Business Dashboard                 │
├─────────────────────────────────────────────────────────┤
│ ┌─────────── Revenue & Courses ──────────────────────┐  │
│ │  MTD Revenue: $X,XXX    Students: XXX              │  │
│ │  Avg Course Price: $XX.XX    Refund Rate: X%       │  │
│ │  Top Course: Course X ($X,XXX this month)          │  │
│ │  Conversion: X%    AOV: $XX.XX                     │  │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Student Progress ───────────────────────┐   │
│ │  Active Students: XXX    Completion Rate: XX%      │   │
│ │  Module Drop-off:                                │   │
│ │  M1: XX%   M2: XX%   M3: XX%   M4: XX%           │   │
│ │  Satisfaction: X.X★    NPS: XX                    │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Acquisition ───────────────────────────┐   │
│ │  New Students: X this week    Email Subs: X,XXX    │   │
│ │  Lead→Student: X%    Webinar Conv: X%             │   │
│ │  Top Source: Organic X%   Affiliate X%   Ads X%   │   │
│ │  CAC: $XX.XX    Ad ROAS: X.Xx                     │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Operations ────────────────────────────┐   │
│ │  Support Tickets: XX open    Response: X.X hrs    │   │
│ │  Refund Rate: X%    Q&A Response: X.X hrs         │   │
│ │  Course Last Updated: Month YYYY                   │   │
│ │  Coaching Utilization: XX%                         │   │
│ └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Reporting Schedule

| Report | Frequency | Stakeholders | Format | Automation |
|--------|-----------|-------------|--------|------------|
| Student Progress | Daily | Founder | Dashboard | Automated |
| Sales | Daily | Founder | Slack | Automated |
| Weekly Review | Weekly (Mon) | Founder | Notion | Semi-auto |
| Course Analytics | Monthly | Founder + Product | Dashboard | Automated |
| Financial P&L | Monthly | Founder | Sheet | Semi-auto |
| Student Feedback | Monthly | Founder + Content | Survey + Report | Semi-auto |
| Quarterly Strategy | Quarterly | Founder | Presentation | Manual |

## OKR Framework

### Phase 1: Launch & Validate (Months 1-6)
- **O1**: Launch first course and get 100 students
  - KR1: First course published (5+ modules)
  - KR2: 100 enrolled students
  - KR3: $10,000 total revenue
- **O2**: Validate learning outcomes
  - KR1: 50%+ course completion rate
  - KR2: 4.5★ student satisfaction
  - KR3: NPS 40+

### Phase 2: Growth (Months 7-18)
- **O1**: Scale to multi-course catalog
  - KR1: 3 courses published
  - KR2: $10,000+/month revenue
  - KR3: 1,000+ total students
- **O2**: Build enrollment engine
  - KR1: 500+ email subscribers/month
  - KR2: Webinars converting at 15%+
  - KR3: Affiliate channel driving 30% of sales

### Phase 3: Scale (Months 19-36)
- **O1**: Build education brand
  - KR1: $100,000+/month revenue
  - KR2: 10,000+ total students
  - KR3: Multiple revenue streams (courses, coaching, community)
- **O2**: Maximize student outcomes
  - KR1: 70%+ completion rate
  - KR2: NPS 60+
  - KR3: 25%+ referral rate

## Governance Rules

1. **Student Success First** — Completion rate and satisfaction prioritized over revenue. Course quality never sacrificed for sales.
2. **Weekly Student Pulse** — Engagement metrics reviewed weekly. Disengaged students triggered for re-engagement.
3. **Refund Analysis** — Every refund reason categorized and reviewed monthly. Patterns addressed in course improvements.
4. **Content Freshness** — Course content reviewed quarterly. Outdated information updated within 2 weeks of discovery.
5. **Marketing Efficiency** — CAC tracked per channel. Channels with CAC > 3× course price retired or optimized.
6. **Outcome Tracking** — Student outcomes tracked and reported. Success stories documented for social proof.
7. **Transparent Feedback** — All feedback collected and reviewed. Critical feedback actioned within 1 week.
8. **Data-Backed Iteration** — Course improvements driven by student data (drop-off points, quiz scores, feedback).
