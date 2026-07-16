# Marketing Department — Audit #6: Social Marketing Channel Audit

> **Purpose:** Per-platform deep audit of all social marketing channels, including account status, API connectivity, publishing history, and automation readiness.
> **Owner:** Marketing-Agent
> **Date:** 2026-07-13

---

## 1. Infrastructure Map

```
Social Publishing Stack
├── WoopSocial MCP (API wrapper)
│   ├── TikTok      → @thecalmmindz     ✅ Connected
│   ├── Instagram   → @dcalmmind        ✅ Connected
│   └── Pinterest   → @thecalmmindz     ✅ Connected
│
├── Buffer MCP (API wrapper)
│   ├── Bluesky     → @not verified     🟡 Key exists, 1 post proven
│   └── YouTube     → @not connected    ❌ Never used
│
├── Playwright (browser automation)
│   ├── Reddit      → u/blueprintstudios?  ❌ No saved sessions
│   ├── Quora       → @not verified        ❌ No saved sessions
│   ├── Bluesky     → @not verified        ❌ No saved sessions
│   └── Medium      → @not verified        ❌ No saved sessions
│
└── Manual / Ad-hoc
    └── All channels → Human-operated fallback
```

---

## 2. WoopSocial Platform Audit

### TikTok

| Detail | Value |
|--------|-------|
| Account ID | `141093572425285632` |
| Username | `thecalmmindz` |
| External ID | `-000NFoDdJvZe0M9AUYLEfW105kw1fuq0rnw` |
| Post Type | VIDEO |
| Post Mode | DIRECT_POST |
| Privacy | PUBLIC_TO_EVERYONE |
| Status | ✅ CONNECTED (verified 2026-07-13) |

**Publishing History:**
| Date | Result | Details |
|------|--------|---------|
| Jun 21 | ✅ 6/6 success | 4-cycle orchestration run |
| Jun 27 | ❌ Failed | "TikTok video posts require at least one video" |
| Jun 29 | ✅ 1/1 success | ws-tiktok-081004 |

**Failure Pattern:** TikTok rejects text-only posts. Video media must be uploaded to WoopSocial CDN before sending. The June 27 attempt had no media attached.

**Key Config in `woopsocial_post.py`:**
- Uses `platform: "TIKTOK"` with `postType: "VIDEO"` and `postMode: "DIRECT_POST"`
- Maximum caption length: 2200 chars (per platform config)
- Requires `media_id` in the content payload

### Instagram

| Detail | Value |
|--------|-------|
| Account ID | `141831129308069888` |
| Username | `dcalmmind` |
| External ID | `26856480784033777` |
| Status | ✅ CONNECTED (verified 2026-07-13) |

**Publishing History:**
| Date | Result | Details |
|------|--------|---------|
| Jun 21 | ❌ 6/6 Story fails | "Instagram Story posts require at least one media item" |
| Jun 27 | ❌ Failed | "Instagram posts require at least one media item" |
| Jun 29 | ✅ 2 carousel successes | 8 slides total uploaded to WoopSocial CDN |

**Failure Pattern:** 100% of Instagram Story attempts fail because:
1. `woopsocial_post.py` sets `postType: "STORY"` for Stories
2. The function requires a `media_id` array with at least 1 item
3. Text-only payloads are rejected by WoopSocial API

**Carousel Posting Requirements:**
- Each carousel slide must be pre-uploaded to WoopSocial CDN (`POST /media/upload-sessions`)
- `media_id` array populated with uploaded media IDs
- June 29 success proves the carousel pipeline works when media is uploaded first

### Pinterest

| Detail | Value |
|--------|-------|
| Account ID | `141088766566596608` |
| Username | `thecalmmindz` |
| External ID | `1095641553005159962` |
| Status | ✅ CONNECTED (verified 2026-07-13) |
| Active Boards | 3 |
| Default Board | `1095641484287491722` ("Anxiety Tools That Actually Work") |

**Publishing History:**
| Date | Result | Details |
|------|--------|---------|
| Jun 21 | ✅ 6/6 success | 4-cycle orchestration |
| Jun 27 | ✅ 1/1 success | postId 144487858764251136 |
| Jun 29 | ❌ ALL failed | "WoopSocial API returned error for pinterest" |

**Failure Pattern:** The June 29 batch failure is unusual — individual posts work fine. Possible causes:
- Batch rate limiting by WoopSocial
- Token expiry during batch processing
- Media ID invalidity (the 1x1 pixel corrupt PNG was removed June 23)

---

## 3. Buffer MCP Platform Audit

