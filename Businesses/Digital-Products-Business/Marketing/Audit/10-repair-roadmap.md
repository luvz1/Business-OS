# Marketing Department — Audit #6: Repair Roadmap

> **Purpose:** Prioritized, phased repair plan with specific actions, dependencies, and evidence-based reasoning.
> **Owner:** Operations-Agent
> **Date:** 2026-07-13

---

## Guiding Principles

1. **Fix publishing first** — nothing else matters if content can't reach platforms
2. **Address the blocking chain** — content → queue → publish → report (upstream before downstream)
3. **Leverage what works** — use WoopSocial for the 3 working platforms before fixing the 5 broken ones
4. **Build monitoring** — every fix must come with a detection mechanism so future failures are caught within hours, not weeks
5. **One channel at a time** — don't try to fix all 8 platforms simultaneously

---

## Phase 1: Immediate (Today — Day 2)

**Goal:** Restore basic publishing capability on working platforms.

| # | Action | Dependencies | Effort | Impact |
|---|--------|-------------|--------|--------|
| 1.1 | **Diagnose why Windows Scheduled Tasks stopped** — check Task Scheduler, re-run `--setup-tasks` | Access to Windows Task Scheduler | 🟢 15 min | 🔴 Restores automation backbone |
| 1.2 | **Publish DAY-002 queue content** — manually trigger or fix automation to post the 38 items | Publishing scripts, WoopSocial connection | 🟡 30 min | 🔴 Gets content live for first time in 14 days |
| 1.3 | **Disable Instagram Story posting** — comment out Stories in woopsocial_post.py OR add a placeholder image | Edit woopsocial_post.py | 🟢 5 min | 🟡 Eliminates guaranteed failures |
| 1.4 | **Verify Playwright sessions** — open Playwright, attempt Reddit login, save session | Playwright MCP | 🟡 15 min | 🟡 Unblocks Reddit automation |
| 1.5 | **Set Medium credentials** — add MEDIUM_EMAIL/MEDIUM_PASSWORD to .env | Env vars | 🟢 5 min | 🟡 Unblocks Medium |
| 1.6 | **Add a simple publishing monitor** — log expected vs actual posts daily, email alert on silence | None | 🟢 10 min | 🔴 Catches future failures fast |

**Phase 1 Output:** At least 2-3 platforms publishing daily within 2 days.

---

## Phase 2: Short-Term (Day 3 — Day 7)

**Goal:** Fill content pipeline and get all WoopSocial channels running.

| # | Action | Dependencies | Effort | Impact |
|---|--------|-------------|--------|--------|
| 2.1 | **Re-enable or replace content generation** — fix engine.py or build a lighter content queue generator | engine.py diagnosis | 🔴 High | 🔴 Unblocks entire pipeline |
| 2.2 | **Generate DAY-003 through DAY-007 queues** — at least 5 days of scheduled content | Content generation fixed | 🔴 High | 🔴 Enables continuous publishing |
| 2.3 | **Fix Pinterest batch posting** — diagnose June 29 batch failure (rate limit? auth? media?) | WoopSocial API investigation | 🟡 Medium | 🟡 Restores Pinterest reliability |
| 2.4 | **Set up proper Instagram media pipeline** — auto-generate or recycle a simple visual for every Instagram post | Content production | 🟡 Medium | 🟡 Fixes Instagram 100% success |
| 2.5 | **Run all 4 publishing cycles for 3 consecutive days** — prove the orchestration works end-to-end | Phases 1.1, 2.2 | 🔴 High | 🔴 Proves automation is restored |
| 2.6 | **Upload Bluesky posting to Buffer** — use Buffer MCP for Bluesky only, not Playwright | Buffer API | 🟢 Low | 🟡 Simplifies Bluesky automation |

**Phase 2 Output:** All 3 WoopSocial platforms publishing daily. Content pipeline producing daily queues.

---

## Phase 3: Medium-Term (Week 2 — Week 4)

**Goal:** Broaden to all channels and build the missing infrastructure.

| # | Action | Dependencies | Effort | Impact |
|---|--------|-------------|--------|--------|
| 3.1 | **Fix Quora question finder** — update search queries or change topic targeting | Quora analysis | 🟡 Medium | 🟡 Unblocks Quora |
| 3.2 | **Save Playwright sessions for Reddit and Quora** | One-time login flow | 🟡 Medium | 🟡 Unblocks 2 channels |
| 3.3 | **Build lead capture** — simple email signup form (landing page or Gumroad integration) | Landing page or tool | 🟢 Low | 🔴 Enables audience building |
| 3.4 | **Connect ESP (email service provider)** — Mailchimp free tier or ConvertKit | ESP account | 🟢 Low | 🔴 Enables email marketing |
| 3.5 | **Create welcome email sequence** — 3-5 automated welcome emails | ESP connected | 🟡 Medium | 🔴 Nurtures new leads |
| 3.6 | **Build a landing page** at blueprintstudios.site — single product page with lead capture | Hosting, domain DNS | 🟡 Medium | 🔴 Conversion + capture |
| 3.7 | **Re-integrate PDE** — stop test mode, wire PDE into publishing pipeline | PDE code | 🟡 Medium | 🟡 Enables intelligent allocation |
| 3.8 | **Fix GSC integration** — resolve Windows env conflict | GSC API troubleshooting | 🟡 Medium | 🟡 SEO data visibility |

