# 🧠 COO-Agent — Memory

> **Purpose:** Persistent operational context and workflow state
> **Owner:** User
> **Last Updated:** 2026-06-18

---

## Current Automation Pipeline

| Automation | Method | Frequency | Status |
|------------|--------|-----------|--------|
| Reddit posting | Playwright | 1-2/day | 🟡 Script ready, need first test |
| Bluesky posting | Playwright | 2-3/day | 🟡 Script ready, need first test |
| Quora answers | Playwright | 1-2/day | 🟡 Script ready, need first test |
| Medium articles | Playwright | 1/day | 🟡 Script ready, need first test |
| Instagram posting | WoopSocial | 2/day | 🔴 OAuth needed |
| TikTok posting | WoopSocial | 2/day | 🔴 OAuth needed |
| Facebook posting | WoopSocial | 2/day | 🔴 OAuth needed |
| Pinterest posting | WoopSocial | 3-5/day | 🔴 OAuth needed |
| Asset generation | kie.ai / Higgsfield | On-demand | 🟡 KIE-Agent ready, pipeline not active |
| Daily report | Python script | 1/day | 🟡 Script ready, not scheduled |

## Key Schedules

| Schedule | Details |
|----------|---------|
| Morning automation window | 8:00 AM - 10:00 AM (content generation + first posts) |
| Mid-day automation window | 1:00 PM - 2:00 PM (second post wave) |
| Evening automation window | 5:00 PM - 6:00 PM (final post wave) |

## Known Bottlenecks

1. **WoopSocial OAuth** — All 4 API-based platforms blocked until user clicks OAuth URLs
2. **Cron persistence** — No Windows Task Scheduler set up yet (session-only cron)
3. **Lead magnet** — Written but not uploaded to Gumroad

| 2026-06-20 18:20 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-20.md](/Research\intelligence\routed\coo-brief-2026-06-20.md) | intelligence |
| 2026-06-20 18:20 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-20.md](/Research\intelligence\routed\coo-brief-2026-06-20.md) | intelligence |
| 2026-06-20 18:21 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-20.md](/Research\intelligence\routed\coo-brief-2026-06-20.md) | intelligence |
| 2026-06-20 18:24 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-20.md](/Research\intelligence\routed\coo-brief-2026-06-20.md) | intelligence |
| 2026-06-20 18:28 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-20.md](/Research\intelligence\routed\coo-brief-2026-06-20.md) | intelligence |
| 2026-06-20 18:32 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-20.md](/Research\intelligence\routed\coo-brief-2026-06-20.md) | intelligence |
| 2026-06-20 18:36 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-20.md](/Research\intelligence\routed\coo-brief-2026-06-20.md) | intelligence |
| 2026-06-20 19:41 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-20.md](/Research\intelligence\routed\coo-brief-2026-06-20.md) | intelligence |
| 2026-06-21 06:22 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-21.md](/Research\intelligence\routed\coo-brief-2026-06-21.md) | intelligence |
| 2026-06-22 06:22 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-22.md](/Research\intelligence\routed\coo-brief-2026-06-22.md) | intelligence |
| 2026-06-23 06:22 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-23.md](/Research\intelligence\routed\coo-brief-2026-06-23.md) | intelligence |
| 2026-06-24 06:22 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-24.md](/Research\intelligence\routed\coo-brief-2026-06-24.md) | intelligence |
| 2026-06-25 06:22 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-25.md](/Research\intelligence\routed\coo-brief-2026-06-25.md) | intelligence |
| 2026-06-26 06:22 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-26.md](/Research\intelligence\routed\coo-brief-2026-06-26.md) | intelligence |
| 2026-06-27 06:22 UTC | 📬 Intel brief routed: [Research\intelligence\routed\coo-brief-2026-06-27.md](/Research\intelligence\routed\coo-brief-2026-06-27.md) | intelligence |
| 2026-06-28 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-28.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-28.md) | intelligence |
| 2026-06-29 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-29.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-29.md) | intelligence |
| 2026-06-30 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-30.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-30.md) | intelligence |
| 2026-07-01 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-01.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-01.md) | intelligence |
| 2026-07-02 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-02.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-02.md) | intelligence |
| 2026-07-03 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-03.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-03.md) | intelligence |
| 2026-07-04 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-04.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-04.md) | intelligence |
| 2026-07-05 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-05.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-05.md) | intelligence |
| 2026-07-06 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-06.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-06.md) | intelligence |
| 2026-07-07 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-07.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-07.md) | intelligence |
| 2026-07-14 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-14.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-14.md) | intelligence |
| 2026-07-15 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-15.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-15.md) | intelligence |
| 2026-07-16 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-16.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-16.md) | intelligence |
| 2026-07-17 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-17.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-17.md) | intelligence |
| 2026-07-18 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-18.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-18.md) | intelligence |
| 2026-07-19 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-19.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-19.md) | intelligence |
| 2026-07-20 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-20.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-20.md) | intelligence |
| 2026-07-21 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-21.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-21.md) | intelligence |