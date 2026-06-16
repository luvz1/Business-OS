# 🏗️ InfoProduct Business — Infrastructure

## Tech Stack Overview

```
┌─────────────────────────────────────────────────────────┐
│                  INFRASTRUCTURE LAYER                    │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │
│  │  Course  │  │  Video   │  │  Email   │  │  Sales │   │
│  │  Platfrm │  │  Hosting │  │  Market  │  │  Page  │   │
│  │  Teachabl│  │  Vimeo   │  │ ConvertK │  │  Kajabi│   │
│  │  Thinkifi│  │  Wistia  │  │ ActiveC  │  │  Gumra │   │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘  │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │
│  │  Payments│  │  Comms   │  │  Create  │  │Analytics│  │
│  │  Stripe  │  │  Zoom    │  │  Canva   │  │ GA4    │   │
│  │  PayPal  │  │  Slack   │  │  OBS     │  │ Hotjar │   │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐    │
│  │           MCP Runtime Layer                      │    │
│  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐    │    │
│  │  │Product │ │Content │ │Marketing│ │Autom.  │    │    │
│  │  │ Agent  │ │ Agent  │ │ Agent  │ │ Agent  │    │    │
│  │  └────────┘ └────────┘ └────────┘ └────────┘    │    │
│  └──────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## Platform Components

### Course Platform Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Course Platform | Teachable / Thinkific / Kajabi | Primary course delivery | $40-200/mo |
| Video Hosting | Vimeo Pro / Wistia | Video streaming | $20-100/mo |
| Course Player | Built-in (platform) | Lesson delivery | Included |
| Drip Schedule | Built-in (platform) | Content release scheduling | Included |
| Community | Circle / Discord | Student community | $30-100/mo |
| Certificate | Built-in (platform) / Designable | Completion certificates | Included |
| Mobile App | Teachable/Thinkific mobile | Student mobile access | Included |

### Video Production Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Screen Recording | OBS Studio / ScreenFlow | Lesson recording | Free-$30 |
| Video Editing | DaVinci Resolve / Camtasia | Lesson editing | Free-$200 |
| Captions | Rev / Descript | Auto-captioning | $20-50/mo |
| Slide Design | Canva Pro / PowerPoint | Visual aids | $15-30/mo |
| Teleprompter | PromptSmart / Teleprompter App | Script delivery | $10-20/mo |
| Audio | Blue Yeti / Rode mic | Voice recording | $100-300 one-time |

### Marketing & Sales Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Email Marketing | ConvertKit / ActiveCampaign | Email sequences | $50-200/mo |
| Sales Page | Kajabi / ClickFunnels / Builderall | Landing pages | $0-100/mo |
| Checkout | Stripe / PayPal / Lemon Squeezy | Payment processing | 2.9% + $0.30 |
| Affiliates | FirstPromoter / PartnerStack | Affiliate management | $50-100/mo |
| Webinar | Zoom Webinar / Demio | Live sessions | $50-100/mo |
| Analytics | GA4 + Hotjar | Website + behavior | Free-$40/mo |

### Student Management Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| CRM | HubSpot / ActiveCampaign | Student tracking | $0-100/mo |
| Support | Intercom / HelpScout | Student support | $20-60/mo |
| Survey | Typeform / SurveyMonkey | Feedback collection | $25-50/mo |
| Progress Tracking | Built-in (platform) | Student analytics | Included |
| Community | Circle / Discord | Student interaction | $30-100/mo |

## Infrastructure Architecture

```
┌────────────────────────────────────────────────────┐
│              Content Delivery Flow                  │
└────────────────────────────────────────────────────┘
                        │
            ┌───────────┴───────────┐
            │                       │
            ▼                       ▼
┌───────────────────┐   ┌──────────────────────┐
│  Course Platform  │   │  Video Hosting        │
│  (Teachable/      │   │  (Vimeo / Wistia)     │
│   Thinkific)      │   │                       │
│                   │   │  • Course videos      │
│  • Curriculum     │   │  • Streaming CDN      │
│  • Student mgmt   │   │  • Analytics          │
│  • Payment gate   │   │  • Password protect   │
│  • Certificates   │   └──────────────────────┘
└───────────────────┘
            │
            ▼
┌────────────────────────────────────────────────────┐
│              Integration Layer                      │
├────────────────────────────────────────────────────┤
│  Email (ConvertKit) → CRM → Community (Circle)     │
│  Payment (Stripe) → Course → Student Access        │
│  Webinar (Zoom) → Replay → Course Library          │
└────────────────────────────────────────────────────┘
```

## Security Infrastructure

| Measure | Implementation | Purpose |
|---------|---------------|---------|
| Video Security | Vimeo password + domain restriction | Content protection |
| Course Access | Student-only access (login required) | Unauthorized access prevention |
| Payment Security | Stripe/PayPal PCI compliance | Payment protection |
| Screen Recording | Watermark student info (optional) | Copyright protection |
| Data Privacy | GDPR compliance + privacy policy | Regulatory compliance |
| Account Security | 2FA on all admin accounts | Account protection |
| Content Backup | Course export + video backup | Disaster recovery |
| License Keys | Lifetime access tracking | Enrollment verification |

## DevOps & Automation

| Capability | Tool | Purpose |
|------------|------|---------|
| Enrollment | Built-in automation | Auto-grant access |
| Welcome Email | ConvertKit automation | Student onboarding |
| Drip Schedule | Platform built-in | Content release |
| Webinar Registration | Zoom + ConvertKit | Event management |
| Certificate issuing | Built-in platform | Completion automation |
| Email Sequences | ConvertKit / ActiveCampaign | Nurture + upsell |
| Launch Timelines | Custom + manual checklists | Product launch |
| Student Analytics | Platform + GA4 dashboards | Performance tracking |

## Cost Structure

| Category | Monthly Cost (Startup) | Monthly Cost (Scaling) |
|----------|----------------------|----------------------|
| Course Platform | $40-100 | $100-200 |
| Video Hosting | $20-50 | $50-100 |
| Email Marketing | $50-100 | $100-300 |
| Community | $30-100 | $100-200 |
| Video Production | $15-50 | $50-100 |
| Webinar Tool | $50-100 | $100-200 |
| Affiliates Platform | $0-100 | $100-300 |
| **Total Monthly** | **$205-500** | **$600-1,400** |

## Governance Rules

1. **Content Protection** — Course videos accessible only to enrolled students. No public streaming of course materials.
2. **Platform Independence** — Content created in portable formats. Videos, scripts, and slides exportable for platform migration.
3. **Student Data Privacy** — Student data never shared. Email addresses used only for course-related communication.
4. **Quality Standards** — All modules reviewed before release. Minimum production standards enforced for video/audio.
5. **Payment Integrity** — All transactions processed through PCI-compliant gateways. No manual payment collection.
6. **Backup Regimen** — Full course export after every module publish. Video files backed up in 2 locations.
7. **Access Management** — Student access verified on login. Lifetime access honored as promised.
8. **Cost Efficiency** — Platform costs scale with student count. Free/cheaper options preferred at early stages.
