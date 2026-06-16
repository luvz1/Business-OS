# 🎯 Lead-Gen-System — Workflows

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|---|---|---|
| **Lead Intake & Processing** | Real-time | Process incoming leads from all sources |
| **Lead Magnet Delivery** | Per download | Deliver magnet, capture email, trigger nurture |
| **Scraping Pipeline** | Weekly | Discover and extract prospects from target sources |
| **Outbound Sequencing** | Daily | Execute personalized outreach sequences |
| **Lead Qualification** | Per lead | Score and route leads based on fit + intent |
| **Appointment Setting** | Per request | Book, confirm, remind, follow up on meetings |
| **CRM Hygiene** | Weekly | Deduplicate, merge, update stale records |
| **List Cleaning** | Monthly | Verify email validity, remove bad addresses |
| **Lead Source Analysis** | Weekly | Review source performance, rebalance investment |
| **Compliance Check** | Monthly | Audit capture processes for regulatory compliance |

---

## 2. Trigger Conditions

| Trigger | Action |
|---|---|
| New lead captured from any source | Initiate intake, enrichment, qualification pipeline |
| Lead magnet downloaded | Trigger delivery email + nurture sequence entry |
| Lead score crosses MQL threshold | Route to Sales-System or Client-Acquisition sequence |
| Lead score crosses SQL threshold | Route to Sales-System for immediate contact |
| Scraping schedule fires | Execute scraping pipeline |
| Bounce detected on outbound | Remove from list, verify email |
| Reply detected on outbound | Route for response handling |
| Appointment booked | Trigger confirmation + reminder sequence |
| Lead inactive for 30+ days | Move to nurture pool, pause outreach |
| Unsubscribe or complaint received | Immediate suppression, compliance log |

---

## 3. Step-by-Step Execution Processes

### Lead Magnet Delivery

```
1. OPT-IN
   - User submits form on landing page
   - Capture: name, email (required), company, role (optional)
   - Record: UTM source, campaign, landing page, timestamp
   - Log consent: GDPR opt-in checkbox, timestamp

2. VERIFICATION
   - Validate email format
   - Check suppression list (not unsubscribed, not existing client)
   - Check for duplicate (merge if exists)

3. DELIVERY
   - Send welcome email with magnet link/attachment
   - Deliver thank-you page with CTA to next step
   - Set expectation: what happens next, what to expect

4. TRACKING
   - Tag source for attribution
   - Add to lead database with score
   - Initiate qualification: BANT/GPCT based on form data

5. NURTURE ENTRY
   - Enter appropriate nurture sequence
   - First email: deliver magnet + next best action
   - Sequence: value → education → case study → offer
```

### Scraping Pipeline

```
1. TARGET IDENTIFICATION
   - Define sources: LinkedIn, industry directories, review sites, job boards
   - Define criteria: industry, company size, role, location, revenue
   - Validate: source terms of service, robots.txt, rate limits

2. EXTRACTION
   - Execute scrape with: proxy rotation, rate limiting, user-agent rotation
   - Extract: name, email (if available), company, role, LinkedIn URL
   - Capture: source URL, scrape date, data confidence score

3. CLEANING
   - Remove: duplicates, invalid emails, role-based addresses (info@, sales@)
   - Standardize: company name, role title, location data
   - Enrich missing fields: use Clearbit/ZoomInfo for gaps

4. VERIFICATION
   - Email verification (ZeroBounce or similar)
   - Remove: invalid, risky (catch-all), disposable emails
   - Score: confidence level based on data completeness

5. CRM ENTRY
   - Create lead record in CRM
   - Add enrichment data (company size, industry, tech stack)
   - Tag with: source, scrape date, confidence score, segment

6. SUPPRESSION CHECK
   - Cross-reference with existing leads, clients, competitors
   - Check do-not-contact, suppressed, and already-contacted lists
```

### Lead Qualification & Scoring

```
1. DATA COLLECTION
   - Demographic: company size, industry, role, seniority, location
   - Firmographic: revenue, funding, growth stage, tech stack
   - Behavioral: pages visited, content downloaded, email engagement
   - Intent: keyword searches, competitor visits, job postings

2. FIT SCORING (0-100)
   - ICP match: does prospect fit ideal client profile?
   - Category weights:
     - Industry match: 25 points
     - Company size: 20 points
     - Role/seniority: 25 points
     - Tech stack compatibility: 15 points
     - Geographic fit: 15 points

3. INTENT SCORING (0-100)
   - Engagement: email opens, clicks, page visits, content downloads
   - Recency: how recent was engagement?
   - Frequency: how many interactions?
   - Intensity: high-value actions (demo request, pricing page, case study)

4. COMPOSITE SCORE
   - Combined = (Fit × 0.6) + (Intent × 0.4)
   - Thresholds:
     - Hot (80+): Route to Sales for immediate contact
     - Warm (60-79): Enter accelerated nurture sequence
     - Cold (40-59): Enter standard nurture
     - Low (<40): Long-term nurture or archive

5. ROUTING
   - By territory: geo-based assignment
   - By segment: industry or company size specialization
   - By urgency: high-intent → immediate contact
   - By round-robin: evenly distribute among team
```

### Appointment Setting

```
1. BOOKING
   - Present available time slots (from calendar integration)
   - Capture: time, timezone, meeting type (phone/video/in-person)
   - Confirm: details, agenda, attendee info
   - Create calendar event with meeting link

2. CONFIRMATION
   - Send confirmation email with:
     - Date, time, timezone
     - Meeting link and dial-in
     - Agenda and prep materials
     - Reschedule/cancel link

3. REMINDERS
   - T-24 hours: email reminder
   - T-2 hours: SMS or email reminder
   - T-15 min: text notification (if applicable)

4. POST-MEETING
   - Follow-up email within 2 hours
   - Include: recap, next steps, resources discussed
   - Capture: outcome, next action, follow-up date

5. NO-SHOW HANDLING
   - T+15 min: check-in message
   - T+1 hour: reschedule offer
   - T+24 hours: re-engagement email
   - Mark: no-show in CRM, reduce priority score
```
