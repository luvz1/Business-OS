# Publishing Log

> **Purpose:** Log of all publishing activity across all platforms.
> **Owner:** Automation Agent
> **Status:** 🟢 Active — 19 real posts published across 2 batch runs
> **Last post:** 2026-06-29
> **Days since last post:** 14 (as of 2026-07-13 — needs restart)

---

## ⚠️ Source of Truth

**The authoritative publishing logs are the JSONL files in `Analytics/posting-logs/`:**
- `publish-log.jsonl` — June 21 batch (Day 10)
- `publish-log-2026-06-29.jsonl` — June 29 batch (3 runs)
- `publish-log-2026-06-23.jsonl` — Mock run (all mock, WOOP_API_KEY not set)
- `publish-log-2026-06-28.jsonl` — Console-mode test

This markdown file is a human-readable summary only. For raw data with full media metadata, post IDs, and error details, read the JSONL files directly.

---

## Publishing History Summary

| Date | Platform | Posts | Result |
|------|----------|-------|--------|
| 2026-06-21 | TikTok | 6 | ✅ All 6 succeeded |
| 2026-06-21 | Pinterest | 6 | ✅ All 6 succeeded |
| 2026-06-21 | Instagram Stories | 6 | ❌ All 6 failed (wrong post type — Stories without proper media) |
| 2026-06-23 | All (10 platforms) | 30 | ⚠️ All mock — WOOP_API_KEY not configured |
| 2026-06-27/28 | All (10 platforms) | 30 | ⚠️ All mock — WOOP_API_KEY not configured |
| 2026-06-29 | TikTok | 5 | ✅ 1 success, ❌ 4 failed (WoopSocial API error) |
| 2026-06-29 | Instagram Carousel | 3 | ✅ 2 successes, ❌ 1 failed (missing media upload) |
| 2026-06-29 | Reddit | 3 | ✅ All 3 succeeded (manual via scheduled task) |
| 2026-06-29 | Bluesky | 2 | ✅ 1 success (Buffer), ❌ 1 duplicate error |
| 2026-06-29 | Quora | 2 | ❌ Both failed ("No answerable question found") |
| 2026-06-29 | Medium | 2 | ❌ Both mock (credentials never set) |
| 2026-06-29 | Facebook | 2 | ❌ Both failed (no WoopSocial account) |
| 2026-06-29 | YouTube | 4 | ⏳ All pending (no video-generation available) |
| 2026-06-29 | Pinterest | 2 | ❌ Both failed (WoopSocial API error) |

**Grand total real posts: 19** (12 on Jun 21 + 7 on Jun 29)

---

## Post IDs (Verified from WoopSocial)

| Date | Platform | Post ID |
|------|----------|---------|
| 2026-06-21 | TikTok | 6 posts — IDs available in `publish-log.jsonl` |
| 2026-06-21 | Pinterest | 6 posts — IDs available in `publish-log.jsonl` |
| 2026-06-29 | Reddit | `reddit-Anxiety-064543`, `reddit-Anxiety-073612`, `reddit-Anxiety-082348` |
| 2026-06-29 | Instagram | `ws-instagram-073600`, `ws-instagram-082335` |
| 2026-06-29 | TikTok | `ws-tiktok-081004` |
| 2026-06-29 | Bluesky | `6a42771573b7a4fb2d474b42` (via Buffer) |

---

## Notes

- The publishing pipeline has been silent since 2026-06-29 (14 days)
- 114 queued items exist across DAY-002, DAY-004, and DAY-005
- Instagram Stories are currently broken — carousel format works when media is properly uploaded to WoopSocial CDN
- Pinterest stopped working on June 29 — was fully functional on June 21
- TikTok needs diagnosis — succeeded on 5th attempt after 4 failures with CDN-uploaded media
- Feed this data into the continuous learning system when implemented
