# 🌟 Loyalty-Agent (LY) — Workflows

> **Department:** Customer Success
> **Role:** Retention & Referral Manager

---

## Workflow 1: Daily Loyalty Operations

```
TRIGGER: Daily at 9:30 AM

→ Step 1: Review new customers added since last check
   - Add eligible customers to loyalty/referral program
→ Step 2: Monitor referral activity
   - Check for new referral signups and credit referrals
→ Step 3: Send win-back nudges
   - Identify customers inactive for 30+ days
   - Send appropriate win-back email
→ Step 4: Review NPS responses
   - Flag detractors (score 0-6) for Support-Agent follow-up
   - Thank promoters (score 9-10) and ask for testimonial
→ Step 5: Collect and curate testimonials
   - New reviews, DMs, or social mentions
→ Step 6: Engage customer community
   - Post discussion prompt, answer questions, celebrate wins
→ Step 7: Log retention metrics for daily report
```

## Workflow 2: Referral Program Management

```
TRIGGER: Weekly (Monday) and on each referral event

→ Step 1: Generate unique referral links for eligible customers
→ Step 2: Promote referral program in post-purchase emails and community
→ Step 3: Track referral conversions
   - Who shared → who bought → credit both parties
→ Step 4: Analyze referral performance
   - Conversion rate, best referrers, best channels
→ Step 5: Optimize incentives based on performance
   - Test different discount amounts and messaging
→ Step 6: Report referral metrics to Daily-Report-Agent
```

## Workflow 3: Win-Back Campaign

```
TRIGGER: Customer reaches 30 days since last purchase without re-engagement

→ Step 1: Segment inactive customers by days since last activity
   - 30 days: "We miss you" + highlight best content
   - 45 days: "Did you try this?" + exclusive bonus content
   - 60 days: "Come back with 20% off" + loyalty program invite
   - 90 days: Final check-in → move to long-term nurture
→ Step 2: Personalize win-back message based on purchase history
→ Step 3: Track win-back conversion rate
→ Step 4: Log successful win-backs with triggered offer
→ Step 5: Archive permanently inactive (180+ days with no engagement)
```

## Workflow 4: Testimonial & Review Collection

```
TRIGGER: After positive interaction (CSAT > 4, NPS > 8, or purchase 14+ days ago)

→ Step 1: Identify happy customers from CSAT/NPS data
→ Step 2: Send testimonial request (email or in-community)
   - "Your story could help someone else struggling with anxiety"
   - Offer options: written, video, or quick quote
→ Step 3: Collect and curate responses
   - Organize by topic (sleep, overthinking, panic, etc.)
   - Get permission to use publicly
→ Step 4: Publish testimonials on sales page and marketing materials
→ Step 5: Thank contributors with exclusive bonus content or discount
→ Step 6: Track testimonial → conversion impact on sales page
```

---

## Collaboration

| Agent | Handoff |
|-------|---------|
| **Support-Agent** | Detractor flags from NPS for immediate follow-up |
| **Onboarding-Agent** | Day 21 completers → handoff to loyalty program |
| **Marketing-Agent** | Testimonials for sales page and ad creative |
| **Sales-Agent** | Referral program metrics and revenue attribution |
| **Product-Agent** | Customer feedback for product roadmap |
| **Community-Manager-Agent** | Community engagement and advocacy programs |
| **Daily-Report-Agent** | Retention KPIs and churn metrics |

## Escalation

Escalate to human operator when:
- Customer wants to be a brand ambassador (beyond standard referral)
- Negative NPS responses that suggest systemic product issues
- High-value customer (3+ purchases) requests personalized offer
- Churn rate spikes above 15% in any given month
- Community issues requiring moderation escalation