| Detail | Value |
|--------|-------|
| API Key Location | `Infrastructure/API-Keys/buffer_key.json` |
| API Key Value | `ZrtrFEtMA4BdVpchNaY6mlAVcqecUchHFBmsdN1uFGs` |
| Env Variable | `BUFFER_ACCESS_TOKEN` |
| MCP Config | ✅ Present in `.mcp.json` |
| PEM Certification | ✅ PASS certified July 7 |
| Bluesky Success | ✅ 1 post on June 29 |
| YouTube Success | ❌ Never used — "No video asset URL available" |

**Available Buffer MCP Tools:**
- `listOrganizations` — list connected orgs
- `listChannels` — list connected channels
- `createPost` — create and publish posts
- `listPosts` — view post history
- `getPost` — get post details
- `deletePost` — remove posts
- `createIdea` — create draft ideas

**Bluesky Publishing (Buffer):**
- Works via `createPost` with `text` and optional `media`
- June 29: First post succeeded, second got a duplicate error
- Reference: `Production/Publishing-Execution-Manager/buffer_publish_workflow.md`

**YouTube Publishing (Buffer):**
- Requires publicly accessible video URL for upload
- Local-only videos cannot be posted via Buffer
- No evidence of public hosting infrastructure for videos

---

## 4. Playwright Browser Automation Audit

| Platform | Session Files Exist? | Last Saved? | Expected to Work? |
|----------|---------------------|-------------|-------------------|
| Reddit | ❌ NONE | Never saved | 🔴 Will fail at login |
| Quora | ❌ NONE | Never saved | 🔴 Will fail at login |
| Bluesky | ❌ NONE | Never saved | 🔴 Will fail at login |
| Medium | ❌ NONE | Never saved | 🔴 Will fail at login |

**Impact:** 4 of 8 defined channels depend on Playwright browser automation to work. All 4 will fail because no authenticated browser sessions have been saved. The `daily_poster.py` script attempts to create temporary Python scripts that load Playwright, but without saved sessions, each attempt requires interactive login.

**Root Cause:** Playwright MCP was configured but no session setup/save workflow was ever executed for these platforms. The PEM certification (July 7) certified the *process* but never verified the *sessions existed*.

---

## 5. Channel Comparison: Capacity vs Reality

| Channel | Target Posts/Week | Actual Peak | Last 14 Days | % of Target |
|---------|------------------|-------------|-------------|-------------|
| TikTok | 21-30 | ~6/week | 0 | 0% |
| Instagram | 14-21 | ~3/week (carousel) | 0 | 0% |
| Pinterest | 21-30 | ~6/week | 0 | 0% |
| Reddit | 14-21 | ~3/week | 0 | 0% |
| Bluesky | 14-21 | ~1/week | 0 | 0% |
| Quora | 14-21 | 0 | 0 | 0% |
| Medium | 7-14 | 0 | 0 | 0% |
| YouTube | 7-14 | 0 | 0 | 0% |
| **Total** | **112-168** | **~19/week** | **0** | **0%** |

---

## 6. Social Brand Consistency Audit

| Channel | Documented Username | Actual Username | Match? |
|---------|-------------------|----------------|--------|
| TikTok | @blueprintstudios | @thecalmmindz | ❌ |
| Instagram | @blueprintstudios | @dcalmmind | ❌ |
| Pinterest | blueprintstudios | thecalmmindz | ❌ |
| Reddit | u/blueprintstudios | Unknown | ❓ Not verified |
| Bluesky | Not documented | Not verified | ❓ |
| Quora | Not documented | Not verified | ❓ |
| Medium | Not documented | Not verified | ❓ |

**Issue:** All branded channels use "blueprintstudios" naming in documentation, but actual accounts use "thecalmmindz" or "dcalmmind" variants. This is a significant brand consistency gap — the public-facing brand doesn't match the documented brand.

---

## 7. Summary

| Channel | Account Status | API Method | Publishing Status | Last Published |
|---------|---------------|------------|-------------------|----------------|
| TikTok | ✅ Connected | WoopSocial | 🔴 Stopped | Jun 29 |
| Instagram | ✅ Connected | WoopSocial | 🔴 Stories broken, carousel works | Jun 29 |
| Pinterest | ✅ Connected | WoopSocial | 🔴 Batch issues, single pins work | Jun 27 |
| Reddit | ❌ No session | Playwright | 🔴 Broken | Jun 29 (manual) |
| Bluesky | 🟡 Buffer key exists | Buffer+Playwright | 🟡 Buffer path works, no sessions | Jun 29 |
| Quora | ❌ No session | Playwright | 🔴 Never worked | Never |
| Medium | ❌ No credentials | Playwright | 🔴 Never worked (mocks only) | Never |
| YouTube | ❌ No connection | Buffer | 🔴 Never worked | Never |
