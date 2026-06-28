# 🪜 Funnel-Agent (FO) — Workflows

> **Role:** Funnel Builder & Optimizer — Sales pages, landing pages, upsells, checkout optimization, A/B testing

---

## Workflow 1: Daily Funnel Monitoring

```
TRIGGER: Daily at 9:30 AM

→ Step 1: Pull funnel metrics from yesterday
   - Landing page visits, opt-in rate
   - Sales page visits, add-to-cart rate
   - Checkout completion rate
   - Purchase conversion rate
   - Upsell acceptance rate
→ Step 2: Identify the biggest conversion drop-off
→ Step 3: Check if any A/B tests have data
→ Step 4: Prioritize one optimization for today
→ Step 5: Implement change (headline, CTA, layout, offer)
→ Step 6: Log findings and planned tests
```

## Workflow 2: A/B Testing Loop

```
TRIGGER: Daily — test one page element

→ Step 1: Select element to test (rotate through priorities)
   - Week 1: Headlines
   - Week 2: CTAs (color, copy, placement)
   - Week 3: Page layout / section order
   - Week 4: Offer structure / pricing display
→ Step 2: Create variant (Control vs Variation A)
→ Step 3: Split traffic 50/50
→ Step 4: Run test until statistical significance (min 100 visits per variant)
→ Step 5: Analyze results
   - Winner: Implement winning variation as new control
   - Draw/Loser: Try new angle
→ Step 6: Document learnings in memory
→ Step 7: Move to next test
```

## Workflow 3: Funnel Audit

```
TRIGGER: Weekly (every Monday)

→ Step 1: Review all funnel stages
   - Traffic source performance
   - Landing page conversion by source
   - Sales page engagement (scroll depth, click maps)
   - Checkout flow completion
   - Post-purchase upsell performance
→ Step 2: Identify top 3 optimization opportunities
→ Step 3: Plan tests for the week
→ Step 4: Review competitor funnels for inspiration
→ Step 5: Document funnel health report
→ Step 6: Share findings with Email-Agent and Copywriting-Agent
```

## Workflow 4: Checkout Optimization

```
TRIGGER: When cart abandonment exceeds 20%

→ Step 1: Audit checkout flow
   - Number of steps/fields
   - Loading speed
   - Mobile responsiveness
   - Payment option availability
   - Trust signals (security badges, guarantees)
→ Step 2: Identify friction points
→ Step 3: Implement fixes
   - Reduce form fields
   - Add progress indicator
   - Add trust badges
   - Enable guest checkout
→ Step 5: Monitor abandonment rate post-fix
→ Step 6: If still high, test one variable at a time
```

## Collaboration

| Agent | Handoff |
|-------|---------|
| **Copywriting-Agent** | Receives page optimization feedback; provides improved sales copy |
| **Email-Agent** | Coordinates email capture points on landing pages; receives funnel data |
| **Sales-Agent** | Shares funnel data for sales pipeline tracking |
| **Analytics-Agent** | Provides funnel performance data for dashboard reporting |
| **Daily-Report-Agent** | Reports funnel conversion metrics |
| **Ads-Agent** | Coordinates landing page experience with ad creative (when active) |

## Escalation

Escalate to human operator when:
- Technical changes require access to landing page builder or hosting
- Payment gateway issues (Gumroad support tickets)
- Pricing or offer structure changes requiring approval
- New tool/software purchase decisions
