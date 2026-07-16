# Marketing Department — Audit #6: Broken Systems Report

> **Purpose:** Catalog of every system, component, or process that exists but is broken, failing, or non-functional.
> **Owner:** Operations-Agent
> **Date:** 2026-07-13

---

## 1. 🔴 Critical: Publishing Pipeline Stopped (14 Days Silent)

**Evidence:**
- `cycles.jsonl`: Last cycle entry Day 10, 2026-06-21
- `publish-log-2026-06-29.jsonl`: Last manual publishing attempt June 29
- No logs for July 1-6 or July 8-13 in any format
- No DAY-003+ queue directories exist
- Windows Scheduled Tasks all stopped after June 21

**Root Cause:** Unknown — could be credentials expired, Python env changed, script path modified, or Task Scheduler service stopped. Combined with zero monitoring, the stoppage went undetected for 14 days.

**Symptoms:**
- No content posted to any platform since June 29
- Marketing intelligence briefs still claim "Publishing ✅ Running" but this is false
- The 4-cycle orchestration hasn't run even once since the single test run

---

## 2. 🔴 Critical: Content Pipeline Broken (engine.py Disabled)

**Evidence:**
- `Content/overview.md` explicitly states: "Content pipeline is broken — engine.py (primary content generator) is disabled. No automated content generation pipeline operational."
- Only 1 day queue exists (DAY-002-2026-07-06)
- This queue was never posted

**Root Cause:** Not diagnosed — engine.py disabled without documented reason. Could be API key issues, code bugs, or intentional pause.

**Impact:** Without content generation, there's nothing to publish. All downstream systems (publishing, campaigns, analytics) are starved of input.

---

## 3. 🔴 High: Instagram Stories 100% Failure Rate

**Evidence:**
- Jun 21: 6/6 Instagram Story failures in `publish-log.jsonl`
- Jun 27: Instagram Story failure in `post-log-2026-06-27.jsonl`
- Code analysis: `woopsocial_post.py` requires `media_id` array with ≥1 items for ALL Instagram post types including Stories

**Root Cause:** The `post_to_instagram()` function always attaches `postType: "STORY"` for story posts, but Stories still require at least one media item. The script generates text-only payloads which WoopSocial immediately rejects.

**Fix Options:**
- 🟢 **Easiest:** Disable Stories posting (8 out of 8 failures, never worked)
- 🟡 **Medium:** Generate or recycle a simple branded graphic for story media
- 🔴 **Hardest:** Build proper story media generation pipeline

---

## 4. 🔴 High: Pinterest Batch Posting Failure

**Evidence:**
- Jun 29: All Pinterest posts failed with "WoopSocial API returned error for pinterest"
- Individual pins worked Jun 21 (6/6) and Jun 27 (1/1)

**Root Cause:** Not determined — could be batch rate limiting, token expiry, or corrupt media reference. The 1×1 pixel corrupt PNG (media ID 141547422265376768) was removed June 23 and may still be referenced in fallback lists.

---

## 5. 🔴 High: Playwright Browser Sessions Not Saved

**Evidence:**
- Playwright MCP configured in `.mcp.json`
- No session/profile files found in any expected location
- `daily_poster.py` generates temp Python scripts using Playwright for Reddit, Bluesky, Quora, Medium
- These scripts will fail at login because no authenticated session exists

**Root Cause:** The session setup/authentication workflow was never executed for any of these platforms. The publishing code assumes sessions exist but nobody ever logged in through Playwright and saved the state.

**Impact:** 4 of 8 defined channels are effectively broken for automated operation. Reddit and Bluesky can work manually (proven June 29), but automation is impossible without saved sessions.

---

## 6. 🟡 Medium: Platform Decision Engine in Test Mode Only

**Evidence:**
- All 5 PDE output files have `"_source": "manual-test"`
- PDE has never made a production decision
- No PDE integration exists in the publishing pipeline

**Root Cause:** PDE was built and tested but never integrated into the live pipeline. The publishing scripts bypass PDE and post based on hardcoded platform assignments in the orchestrator.

---

## 7. 🟡 Medium: Medium Channel Never Functional

**Evidence:**
- `publish-log-2026-06-29.jsonl`: "Mock posting to Medium — MEDIUM_EMAIL/MEDIUM_PASSWORD not set"
- No evidence of `MEDIUM_EMAIL` or `MEDIUM_PASSWORD` in `.env.example`
- Every Medium attempt recorded as "mock" — zero real posts

**Root Cause:** Required credentials were never configured. These env vars don't exist in `.env.example` either.

---

## 8. 🟡 Medium: Quora Question-Finding Logic Broken

