# Email Marketing Strategy

> **Purpose:** Email marketing strategy for lead nurturing and product sales.
> **Owner:** Marketing Agent
> **Status:** 🟡 Initialized

---

## Account Details

- **Sender:** hello@blueprintstudios.site
- **Platform:** Resend API (configured in .env)
- **Lead Capture:** Landing page email form → Netlify Blob → email_queue_worker.py
- **Sequence Engine:** Scripts/email_lib.py (full sequence management)

## Email Sequences

### 1. Lead Magnet Sequence (free guide download)
| Day | Email | Purpose |
|-----|-------|---------|
| 0 | Lead Magnet Delivery | Instant download link |
| +1 | Welcome | Quick tip, set expectations |
| +3 | Nurture | Neuroscience insight, build trust |
| +7 | Sales | Calm Mind Blueprint offer |

### 2. Purchase Confirmation
| Trigger | Email | Purpose |
|---------|-------|---------|
| Immediate | Order Confirmation | Receipt + download link |
| +3 days | Getting Started | Tips for first week |
| +7 days | Progress Check | How's it going? Survey |
| +14 days | Results | Share your story prompt |

### 3. Re-engagement (inactive 30+ days)
| Day | Email |
|-----|-------|
| 30 | "We Miss You" — comeback offer |
| 45 | Final reminder — unsubscribe or stay |
| 60 | Auto-unsubscribe with survey link |

## Email Brand Guidelines

- **From Name:** "Calm Mind Blueprint"
- **Reply-To:** hello@blueprintstudios.site
- **Brand Colors:** Calm Teal (#4A9E8E) for headers, Warm Amber (#E8A87C) for CTAs
- **Font:** Inter, sans-serif
- **Footer:** Unsubscribe link + physical address (when required)

## Performance Targets

| Metric | Target |
|--------|--------|
| Open Rate | 35%+ |
| Click Rate | 5%+ |
| Unsubscribe Rate | <0.5% per send |
| Lead Magnet Conversion | 1% to purchase |

## Setup Checklist

- [x] Resend API key in .env
- [x] Sender domain verified (blueprintstudios.site)
- [x] Email capture form on landing page
- [ ] Test lead magnet delivery sequence
- [ ] Set up purchase confirmation sequence
- [ ] Create welcome email content
- [ ] Build nurture sequence (3 emails)
- [ ] Configure re-engagement automation
- [ ] Set up email analytics dashboard
