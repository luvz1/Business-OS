# 📊 Ecommerce Brand — Metrics

## Key Performance Indicators

### Revenue & Profit Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Monthly Revenue | $10,000 → $500,000+ | Total order value | Daily | < $2,000/week |
| Gross Margin | 40-60% | (Revenue - COGS) / Revenue | Weekly | < 30% |
| Net Profit Margin | 15-25% | (Revenue - all costs) / Revenue | Monthly | < 10% |
| Average Order Value | $50-100 | Revenue / number of orders | Weekly | < $35 |
| Customer Acquisition Cost | $20-50 | Total marketing / new customers | Weekly | > $80 |
| Customer Lifetime Value | $150-500 | AOV × purchase frequency × avg lifespan | Monthly | < $80 |
| LTV:CAC Ratio | 3:1+ | LTV / CAC | Monthly | < 2:1 |
| Monthly Profit | $2,000 → $100,000+ | Revenue - all costs | Daily | Negative |

### Advertising & Acquisition Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| ROAS (Return on Ad Spend) | 3.0-5.0x | Revenue / ad spend | Daily | < 2.0x |
| MER (Marketing Efficiency Ratio) | 4.0-6.0x | Total revenue / total marketing spend | Weekly | < 2.5x |
| CTR (Ad) | 1-3% | Clicks / impressions | Weekly | < 0.5% |
| CPM | $5-15 | Ad spend / impressions × 1,000 | Weekly | > $20 |
| CPC | $0.50-2.00 | Ad spend / clicks | Weekly | > $3.00 |
| Conversion Rate (Visit→Purchase) | 2-5% | Purchases / visitors | Weekly | < 1% |
| Add to Cart Rate | 15-25% | Add to carts / visitors | Weekly | < 8% |
| Checkout Abandonment | < 70% | Abandoned / started checkout | Weekly | > 80% |
| New Customer Ratio | 60-80% | New / total customers | Monthly | < 40% |

### Operations & Fulfillment Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Fulfillment Accuracy | > 99% | Correct orders / total | Daily | < 98% |
| On-Time Shipping | > 98% | Shipped on time / total | Weekly | < 95% |
| Order Processing Time | < 2 hours | Order → fulfillment start | Daily | > 4 hours |
| Average Delivery Time | 3-7 days | Ship → delivered | Weekly | > 10 days |
| Inventory Turnover | 4-6×/year | COGS / avg inventory value | Monthly | < 2×/year |
| Stockout Rate | < 3% | Out of stock SKUs / total | Weekly | > 5% |
| Inventory Accuracy | > 98% | Physical count / system count | Monthly | < 95% |
| Return Rate | < 8% | Returns / orders | Monthly | > 12% |

### Customer & Brand Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Customer Satisfaction | 4.5/5.0+ | Avg review score | Monthly | < 4.0 |
| Repeat Purchase Rate | 20-30% | Customers 2+ orders / total | Monthly | < 10% |
| Net Promoter Score | 40-60+ | Promoters - Detractors | Quarterly | < 20 |
| Email Subscriber Rate | 20-40% | Email signups / visitors | Weekly | < 10% |
| Email Open Rate | 25-40% | Opens / delivered | Weekly | < 15% |
| Email Click Rate | 3-8% | Clicks / delivered | Weekly | < 2% |
| SMS Opt-in Rate | 10-20% | SMS subscribers / visitors | Monthly | < 5% |
| Chargeback Rate | < 0.5% | Chargebacks / orders | Monthly | > 1% |

## Dashboard Structure

