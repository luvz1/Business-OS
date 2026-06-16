# 📝 Content-System — Integrations

---

## 1. Core Integration Inventory

| Platform | Purpose | Data Flow | Sync Type | Auth Method |
|---|---|---|---|---|
| **WordPress / Webflow / Ghost** | CMS publishing | Push (posts, pages, media) | Real-time | API key / OAuth |
| **ConvertKit / Klaviyo / Mailchimp** | Email content delivery | Push (emails, sequences) / Pull (performance) | Real-time + daily | API key |
| **Buffer / Hootsuite / Later** | Social scheduling | Push (posts, media, schedule) / Pull (analytics) | Real-time | OAuth 2.0 |
| **Ahrefs / SEMrush / Surfer** | SEO research, rank tracking | Pull (keywords, rankings, competitors) | On-demand + daily | API key |
| **Google Analytics 4** | Content performance | Pull (traffic, engagement, conversions) | Daily | OAuth 2.0 |
| **Canva / Figma** | Visual content design | Pull (templates, assets) / Webhook (completed) | On-demand | OAuth 2.0 |
| **Grammarly / Hemingway** | Quality and readability | Pull (text analysis) | Real-time | API key |
| **Descript / Riverside** | Audio/video transcription | Push (media) / Pull (transcripts) | On-demand | OAuth 2.0 |
| **Google Search Console** | SEO performance | Pull (impressions, clicks, positions) | Daily | OAuth 2.0 |
| **Notion / Airtable** | Editorial calendar | Bi-directional (calendar, status, assets) | Real-time | OAuth 2.0 |

---

## 2. Data Flow Architecture

```
Content Creation (Write / AI Tools)
        │
    Auto-QA (Grammarly, Hemingway, Brand Voice Scanner)
        │
    CMS Push (WordPress / Webflow / Ghost API)
        │
    ┌──────────┴──────────┐
    │                     │
Social (Buffer/Hootsuite)   Email (ConvertKit/Klaviyo)
    │                     │
    └──────────┬──────────┘
               │
        Analytics (GA4 / Ahrefs)
               │
        Performance Data → Strategy Adjustment
```

---

## 3. Rate Limit Management

| Integration | Limit | Strategy |
|---|---|---|
| WordPress API | 200 req/min | Batch publishes during off-peak |
| ConvertKit API | 10 req/s | Queue email sequences |
| Buffer API | 120 req/min | Schedule posts in batches |
| Ahrefs API | Varies by plan | Cache rank data, update daily |
| GA4 API | 200,000 req/day per project | Batch query, cache results |
| Canva API | 500 req/min | Cache completed design assets |

---

## 4. Auth & Security

| Integration | Auth Type | Credential Storage | Rotation |
|---|---|---|---|
| CMS (WordPress/Webflow) | API Key / OAuth | Encrypted vault | Quarterly |
| Email platforms | API Key | Encrypted vault | Quarterly |
| Social schedulers | OAuth 2.0 | Token store with auto-refresh | Auto-refresh |
| SEO tools | API Key | Encrypted vault | Quarterly |
| Analytics | OAuth 2.0 | Token store with auto-refresh | Auto-refresh |
| Design tools | OAuth 2.0 | Token store | Auto-refresh |
