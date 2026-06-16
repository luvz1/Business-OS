# 🏗️ Dropshipping Business — Infrastructure

## Tech Stack Overview

```
┌─────────────────────────────────────────────────────────┐
│                  INFRASTRUCTURE LAYER                    │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │
│  │  E-Com   │  │ Supplier │  │  Ad      │  │ Email  │   │
│  │  Store   │  │ Integr.  │  │ Platform │  │ / SMS  │   │
│  │ Shopify  │  │ DSers    │  │ FB Ads   │  │Klvaiyo │   │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘  │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │
│  │  Product │  │ Analytics│  │  Customer│  │  Chat  │   │
│  │Research  │  │  Pix/Ecom│  │  Service │  │  App   │   │
│  │  eComHunt│  │  GA4     │  │ Gorgias  │  │ Tidio  │   │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐    │
│  │           MCP Runtime Layer                      │    │
│  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐    │    │
│  │  │Research│ │Product │ │Marketing│ │Autom.  │    │    │
│  │  │ Agent  │ │ Agent  │ │ Agent  │ │ Agent  │    │    │
│  │  └────────┘ └────────┘ └────────┘ └────────┘    │    │
│  └──────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## Platform Components

### Ecommerce Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Storefront | Shopify (Basic or Shopify) | Ecommerce platform | $30-80/mo |
| Theme | Custom or Premium Shopify Theme | Design | $0-200 one-time |
| Dropshipping App | DSers / Spocket / CJ Dropshipping | Supplier integration | $20-50/mo |
| Product Research | EcomHunt / Niche Scraper | Product discovery | $30-50/mo |
| Inventory Sync | DSM Tool / Zigaflow | Multi-supplier sync | $20-40/mo |
| Checkout | Shopify Payments + PayPal | Payment processing | 2.9% + $0.30 |

### Advertising Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Ad Platform | Facebook Ads Manager | Primary acquisition | Ad spend + $0 |
| Ad Platform | TikTok Ads | Secondary acquisition | Ad spend + $0 |
| Ad Platform | Google Shopping | Product discovery | Ad spend + $0 |
| Creative | Canva Pro / CapCut | Ad creative | $15-30/mo |
| Retargeting | Facebook Pixel + CAPI | Conversion tracking | Free |
| Influencer | Upfluence / Grin | Influencer discovery | $100-300/mo |

### Customer Service Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Help Desk | Gorgias / Zendesk | Customer support | $60-100/mo |
| Chat | Tidio / Shopify Inbox | Live chat | $10-30/mo |
| Reviews | Loox / Yotpo | Review collection | $30-50/mo |
| Returns | AfterShip / Loop Returns | Return management | $10-30/mo |
| Email/SMS | Klaviyo / SMSBump | Post-purchase flows | $50-200/mo |

### Analytics Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Analytics | Google Analytics 4 + Shopify Analytics | Performance tracking | Free |
| Ad Analytics | Ads Manager + Triple Whale | Ad performance | $50-100/mo |
| Profit Calc | Profit Calc / BeProfit | True profit tracking | $10-20/mo |
| Dashboard | Google Looker Studio | Executive reporting | Free |

## Infrastructure Architecture

```
┌────────────────────────────────────────────────────┐
│              Cloudflare DNS + CDN                   │
└────────────────────────────────────────────────────┘
                        │
            ┌───────────┴───────────┐
            │                       │
            ▼                       ▼
┌───────────────────┐   ┌──────────────────────┐
│  Shopify (SaaS)   │   │  Third-party Apps    │
│  Hosted Platform  │   │  (Gorgias, Klaviyo)  │
└───────────────────┘   └──────────────────────┘
            │                       │
            ▼                       ▼
┌───────────────────┐   ┌──────────────────────┐
│  Shopify Checkout │   │  Payment Gateways    │
│  + Shop Pay       │   │  Stripe, PayPal      │
└───────────────────┘   └──────────────────────┘
            │
            ▼
┌────────────────────────────────────────────────────┐
│                 Supplier APIs                       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│  │  AliExpress│ │  CJ      │ │  Spocket │           │
│  │  DSers   │ │Dropshipp │ │          │           │
│  └──────────┘ └──────────┘ └──────────┘           │
└────────────────────────────────────────────────────┘
```

## Security Infrastructure

| Measure | Implementation | Purpose |
|---------|---------------|---------|
| SSL/TLS | Shopify built-in + Cloudflare | Encrypt traffic |
| Fraud Analysis | Shopify Fraud Protect | Transaction screening |
| 2FA | All admin accounts (Shopify, Meta, Google) | Account security |
| Password Management | 1Password / Bitwarden | Credential security |
| Backups | Shopify automated + export weekly | Data backup |
| App Permissions | Regular app access audit | Third-party risk |
| Payment Security | PCI DSS Level 1 (Shopify) | Payment compliance |

## DevOps & Automation

| Capability | Tool | Purpose |
|------------|------|---------|
| Order Processing | DSers automated + Shopify Flow | Auto-fulfillment |
| Inventory Sync | DSers / CJ Dropshipping API | Real-time stock updates |
| Pricing Automation | Custom script + Shopify API | Margin protection |
| Ad Automation | Facebook Automated Rules | Budget management |
| Email Flows | Klaviyo automated sequences | Post-purchase automation |
| Abandoned Cart | Shopify built-in + Klaviyo | Recovery automation |
| Review Requests | Loox / Yotpo automation | Post-purchase review |
| Reporting | Google Looker Studio auto-refresh | Automated dashboards |

## Cost Structure

| Category | Monthly Cost (Startup) | Monthly Cost (Scaling) |
|----------|----------------------|----------------------|
| Shopify Subscription | $30-80 | $300-2,000+ |
| Dropshipping Apps | $40-90 | $100-300 |
| Email/SMS Marketing | $50-200 | $200-1,000 |
| Customer Service | $70-130 | $200-500 |
| Ad Creative Tools | $15-30 | $50-100 |
| Analytics | $50-120 | $200-500 |
| Ad Spend (COGS) | $500-2,000 | $5,000-50,000+ |
| **Total (excl. ad spend)** | **$255-650** | **$1,050-4,400** |

## Governance Rules

1. **Platform Lock-in Mitigation** — Shopify preferred for ease. Exportable data maintained for migration readiness.
2. **Supplier Redundancy** — 2+ suppliers per product category. Automatic failover configured in fulfillment app.
3. **Fraud Prevention** — All new orders screened. High-risk orders flagged for manual review (velocity, address mismatch).
4. **App Hygiene** — Unused apps removed quarterly. Permissions reviewed every 90 days.
5. **Data Portability** — Customer data exportable on demand. No proprietary lock-in on CRM or email.
6. **Cost Control** — Automation rules cap daily ad spend. Budget alerts at 80% threshold.
7. **Performance Monitoring** — Store speed monitored monthly. Page load < 3 seconds enforced.
8. **Backup Regimen** — Product database exported weekly. Theme files version-controlled via GitHub.
