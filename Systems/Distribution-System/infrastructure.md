# 📤 Distribution-System — Infrastructure

---

## 1. Tech Stack Architecture

```
CONTENT INGESTION
─────────────────────────────────────
Content-System API
Direct Upload Portal
Repurposing Pipeline
    │
DISTRIBUTION ENGINE (Node.js / Python)
─────────────────────────────────────
Content Queue (Redis / Bull)
Format Adapters (FFmpeg, ImageMagick, Sharp)
Template Engine (Handlebars / Nunjucks)
Link Builder (UTM Generator + Shortener)
    │
PLATFORM GATEWAY
─────────────────────────────────────
API Gateway (Auth, Rate Limit, Retry)
OAuth Token Manager (Auto-Refresh)
Webhook Receiver (Platform Callbacks)
    │
PLATFORM ADAPTERS
─────────────────────────────────────
TikTok SDK ──── Instagram API ──── YouTube API ──── X/Twitter API ──── LinkedIn API
    │
EMAIL INFRASTRUCTURE
─────────────────────────────────────
SendGrid / Mailgun / AWS SES
Email Template Store (PostgreSQL)
Subscriber Database (PostgreSQL)
Bounce / Complaint Handler
    │
STORAGE LAYER
─────────────────────────────────────
Media Assets (S3 / Cloud Storage)
Post Archives (S3)
Performance Data (PostgreSQL / Data Warehouse)
    │
OBSERVABILITY
─────────────────────────────────────
Metrics (Prometheus / Datadog)
Logging (Elasticsearch / Loki)
Alerting (PagerDuty / Slack)
Dashboard (Grafana)
```

---

## 2. Platform Adapter Specifications

| Platform | Supported Formats | Max Resolution | Max Duration | File Size Limit |
|---|---|---|---|---|
| TikTok | MP4, MOV | 1080×1920 (9:16) | 10 min | 500MB |
| Instagram Feed | JPG, PNG, MP4 | 1080×1080 (1:1) | — | 100MB (video) |
| Instagram Reels | MP4 | 1080×1920 (9:16) | 90s | 250MB |
| YouTube | MP4, MOV, AVI, MKV | 3840×2160 (16:9) | 12 hours | 256GB |
| X/Twitter | JPG, PNG, GIF, MP4 | 1920×1080 (16:9) | 2 min 20s | 512MB |
| LinkedIn | JPG, PNG, MP4, PDF | 1200×627 (link) | 10 min | 100MB |
| Email | HTML + Plain Text | 600px max width | — | 25MB |

---

## 3. Email Infrastructure

### Sending Architecture

```
Email Content Queue
    │
    ▼
ESP Router
    ├── Transactional → AWS SES
    ├── Marketing → SendGrid
    └── High-Volume → Mailgun
    │
    ▼
Delivery Monitor
    ├── Opens (tracking pixel)
    ├── Clicks (redirect tracking)
    ├── Bounces (hard/soft classification)
    └── Complaints (FBL processing)
    │
    ▼
Reputation Manager
    ├── Bounce rate < 3% → Normal
    ├── Bounce rate 3-5% → Throttle, investigate
    └── Bounce rate >5% → Pause, warm up new domain
```

### Email Infrastructure Requirements

| Component | Requirement |
|---|---|
| Dedicated IP | Required for high-volume sending (>10K/month) |
| Domain Authentication | SPF, DKIM, DMARC on all sending domains |
| Custom Tracking Domain | Separate from primary domain for reputation isolation |
| Feedback Loop | Configured with major ISPs (Gmail, Outlook, Yahoo) |
| List-Unsubscribe Header | RFC 2369 compliant header on all bulk mail |
| Suppression List | Real-time sync across all ESPs |

---

## 4. Distribution Queue Architecture

```
Content Queue (Redis)
    │
    ├── Priority Queue: Campaign launches, time-sensitive content
    ├── Standard Queue: Scheduled daily posts
    ├── Syndication Queue: Cross-platform repurposing
    └── Retry Queue: Failed posts awaiting retry
    │
    ▼
Worker Pool
    ├── Formatter Workers (media processing)
    ├── Publisher Workers (platform API calls)
    ├── Analytics Workers (metric collection)
    └── Email Workers (ESP dispatch)
    │
    ▼
Dead Letter Queue (after 3 retries → manual review)
```

---

## 5. Content Storage Structure

```
s3://distribution/
├── assets/
│   ├── videos/{content-id}/{platform}.mp4
│   ├── images/{content-id}/{platform}.jpg
│   └── thumbnails/{content-id}/{platform}.jpg
├── posts/
│   ├── scheduled/{timestamp}-{platform}-{content-id}.json
│   ├── published/{date}/{platform}/{content-id}.json
│   └── failed/{date}/{platform}/{content-id}.json
├── templates/
│   ├── captions/{platform}/base.txt
│   ├── email/{template-name}.html
│   └── thumbnails/{format}-overlay.png
└── analytics/
    ├── daily/{date}/{platform}.json
    └── aggregated/{week}/{platform}.json
```

---

## 6. Scaling Thresholds

| Resource | Current Limit | Scale Trigger | Scale Action |
|---|---|---|---|
| Posts per hour | — | Queue > 50 pending posts | +2 publisher workers |
| Media processing | — | Queue > 20 media items | +2 formatter workers |
| Email send rate | — | Queue > 5,000 pending | Throttle, add ESP capacity |
| API rate limit usage | — | > 80% of platform limit | Spread over longer window |
| Storage (media assets) | — | > 80% of allocated | Archive old assets to cold storage |
| Memory per worker | — | > 500MB | Increase worker memory limit |

---

## 7. Disaster Recovery

| Scenario | RTO | RPO | Recovery Plan |
|---|---|---|---|
| Platform API deactivated | 1 hour | 0 | Switch to backup platform account or alternate channel |
| Email reputation drop | 2 hours | — | Pause sending, warm secondary domain, investigate cause |
| Media storage failure | 15 min | <5 min | Failover to secondary storage region |
| Distribution engine down | 5 min | 0 (queue persisted) | Restart workers, replay unprocessed queue |
| OAuth token leak | Immediate | — | Rotate all tokens, audit recent API calls |
| Content accidentally re-published | 30 min | — | Run dedup check, schedule deletion from platforms |
| Platform algorithm change | 1 day | — | Update adapter specs, reformat content |
