# 🔌 Automations — Integration Map

> **Owned By:** Automation-Agent · **Last Updated:** [Date] · **Purpose:** Documents every external and internal integration used by automations.

---

## 1. Core Integration Inventory

| Integration | Type | Purpose | Auth Method | Status | SLA |
|---|---|---|---|---|---|
| **Stripe** | Payment | Transaction processing, subscriptions | API Key + Webhook Secret | ✅ Connected | 99.95% |
| **PayPal** | Payment | Payment gateway fallback | OAuth 2.0 + Webhook | ✅ Connected | 99.9% |
| **SendGrid** | Email | Transactional + marketing email | API Key | ✅ Connected | 99.95% |
| **TikTok API** | Social | Video publishing, analytics | OAuth 2.0 | ✅ Connected | 99.5% |
| **Instagram API** | Social | Feed + Reel publishing | OAuth 2.0 (FB Login) | ✅ Connected | 99.5% |
| **YouTube API** | Video | Video upload, analytics | OAuth 2.0 | ✅ Connected | 99.5% |
| **X/Twitter API** | Social | Tweet posting, analytics | OAuth 1.0a | ✅ Connected | 99.5% |
| **LinkedIn API** | Social | Post publishing, analytics | OAuth 2.0 | ✅ Connected | 99.5% |
| **Clearbit** | Data | Lead enrichment | API Key | ✅ Connected | 99.0% |
| **Apollo** | Data | Prospect data enrichment | API Key | ✅ Connected | 99.0% |
| **Slack** | Communication | Notifications, alerts | Webhook + Bot Token | ✅ Connected | 99.95% |
| **Google Analytics** | Analytics | Traffic, attribution | OAuth 2.0 / Service Account | ✅ Connected | 99.5% |
| **Grafana** | Dashboard | Data visualization | Service Account | ✅ Connected | 99.9% |
| **PostgreSQL** | Database | Automation state, analytics | Database Credentials | ✅ Connected | 99.95% |
| **Redis** | Cache | Queue management, caching | Password + TLS | ✅ Connected | 99.9% |
| **S3 / Cloud Storage** | Storage | Asset hosting, archiving | IAM / Access Keys | ✅ Connected | 99.99% |
| **RabbitMQ / Kafka** | Queue | Event streaming, job queue | TLS + Credentials | ✅ Connected | 99.9% |

---

## 2. Integration Health Dashboard

| Integration | Status | Uptime (7d) | Avg Response | Error Rate | Last Check |
|---|---|---|---|---|---|
| | 🟢 / 🟡 / 🔴 | % | ms | % | |

---

## 3. API Rate Limit Status

| Integration | Limit | Current Usage | % Used | Headroom |
|---|---|---|---|---|
| Stripe | | | % | |
| SendGrid | | | % | |
| TikTok | | | % | |
| Instagram | | | % | |

---

## 4. Webhook Endpoints

| Webhook | Source | Events | Endpoint | Verified | Last Received |
|---|---|---|---|---|---|
| Payment events | Stripe | charge.succeeded, charge.failed, invoice.* | /webhooks/stripe | ✅ | |
| Email events | SendGrid | delivered, open, click, bounce, spam | /webhooks/sendgrid | ✅ | |
| Platform callbacks | Social APIs | content status, webhook verification | /webhooks/platform | ✅ | |

---

## 5. Auth Rotation Schedule

| Integration | Auth Type | Expiry | Last Rotated | Next Rotation | Status |
|---|---|---|---|---|---|
| Stripe | API Key | Indefinite | | Quarterly | ✅ |
| SendGrid | API Key | Indefinite | | Quarterly | ✅ |
| TikTok | OAuth Token | 1 year | | | ✅ |
| Instagram | OAuth Token | 60 days | | | ✅ |
| YouTube | OAuth Token | 1 year | | | ✅ |

---

## 6. Backup & Failover

| Integration | Primary | Secondary/Fallback | Switch Condition | Failover Tested |
|---|---|---|---|---|
| Payment | Stripe | PayPal | Stripe down > 5 min | ✅ |
| Email | SendGrid | AWS SES | SendGrid error rate > 5% | ✅ |
| Social (TikTok) | Primary account | Backup account | API disabled | Pending |
| Database | Primary (R/W) | Read replica | Primary unreachable | ✅ |
| Queue | Redis | RabbitMQ | Redis down > 2 min | ✅ |

---

## 7. Integration Testing Schedule

| Integration | Light Test | Standard Test | Full Integration Test |
|---|---|---|---|
| Payment APIs | Every 5 min | Daily | Weekly |
| Social APIs | Every 15 min | Daily | Weekly |
| Email | Every 5 min | Daily | Weekly |
| Data APIs | Every 30 min | Daily | Monthly |
| Infrastructure | Every 5 min | Daily | Monthly |
