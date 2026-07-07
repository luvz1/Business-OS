# Lead Nurture Email Sequence

> **Purpose:** 7-day email sequence for lead magnet subscribers — build trust → drive purchase.
> **Owner:** Sales Intelligence
> **Status:** 🔴 Not implemented — awaiting email delivery infrastructure

---

## Sequence Overview

| Day | Email | Goal |
|-----|-------|------|
| 1 | Welcome + Deliver Free Guide | Deliver lead magnet, set expectations |
| 2 | "The One Technique That Changed Everything" | Demonstrate value, build credibility |
| 3 | "Why Most Anxiety Advice Is Wrong" | Differentiate from competitors |
| 4 | "Your Brain On Anxiety: The Science" | Education, establish authority |
| 5 | "3 Quick Wins For Today" | Quick value, build habit |
| 6 | "Meet The Calm Mind Blueprint" | Soft product introduction |
| 7 | "Your 21-Day Transformation Starts Here" | Purchase CTA with offer |

## Email Templates

### Day 1: Welcome + Delivery

**Subject:** Your 7-Day Anxiety Relief Guide is inside
**Preheader:** Plus 3 bonus techniques to try today

```
Hi {name},

You just took the first step toward reclaiming your peace.

Your free guide is ready: [Download Link]

Here's what's inside:
→ Day 1: The 5-4-3-2-1 Grounding Technique (works in 2 minutes)
→ Day 2: The Physiological Sigh (resets your nervous system in 10 seconds)
→ All 7 days of proven, science-backed techniques

Over the next week, I'll send you one email per day with:
- A technique you can use immediately
- The science behind why it works
- A simple action step

No fluff. No spam. Just evidence-based tools that work.

Talk tomorrow,
Tyler

P.S. Save this email — the download link is good for 72 hours.
```

### Day 7: Purchase CTA

**Subject:** Your 21-Day Transformation Starts Here
**Preheader:** The full Calm Mind Blueprint — built on everything you've learned this week

```
Hi {name},

This week you've learned:
✓ The Physiological Sigh (nervous system reset in 10 seconds)
✓ 5-4-3-2-1 Grounding (interrupt panic in 2 minutes)
✓ Box Breathing (Navy SEAL protocol for calm under pressure)
✓ And several more evidence-based techniques

These are powerful tools. But they're just the beginning.

The Calm Mind Blueprint contains ALL 21 techniques — organized into a
structured, day-by-day system that builds on itself:

→ 329 pages of science-backed content
→ 21 structured steps from first technique to full recovery
→ 50+ printable worksheets and exercises
→ Sleep recovery protocol, crisis plan builder, 21-day action plan
→ Lifetime updates (you get every new technique we add)

"Nothing clicked until the Box Breathing + STOP combination.
My wife noticed the difference before I did."
— Marcus J., 6 weeks in

Get instant access for $25+ (pay-what-you-want):
[CTA: Buy The Calm Mind Blueprint →]

Thank you for trusting me with your journey,
Tyler

P.S. Your free guide will always be yours. These techniques work
on their own — the Blueprint just gives you the complete system.
```

## Implementation Requirements

- [ ] Email delivery service configured (e.g., ConvertKit, Mailchimp, SendGrid)
- [ ] Netlify function connects to email API
- [ ] Lead magnet download link auto-generated
- [ ] UTM tracking on all links
- [ ] Unsubscribe link included in every email
- [ ] Open tracking enabled
- [ ] Click tracking enabled
