# Automation Department & 24/7 Operations

> **Purpose:** Automate every possible process to achieve near-24/7 operational continuity
> **Owner:** Automation-Agent

## Automation Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   AUTOMATION ENGINE                      │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  Content Creation     Content Publishing     Research    │
│  ┌──────────────┐    ┌──────────────┐    ┌───────────┐  │
│  │ Higgsfield   │    │ WoopSocial   │    │ Firecrawl │  │
│  │ Generate     │    │ Post to FB   │    │ Scrape    │  │
│  │ images/vids  │    │ IG, TT, Pin  │    │ research  │  │
│  └──────────────┘    └──────────────┘    └───────────┘  │
│                                                          │
│  Playwright           Claude Tasks        Cron Jobs      │
│  ┌──────────────┐    ┌──────────────┐    ┌───────────┐  │
│  │ Reddit       │    │ Task Mgmt    │    │ Scheduled │  │
│  │ Quora        │    │ Reporting    │    │ Actions   │  │
│  │ Medium       │    │ Tracking     │    │ Alerts    │  │
│  │ Bluesky      │    │              │    │           │  │
│  └──────────────┘    └──────────────┘    └───────────┘  │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## Automation Inventory

| # | Automation | Tool/Method | Trigger | Frequency | Setup Status |
|---|-----------|-------------|---------|-----------|-------------|
| 1 | Research Reddit for content ideas | Firecrawl + Claude | Time-based | Daily | 🟡 Script needed |
| 2 | Generate MasterContent (1 AI call) | ContentEngine + Claude | On-demand | Per topic | ✅ Schema ready |
| 3 | Derive PlatformPackages (no AI) | ContentEngine.derive_all() | After MC | Per topic | ✅ Schema ready |
| 4 | Execute media asset generation | Higgsfield MCP (from prompts) | After derive | Per topic | 🟡 Auth needed |
| 5 | Post to Instagram | WoopSocial MCP | Schedule | 2x/day | 🔴 OAuth needed |
| 6 | Post to TikTok (VIDEO-first, no PHOTO) | WoopSocial MCP | Schedule | 2-3x/day | 🔴 OAuth needed |
| 7 | Post to Facebook | WoopSocial MCP | Schedule | 2x/day | 🔴 OAuth needed |
| 8 | Post to Pinterest (with UTM) | WoopSocial MCP | Schedule | 3-5/day | 🔴 OAuth needed |
| 9 | Post to Reddit | Playwright | Schedule | 1-2/day | 🟡 Needs script |
| 10 | Post to Quora | Playwright | Schedule | 1-2/day | 🟡 Needs script |
| 11 | Post to Medium | Playwright | Schedule | 1/day | 🟡 Needs script |
| 12 | Post to Bluesky | Playwright | Schedule | 2-3/day | 🟡 Needs script |
| 13 | Post to YouTube Shorts | Planned (future) | Schedule | 1-2/day | ⬜ Not started |
| 14 | Post to YouTube Longform | Planned (future) | Schedule | 1/week | ⬜ Not started |
| 15 | Competitor monitoring | Firecrawl | Time-based | Daily | 🟡 Needs setup |
| 16 | Trend discovery | WebSearch | Time-based | Daily | ✅ Available |
| 17 | Daily morning report | Claude Task | Time-based | Once/day | 🟡 Needs setup |
| 18 | Gumroad order tracking | WebFetch | Time-based | Daily | 🟡 Needs setup |

## Automation Workflows

### Auto-Research Workflow
```
TRIGGER: Every morning at 6:00 AM (Cron)
→ Step 1: WebSearch for "anxiety relief tips 2026"
→ Step 2: WebSearch for "anxiety ebook reviews"
→ Step 3: Firecrawl top 5 Reddit threads on r/Anxiety
→ Step 4: Log findings to Research/ directory
→ Step 5: Generate 5 content ideas from findings
→ Step 6: Queue content for creation
```

