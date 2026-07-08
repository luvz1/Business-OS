# Email & Sales Pipeline

> **Purpose:** Transactional email sending and sales tracking infrastructure for The Calm Mind / Blueprint Studios digital products.
> **Owner:** Content Factory / Sales
> **Status:** Part 11 — Complete

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       CLI (cli.py)                                │
│  email | templates | sales-summary | sales-daily                │
│  sequences-register | sequences-list | sequences-process        │
│  leads-add | leads-list | leads-stats | stats | export          │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│                    Sequence Engine (email_sequences.py)           │
│  Post-purchase (Day 0/3/7)  │  Lead magnet delivery            │
│  Abandoned checkout recovery │  Upsell mapping                  │
└─────────────────────────┬───────────────────────────────────────┘
                          │
              ┌───────────┴───────────┐
              │                       │
┌─────────────▼──────────┐  ┌────────▼──────────────┐
│    Email Client         │  │    Sales Tracker       │
│  (email_client.py)      │  │  (sales_tracker.py)    │
│  ─ Resend API           │  │  ─ Gumroad API         │
│  ─ 6 HTML templates     │  │  ─ Sales caching       │
│  ─ Rate limiting        │  │  ─ Daily aggregates    │
└─────────────────────────┘  └────────────────────────┘
              │                       │
┌─────────────▼───────────────────────▼───────────────────────────┐
│                         Email & Sales Log (email_log.py)          │
│  ├─ JSONL event log     │  Sales + email daily aggregation      │
│  ├─ Error logging       │  Analytics export                     │
└─────────────────────────────────────────────────────────────────┘
```

## Component Overview

| Component | File | Responsibility |
|-----------|------|----------------|
| Email Client | `email_client.py` | Resend transactional email with 6 HTML templates |
| Sales Tracker | `sales_tracker.py` | Gumroad sales API + local cache + summaries |
| Sequence Engine | `email_sequences.py` | Post-purchase / lead magnet / abandoned checkout automation |
| Lead Manager | `lead_manager.py` | Customer/lead database, segmentation, Gumroad sync |
| Email & Sales Log | `email_log.py` | JSONL event log, daily aggregation, analytics export |
| CLI | `cli.py` | Unified CLI — 13 subcommands |

## Email Templates

| Template | Purpose |
|----------|---------|
| `post_purchase_welcome` | Day 0: Welcome + download links |
| `post_purchase_tips` | Day 3: Science-backed tips |
| `post_purchase_review` | Day 7: Review request + upsell |
| `lead_magnet_delivery` | Free resource delivery |
| `abandoned_checkout` | Cart recovery (4h delay) |
| `generic` | Custom content |

## Usage

### Send an Email

```bash
# Preview a template
python cli.py email --template post_purchase_welcome --product nsr-toolkit --preview

# Send
python cli.py email \
    --to customer@example.com \
    --template post_purchase_welcome \
    --product nsr-toolkit \
    --subject "Welcome to the Toolkit!"
```

### Sales Tracking

```bash
# Summary from local cache
python cli.py sales-summary

# Fetch fresh data from Gumroad API
python cli.py sales-summary --fetch

# Daily breakdown
python cli.py sales-daily --days 30
```

### Sequence Management

```bash
# Register a post-purchase sequence (creates Day 0/3/7 steps)
python cli.py sequences-register \
    --type post_purchase \
    --email customer@example.com \
    --product nsr-toolkit

# Register a lead magnet delivery
python cli.py sequences-register \
    --type lead_magnet \
    --email subscriber@example.com \
    --product anxiety-reset-guide

# Process all due steps (call via cron or scheduler)
python cli.py sequences-process

# List active sequences
python cli.py sequences-list --status active
```

### Lead Management

```bash
# Add a lead
python cli.py leads-add --email user@example.com --source gumroad --status customer

# List leads
python cli.py leads-list --status customer

# Show statistics
python cli.py leads-stats
```

### Programmatic Usage

```python
from email_client import EmailClient

client = EmailClient()
result = client.send(
    to="customer@example.com",
    subject="Your download is ready",
    template="post_purchase_welcome",
    template_data={"product_name": "NSR Toolkit", "download_link": "https://..."},
)
print(f"Sent: {result['status']}")
```

## Products

| Product | Price | Type |
|---------|-------|------|
| The Calm Mind Blueprint | $25+ | Pay-what-you-want |
| Nervous System Regulation Toolkit | $17 | Paid |
| 5-Minute Anxiety Reset Guide | Free | Lead magnet |
| NSR Course | $27 | Paid |
| NSR eBook | Free | Lead magnet |

## Data Storage

| Path | Content |
|------|---------|
| `output/email-sales/logs/emails.jsonl` | Email send event log |
| `output/email-sales/logs/sales.jsonl` | Sales event log |
| `output/email-sales/logs/errors.jsonl` | Error event log |
| `output/email-sales/logs/daily/YYYY-MM-DD.json` | Daily aggregations |
| `output/email-sales/sales/sales_cache.json` | Cached Gumroad sales |
| `output/email-sales/sales/daily_sales.json` | Daily sales breakdown |
| `output/email-sales/sequences.json` | Sequence state |
| `output/email-sales/sequences_history.jsonl` | Sequence history log |
| `output/email-sales/leads.json` | Lead database |
| `output/email-sales/leads_history.jsonl` | Lead change log |
| `Analytics/revenue/email-sales-stats.json` | Analytics export |

## Brand Identity

| Element | Value |
|---------|-------|
| Brand | The Calm Mind / Blueprint Studios |
| Domain | blueprintstudios.site |
| Email From | The Calm Mind <calm@blueprintstudios.site> |
| TikTok | @thecalmmindz |
| Gumroad Store | blueprintstudios.gumroad.com |

## Sequence Definitions

### Post-Purchase (Day 0 / 3 / 7)

| Step | Delay | Template | Subject |
|------|-------|----------|---------|
| Day 0 | Immediate | `post_purchase_welcome` | "Welcome to {product}! Your download is inside" |
| Day 3 | 72 hours | `post_purchase_tips` | "Getting the most from {product}" |
| Day 7 | 168 hours | `post_purchase_review` | "How are you finding {product}?" |

### Lead Magnet

| Step | Delay | Template | Subject |
|------|-------|----------|---------|
| Delivery | Immediate | `lead_magnet_delivery` | "Your free guide is ready — {resource}" |

### Abandoned Checkout

| Step | Delay | Template | Subject |
|------|-------|----------|---------|
| Recovery | 4 hours | `abandoned_checkout` | "Did you forget something? {product} is still waiting" |

## Integration

- **Email Provider:** Resend (transactional email API)
- **Sales Data:** Gumroad API (sales tracking and product data)
- **Analytics:** Stats exported to `Analytics/revenue/email-sales-stats.json`
- **Pipeline:** Can be called from Content Factory pipeline Step 13 after Publishing Step 12
