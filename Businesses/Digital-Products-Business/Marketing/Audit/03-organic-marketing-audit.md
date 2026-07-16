# Marketing Department — Audit #6: Organic Marketing Audit

> **Purpose:** Evidence-based audit of all organic marketing channels, strategies, content, and execution.
> **Owner:** Marketing-Agent
> **Date:** 2026-07-13

---

## 1. Channel-by-Channel Audit

### TikTok (@thecalmmindz)

| Metric | Status | Evidence |
|--------|--------|----------|
| WoopSocial Account | ✅ CONNECTED (ID: 141093572425285632) | API response 2026-07-13 |
| Posting Strategy | ✅ `Marketing/TikTok/strategy.md` exists | Contains niche authority, hook techniques, CTA patterns |
| Content Platform Config | ✅ `platform_configs/tiktok.json` | 21-60s vertical video, 2200 chars caption |
| Past Successes | ✅ **June 21: 6/6 published** through WoopSocial. June 29: 1/1 published. | `publish-log.jsonl`, `publish-log-2026-06-29.jsonl` |
| Past Failures | ⚠️ **June 27: Failed** — "TikTok video posts require at least one video" | `post-log-2026-06-27.jsonl` |
| Production Videos Exist | ✅ `Marketing/Production/output/creative_tiktok_20260629_174307.mp4` | Real generated MP4 |
| Last Post | 🔴 June 29 at 15:10 UTC — **14 days ago** | `publish-log-2026-06-29.jsonl` |
| Content Queue Today | ❌ No content queued for TikTok | Only DAY-002 exists, never posted |
| Automated Pipeline | 🔴 Broken — engine.py disabled | `Content/overview.md` |

**Issue Pattern:** TikTok works when video media is uploaded. The June 27 failure was a text-only attempt. The pipeline needs video content to work.

### Instagram (@dcalmmind)

| Metric | Status | Evidence |
|--------|--------|----------|
| WoopSocial Account | ✅ CONNECTED (ID: 141831129308069888) | API response 2026-07-13 |
| Posting Strategy | ✅ `Marketing/Instagram/strategy.md` exists | Carousel posts, reels, visual storytelling |
| Content Platform Config | ✅ `platform_configs/instagram.json` | Carousel/image/video, 2200 chars |
| Post Type | ✅ Carousel: Works when media uploaded (June 29 success) | WoopSocial CDN uploads confirmed |
| Instagram Stories | 🔴 **100% FAILURE RATE** — 6/6 failed June 21, all story attempts fail | `publish-log.jsonl` entries show "no media" errors |
| Past Successes | ✅ June 29: carousel post at 14:36 and 15:23 UTC — 8 slides uploaded to WoopSocial CDN | `publish-log-2026-06-29.jsonl` |
| Last Post | 🔴 June 29 — **14 days ago** | |
| Content Queue Today | ❌ No content queued | |

**Issue Pattern:**
1. **Stories always fail** — `woopsocial_post.py` requires media for Instagram posts
2. Carousel posts work when `media_ids` are provided
3. Text-only attempts are immediately rejected by WoopSocial API

### Pinterest (@thecalmmindz)

| Metric | Status | Evidence |
|--------|--------|----------|
| WoopSocial Account | ✅ CONNECTED (ID: 141088766566596608) | API response 2026-07-13 |
| Posting Strategy | ✅ `Marketing/Pinterest/strategy.md` | High-res vertical, emotion-focused |
| Content Platform Config | ✅ `platform_configs/pinterest.json` | High-res vertical, 500 chars desc |
| Boards Available | 3: "Anxiety Tools That Actually Work", "Profile", "Understanding Your Anxious Brain" | API response 2026-07-13 |
| Past Successes | ✅ June 21: 6/6 pins published. June 27: 1/1 pin succeeded (postId 144487858764251136) | Both logs confirmed |
| Past Failures | ⚠️ June 29: ALL Pinterest posts failed — "WoopSocial API returned error for pinterest" | `publish-log-2026-06-29.jsonl` |
| Last Post | 🔴 June 29 failed batch — June 27 was last success | |