```
┌─────────────────────────────────────────────────────────┐
│            Ecommerce Brand Dashboard (CEO View)          │
├─────────────────────────────────────────────────────────┤
│ ┌─────────── Revenue & Profit ───────────────────────┐  │
│ │  Today: $XX,XXX    MTD: $XXX,XXX    YoY: +XX%     │  │
│ │  Gross Margin: XX%    Net: XX%    AOV: $XX.XX    │  │
│ │  Orders Today: XX    Units: XX    Returns: X      │  │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Advertising ───────────────────────────┐   │
│ │  Spend MTD: $XX,XXX    ROAS: X.XX    MER: X.XX   │   │
│ │  CTR: X%    CPM: $XX.XX    CPC: $X.XX            │   │
│ │  CAC: $XX.XX    New Customers: XXX               │   │
│ │  Top Channel: Meta (ROAS X.X)                     │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Operations ────────────────────────────┐   │
│ │  Fulfillment Accuracy: XX%    On-Time: XX%        │   │
│ │  Inventory Turnover: X.X×    Stockouts: X SKUs    │   │
│ │  Returns: X%    Chargebacks: X%                   │   │
│ │  Avg Delivery: X.X days    Backorders: X          │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Customers ─────────────────────────────┐   │
│ │  Total Customers: X,XXX    Repeat: XX%            │   │
│ │  LTV: $XXX.XX    NPS: XX    CSAT: X.X★           │   │
│ │  Email Subs: X,XXX    SMS Opt-in: X,XXX           │   │
│ │  Top Product: Product X ($XX,XXX MTD)             │   │
│ └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Reporting Schedule

| Report | Frequency | Stakeholders | Format | Automation |
|--------|-----------|-------------|--------|------------|
| Daily Sales | Daily | Founder + Ops | Slack | Automated |
| Ad Performance | Daily | Founder + Marketing | Dashboard | Automated |
| Operations | Daily | Operations | Email | Automated |
| Weekly P&L | Weekly (Mon) | Founder | Sheet | Semi-auto |
| Inventory Report | Weekly | Operations | Dashboard | Automated |
| Full P&L | Monthly | Founder | Sheet | Semi-auto |
| Customer Health | Monthly | Founder + CS | Dashboard | Automated |
| Quarterly Strategy | Quarterly | Founder | Presentation | Manual |

## OKR Framework

### Phase 1: Launch & Validate (Months 1-6)
- **O1**: Launch brand and get first 1,000 orders
  - KR1: 1,000 orders fulfilled
  - KR2: $30,000+ total revenue
  - KR3: 40%+ gross margin
- **O2**: Find winning ad channels
  - KR1: 1 channel with ROAS > 3.0
  - KR2: 3 winning ad creatives (ROAS > 3.0)
  - KR3: CAC < $30

### Phase 2: Growth (Months 7-18)
- **O1**: Scale to $100K MRR
  - KR1: $100,000+/month revenue
  - KR2: 1,000+ monthly orders
  - KR3: 3+ advertising channels profitable
- **O2**: Build brand loyalty
  - KR1: Repeat purchase rate 20%+
  - KR2: Email list 20,000+
  - KR3: 4.5★+ review average

### Phase 3: Scale (Months 19-36)
- **O1**: Category leadership
  - KR1: $500,000+/month revenue
  - KR2: 2,000+ monthly orders
  - KR3: 50,000+ email subscribers
- **O2**: Maximize profitability
  - KR1: Net profit margin 20%+
  - KR2: LTV:CAC > 5:1
  - KR3: Repeat rate 35%+

## Governance Rules

1. **Real-Time Revenue** — Revenue monitored in real time. Significant drops (< 20% vs expected) investigated immediately.
2. **Daily Ad Review** — Ad performance reviewed every morning. Underperforming ads paused before budget wasted.
3. **Profit-First Mindset** — Gross margin and net profit reviewed weekly. Unprofitable products restructured or cut.
4. **Customer Health** — Repeat rate, CSAT, and chargebacks reviewed weekly. Negative trends addressed immediately.
5. **Inventory Discipline** — Stockouts and overstock tracked. Reorder points adjusted based on sales velocity.
6. **Cost Tracking** — All costs categorized and tracked. Hidden fees (payment processing, shipping) accounted for.
7. **Data Source Hygiene** — All metrics verified from source. Dashboard discrepancies investigated and corrected.
8. **Weekly Revenue Meeting** — Every Monday: revenue review, ad optimization, inventory check, priority setting.