**Phase 3 Output:** 6 of 8 channels publishing. Lead capture live. Email sequence running. First analytics data flowing.

---

## Phase 4: Long-Term (Month 2 — Month 3)

**Goal:** Full operational marketing department.

| # | Action | Dependencies | Effort | Impact |
|---|--------|-------------|--------|--------|
| 4.1 | **YouTube channel** — produce long-form content (7-15 min) AND set up public hosting for Buffer uploads | Content creation capability | 🔴 High | 🟡 Opens YouTube channel |
| 4.2 | **Full analytics pipeline** — GA4, GSC, social analytics, revenue dashboard all integrated | All data sources connected | 🔴 High | 🟡 Data-driven operation |
| 4.3 | **Paid advertising** — start small test ($50-100/month) on best-performing organic channel | Analytics data to identify top channel | 🟡 Medium | 🟡 Accelerates growth |
| 4.4 | **Funnel design** — awareness → consideration → conversion → retention pathways | Landing pages, email, analytics | 🔴 High | 🟡 Structured conversion |
| 4.5 | **Marketing-Agent agent.py** — build executable agent code for the root Marketing-Agent | Python, MCP integrations | 🔴 High | 🟡 Autonomous department |
| 4.6 | **Automated monitoring & alerting** — email/Slack notification on publishing failures | Monitoring infrastructure | 🟡 Medium | 🟡 Self-healing pipeline |

**Phase 4 Output:** All 8 channels publishing. Full analytics. Lead capture → email → landing page funnel operational. Marketing department running autonomously.

---

## Effort-Impact Matrix

```
                    High Impact
                        │
          Fix Instagram  │  Restart Publishing Pipeline (1.1)
          Stories (1.3)  │  Generate Content Queues (2.2)
              🟢         │         🔴 🔴
                        │
   Low Effort ──────────┼────────── High Effort
                        │
          Set Medium    │  Build YouTube Channel (4.1)
          Creds (1.5)   │  Build Lead Capture (3.3)
              🟢         │     Connect ESP (3.4)
                        │
                    Low Impact
```

**Quick Wins (top-right quadrant):**
1. **Restart publishing** — highest priority, biggest impact
2. **Fix Instagram Stories** — trivial fix, eliminates guaranteed failures
3. **Add publishing monitoring** — prevents future silent failures
4. **Set Medium credentials** — 5-minute fix, unblocks channel

---

## Dependency Graph

```
Content Pipeline (2.1) ──→ Content Queues (2.2) ──→ Publishing (1.1, 2.5)
                                                            │
                                ┌───────────────────────────┤
                                ▼                           ▼
                     Platform Coverage (1.2-1.5,    Publishing Monitor (1.6)
                     2.3-2.4, 3.1-3.2)
                                │
                                ▼
                     Lead Capture (3.3) → Email (3.4, 3.5) → Landing Page (3.6)
                                │
                                ▼
                     Analytics (3.8, 4.2) → Paid (4.3) → Funnel (4.4)
```

**Critical Path:**
1. Restart content pipeline (or manually create queues) — **this is the bottleneck**
2. Use those queues to feed publishing
3. While publishing runs, build missing infrastructure (lead capture, email)
4. Once infrastructure exists, start measuring and optimizing

---

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| engine.py cannot be easily fixed | High | Critical | Build lighter replacement without engine.py dependencies |
| Windows Scheduled Tasks unreliable long-term | Medium | High | Migrate to alternative scheduler (cron via WSL, or Python-script-loop with task manager) |
| WoopSocial API changes | Low | High | API wrapper isolates from direct dependency |
| Platform policy changes (TikTok ban, etc.) | Medium | High | Platform-agnostic content strategy reduces dependency on any one platform |
| Revenue remains $0 | Medium | Critical | Lead capture + email reduces customer acquisition cost |
| No time to implement repairs | High | Critical | Focus on quick wins first (Phase 1 in 2 days) |

---

## Cost of Delay

| If Publishing Remains Stopped For | Cost |
|----------------------------------|------|
| 1 more week (Jul 20) | 21 days of no content. Audience decay. Platform algorithm penalties for inactivity. |
| 1 more month (Aug 13) | Near-complete loss of algorithm standing on TikTok, Instagram, Pinterest. All social accounts may be treated as abandoned. |
| 3 more months (Oct 13) | Accounts may be deactivated by platforms. Brand damage from domain inactivity. Starting over on some platforms. |

---

## Phase 1 Execution Plan (Today)

The following can be done immediately without dependencies:

| Action | Time | Who |
|--------|------|-----|
| Check Windows Task Scheduler status | 5 min | Operations |
| Disable Instagram Story posting | 5 min | Dev |
| Add MEDIUM_EMAIL/PASSWORD to .env | 5 min | Ops |
| Deploy publishing monitor shim | 10 min | Dev |
| Run first cycle manually | 15 min | Ops |
| **Total Phase 1** | **~40 min** | |

--- 

**Bottom Line:** The repair roadmap is not about building new things. It's about restarting what already works, fixing a few small blockers (Instagram Stories, Medium creds), and adding basic monitoring so failures are caught immediately. Phase 1 can be completed in under an hour. Phase 2 requires fixing the content pipeline — which is the hard dependency.