**Evidence:**
- `publish-log-2026-06-29.jsonl`: "No answerable question found"
- All Quora attempts throughout history have failed with this error

**Root Cause:** The question-matching logic doesn't find relevant questions for the anxiety niche on Quora. Either the search queries are wrong, or Quora's content doesn't match the topic targeting.

---

## 9. 🟡 Medium: YouTube Channel Never Functional

**Evidence:**
- `publish-log-2026-06-29.jsonl`: "YouTube requires a generated video. No video asset URL available"
- YouTube requires 7-15 minute long-form videos
- Only short-form MP4s exist in `Marketing/Production/output/`
- Buffer requires public URL for video upload — no hosting solution exists

**Root Cause:** Multiple blockers: (1) no long-form video content, (2) no public video hosting, (3) YouTube not connected to WoopSocial or Buffer.

---

## 10. 🟡 Medium: Windows Scheduled Tasks Not Firing

**Evidence:**
- 11 tasks registered (June 20 setup)
- `cycles.jsonl`: Last fired Day 10 (June 21)
- No automated activity since June 21 (22 days)

**Root Cause:** Not diagnosed — likely one of:
1. Windows user credentials expired or changed
2. Python path/environment changed
3. Script files moved from their registered location
4. Task Scheduler disabled or service stopped
5. Windows update disrupted schedule

---

## 11. 🟡 Medium: Analytics GSC Integration Removed

**Evidence:**
- `Analytics/overview.md`: "GSC: ❌ Removed — MCP runtime env conflict on Windows"
- Google Search Console MCP was decommissioned

**Root Cause:** Environment compatibility issue specific to Windows — the MCP server couldn't run correctly in this environment.

---

## 12. 🟡 Medium: Social Analytics API Keys Not Set

**Evidence:**
- `Analytics/overview.md`: "Social Analytics: 🔴 Blocked — API key not set"
- Required API credentials for platform-specific analytics are missing

---

## 13. 🟢 Low: Brand Name Mismatch in Documentation

**Evidence:**
- `Marketing/overview.md` lists @blueprintstudios across all channels
- Actual accounts: @thecalmmindz (TikTok), @dcalmmind (Instagram), thecalmmindz (Pinterest)
- Platform configs reference Blueprint Studios brand voice

**Impact:** Low for current operations (no one is seeing the content), but would become problematic if publishing resumes under wrong brand identity.

---

## 14. 🟢 Low: Missing Platform Subdirectories

**Evidence:**
- X/Twitter directory doesn't exist (no platform folder)
- YouTube directory doesn't exist (no platform folder)
- Content-queue/, published/, analytics/ missing under all 7 platform directories

**Impact:** Low — directories are organizational. No operational impact until content volume increases.

---

## 15. Broken Systems Summary

| # | System | Breakage | Days Broken | Fix Complexity |
|---|--------|----------|-------------|----------------|
| 1 | Publishing Pipeline | Complete stop | 14+ | 🟡 Medium |
| 2 | Content Pipeline | engine.py disabled | Unknown | 🔴 High |
| 3 | Instagram Stories | 100% failure rate | 22+ | 🟢 Trivial |
| 4 | Pinterest Batch | Intermittent failure | 14+ | 🟡 Medium |
| 5 | Playwright Sessions | Never created | Always | 🟢 Low |
| 6 | Platform Decision Engine | Test-only mode | Always | 🟡 Medium |
| 7 | Medium Channel | No credentials | Always | 🟢 Low |
| 8 | Quora Channel | No questions found | Always | 🟡 Medium |
| 9 | YouTube Channel | No content/connection | Always | 🔴 High |
| 10 | Windows Scheduled Tasks | Stopped firing | 22+ | 🟡 Medium |
| 11 | GSC Analytics | Removed (env conflict) | Always | 🟡 Medium |
| 12 | Social Analytics | API keys not set | Always | 🟢 Low |
| 13 | Brand Name Mismatch | Documentation vs reality | Always | 🟢 Low |

---

## Time Since Last Working State

```
Jun 21 │ Orchestrated publishing run (4 cycles)         ← 22 days ago
Jun 27 │ Last WoopSocial Pinterest success              ← 16 days ago
Jun 29 │ Last manual publishing of any kind             ← 14 days ago
       │
Jul 06 │ Last queue generated (DAY-002, never posted)   ← 7 days ago
Jul 07 │ PEM certification (systems already stopped)    ← 6 days ago
Jul 13 │ TODAY — still stopped
```

**The Marketing Department's automation has been partially or fully broken for 22 days, and completely silent for 14 days.**
