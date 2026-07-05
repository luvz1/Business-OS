# Content Creation & Distribution Department

> **Purpose:** Create, adapt, and distribute content across 10 platforms using the master-content → platform-package engine.
> **Owner:** Content-Agent
> **Architecture:** `content_package/schema.py` + `content_package/engine.py` — single MasterContent → 10 PlatformPackages

## Platform Coverage

| Platform | Automation Method | Status | Content Type | Frequency | Video-First |
|----------|-----------------|--------|-------------|-----------|-------------|
| TikTok | WoopSocial (VIDEO-first — no PHOTO) | 🟡 Pending auth | Short vertical video (hook-driven) | 2-3/day | ✅ |
| YouTube Shorts | Planned | ⬜ Not started | Vertical video 15-60s | 1-2/day | ✅ |
| YouTube Longform | Planned | ⬜ Not started | Horizontal video 5-15min | 1/week | ✅ |
| Instagram | WoopSocial | 🟡 Pending auth | Carousels + Reels + Stories | 2/day | |
| Facebook | WoopSocial | 🟡 Pending auth | Posts + images | 2/day | |
| Pinterest | WoopSocial | 🟡 Pending auth | Pins with product links + UTM | 3-5/day | |
| Reddit | Playwright browser automation | 🟡 Needs setup | Value posts in mental health subs | 1-2/day | |
| Quora | Playwright browser automation | 🟡 Needs setup | Answer questions | 1-2/day | |
| Medium | Playwright browser automation | 🟡 Needs setup | Blog posts (repurposed) | 1/day | |
| Bluesky | Playwright browser automation | 🟡 Needs setup | Short posts + threads | 2-3/day | |

## Content Generation Pipeline

```
┌──────────────────────────────────────────────────────┐
│   1. CREATE MASTER CONTENT (1 AI call per topic)      │
│                                                       │
│   ContentEngine.master_fill_template() → LLM fills    │
│   → MasterContent(topic, hooks[10 platforms],         │
│     body_copy[10 platforms], cta[10 platforms],        │
│     seo_keywords, media_asset_prompts, references)     │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│   2. DERIVE PLATFORM PACKAGES (no AI, pure transform) │
│                                                       │
│   ContentEngine.derive_all(master)                    │
│   → 10 PlatformPackages (one per platform)             │
│   → Media prompts only (no generated files)            │
│   → Publisher-agnostic PublishConfig                   │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│   3. EXECUTE MEDIA GENERATION (separate, parallel)     │
│                                                       │
│   MediaAssetPrompt → Higgsfield MCP                   │
│   MediaAssetPrompt → MPT Content Factory / Kie.ai MCP  │
│   MediaAssetPrompt → Manual creation                  │
└──────────────────────┬───────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────┐
│   4. PUBLISH (MCP or REST API — same package schema)  │
│                                                       │
│   PlatformPackage → woopsocial_post.py (MCP)          │
│   PlatformPackage → RestPublisher (future)            │
└──────────────────────────────────────────────────────┘
```

## Content Categories

Based on The Calm Mind Blueprint:

| Category | Content Type | Hook Angle | Conversion Intent |
|----------|-------------|------------|-------------------|
| Anxiety Facts | Stat/fact cards | "Did you know..." | Awareness |
| Quick Techniques | Step-by-step carousels | "Try this now" | Engagement |
| Personal Stories | Relatable posts | "I used to..." | Connection |
| Tip Series | Thread/carousel | "Day 1 of 7..." | Lead gen |
| Myth Busting | Comparison posts | "Stop believing..." | Authority |
| Product Teasers | Direct promo | "Your calm starts here" | Sales |
| Testimonials | Social proof | "This changed..." | Trust |
| Free Value | Lead magnet | "Free guide inside" | Lead gen |

## Content Conversion Funnel

```
Awareness (Top of Funnel - 60% of content)
├── Anxiety facts, relatable posts, quick tips
├── Platform: All 10 platforms
├── Goal: Get attention, drive profile visits
└── CTA: Follow/save for more

Interest (Middle of Funnel - 25% of content)
├── Deep dives, techniques, free value
├── Platform: Instagram, Medium, Reddit, Pinterest, YouTube
├── Goal: Get email sign-ups, Gumroad visits
└── CTA: Link in bio → Free guide

Decision (Bottom of Funnel - 15% of content)
├── Product features, testimonials, limited offers
├── Platform: All platforms (rotating)
├── Goal: Direct sales
└── CTA: Link to Gumroad product
```

## Content Formats Per Platform

### TikTok (2-3/day) — VIDEO-FIRST
```
Format: 15-60 second vertical video (9:16)
Hook: First 2 seconds must grab attention
Content: One anxiety technique per video
PostType: Always VIDEO (no PHOTO carousels — avoids ffmpeg issues)
Sound: Trending audio (autoAddMusic: true)
Media: No pre-uploaded media required — talking head or text-on-screen
CTA: "Link in bio for the full blueprint"
Media prompts: 3 per package (hook, main content, end card)
```