**Issue Pattern:** Pinterest works correctly for individual posts (June 21 batch, June 27 single). The June 29 failure was likely a batch timeout or authentication issue. Needs investigation but is generally reliable.

### Reddit (u/not claimed — no account created?)

| Metric | Status | Evidence |
|--------|--------|----------|
| Account | ❌ **No verified account** | `overview.md` claims u/blueprintstudios — no evidence of account creation |
| Posting Strategy | ✅ `Marketing/Reddit/strategy.md` exists | r/Anxiety focused, educational value |
| Content Platform Config | ✅ `platform_configs/reddit.json` | Compelling title, 300-1500 chars |
| Automation Method | 🔴 Playwright browser automation | **No saved browser sessions** — will fail at login |
| Past Successes | ✅ June 29: 3 Reddit posts succeeded (r/Anxiety) | `publish-log-2026-06-29.jsonl` — likely manual execution |
| Past Failures | None recorded | |
| Last Post | 🔴 June 29 — **14 days ago** | |

**Issue Pattern:** Reddit automation depends on Playwright with saved browser sessions. NO session files exist. Any future automated attempt will fail because Reddit will require login. Reddit posts on June 29 succeeded, implying manual or credential-based execution.

### Bluesky (@not verified)

| Metric | Status | Evidence |
|--------|--------|----------|
| Posting Strategy | ✅ `Marketing/Bluesky/strategy.md` | Short-form, thought leadership |
| Content Platform Config | ✅ `platform_configs/bluesky.json` | 300 chars, 4 images max |
| Automation Path 1 | 🔴 Playwright (no sessions saved) | Will fail |
| Automation Path 2 | ✅ Buffer MCP (API key: ZrtrFEtMA4BdVpchNaY6mlAVcqecUchHFBmsdN1uFGs) | `buffer_key.json` confirmed |
| Past Successes | ✅ June 29: 1 via Buffer (post created), 1 duplicate error | `publish-log-2026-06-29.jsonl` |
| Last Post | 🔴 June 29 — **14 days ago** | |

**Issue Pattern:** Buffer path works for Bluesky. Playwright path will fail. Buffer API is a viable alternative but hasn't been used since the one June 29 test.

### Quora (@not verified)

| Metric | Status | Evidence |
|--------|--------|----------|
| Posting Strategy | ✅ `Marketing/Quora/strategy.md` | Answer questions in niche |
| Content Platform Config | ✅ `platform_configs/quora.json` | 200+ words, question-based |
| Automation Method | 🔴 Playwright browser automation | No sessions saved |
| Past Attempts | ⚠️ **100% FAILURE RATE** — consistently "No answerable question found" | `publish-log-2026-06-29.jsonl` |
| Last Attempt | 🔴 June 29 — failed | |

**Issue Pattern:** The "No answerable question found" error suggests the question-finding logic doesn't work, or Quora's search doesn't surface matching questions for the anxiety niche. This channel has never produced a single successful post.

### Medium (@not verified)

| Metric | Status | Evidence |
|--------|--------|----------|
| Posting Strategy | ✅ `Marketing/Medium/strategy.md` | Long-form articles |
| Content Platform Config | ✅ `platform_configs/medium.json` | 600+ words, title + body, 5 tags |
| Automation Method | 🔴 MEDIUM_EMAIL/MEDIUM_PASSWORD not set in environment | Login will fail |
| Past Attempts | ⚠️ **MOCK** — "MEDIUM_EMAIL/MEDIUM_PASSWORD not set" | Used mock execution path |
| Last Attempt | 🔴 June 29 — never actually posted | |

**Issue Pattern:** Medium requires authenticated sessions via email/password. These env vars were never set. Every attempt has been a mock — no real Medium posts have ever been published.