### Master Content → Platform Package Workflow (NEW)
```
TRIGGER: Content topic approved
→ Step 1: Create MasterContent (1 AI call)
│   ├── Define topic, core_message, target_emotion
│   ├── Write hooks for each target platform
│   ├── Write body_copy per platform
│   ├── Set SEO keywords, hashtags, references
│   └── Describe media concept (not media files)
│
→ Step 2: Derive PlatformPackages (pure transform, no AI)
│   ├── ContentEngine.derive_all(master)
│   ├── → 10 PlatformPackages generated
│   ├── → MediaAssetPrompts generated (not executed)
│   └── → PublishConfig set per platform
│
→ Step 3: Execute media generation (separate from content)
│   ├── Read MediaAssetPrompt specs from each package
│   ├── Generate via Higgsfield MCP, Kie.ai, or manual
│   └── Store generated assets with package
│
→ Step 4: Publish per platform
│   ├── MCP platforms (WoopSocial): Post via woopsocial_post.py
│   ├── Playwright platforms: Post via browser scripts
│   └── Future: REST API adapters (same package schema)
→ Log to Analytics/posting-logs/
```

### Auto-Content-Publish Workflow (MCP)
```
TRIGGER: PlatformPackage ready in Queue
→ For each platform:
   ├── WoopSocial platforms (FB, IG, TT, Pin):
   │   → Read PlatformPackage JSON
   │   → Format post per package body + media requirements
   │   → Post via MCP (VIDEO-first for TikTok — no PHOTO)
   │   → Log to Content/Published/
   ├── Playwright platforms (Reddit, Quora, Medium, Bluesky):
   │   → Open browser
   │   → Navigate to platform
   │   → Create post from package content
   │   → Close browser
   │   → Log to Content/Published/
   ├── YouTube platforms (future):
   │   → Use PlatformPackage (same schema)
   │   → Upload via YouTube Data API
   │   → Log to Analytics/
→ Update content calendar
```

### Auto-Media-Generation Workflow (New, Separate)
```
TRIGGER: PlatformPackage with media_requirements available
→ For each MediaAssetPrompt in package:
   ├── Check asset_type: "video" vs "image" vs "carousel_slide"
   ├── Check purpose: "hook" vs "main_content" vs "end_card"
   ├── Generate:
   │   ├── if video: MPT Content Factory / Kie.ai / Higgsfield
   │   ├── if image: Higgsfield / Canva API
   │   └── if carousel: Slide-by-slide generation
   ├── Validate against brand_style.json
   └── Attach generated asset to package
→ Update package with media references
→ Mark ready for publishing
```

### Auto-Report Workflow
```
TRIGGER: Daily at 8:00 AM (Cron)
→ Step 1: Check Gumroad sales (WebFetch or manual)
→ Step 2: Review content published yesterday
→ Step 3: Check engagement (if analytics available)
→ Step 4: Compile executive report
→ Step 5: Save to Dashboard/reports/
→ Step 6: Present to user
```

## What Cannot Be Automated

| Process | Reason | Alternative |
|---------|--------|-------------|
| Social account OAuth login | Requires browser interaction | User clicks OAuth URLs once |
| Product creation | Requires expertise | Can assist but user creates |
| Customer support responses | Nuance required | Template responses for common Qs |
| Strategy decisions | Context-dependent | Recommendations + user decides |
| Gumroad account setup | One-time manual setup | Already set up ✅ |

## Setup Requirements

### Immediate (User Action Required)
1. Click OAuth URLs to connect: Instagram, TikTok, Facebook, Pinterest
2. Provide any existing social account URLs/usernames

### Technical Setup (My Actions)
1. Write Playwright automation scripts for Reddit, Quora, Medium, Bluesky
2. Create content templates and copy
3. Build research automation pipeline
4. Configure daily reporting

## Monitoring & Alerting

Each automation reports:
- Status (success/failure)
- Timestamp
- Error details (if failed)
- Output summary

Automation failures trigger:
1. Log the error
2. Retry (up to 3 times)
3. If still failed: flag in next report
4. Critical failures: immediate notify user
