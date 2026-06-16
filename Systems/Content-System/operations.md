# ✍️ Content-System — Operations & Protocols

> **System ID:** CE-01 · **Business-OS Layer:** Content Production  
> **Derived From:** `Systems/content-engine.md` (merged into subdirectory)

---

## 1. Ideation & Planning

```
1. TRIGGER: Weekly planning cycle / campaign request / trend signal
2. RESEARCH:
   ├── Keyword analysis (volume, difficulty, intent)
   ├── Competitor content audit (gaps, opportunities)
   ├── Customer question analysis (forums, support, social)
   └── Trend monitoring (industry news, platform trends)
3. PRIORITIZE:
   ├── Score by: search volume × relevance × conversion potential
   ├── Map to funnel stage: TOF / MOF / BOF
   └── Assign content format: blog, video, infographic, email, social
4. SCHEDULE:
   ├── Add to editorial calendar with publish date
   ├── Assign writer / designer / reviewer
   └── Set milestone deadlines (draft, review, final, publish)
```

## 2. Content Production Pipeline

```
1. BRIEF:
   ├── Topic, target keyword, word count, format
   ├── Key points, angle, CTA
   ├── Sources to reference, examples to include
   └── SEO requirements (meta title, description, headings)
2. DRAFT:
   ├── Write first draft following brief
   ├── Include: headings, subheadings, bullet points, tables
   ├── Optimize: keyword density, readability, internal links
   └── Length: meet or exceed brief spec
3. REVIEW:
   ├── Quality check: accuracy, completeness, brand voice
   ├── SEO check: keyword usage, meta, URL slug
   ├── Legal check: claims, citations, disclosures
   └── Edit: grammar, flow, formatting, CTAs
4. APPROVE:
   ├── Final read by responsible party
   ├── Sign-off on content + metadata
   └── Schedule or queue for publishing
5. PUBLISH:
   ├── Upload to platform (CMS, video host, email tool)
   ├── Apply: featured image, tags, categories, schema
   ├── Set: publish date, author, canonical URL
   └── Brief marketing: notify for distribution
```

## 3. Content Repurposing

```
1. SOURCE IDENTIFICATION:
   ├── Top-performing content (past 30-90 days)
   ├── Evergreen content needing refresh
   └── Multi-format compatible topics
2. FORMAT MAPPING:
   ├── Blog post → LinkedIn carousel + tweet thread + email
   ├── Video → Reels clip + audiogram + blog transcript
   ├── Podcast → Show notes + social snippets + YouTube video
   └── Webinar → Blog series + infographic + email sequence
3. TRANSFORM:
   ├── Extract key points for each format
   ├── Resize/recut media for platform specs
   ├── Rewrite caption/headline for platform voice
   └── Add format-specific elements (hashtags, CTAs, thumbnails)
4. DISTRIBUTE:
   ├── Route to Distribution System for scheduling
   ├── Tag with original source content ID
   └── Set freshness rules (no same content same platform within 30d)
```

## 4. Content Asset Schema

```json
{
  "content": {
    "id": "uuid",
    "title": "string",
    "type": "blog | video | email | social | infographic | podcast",
    "format": "long-form | short-form | carousel | reel | story",
    "status": "idea | briefed | drafted | reviewed | approved | published | archived",
    "primaryKeyword": "string",
    "seoScore": "integer (0-100)",
    "targetFunnelStage": "tof | mof | bof",
    "wordCount": "integer",
    "publishDate": "timestamp",
    "author": "string",
    "brandVoice": "string",
    "sourceContentId": "uuid (if repurposed)",
    "performance": {
      "views": "integer",
      "engagementRate": "float",
      "conversionRate": "float",
      "avgTimeOnPage": "seconds"
    }
  }
}
```

## 5. Automation Integration

| Automation | Trigger | Schedule | Status |
|------------|---------|----------|--------|
| SEO metadata generation | Content finalized | Real-time | ✅ Active |
| Internal linking suggestions | Content published | Real-time | ✅ Active |
| Editorial calendar reminders | Milestone deadlines | Daily | ✅ Active |
| Content repurposing pipeline | Top performer detected | Weekly | ✅ Active |
| Competitor content tracking | Weekly scan | Weekly | ✅ Active |
| Keyword rank monitoring | Daily check | Daily | ✅ Active |
| Content refresh alerts | 6 months since publish | Monthly | ✅ Active |

## 6. Escalation Paths

| Scenario | Detection | Auto-Response | Escalate To |
|----------|-----------|---------------|-------------|
| Plagiarism detected | Copyscape / GPT | Flag content, block publish | Content-Agent |
| SEO score below threshold | On-page checker | Flag for re-optimization | Content-Agent |
| Publishing API failure | Automation health | Queue, retry, notify | Automation System |
| Brand voice drift | Style checker | Flag deviations | Content-Agent |
| Content performance >3σ below mean | Analytics | Flag for review | Marketing |

## 7. Quality Gates

| Gate | Check | Action on Failure |
|------|-------|-------------------|
| Plagiarism scan | <5% match | Rewrite flagged sections |
| Readability score | Grade 8 or below | Simplify language |
| SEO score | ≥70/100 | Re-optimize before publish |
| Brand voice consistency | Style guide match | Edit tone/reset |
| Factual accuracy | Sources verified | Add citations or correct |
| CTA clarity | Single clear action | Rewrite CTA |