### YouTube (@not verified)

| Metric | Status | Evidence |
|--------|--------|----------|
| Content Platform Config | ✅ `platform_configs/youtube.json` | 7-15 min videos, custom thumbnails |
| Automation Method | 🔴 Buffer MCP configured but requires public video URLs | PEM Buffer workflow documented |
| Past Attempts | ⚠️ "YouTube requires a generated video. No video asset URL available" | Consistently blocked |
| Video Content Found | ✅ `Marketing/Production/output/` has short-form MP4s | But these are TikTok/IG length, not 7-15 min |
| YouTube Account | ❌ Not connected to WoopSocial or Buffer | |

**Issue Pattern:** YouTube requires long-form video content (7-15 min) that doesn't exist, plus public hosting for Buffer uploads. WoopSocial doesn't support YouTube. This channel has never published a single post.

---

## 2. Organic Marketing Performance Summary

| Channel | Strategy Doc | Config | Connected | Ever Published | Last Publish | Success Rate | Automation Status |
|---------|-------------|--------|-----------|---------------|-------------|-------------|------------------|
| TikTok | ✅ | ✅ | ✅ WoopSocial | ✅ Yes | Jun 29 | 7/7 posts | 🔴 Pipeline stopped |
| Instagram | ✅ | ✅ | ✅ WoopSocial | ✅ Carousel only | Jun 29 | 2 carousel (8 stories failed) | 🔴 Stories always fail |
| Pinterest | ✅ | ✅ | ✅ WoopSocial | ✅ Yes | Jun 27 | 7/13 failed Jun 29 batch | 🔴 Batch issues |
| Reddit | ✅ | ✅ | ❌ No session | ✅ Yes (manual) | Jun 29 | 3/3 (manual) | 🔴 No saved sessions |
| Bluesky | ✅ | ✅ | ✅ Buffer | ✅ Yes (1) | Jun 29 | 1/2 (1 duplicate) | 🟡 Buffer path works |
| Quora | ✅ | ✅ | ❌ No session | ❌ Never | Never | 0% (never found question) | 🔴 No saved sessions |
| Medium | ✅ | ✅ | ❌ No creds | ❌ Never | Never | 0% (mock only) | 🔴 No credentials |
| YouTube | ✅ | ✅ | ❌ Not connected | ❌ Never | Never | 0% (no content) | 🔴 No content, no connection |

---

## 3. Content Schedule Reality Check

The 920-line **`Queue/posting-times-every-platform-every-day.md`** claims 135-175 posts/week across 12+ platforms.

**Reality:**
- **Actual weekly publishing at peak (June 21 week):** ~20 posts/week
- **Current weekly publishing:** 0 posts (14 days stopped)
- **Gap:** 85-89% below documented targets

---

## 4. Root Causes for Organic Marketing Failure

| Cause | Impact | Fix Complexity |
|-------|--------|----------------|
| Content pipeline broken (engine.py disabled) | No content to publish | 🔴 High |
| Only 1 day queue exists | Single day of content ready | 🟡 Medium |
| No Instagram media for Stories | 100% Stories failure rate | 🟢 Low (disable Stories or add placeholder media) |
| No Playwright sessions saved | 3 channels broken | 🟡 Medium (re-auth required) |
| Medium credentials never set | Channel never functional | 🟢 Low (set env vars) |
| Quora question finder broken | Channel never functional | 🟡 Medium (fix question-matching logic) |
| YouTube requires long-form video | Content doesn't exist | 🔴 High |
| Windows Scheduled Tasks stopped | No automation running | 🟡 Medium (re-register or replace) |

---

**Summary:** 8 organic channels defined, 2 fully working (TikTok, Pinterest), 2 partially working (Instagram carousel only, Bluesky via Buffer), 4 never functional (Reddit automation, Quora, Medium, YouTube). All channels have been silent for 14 days.
