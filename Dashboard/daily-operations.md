# Digital-Products-Business — Daily Operations Map

> **How every agent activates through a typical day**
> **Last Updated:** 2026-06-20

---

## THE DAILY TIMELINE

```
OVERNIGHT ──────────────────────────────────────────────────────────────
   [00:00 - 06:59]  Research agents collect data. System prepares.

MORNING ────────────────────────────────────────────────────────────────
   [07:00 - 07:59]  ⏰ FULL PIPELINE: Generate → Post → Monitor
   [08:00 - 08:59]  ⏰ POSTING: Queue content goes live
   [09:00 - 11:59]  Engagement, comments, community

AFTERNOON ──────────────────────────────────────────────────────────────
   [12:00 - 12:30]  ⏰ FEEDBACK: Monitor → Analyze → Route insights
   [13:00 - 15:00]  Product research, trend scanning
   [15:00 - 17:00]  Content creation, script writing

EVENING ────────────────────────────────────────────────────────────────
   [18:00 - 18:30]  ⏰ POST CHECK: Retry any failed posts
   [19:00 - 21:00]  Analytics, reporting, optimization
   [21:00 - 23:59]  Prep queue for tomorrow, research collection
```

---

## ⏰ 07:00 — FULL PIPELINE TRIGGER (`run.py --all`)

```
┌─────────────────────────────────────────────────────────────────┐
│  WINDOWS TASK SCHEDULER fires: python Scripts/run.py --all     │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
```

### PHASE 1: CONTENT GENERATION (07:00 - 07:15)

```
Script engine.py generates tomorrow's content queue
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
        ▼                       ▼                       ▼
┌───────────────┐     ┌───────────────┐     ┌───────────────┐
│  research.py  │────►│  offer.py     │────►│  engine.py   │
│  Collect data │     │  Build offer  │     │  Generate     │
│  from sources │     │  & messaging  │     │  Day N queue  │
└───────────────┘     └───────────────┘     └───────┬───────┘
                                                     │
                                                     ▼
                                        ┌─────────────────────┐
                                        │    QUEUE/DAY-N/     │
                                        │  manifest.json      │
                                        │  tiktok/*.md        │
                                        │  instagram/*.md     │
                                        │  pinterest/*.json   │
                                        │  reddit/*.md        │
                                        │  bluesky/*.json     │
                                        │  quora/*.md         │
                                        └─────────────────────┘
```

### PHASE 2: POSTING (07:15 - 07:45)

```
Script daily_poster.py reads Queue/ and posts everywhere
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
        ▼                       ▼                       ▼
┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
│ WOOSOCIAL API   │   │ PLAYWRIGHT      │   │ LOGGING         │
│ (Auto - no GUI) │   │ (Browser - GUI) │   │                 │
│                 │   │                 │   │                 │
│ TikTok  ────────┤   │ Reddit ─────────┤   │ success/fail    │
│ Pinterest ──────┤   │ Bluesky ────────┤   │ per platform    │
│ IG Stories ─────┤   │ Quora ──────────┤   │                 │
│                 │   │                 │   │                 │
│ woopsocial_post │   │ reddit_post.py  │   │ Analytics/      │
│ .py             │   │ bluesky_post.py │   │ posting-logs/   │
│                 │   │ quora_post.py   │   │                 │
└─────────────────┘   └─────────────────┘   └─────────────────┘
```

### PHASE 3: MONITORING (07:45 - 07:55)

```
Script comment_monitor.py checks for notifications
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                       │
        ▼                       ▼                       ▼
┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
│ REDDIT CHECK    │   │ BLUESKY CHECK   │   │ QUORA CHECK     │
│                 │   │                 │   │                 │
│ Notifications   │   │ Notifications   │   │ Notifications   │
│ New comments    │   │ Replies/Likes   │   │ Votes/Answers   │
│ on our posts    │   │ on our posts    │   │                 │
└─────────────────┘   └─────────────────┘   └─────────────────┘
                                │
                                ▼
                  ┌─────────────────────────┐
                  │ Analytics/monitoring/   │
                  │ monitor-YYYY-MM-DD.jsonl│
                  └─────────────────────────┘
```

---

## ☀️ 08:00 — POSTING ONLY (`run.py --post`)

```
Separate from the full pipeline — posts queue content to all platforms
(same as Phase 2 above but standalone)
```

