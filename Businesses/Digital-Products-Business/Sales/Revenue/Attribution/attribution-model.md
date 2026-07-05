# Attribution Model

> **Purpose:** Defines how revenue is attributed to marketing channels.
> **Owner:** Revenue-Agent
> **Status:** 🟢 Active

## Current Model: Last-Click Attribution

Until multi-touch tracking is implemented, all sales are attributed to the platform that generated the click to Gumroad.

### Channel Attribution Rules

| Channel | Attribution Trigger | Tracking Method | Status |
|---------|-------------------|-----------------|--------|
| TikTok | Link in bio / profile click | Gumroad referrer | 🟠 Manual |
| Instagram | Link in bio / story link | Gumroad referrer | 🟠 Manual |
| Pinterest | Pin → Gumroad link click | Gumroad referrer | 🟠 Manual |
| Reddit | Post/comment link click | Gumroad referrer | 🟠 Manual |
| Quora | Answer link click | Gumroad referrer | 🟠 Manual |
| Bluesky | Post link click | Gumroad referrer | 🟠 Manual |
| Medium | Article link click | Gumroad referrer | 🟠 Manual |

## Future: Multi-Touch Attribution

When Gumroad API is integrated, implement:
- First-touch: Which channel introduced the customer
- Last-touch: Which channel converted the sale
- Weighted: 40% first, 40% last, 20% middle touches

## Revenue Data Schema

```json
{
  "sale_id": "gumroad_tx_id",
  "product": "Calm Mind Blueprint",
  "amount": 19.00,
  "fees": 1.90,
  "net": 17.10,
  "customer_email": "***",
  "sale_date": "2026-06-22T00:00:00Z",
  "attribution": {
    "source_channel": "tiktok|instagram|pinterest|reddit|quora|bluesky|medium",
    "touchpoints": [],
    "last_click": "platform"
  },
  "refunded": false
}
```

## Metrics

| Metric | Definition | Tracking |
|--------|-----------|----------|
| Revenue | Gross sales before fees | Manual via Gumroad dashboard |
| Net Revenue | Revenue after Gumroad fees | Calculated (gross * 0.9) |
| Sales Volume | Number of transactions | Manual count |
| Refund Rate | Refunds / Total sales | Manual tracking |
| Average Order Value | Revenue / Sales | $19.00 (fixed) |
| Channel ROI | (Revenue from channel - channel cost) / channel cost | N/A until sales |
| CAC | Customer acquisition cost | N/A until spend |
| LTV | Average customer lifetime value | N/A until repeat sales |
