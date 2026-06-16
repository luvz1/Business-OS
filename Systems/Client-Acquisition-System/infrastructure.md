# 🤝 Client-Acquisition-System — Infrastructure

---

## 1. Tech Stack Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     ACQUISITION TECH STACK                       │
├───────────────────┬───────────────────┬─────────────────────────┤
│  SENDING LAYER    │  CRM & DATA LAYER │ OUTREACH & AUTOMATION   │
├───────────────────┼───────────────────┼─────────────────────────┤
│ SendGrid          │ HubSpot           │ Outreach.io             │
│ Amazon SES        │ Salesforce        │ Lemlist                 │
│ Resend            │ Pipedrive         │ SalesLoft               │
│ Mailgun           │                   │                         │
├───────────────────┼───────────────────┼─────────────────────────┤
│  ENRICHMENT       │  CAPTURE          │  MONITORING             │
├───────────────────┼───────────────────┼─────────────────────────┤
│ Clearbit          │ Calendly          │ Google Postmaster       │
│ ZoomInfo          │ Typeform          │ Microsoft SNDS          │
│ Apollo            │ Tally             │ Blacklist Monitor       │
│ Lusha             │ Jotform           │ MXToolbox               │
└───────────────────┴───────────────────┴─────────────────────────┘
```

---

## 2. Email Sending Infrastructure

### Domain Configuration

| Requirement | Setup | Verification |
|---|---|---|
| **SPF Record** | v=spf1 include:sendgrid.net include:amazonses.com ~all | Pass |
| **DKIM** | Sign all outbound email with domain key | 2048-bit key |
| **DMARC** | p=quarantine; rua=dmarc@domain.com | Reporting active |
| **Custom Tracking Domain** | track.domain.com for click tracking | Separate from primary domain |
| **rDNS (PTR)** | Match sending IP to sending domain | Required for SES |
| **MX Record** | Handle inbound replies to email@domain.com | Catch-all or specific |

### Domain Scaling

| Phase | Domains | Daily Volume | Send Rate | Duration |
|---|---|---|---|---|
| Warm-Up | 1 primary | 0 → 50/day | Gradual ramp | 4 weeks |
| Standard | 1 primary + 2 secondary | 200/day per domain | Spread across day | Ongoing |
| Scale | 1 primary + 5 secondary | 500/day per domain | Hourly batches | After 8+ weeks reputation |
| Max | 2 primary + 10 secondary | 1,000/day per domain | Continuous with throttling | Established reputation |

### Sending Volume Architecture

```
Daily Sending Limit = Σ(Domain Capacity × Reputation Factor)
Domain Capacity = Min(Warm-up Stage Limit, Platform Limit)
Reputation Factor = 1.0 (healthy) → 0.5 (warning) → 0 (quarantine)
```

### Platform Failover Architecture

```
Primary: SendGrid
    │
    ├── Health Check (every 5 min): API status + delivery rate
    │
    ├── Healthy → Continue normal sending
    │
    └── Unhealthy (3 consecutive failures)
         │
         ├── Route 50% traffic to SES
         ├── Route 50% traffic to Resend
         └── Alert operator with failover summary