### YouTube Shorts (1-2/day)
```
Format: 15-60 second vertical video (9:16)
Hook: First 2 seconds must grab attention — keyword in first 40 chars
Content: One technique per video, high energy
Captions: Required
Discovery: SEO title, description optimized for YouTube search
Structure: Hook → Technique → Result → CTA (Subscribe + Product)
Media prompts: 3 per package (hook, main content, end card)
```

### YouTube Longform (1/week)
```
Format: 5-15 minute horizontal video (16:9)
Hook: First 15 seconds establishes the problem
Content: In-depth science + technique walkthrough + practice
Structure: Hook → Problem → Science → Solution → Practice → CTA
Discovery: SEO title, chapters in description, timestamps
Media prompts: 3 per package (hook, main content, end card)
```

### Instagram (2/day)
```
Post 1 - Carousel (Top of Funnel):
├── Slide 1: Hook title
├── Slides 2-6: Quick anxiety tips
├── Slide 7: CTA to save/share
└── Slide 10: Product mention

Post 2 - Static/Reel:
├── Quote from the book
├── Quick technique demo (Reel)
└── CTA in caption

Media prompts: 8 carousel slide prompts + optional reel
```

### Facebook (2/day)
```
Post 1: Value post (tip, fact, technique)
Post 2: Community engagement (question, poll)
Share to relevant mental health groups
```

### Reddit (1-2/day)
```
Target subreddits: r/Anxiety, r/mentalhealth, r/selfimprovement, r/AnxietyHelp
Format: Pure value posts (no direct promotion)
Content: share one technique in detail
CTA: Only if asked - "I found this guide helpful, link in profile"
No media required (text-only platform)
```

### Quora (1-2/day)
```
Answer questions about anxiety, overthinking, sleep
Format: Detailed, personal, helpful
Include: One technique from the book
CTA: "I cover 21 methods in my guide (link in bio)"
No media required (text-only platform)
```

### Pinterest (3-5/day)
```
Pins: Vertical images (2:3 ratio, 1000×1500)
Content: Tips, quotes, infographics
Boards: Anxiety relief, mental health, self-care, calm mind
Links: Direct to Gumroad product with UTM tracking
Categories: Product pins, education pins, discovery pins, trust pins
Media prompts: 1 pin image per package
```

### Medium (1/day)
```
Posts: 500-1000 word articles repurposed from book content
Format: Listicles, how-tos, personal narrative
CTA: Free chapter download → email capture
No media required (text-optional platform)
```

### Bluesky (2-3/day)
```
Short posts: Tips, thoughts, questions
Threads: 2-5 post threads covering a technique
Engagement: Reply to others in mental health space
No media required (text-first platform)
```

## Content Calendar Structure

```
Daily Minimum: 16+ pieces of content across 10 platforms
├── TikTok: 2-3 videos (VIDEO-first)
├── YouTube Shorts: 1-2 videos
├── YouTube Longform: 0-1 video (1/week)
├── Instagram: 2 posts (1 carousel, 1 reel/static)
├── Facebook: 2 posts
├── Reddit: 1-2 posts
├── Quora: 1-2 answers
├── Pinterest: 3-5 pins (with UTM)
├── Medium: 1 article
└── Bluesky: 2-3 posts

Weekly Total: ~120 pieces of content from ~10 MasterContent objects
```

## SOP: Content Batch Creation

### Using the Content Package Engine

```
1. TOPIC SELECTION (5 min)
   ├── Pick topic from content calendar
   ├── Define core_message (one sentence)
   └── Identify target platforms for this topic

2. MASTER CONTENT GENERATION (1 AI call)
   ├── Fill MasterContent JSON template
   ├── Write hooks for target platforms
   ├── Write body_copy for target platforms
   ├── Write CTAs per platform
   ├── List SEO keywords and references
   └── Describe media concept (not media prompts)

3. PLATFORM DERIVATION (automated)
   ├── ContentEngine.derive_all(master)
   ├── Validates all packages
   └── Saves to Queue/day-NNN/

4. MEDIA GENERATION (separate, parallel)
   ├── Read MediaAssetPrompt specs
   ├── Generate via MPT Content Factory, Kie.ai, or manual
   └── Attach to packages

5. PUBLISHING (separate layer)
   ├── MCP Publisher: WoopSocial, Playwright
   └── REST Publisher (future): Direct APIs
```

### Traditional Batch Creation (Fallback)

```
Week 1 (Foundation):
├── Day 1-2: Create 30 text posts (tips, facts, questions)
├── Day 3-4: Create 20 carousel templates
├── Day 5-6: Create 10 video scripts
├── Day 7: Create 7 Medium article drafts

Week 2+ (Daily):
├── Based on performance data
├── Double down on what works
├── Iterate formats
└── Test new angles
```
