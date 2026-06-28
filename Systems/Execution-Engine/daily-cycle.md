# Daily Execution Cycle

> **Run once per day** to execute the full 9-phase automation pipeline.
> **Trigger**: `python Systems/Execution-Engine/schedule.py` to check what's scheduled.
>
> **Last Updated:** 2026-06-18

---

## Phase 1 — Deep Research (Morning, 5-6 AM)

1. Run `Trend-Research-Agent`: WEBSEARCH trending anxiety/self-help topics
2. Run `Competitor-Intelligence-Agent`: Check top competitors' new content
3. Run `Social-Audit-Agent`: Check yesterday's post performance
4. Run `Internet-Prospecting-Agent`: Scan forums for questions we can answer

**Output:** `Queue/research-brief-YYYY-MM-DD.md` with:
- 3-5 trending topics
- Competitor moves
- Content gaps found

---

## Phase 2 — Strategy (Morning, 6-7 AM)

1. Run `Strategy-Agent`: Pick the winning angle from research
2. Align with `CEO-Agent`: Confirm daily OKRs

**Output:** `Queue/strategy-brief-YYYY-MM-DD.md` with:
- Content angle for today
- Platform priority order
- Offer/CTA for each post

---

## Phase 3 — Content Creation (Morning, 7-9 AM)

1. Run `Content-Agent`: Write 3-5 posts based on strategy brief
2. Run `Content-Writing-Agent`: Expand the top angle into a full blog/article
3. Run `Copywriting-Agent`: Write direct-response copy for sales posts
4. Run `Video-Agent`: Script 1-2 short-form video concepts

**Output:** `Queue/content-queue-YYYY-MM-DD.jsonl` with:
- Post body per platform
- Media requirements
- CTAs and links

---

## Phase 4 — Distribution (9 AM - 9 PM, per schedule)

1. Run `Social-Media-Agent` → Post via WooSocial to Instagram/TikTok/X/LinkedIn/Facebook/YouTube/Pinterest
2. Run `SEO-Agent` → Optimize blog post, submit to indexing
3. Run `Ads-Agent` → Review ad spend, check ROAS

**Schedule:** See `Queue/posting-times-every-platform-every-day.md`

After each post → `python Systems/Execution-Engine/tracker.py` to log.
At end of day → `python Systems/Execution-Engine/tracker.py` for summary.

---

## Phase 5 — Sales (Ongoing)

1. Run `Sales-Agent`: Check Gumroad sales, calculate affiliate commissions
2. Run `Funnel-Agent`: Review conversion pages
3. Run `Email-Agent`: Send nurture sequence if triggered

---

## Phase 6 — Customer Success (Evening, 5-6 PM)

1. Run `Support-Agent`: Check for open tickets/refunds
2. Run `Loyalty-Agent`: Send win-back to inactive buyers
3. Run `Onboarding-Agent`: Check new buyers got welcome sequence

---

## Phase 7 — Product Improvement (Weekly, Friday)

1. Run `Product-Agent`: Review feedback, prioritize features
2. Run `UX-Agent`: Audit ebook/landing page UX
3. Update product roadmap

---

## Phase 8 — Finance/Legal (Weekly, Monday)

1. Run `Finance-Agent`: Generate P&L snapshot
2. Review affiliate payables
3. Check contracts/compliance with `Security-Agent`

---

## Phase 9 — Reporting (End of Day)

1. Run `Daily-Report-Agent`: Summarize today's output
2. Run `COO-Agent`: Check SLAs, flag bottlenecks
3. Run `Analytics-Agent`: Update dashboards

**Output:** `Queue/daily-report-YYYY-MM-DD.md`

---

## Quick Start

```bash
# Check what's scheduled for today
python Systems/Execution-Engine/schedule.py

# Check tracking stats
python Systems/Execution-Engine/tracker.py

# Log a post after publishing
# → python Systems/Execution-Engine/tracker.py
# (or call log_post() from Python)
```