```

---

## 3. Prospect Data Architecture

### Data Model

```json
{
  "prospect": {
    "id": "string (UUID)",
    "email": "string (unique, verified)",
    "company": {
      "name": "string",
      "domain": "string",
      "size": "int (employees)",
      "industry": "string",
      "revenue": "string (range)",
      "funding": "string",
      "tech_stack": ["string"]
    },
    "contact": {
      "first_name": "string",
      "last_name": "string",
      "role": "string",
      "seniority": "string (IC, Manager, Director, VP, C-Suite)",
      "linkedin_url": "string",
      "phone": "string (optional)",
      "location": "string"
    },
    "enrichment": {
      "source": "string (Clearbit, ZoomInfo, Manual)",
      "score": "int (fit score 0-100)",
      "last_enriched": "datetime",
      "data_points": ["string"]
    },
    "sequence": {
      "id": "string",
      "status": "string (active, completed, paused, archived)",
      "current_step": "int",
      "total_steps": "int",
      "channels": ["email", "linkedin", "phone"],
      "started_at": "datetime",
      "completed_at": "datetime"
    },
    "engagement": {
      "emails_opened": "int",
      "emails_clicked": "int",
      "replied": "boolean",
      "meeting_booked": "boolean",
      "last_engagement": "datetime",
      "engagement_score": "int"
    },
    "appointment": {
      "booked": "boolean",
      "time": "datetime",
      "source": "string",
      "status": "string (scheduled, confirmed, completed, no-show, cancelled, rescheduled)",
      "meeting_link": "string",
      "reminder_count": "int"
    },
    "compliance": {
      "gdpr_consent": "boolean",
      "consent_date": "datetime",
      "unsubscribed": "boolean",
      "unsubscribe_date": "datetime",
      "suppression_reason": "string",
      "data_retention_date": "datetime"
    },
    "pipeline": {
      "opportunity_id": "string",
      "deal_stage": "string",
      "deal_value": "float",
      "close_date": "datetime",
      "loss_reason": "string"
    },
    "metadata": {
      "source": "string (outbound, inbound, partner, referral)",
      "created_at": "datetime",
      "updated_at": "datetime",
      "tags": ["string"]
    }
  }
}
```

### Data Storage Requirements

| Data Type | Storage | Retention | Backup Cadence |
|---|---|---|---|
| Prospect profiles | CRM + Data warehouse | 7 years (GDPR) + 90 day grace | Daily |
| Email engagement | Sending platform + Analytics | 2 years | Daily |
| Sequence history | Sales engagement platform | Life of account | Weekly |
| Appointment data | Calendar + CRM | 3 years | Daily |
| Compliance records | CRM + Audit log | 7 years (legal requirement) | Real-time |
| Enrichment cache | Cache layer (Redis) | 90 days | Weekly refresh |
| Suppression list | CRM + All sending platforms | Permanent | Real-time sync |

---

## 4. API Rate Limit Architecture

### Tiered Sending Architecture

```
Send Request → Queue Manager → Throttle Evaluator
                                    │
                    ┌───────────────┴───────────────┐
                    │                                │
            Under Limit?                        Over Limit?
                    │                                │
              Send Now                     Queue (retry in 5 min)
                    │                                │
           Track: sent              Track: queued, attempted resend
```

### Rate Limit Capacity Planning

| Infrastructure | Soft Limit | Hard Limit | Scaling Strategy |
|---|---|---|---|
| Primary sending domain | 200/day | 500/day | Add secondary domains |
| Secondary domains | 100/day | 300/day | Warm additional domains |
| API calls (enrichment) | 200/month (free tier) | — | Upgrade plan or batch |
| CRM API calls | 250/s (HubSpot) | — | Batch operations |
| Calendar API calls | 20/s (Calendly) | — | Cache availability data |
| LinkedIn outreach | 50/day per account | 100/day | Rotate accounts |

---

## 5. Compliance Infrastructure

### GDPR Compliance

| Requirement | Implementation |
|---|---|
| Lawful basis for processing | Explicit consent (checkbox) + legitimate interest (outbound) |
| Consent recording | Timestamp + source + consent text stored per prospect |
| Right to access | Automated data export endpoint |
| Right to erasure | Automated suppression + deletion workflow |
| Data minimization | Only collect data needed for acquisition purpose |
| Retention limitation | 7-year retention with automated archival |
| Breach notification | Automated alerting within 24 hours |

### CAN-SPAM Compliance

| Requirement | Implementation |
|---|---|
| Accurate from/from-address | Sender name + email in every message |
| Clear subject line | Not deceptive; reflects message content |
| Identify as advertisement | Only if solicited; not applicable for transactional |
| Physical address | Company address in every email footer |
| Unsubscribe mechanism | One-click unsubscribe in every email, processed within 24 hours |
| Honor opt-out | Immediate suppression, propagated across all platforms within 24 hours |

### Suppression List Management

```
Unsubscribe / Complaint → CRM Suppression Record
                                │
                      ┌─────────┴──────────┐
                      │                     │
                  Mark Suppressed    Propagate via API
                  in CRM             to all platforms
                      │                     │
                  Trigger:           SendGrid: add to
                  Compliance Log     suppression group
                      │                     │
                  Flag for            SES: add to
                  Audit Trail         suppression list
                      │                     │
                  Data Retention      LinkedIn: block
                  Timer Start         connection/message
