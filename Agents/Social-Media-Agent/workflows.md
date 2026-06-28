# ⚙️ Social-Media-Agent — Workflows

---

## Workflow 1: Daily Social Media Posting

```
TRIGGER: Daily — Morning batch (8:00 AM), Afternoon batch (2:00 PM)
→ Step 1: Check content-posts.md for today's assigned posts
→ Step 2: For WoopSocial platforms (TikTok, Instagram, Facebook, Pinterest):
   → Format content with platform-native copy
   → Upload media if needed
   → Schedule post via WoopSocial API
→ Step 3: For Playwright platforms (Reddit, Bluesky, Quora, Medium):
   → Use saved sessions to log in
   → Submit post content
   → Verify successful submission
→ Step 4: Log all published posts in daily activity record
→ Step 5: Report status to Daily-Report-Agent
```

## Workflow 2: Content Repurposing

```
TRIGGER: When new blog post published by Content-Agent
→ Step 1: Read Content-Agent's latest blog post
→ Step 2: Extract key hook, statistics, and main points
→ Step 3: Adapt into carousel (5-7 slides with key takeaways)
→ Step 4: Create 2 quote cards (best stat + best quote)
→ Step 5: Write tweet thread (hook + 5-8 tweets)
→ Step 6: Write LinkedIn story post
→ Step 7: Schedule repurposed content across next 3 days
```

## Workflow 3: Trend Hijacking

```
TRIGGER: Daily at 12:00 PM
→ Step 1: WebSearch for trending topics in anxiety, mental health, self-improvement
→ Step 2: Check Reddit r/Anxiety and r/selfimprovement for hot posts
→ Step 3: Check Twitter/X trending for mental health topics
→ Step 4: Identify 2-3 trends where brand can add value
→ Step 5: Create trend-responsive post content
→ Step 6: Publish within 2 hours of trend detection
```

## Workflow 4: Engagement

```
TRIGGER: After each posting session
→ Step 1: Log into each platform with recent posts
→ Step 2: Read and respond to all new comments
→ Step 3: Reply to DMs and mentions
→ Step 4: Engage with 5-10 relevant posts from other creators
→ Step 5: Document engagement activity
```

## Collaboration

| Agent | Handoff |
|-------|---------|
| **Content-Agent** | Receives blog posts → returns social snippets |
| **Video Content Agent** | Receives videos → publishes to TikTok/Instagram/Reels |
| **Community Manager Agent** | Coordinates community engagement overlap |
| **Ads-Agent** | Coordinates paid promotion of top organic posts |
