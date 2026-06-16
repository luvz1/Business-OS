# 📤 Distribution-System — Integrations

---

## 1. Core Integration Inventory

| Platform | Purpose | Data Flow | Sync Type | Auth Method |
|---|---|---|---|---|
| **TikTok API** | Video posting, analytics, comment management | Bi-directional (post, read metrics) | Real-time + scheduled | OAuth 2.0 |
| **Instagram Graph API** | Feed/Reel posting, Stories, analytics | Bi-directional (post, read metrics) | Real-time + scheduled | OAuth 2.0 (Facebook Login) |
| **YouTube Data API** | Video upload, Shorts, Community posts | Bi-directional (upload, read metrics) | Real-time + scheduled | OAuth 2.0 |
| **X/Twitter API** | Tweet/thread posting, media upload | Bi-directional (post, read metrics) | Real-time | OAuth 1.0a / OAuth 2.0 |
| **LinkedIn API** | Post/carousel/article publishing | Bi-directional (post, read metrics) | Real-time | OAuth 2.0 |
| **Email Service (SendGrid/Mailgun/AWS SES)** | Newsletter, sequences, transactional | Push (send) + Pull (events) | Real-time | API key / SMTP |
| **Link Management (Bitly/UTM)** | Link shortening, UTM building | Push (create links) | Real-time | API key |
| **Canva/Design API** | Template-based visual adaptation | Pull (download formatted assets) | On-demand | OAuth 2.0 |
| **Buffer/Hootsuite** | Alternate scheduling queue | Bi-directional (schedule, post) | Real-time | OAuth 2.0 |
| **Analytics-System** | Performance data export | Push (metrics) | Scheduled | Internal API |
| **Monitoring (Datadog/Grafana)** | Distribution health metrics | Push (post success/fail rates) | Real-time | API key |

---

## 2. Integration Architecture

```
CONTENT SOURCE
    │
    ▼
DISTRIBUTION ENGINE
    │
    ├── Format Adapter Layer ──► TikTok API ──► TikTok
    │   ├── Video resizer           Instagram API ──► Instagram
    │   ├── Caption generator       YouTube API ──► YouTube
    │   ├── Hashtag optimizer       X/Twitter API ──► X/Twitter
    │   └── Thumbnail creator       LinkedIn API ──► LinkedIn
    │
    ├── Email Engine ──► SendGrid/Mailgun/AWS SES ──► Subscribers
    │
    ├── Link Builder ──► Bitly/UTM Builder ──► Trackable Links
    │
    └── Analytics Connector ──► Analytics-System
```

---

## 3. Rate Limit Architecture

| Platform | Rate Limit | Burst | Window | Backoff Strategy |
|---|---|---|---|---|
| TikTok | 100 posts/day | 10 posts/15 min | Daily rolling | Linear backoff, retry next window |
| Instagram | 200 posts/day | 25 posts/hour | Daily | Exponential backoff, max 4 retries |
| YouTube | 10,000 units/day | — | Daily | Queue for next day if exhausted |
| X/Twitter | 300 posts/3 hours | 50 posts/15 min | Rolling 3h | Backoff, split across multiple windows |
| LinkedIn | 100 posts/day | 25 posts/4 hours | Daily | Linear backoff, retry next window |
| Email (SendGrid) | 100K/day (default) | — | Daily | Queue, throttle to stay under limit |

---

## 4. Auth Management

| Service | Auth Type | Rotation | Refresh Strategy |
|---|---|---|---|
| TikTok | OAuth 2.0 | 1 year | Manual re-auth required (no refresh token) |
| Instagram | OAuth 2.0 (FB) | 60 days | Auto-refresh via Facebook Login |
| YouTube | OAuth 2.0 | 1 year | Auto-refresh token (7 day expiry without use) |
| X/Twitter | OAuth 1.0a | Indefinite | API key + secret rotation quarterly |
| LinkedIn | OAuth 2.0 | 1 year | Auto-refresh with saved refresh token |
| SendGrid | API Key | Quarterly | Manual rotation, dual-key overlap |

---

## 5. Health Checks

| Check | Frequency | Success Criteria | Failure Action |
|---|---|---|---|
| Platform API connectivity | Every 30 min | 200 response on status endpoint | Alert, attempt reconnect |
| Auth token validity | Hourly | Token not expired, not near expiry | Refresh or alert for manual re-auth |
| Post delivery verification | After each post | Post visible on platform, status 200 | Retry or log failure |
| Rate limit headroom | Before each post | Headroom > 10% of limit | Delay or throttle |
| Email delivery health | Every 15 min | Inbox rate > 95%, bounce rate < 2% | Investigate sender reputation |
| Link shortener availability | Every 5 min | API responsive | Fallback to full URL |
