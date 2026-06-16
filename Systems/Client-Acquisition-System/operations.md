# 🎯 Client-Acquisition-System — Operations & Protocols

> **System ID:** ACS-01 · **Business-OS Layer:** Client Acquisition  
> **Derived From:** `Systems/acquisition-system.md` (merged into subdirectory)

---

## 1. Inbound Lead Capture & Routing

```
1. TRIGGER: Prospect completes form / downloads lead magnet / chats with bot
2. VALIDATE: Email format, spam score, existing record check
3. ENRICH: Append firmographic + technographic data (Clearbit / Apollo)
4. SCORE: Apply lead scoring model (behavioral + demographic)
5. ROUTE:
   ├── Hot (score > 80) → Immediate sales notification + warm transfer
   ├── Warm (score 50-80) → Add to nurture sequence (24h cadence)
   └── Cold (score < 50) → Add to long-term nurture (weekly cadence)
6. LOG: Source, timestamp, score, route decision to CRM
```

## 2. Outbound Prospecting Sequence

```
1. TRIGGER: Target list uploaded or segment refreshed
2. RESEARCH: Enrich each prospect with intent data and personalization signals
3. CRAFT:
   ├── Cold Email: Personalized subject line, value prop, social proof, CTA
   ├── LinkedIn DM: Connection request + note, then follow-up message
   └── Phone: Script with discovery questions (if high-value)
4. SEND SEQUENCE (Automation):
   ├── Day 1: Initial outreach (email + LinkedIn)
   ├── Day 3: Follow-up (new angle or social proof)
   ├── Day 7: Breakup (final CTA or "should I close this?")
   └── Day 14: Re-engage (new trigger event or content share)
5. RESPOND: Route reply to human if interested, auto-categorize if not
6. ANALYZE: Track sequence performance, refine messaging per segment
```

## 3. Lead Nurture & Re-Engagement

```
1. TRIGGER: Lead enters nurture pipeline (cold or not-yet-ready)
2. SEGMENT: By lead source, industry, behavior, engagement score
3. NURTURE CADENCE:
   ├── Week 1-2: Educational content (blog, case study, whitepaper)
   ├── Week 3-4: Social proof (testimonials, reviews, success stories)
   ├── Week 5-6: Offer (consultation, demo, trial, discount)
   └── Week 7+: Re-engagement (new content, trigger events, break-up)
4. MONITOR: Open rates, click-through, content consumption, site visits
5. ESCALATE: Re-engage → score increase → hot lead → sales notification
6. ARCHIVE: No engagement after 90 days → suppress, review quarterly
```

## 4. Data Schema

```json
{
  "lead": {
    "id": "uuid",
    "email": "string",
    "firstName": "string",
    "lastName": "string",
    "company": "string",
    "title": "string",
    "source": "inbound | outbound | referral | partner",
    "score": "integer (0-100)",
    "status": "new | contacted | qualified | nurtured | converted | archived",
    "segments": ["industry", "company_size", "interest"],
    "firstTouch": "timestamp",
    "lastTouch": "timestamp",
    "conversionDate": "timestamp",
    "attribution": { "channel": "string", "campaign": "string", "content": "string" }
  }
}
```

## 5. Automation Integration

| Automation | Trigger | Schedule | Status |
|------------|---------|----------|--------|
| Inbound lead enrichment & routing | Form submission | Real-time | ✅ Active |
| Outbound email sequence execution | Segment push | Daily batch | ✅ Active |
| Lead scoring recalculation | Behavior event | Real-time | ✅ Active |
| Nurture drip campaign dispatch | Lead enters pipeline | Daily | ✅ Active |
| Appointment reminder & follow-up | Booking confirmed | Real-time | ✅ Active |
| CRM deduplication & cleanup | Weekly schedule | Weekly | ✅ Active |
| Re-engagement campaign trigger | 60 days inactive | Daily | ✅ Active |

## 6. Escalation Paths

| Scenario | Detection | Auto-Response | Escalate To |
|----------|-----------|---------------|-------------|
| Lead score spikes >20 points | Real-time scoring | Immediate sales notification | Sales System |
| Outbound reply received | Email parsing | Categorize intent | Operator if high-intent |
| CRM sync failure | Health check | Reconnect, queue pending | Automation System |
| Inbound form spam >10% | Rate detection | Enable CAPTCHA, filter IPs | Operations |
| Appointment no-show | Calendar check | Auto-resend booking link | Sales System |
| Bounce rate >5% on sequence | Delivery monitor | Pause sequence, clean list | Operations |

## 7. Quality Gates

| Gate | Check | Action on Failure |
|------|-------|-------------------|
| Email validation | MX record + SMTP check | Flag invalid, do not route |
| Spam score | < 3 on outreach copy | Edit subject/body to reduce score |
| Lead enrichment | ≥3 data fields appended | Flag for manual enrichment |
| Sequence compliance | CAN-SPAM, GDPR checklist | Block send until compliant |
| Scoring model drift | Predicted vs actual conversion | Retrain model |