```

---

## 6. Monitoring & Alerting

| Component | Monitor | Threshold | Alert |
|---|---|---|---|
| Domain reputation | Postmaster Tools | Placement ≥90% | Warning at <95%, Critical at <90% |
| Blacklist status | Multi-provider check | Not blacklisted | Immediate alert on detection |
| Bounce rate | Sending platform | <3% daily | Warning at 3%, pause at 5% |
| Spam rate | Complaint feedback loop | <0.1% | Alert at 0.1%, pause at 0.3% |
| Inbox placement | Seed testing | ≥95% | Warning at 95%, investigate at 90% |
| Sending volume | Daily volume count | +20% day-over-day | Alert on sudden increase |
| API error rate | Per integration | <1% | Warning at 1%, critical at 5% |
| Queue depth | Sending queue | >1,000 pending | Alert and review platform health |
| CRM sync lag | Last sync timestamp | <5 min | Warning at 5 min, critical at 30 min |
| Calendar connectivity | Health check | Available | Alert on API failure |

---

## 7. Scaling Infrastructure

### Scaling Thresholds

| Metric | Current | Warning | Critical | Action |
|---|---|---|---|---|
| Emails sent/day | — | 80% of domain cap | 95% of domain cap | Add domains, expand infrastructure |
| Active sequences | — | 15+ concurrent | 25+ concurrent | Prioritize, add system capacity |
| Active prospects in sequence | — | 500+ | 1,000+ | Segment, add processing capacity |
| API calls/month | — | 80% of plan limit | 95% of plan limit | Upgrade plan, optimize calls |
| CRM records | — | 80% of tier limit | 95% of tier limit | Archive, upgrade tier |
| Appointment bookings/day | — | 20+ | 50+ | Add calendar capacity, automate more |

### Capacity Planning Formula

```
Required Domain Capacity = (Target Daily Sends) / (Min(Inbox Rate, 0.95))
Required Accounts = (Target LinkedIn Actions) / (Daily Limit per Account)
Required Sequence Slots = (Total Active Prospects) / (Avg Sequence Completion Rate)
Required Enrichment API Calls = (New Prospects/Day) × (Enrichments per Prospect) × 1.1 (buffer)
```

---

## 8. Disaster Recovery

| Scenario | Impact | RTO | Recovery Plan |
|---|---|---|---|
| Primary email domain blacklisted | All sending stopped | 4 hours | Route to backup domain, begin delisting |
| SendGrid outage | Send platform unavailable | 5 min | Failover to SES |
| CRM outage | Prospect management unavailable | 30 min | Queue leads locally, sync on restore |
| Calendly outage | Booking unavailable | 5 min | Redirect to Cal.com, manual booking form |
| Enrichment API down | New prospects unenriched | 1 hour | Queue enrichment, use available cache data |
| LinkedIn API changes | LinkedIn outreach broken | 48 hours | Shift to email-only sequences, adapt script |
| Data leak / breach | Compliance breach | Immediate | Takedown, notification per regulatory requirements |
| Reputation collapse | All domains poor reputation | 2–4 weeks | Stop cold sending, warm fresh domains, rebuild |


## 9. System Requirements

| Resource | Recommended | Notes |
|---|---|---|
| Sending domains | 3+ | 1 primary + 2 backup for warm rotation |
| Email sending platforms | 2+ | Primary + failover (SendGrid + SES) |
| CRM seats | 1–3 | Admin + SDR/BDR |
| Calendar connection | 1–3 | Per team member handling meetings |
| Enrichment credits | 500–2,000/mo per active sequence | Scale with prospect volume |
| IP addresses | 2–5 | Dedicated sending IPs per domain |
| LinkedIn accounts | 1–5 | Per team member; rotate for volume |
