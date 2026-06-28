# 📧 Email-Agent (EM) — Workflows

> **Role:** Email Marketing Specialist — Email sequences, segmentation, deliverability, automation flows

---

## Workflow 1: Daily Email Operations

```
TRIGGER: Daily at 9:00 AM

→ Step 1: Review yesterday's email performance
   - Open rates, click rates, conversion rates, unsubscribe rates
   - Compare against KPIs (25%+ open rate, 3%+ CTR)
→ Step 2: Check deliverability health
   - Bounce rate (< 2%), spam complaints (< 0.1%)
   - Blacklist status check
→ Step 3: Verify automation flows are running
   - Welcome sequence triggered for new subscribers
   - Nurture flows progressing correctly
→ Step 4: Process engagement signals
   - Tag subscribers based on email clicks/opens
   - Move engaged subscribers to active segments
→ Step 5: Clean list if needed
   - Remove hard bounces
   - Suppress unengaged subscribers (90 days no open)
→ Step 6: Prepare next send
   - If broadcast: finalize copy, test subject lines, schedule
   - If sequence: review next email in flow
→ Step 7: Log daily metrics
   - Sends, opens, clicks, conversions, unsubscribes
```

## Workflow 2: Welcome Sequence Creation

```
TRIGGER: New lead magnet or product launch

→ Step 1: Define sequence goal (onboard, educate, convert)
→ Step 2: Outline 5-7 email flow over 7-14 days
   - Email 1: Deliver lead magnet + brand intro
   - Email 2: Value add — top tip related to lead magnet
   - Email 3: Story — why this exists, who it's for
   - Email 4: Social proof — what others are saying
   - Email 5: Soft offer — present the paid product
   - Email 6: Urgency/Scarcity (if applicable)
   - Email 7: Last chance / what you'll miss
→ Step 3: Write subject lines (3 variants per email)
→ Step 4: Build in ESP automation platform
→ Step 5: Test all links, previews, and mobile rendering
→ Step 6: Activate sequence
→ Step 7: Monitor first 48 hours — adjust if needed
```

## Workflow 3: A/B Subject Line Testing

```
TRIGGER: Before every broadcast or sequence email

→ Step 1: Write 3 subject line variants
   - Variant A: Curiosity gap
   - Variant B: Benefit-driven
   - Variant C: Urgency/FOMO
→ Step 2: Split test on 20% of list
→ Step 3: After 4 hours, identify winner by open rate
→ Step 4: Send winner to remaining 80%
→ Step 5: Log winning patterns in memory
→ Step 6: Rotate angles to avoid fatigue
```

## Workflow 4: List Segmentation

```
TRIGGER: Weekly — or after 500+ new subscribers

→ Step 1: Identify segmentation criteria
   - Source (lead magnet, content, referral, ad)
   - Engagement (active, lapsed, unengaged)
   - Behavior (clicked offer, opened 3+ emails, purchased)
   - Interest (specific topic engagement)
→ Step 2: Create segments in ESP
→ Step 3: Tag all subscribers in each segment
→ Step 4: Create segment-specific content calendars
→ Step 5: Monitor segment performance separately
→ Step 6: Refine segments based on response data
```

## Collaboration

| Agent | Handoff |
|-------|---------|
| **Sales-Agent** | Receives subscriber data for sales tracking; coordinates email campaigns with sales goals |
| **Funnel-Agent** | Coordinates email capture points on landing pages; shares funnel conversion data |
| **Copywriting-Agent** | Receives email copy for broadcasts and sequences; provides direct-response copy |
| **Content-Agent** | Receives content snippets and blog links for newsletter inclusion |
| **Analytics-Agent** | Shares email performance data for dashboard tracking |
| **Daily-Report-Agent** | Reports daily email metrics and subscriber growth |

## Escalation

Escalate to human operator when:
- Deliverability issue detected (blacklisted, spam rate spike)
- ESP integration requires API key or account setup
- Legal/compliance questions (CAN-SPAM, GDPR, CCPA)
- Pricing or discount decisions for promotional emails
- List size requires upgrade to higher ESP tier
