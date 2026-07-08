# Revenue Attribution Framework

> **Purpose:** Track which channels, campaigns, and content drive sales.
> **Owner:** Sales Intelligence
> **Status:** ✅ Framework defined, awaiting sales data

---

## Attribution Channels

| Channel | Tracking Method | UTM Parameter |
|---------|----------------|---------------|
| Landing Page | `utm_source=landing-page` | `utm_medium=web` |
| TikTok | `utm_source=tiktok` | `utm_source=tiktok` |
| Instagram | `utm_source=instagram` | `utm_source=instagram` |
| Pinterest | `utm_source=pinterest` | `utm_source=pinterest` |
| Reddit | `utm_source=reddit` | `utm_source=reddit` |
| Quora | `utm_source=quora` | `utm_source=quora` |
| Bluesky | `utm_source=bluesky` | `utm_source=bluesky` |
| Medium | `utm_source=medium` | `utm_source=medium` |
| Email | `utm_source=email` | `utm_medium=email` |

## Conversion Funnel

```
Impressions (Social)
    ↓
Clicks (Link in bio / landing page)
    ↓
Landing Page Visit
    ↓
Email Capture (Lead magnet opt-in)
    ↓
Email Sequence
    ↓
Product Page Visit (Gumroad)
    ↓
Purchase
    ↓
Post-Purchase (Delivery → Upsell → Review)
```

## Metrics to Track

| Stage | Metric | Target |
|-------|--------|--------|
| Top of Funnel | Social impressions | Track baseline |
| Landing Page | Visit-to-email rate | ≥3% |
| Email | Open rate | ≥30% |
| Email | Click-through rate | ≥3% |
| Product Page | Visit-to-purchase rate | ≥2% |
| Post-Purchase | Review rate | ≥5% |
| Overall | Revenue per visitor | Track baseline |