---

## 🕐 09:00 - 11:59 — DAYTIME ENGAGEMENT (Manual + Automated)

```
Each agent has its role during the core business hours:
```

| Time | Agent Who Activates | What They Do |
|------|-------------------|--------------|
| 09:00 | **Reddit-Agent** | Check r/Anxiety, r/selfhelp, r/mentalhealth for new posts to engage with |
| 09:30 | **Internet-Prospecting-Agent** | Scan forums, marketplaces for new listing opportunities |
| 10:00 | **Demand-Discovery-Agent** | Search Google Trends, Reddit, TikTok for rising question topics |
| 10:30 | **Competition-Mining-Agent** | Check competitor social feeds, product pages for changes |
| 11:00 | **Community-Manager-Agent** | Monitor Facebook Groups, Discord for anxiety/mental health discussions |
| 11:30 | **Social-Media-Agent** | Check all platforms for engagement, reply to comments |

---

## ⏰ 12:00 — FEEDBACK CYCLE (`run.py --feedback`)

```
┌─────────────────────────────────────────────────────────────────┐
│  WINDOWS TASK SCHEDULER fires: python Scripts/run.py --feedback│
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
```

```
┌──────────────────────────────────────────────────────────────────┐
│  STEP 1: comment_monitor.py --cycle                              │
│  [Reddit] → Check notifications + recent posts for new comments  │
│  [Bluesky] → Check notifications for replies/likes               │
│  [Quora] → Check notifications for votes/comments                │
└────────────────────────────────┬─────────────────────────────────┘
                                 │
                                 ▼
┌──────────────────────────────────────────────────────────────────┐
│  STEP 2: feedback_loop.py (analyze)                              │
│  Reads today's monitor-YYYY-MM-DD.jsonl                          │
│  Categorizes: pain points, questions, objections, language       │
└────────────────────────────────┬─────────────────────────────────┘
                                 │
                                 ▼
┌──────────────────────────────────────────────────────────────────┐
│  STEP 3: Route insights to agent memory                          │
│                                                                  │
│  ┌────────────────────┐    ┌─────────────────────────────────┐   │
│  │ PAIN POINTS        │───►│ Voice-of-Customer-Agent        │   │
│  │ OBJECTIONS         │───►│  memory.md updated with         │   │
│  └────────────────────┘    │  new insight brief              │   │
│                            └─────────────────────────────────┘   │
│  ┌────────────────────┐    ┌─────────────────────────────────┐   │
│  │ QUESTIONS          │───►│ Demand-Discovery-Agent          │   │
│  └────────────────────┘    │  memory.md updated              │   │
│                            └─────────────────────────────────┘   │
│  ┌────────────────────┐    ┌─────────────────────────────────┐   │
│  │ CONTENT GAPS       │───►│ Gap-Analysis-Agent             │   │
│  └────────────────────┘    │  memory.md updated              │   │
│                            └─────────────────────────────────┘   │
│  ┌────────────────────┐    ┌─────────────────────────────────┐   │
│  │ OPPORTUNITIES      │───►│ Product-Opportunity-Agent      │   │
│  └────────────────────┘    │  memory.md updated              │   │
│                            └─────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
                  ┌─────────────────────────────┐
                  │ Research/audience-insights/  │
                  │   aggregated-insights.json   │
                  │   insight-brief-*.md        │
                  │   reports/insights-*.md     │
                  └─────────────────────────────┘
```

---

## 🕐 13:00 - 17:00 — AFTERNOON RESEARCH & CREATION

```
Product Department Agents activate (the pipeline):
```

```
                         ┌─────────────────────┐
    Demand-Discovery ────►  "What are people    │
                         │   searching for?"    │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Competition-Mining ──►  "What are           │
                         │   competitors doing?"│
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Voice-of-Customer ───►  "What are customers │
                         │   saying?"           │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Gap-Analysis ────────►  "What's missing?"   │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Product-Opportunity─►  "What should we      │
                         │   build next?"       │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Product-Builder ─────►  "Build it"          │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Offer-Creation ──────►  "Package it as      │
                         │   an offer"          │
                         └─────────────────────┘
```

```
Content Research + Creation Agents activate (the content factory):
```

