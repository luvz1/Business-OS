# Deliverable 15 — Missing APIs

> **Purpose:** Inventory of API integrations that are needed, partially implemented, or broken.
> **Deliverable:** 15 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## API Integration Summary

| API | Department | Status | Purpose | Priority |
|-----|-----------|--------|---------|----------|
| Gumroad | Sales | ❌ Not integrated | Product sales, revenue tracking, customer management | P0 |
| WoopSocial | Publishing | ✅ Connected (MCP) | Social media publishing | ✅ Active |
| Playwright | Publishing | ✅ Connected (MCP) | Browser automation for publishing | ✅ Active |
| Resend | Customer | ⚠️ Configured (hardcoded key) | Email delivery for nurture sequences | ⚠️ Needs fix |
| Google Search Console | Analytics | ❌ Broken (401 error) | SEO performance data | ❌ Needs fix |
| Claude API | All | ✅ Configured | AI model access | ✅ Active |
| Netlify | Operations | ✅ Deployed | Hosting and serverless functions | ✅ Active |
| Firecrawl | Research | ✅ Connected (MCP) | Web scraping and research | ✅ Active |
| GitHub | Operations | ✅ Connected (MCP) | Version control | ✅ Active |

**Total APIs: 9 needed. 5 fully working. 1 partially working (needs env var fix). 2 broken/missing. 1 not started.**

---

## 1. Gumroad API — NOT INTEGRATED (P0)

**Department:** Sales
**Purpose:** Product sales, revenue collection, customer data, license key management

| Feature | Status | Impact |
|---------|--------|--------|
| Product listing | ✅ Product page live ($19 Calm Mind Blueprint) | Can sell |
| API connection | ❌ Not integrated | Can't automate |
| Revenue tracking | ❌ No API calls | $0 tracked |
| Customer data | ❌ Not synced | Can't onboard |
| License management | ❌ Not integrated | Manual delivery |

**Required Actions:**
1. Get Gumroad API access token (from Gumroad settings)
2. Add `GUMROAD_API_KEY` to `.env` and `.env.example`
3. Create `Sales/Gumroad/gumroad_client.py` with:
   - List products
   - Get sales
   - Verify licenses
   - Get customer info
4. Create `Sales/Gumroad/sales_sync.py` to periodically sync sales data
5. Connect sales sync to sales_report.json output

**Resources:**
- Gumroad API: https://gumroad.com/api
- API key location: Gumroad Settings → Advanced → API

---

## 2. Resend API — HARDCODED KEY (P1)

**Department:** Customer
**Purpose:** Email delivery for lead magnet, nurture sequences, and notifications

| File | Issue | Severity |
|------|-------|----------|
| Deploy/capture-email.js | Key hardcoded: `re_CiLNADJu_4UJNS8UG2hBnLxJrWVFcLCxP` | HIGH — security risk |

**Required Actions:**
1. Add `RESEND_API_KEY` to `.env` and `.env.example`
2. Update capture-email.js to read from `process.env.RESEND_API_KEY`
3. Update Netlify environment variables in deploy config
4. Verify email delivery still works after migration

---

## 3. Google Search Console — BROKEN (P2)

**Department:** Analytics
**Purpose:** SEO performance tracking, content performance analysis

| Symptom | Status |
|---------|--------|
| GSC 401 error | Ongoing — authentication failure |
| Analytics dashboard | Shows no GSC data |
| Content attribution | Missing — can't measure organic search performance |

**Required Actions:**
1. Verify GSC property is verified: `blueprintstudios.site`
2. Re-authenticate via Google OAuth
3. Update credentials in `.env`
4. Test with a manual query
5. Record in MCP health check

---

## 4. Missing API Integrations (Future)

| API | Department | Use Case | Priority |
|-----|-----------|----------|----------|
| Stripe | Sales | Alternative payment processor (backup for Gumroad) | P4 |
| Gumroad Ping (Webhook) | Sales | Real-time sale notifications | P2 |
| Google Analytics API | Analytics | Website traffic analytics | P3 |
| YouTube Data API | Publishing | YouTube video analytics and management | P3 |
| TikTok API | Publishing | TikTok analytics and native publishing | P3 |
| Instagram Graph API | Publishing | Instagram analytics | P3 |
| Pinterest API | Publishing | Pinterest analytics | P3 |
| OpenAI / Anthropic API | All | AI content generation (Claude API already configured) | ✅ Done |
| ElevenLabs API | Creative | AI voiceover for video content | P4 |
| Runway ML API | Production | AI video generation | P4 |

---

## API Integration Timeline

| Phase | API | Department | Target |
|-------|-----|-----------|--------|
| Phase 2 | Gumroad API | Sales | First month |
| Phase 2 | Resend key → env var | Customer | First week |
| Phase 2 | GSC fix | Analytics | First month |
| Phase 3 | Gumroad Ping webhook | Sales | After Gumroad API |
| Phase 3 | Google Analytics API | Analytics | After GSC fix |
| Phase 4 | YouTube/TikTok/IG APIs | Publishing | Mature publishing pipeline |
