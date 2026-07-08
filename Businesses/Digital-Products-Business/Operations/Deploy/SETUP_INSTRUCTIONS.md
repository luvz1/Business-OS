# Deployment & Email System Setup Instructions

> **Purpose:** Step-by-step instructions to deploy blueprintstudios.site and activate the email revenue system.
> **Owner:** Operations

---

## 1. Prerequisites

Before starting, ensure you have access to:

| Credential | Where to Get It | Status |
|-----------|----------------|--------|
| GitHub account | github.com | ✅ Repo created |
| Netlify account | netlify.com | Need NETLIFY_AUTH_TOKEN |
| Resend API key | resend.com/api-keys | ✅ Working (`re_TuSYcn62_7Fn9jW5FQ2bDuUYVMaRgW2oM`) |
| Gumroad account | gumroad.com | ✅ Product live |

---

## 2. Deploy Landing Pages

### Option A: GitHub Actions (Recommended)

The `.github/workflows/deploy.yml` auto-deploys on push to `master`.

**You need to add 2 GitHub repository secrets:**

1. Go to https://github.com/luvz1/Business-OS/settings/secrets/actions
2. Add `NETLIFY_AUTH_TOKEN` — your Netlify personal access token
3. Add `NETLIFY_SITE_ID` — `923d1630-3698-46f9-9556-e6a585256f28`
4. Push to `master` — the action runs automatically

### Option B: Manual Deploy

```bash
# From repo root
cd Businesses/Digital-Products-Business/Operations/Deploy
python build.py                           # Build index.html
npx netlify-cli deploy --prod --dir .     # Requires auth
```

---

## 3. Set Up Email Queue Worker

The email system uses a **local queue worker** (`Scripts/email_queue_worker.py`) that runs every 15 minutes via Windows Task Scheduler. It processes:
- **Lead magnet** (immediate) — delivers PDF download link
- **Welcome** (24h later) — quick start tip
- **Nurture** (72h later) — neuroscience insight + product CTA
- **Sales** (168h later / Day 7) — full product pitch

### Step 1: Test the Queue Worker

```powershell
cd C:\Users\tnduk\Business-OS
python Scripts\email_queue_worker.py --force
```

This sends all pending emails immediately. Check the output for errors.

### Step 2: Create Windows Task Scheduler Entry

1. Open **Task Scheduler** (search in Start menu)
2. Click **Create Task...**
3. **General tab:**
   - Name: `Business-OS Email Queue Worker`
   - Run whether user is logged on or not
   - Check "Run with highest privileges"
4. **Triggers tab:**
   - New → Begin task: On a schedule
   - Daily, repeat every 15 minutes, indefinitely
   - Start: Today's date
5. **Actions tab:**
   - New → Start a program
   - Program: `C:\Users\tnduk\AppData\Local\Programs\Python\Python311\python.exe`
   - Arguments: `Scripts\email_queue_worker.py`
   - Start in: `C:\Users\tnduk\Business-OS`
6. **Settings tab:**
   - Allow task to run on demand
   - If task fails, restart every 5 minutes (up to 3 times)

### Step 3: Verify It's Running

```powershell
Get-ScheduledTask -TaskName "Business-OS Email Queue Worker" | fl
```

---

## 4. Netlify Functions (Email Capture & Tracking)

The following Netlify Functions are already written and deployed with the site:

| Function | Purpose | Endpoint |
|----------|---------|----------|
| `capture-email.js` | Captures leads to Netlify Blob | `POST /.netlify/functions/capture-email` |
| `track-event.js` | Tracks opens, clicks, unsubscribes | `GET /.netlify/functions/track-event` |

These deploy automatically when the site is deployed.

The local queue worker syncs subscribers from Netlify Blob to the local file system:
```powershell
python Scripts\email_queue_worker.py --sync
```

---

## 5. Verify Everything

### Landing Pages
- [ ] Visit https://blueprintstudios.site — page loads with Calm Mind branding
- [ ] Enter an email address in the capture form
- [ ] Check Netlify Blob for the lead: `python Scripts\email_queue_worker.py --sync`

### Email Sequence
- [ ] Run `python Scripts\email_queue_worker.py --force` — sends sequence emails
- [ ] Check `Businesses/Digital-Products-Business/Leads/email-events.jsonl` for delivery records
- [ ] Verify emails land in inbox (check spam folder)

### Tracking
- [ ] Open the lead magnet email — opening triggers the 1×1 pixel
- [ ] Click a link in the email — tracked as "clicked" event
- [ ] Click the unsubscribe link — confirmation page loads

---

## 6. Architecture Overview

```
                    ┌─────────────────────────────────┐
                    │     blueprintstudios.site        │
                    │  (landing page + capture form)   │
                    └───────────┬─────────────────────┘
                                │ POST email
                                ▼
                    ┌───────────────────┐
                    │ capture-email.js  │
                    │ (Netlify Function)│
                    └────────┬──────────┘
                             │ store to Blob
                             ▼
                    ┌───────────────────┐
                    │ Netlify Blob      │
                    │ (store: 'leads')  │
                    └────────┬──────────┘
                             │ sync every 15 min
                             ▼
                    ┌───────────────────┐
                    │ email_queue_worker│
                    │ .py (local)       │
                    └────────┬──────────┘
                             │ send via Resend API
                             ▼
                    ┌───────────────────┐
                    │ Resend API        │
                    │ (email delivery)  │
                    └───────────────────┘
```

The system is **decoupled** by design:
- Netlify handles capture + tracking (serverless, zero maintenance)
- Local worker handles email sending (Resend API free tier: 100 emails/day)
- No inline sending in serverless functions (avoids cold-start limits)
- Sync is pull-based: local worker pulls from Netlify Blob on its 15-min cycle

---

## 7. Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Site not loading | Not deployed | Add GitHub secrets and push to master |
| Emails not sending | Queue worker not running | Start Task Scheduler task |
| Emails going to spam | Domain not verified in Resend | Verify `blueprintstudios.site` in Resend dashboard |
| Sync returns 0 | NETLIFY_SITE_ID not set | Check `.env` file |
| Resend API errors | Key rotated | Update `RESEND_API_KEY` in `.env` |