```
                         ┌─────────────────────┐
    Template-Mining ─────►  "What formats are   │
                         │   winning?"          │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Viral-Pattern ───────►  "What hooks/        │
                         │   structures work?"  │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Trend-Monitoring ───►  "What's trending     │
                         │   right now?"        │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Viral-Content-Gen ───►  "Generate 10 pieces │
                         │   of short-form"     │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    YouTube-Script ──────►  "Write 1-2 YT       │
                         │   scripts"           │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    KIE-Agent ───────────►  "Generate images &  │
                         │   videos for pins"   │
                         └─────────┬───────────┘
                                   │
                                   ▼
                         ┌─────────────────────┐
    Remotion-Agent ──────►  "Render programmatic│
                         │   video content"     │
                         └─────────────────────┘
```

---

## ⏰ 18:00 — EVENING POST CHECK (`run.py --post`)

```
Retry any posts that failed during the morning run.
Check queue for any remaining items.
```

---

## 🌙 19:00 - 21:00 — ANALYTICS & REPORTING

```
┌──────────────────────────────────────────────────────────────────┐
│  analytics.py --report                                           │
│                                                                  │
│  Reads:  Analytics/posting-logs/*.jsonl                          │
│          Analytics/monitoring/*.jsonl                             │
│                                                                  │
│  Produces: Analytics/content-performance.csv                     │
│            Analytics/experiment-log.csv                          │
└────────────────────────────────┬─────────────────────────────────┘
                                 │
                                 ▼
┌──────────────────────────────────────────────────────────────────┐
│  optimize.py --next                                             │
│                                                                  │
│  "If topic underperforms → reduce frequency"                    │
│  "If topic wins → expand variations"                            │
│  "If CTR low → test new hooks"                                  │
│  "If saves high → create more variations"                       │
└──────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌──────────────────────────────────────────────────────────────────┐
│  Daily-Report-Agent aggregates all data into:                   │
│  Dashboard/daily-report-YYYY-MM-DD.md                           │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🌃 21:00 - 23:59 — OVERNIGHT PREP

```
┌──────────────────────────────────────────────────────────────────┐
│  Overnight background collection (for next day's research)      │
│                                                                  │
│  research.py scans:                                              │
│    - Reddit (r/Anxiety, r/selfhelp)                              │
│    - Amazon reviews (competing products)                         │
│    - Google search trends                                        │
│    - YouTube comments on mental health content                   │
│                                                                  │
│  Feeds into: Research/evidence-store.json                        │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🧠 WHO ACTIVATES WHEN — CHEAT SHEET

```
TIME      AGENT                     ACTION                    TRIGGER
────      ───────────────────────── ────────────────────────  ─────────────
07:00     CEO-Agent                 Sets daily strategy       Scheduled
07:00     COO-Agent                 Initiates full pipeline   Scheduled
07:00     Strategy-Agent            Prioritizes day's offers  Scheduled
07:00     research.py               Collect evidence          run.py --loop
07:05     offer.py                  Build messaging           run.py --loop
07:10     engine.py                 Generate Day N queue      run.py --all
07:15     daily_poster.py           Post all platforms        run.py --all
07:15     woopsocial_post.py        Post TikTok/Pin/IG        daily_poster
07:25     reddit_post.py            Post Reddit               daily_poster
07:30     bluesky_post.py           Post Bluesky              daily_poster
07:35     quora_post.py             Post Quora                daily_poster
07:45     comment_monitor.py        Check notifications       run.py --all
08:00     daily_poster.py           Post (standalone)         Scheduled

09:00     Reddit-Agent              Engagement                Scheduled
09:30     Internet-Prospecting-Agent Scan opportunities       Scheduled
10:00     Demand-Discovery-Agent    Trend scan                Research time
10:30     Competition-Mining-Agent  Competitor check          Research time
11:00     Community-Manager-Agent   Community engagement      Scheduled
11:30     Social-Media-Agent        Platform check            Scheduled

12:00     comment_monitor.py        Monitor cycle             Scheduled
12:05     feedback_loop.py          Analyze + route insights  Scheduled
12:10     Voice-of-Customer-Agent   Receive insight brief     Feedback loop
12:10     Demand-Discovery-Agent    Receive questions         Feedback loop
12:10     Gap-Analysis-Agent        Receive gaps             Feedback loop
12:10     Product-Opportunity-Agent Receive opps             Feedback loop

13:00     Product Department (all 8) Pipeline research        Afternoon cycle
14:00     Content Research (3)      Template/pattern mining   Afternoon cycle
15:00     Content Creation (8)      Write/generate content    Content time
15:30     KIE-Agent                 Image generation          Content time
16:00     Remotion-Agent            Video generation          Content time
16:30     Creative-Agent            Visual assets             Content time

18:00     daily_poster.py           Retry failed posts        Scheduled

19:00     analytics.py              Performance tracking      Evening cycle
19:30     optimize.py               Optimization reco         Evening cycle
20:00     Daily-Report-Agent        Daily report              Evening cycle
20:30     Finance-Agent             Revenue tracking          Evening cycle

21:00     research.py               Overnight data collect    Background
22:00     Deep-Research-Agent       Trend forecasting         Background
23:00     Competitor-Intelligence    Silent monitoring         Background
```

---

## 🔄 THE CLOSED LOOP (Full 24h Cycle)

```
                          ┌───────────────────────┐
                          │   DAY N START (7am)   │
                          │   Generate Day N+1    │
                          └───────────┬───────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │   POST DAY N QUEUE    │
                          │   TikTok, Pinterest,  │
                          │   IG, Reddit, Bluesky,│
                          │   Quora               │
                          └───────────┬───────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │   AUDIENCE RESPONDS   │
                          │   Comments, questions, │
                          │   pain points, likes   │
                          └───────────┬───────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │  12PM FEEDBACK CYCLE  │
                          │  Comment Mining ──────┤
                          │  Analyze              │
                          │  Route to agents      │
                          └───────────┬───────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │  AFTERNOON RESEARCH   │
                          │  Product Dept finds   │
                          │  new opportunities    │
                          └───────────┬───────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │  CONTENT CREATION     │
                          │  Write scripts, make  │
                          │  pins, generate videos│
                          └───────────┬───────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │   EVENING ANALYTICS   │
                          │  What worked today?   │
                          │  Optimize for Day N+1 │
                          └───────────┬───────────┘
                                      │
                                      ▼
                          ┌───────────────────────┐
                          │   DAY N+1 (7am)       │ ◄──── LOOP REPEATS
                          └───────────────────────┘
```

---

## 📦 DELIVERABLES PER PHASE

| Phase | Time | Deliverable | Location |
|-------|------|------------|----------|
| Research | 07:00 | Evidence store update | `Research/evidence-store.json` |
| Offer | 07:05 | Offer docs, messaging | `Offer/` |
| Generation | 07:10 | Queue for Day N+1 | `Queue/DAY-N/` |
| Posting | 07:15 | Posts on all 6 platforms | Live platforms |
| Monitoring | 07:45 / 12:00 | Raw audience data | `Analytics/monitoring/` |
| Feedback | 12:05 | Insight briefs | `Research/audience-insights/` |
| Creation | 13:00-17:00 | New content drafts | `Content/` |
| Analytics | 19:00 | Performance CSV | `Analytics/content-performance.csv` |
| Optimization | 19:30 | Next actions | `Analytics/` |
| Report | 20:00 | Daily summary | `Dashboard/daily-report.md` |

---

## 🛠️ AUTOMATION SCHEDULE (Windows Task Scheduler)

| Time | Task Name | Command |
|------|-----------|---------|
| 07:00 | `Business-OS\Daily-Pipeline` | `python Scripts/run.py --all` |
| 08:00 | `Business-OS\Daily-Post` | `python Scripts/run.py --post` |
| 12:00 | `Business-OS\Daily-Monitor` | `python Scripts/run.py --feedback` |

> To register: Run `python Scripts/setup_scheduler.py` as Administrator

---

## ⚡ MANUAL COMMANDS

```
python Scripts/run.py --all           # Full day: generate → post → monitor
python Scripts/run.py --loop          # Research → Offer → Generate → Post → Monitor → Analytics
python Scripts/run.py --post          # Just post today's queue
python Scripts/run.py --post-only X   # Post single platform (tiktok, pinterest, reddit, etc.)
python Scripts/run.py --feedback      # Monitor → analyze → route insights
python Scripts/run.py --status        # Check everything
```

*See: `Dashboard/org-hierarchy.md` for the agent structure*
*See: `Dashboard/task-queue.md` for task tracking*
