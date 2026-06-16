# 📝 Content-System — Automations

---

## 1. Automation Inventory

| Automation | Trigger | Action | Frequency |
|---|---|---|---|
| **Content Calendar Generation** | Weekly schedule | Auto-generate weekly content calendar from backlog + priorities | Weekly |
| **SEO Content Brief Generation** | Topic selected | Auto-research keywords, SERP, competitors → produce content brief | On-demand |
| **Repurposing Pipeline** | Content published | Auto-convert to 3+ formats (social, email, video, audio) | Per asset |
| **Social Media Batch Scheduling** | Content pool ready | Auto-format and schedule posts per platform cadence | Daily |
| **Hook A/B Testing** | New content created | Auto-post hook variants, track engagement, select winner | Weekly |
| **Performance Monitoring** | Continuous | Auto-track content KPIs, detect drops, trigger alerts | Hourly |
| **SEO Rank Tracking** | Daily schedule | Auto-check keyword positions, compare to competitors, report changes | Daily |
| **Content Freshness Audit** | Monthly schedule | Auto-scan content library for stale/outdated content, flag for refresh | Monthly |
| **Lead Magnet Refresh** | Conversion drops >30% | Auto-trigger content refresh and A/B test of new version | As triggered |
| **Viral Detection** | Continuous | Auto-detect viral content signals, trigger amplification sequence | Real-time |
| **Brand Voice Check** | Content about to publish | Auto-scan against brand voice guidelines, flag violations | Per publish |

---

## 2. Automated Workflow Chains

### Content Production Pipeline

```
Topic Selected (Research-Agent / Calendar)
        │
    Auto-SERP Analysis (keywords, intent, competitors)
        │
    Auto-Generate Content Brief (structure, keywords, length)
        │
    Content Written (human or AI-assisted)
        │
    Auto-QA: Readability, SEO Score, Brand Voice, Plagiarism Check
        │
    Pass? ─── No ───→ Flag for human review
        │
       Yes
        │
    Auto-Format: Meta, Schema, Images, Internal Links
        │
    Schedule in Calendar (auto)
        │
    Distribution Triggers: Social + Email + Syndication
        │
    Initiate Repurposing Pipeline
```

### Repurposing Automation

```
Pillar Content Published
        │
    Auto-Extract: Key insights, quotes, statistics, frameworks
        │
    Format Mapping (based on performance data):
    → Twitter/X thread (7-15 tweets)
    → LinkedIn post (300-500 words + carousel)
    → Instagram Reel script (30-60 sec)
    → Email newsletter excerpt (200-300 words)
    → YouTube short script (60 sec)
    → Podcast episode outline (if applicable)
        │
    Draft Each Variant (template-based)
        │
    Schedule Across Calendar (auto-spaced 2-5 days apart)
        │
    Track Performance Per Format
```

---

## 3. Cross-System Automation Triggers

| Source System | Trigger Event | Action in Content-System |
|---|---|---|
| **Research-Agent** | New trend/keyword report | Generate content brief for high-opportunity topics |
| **Lead-Gen-System** | Lead magnet conversion drops | Trigger content refresh and A/B test |
| **Sales-System** | Deal feedback reveals content gap | Create content to address gap |
| **Distribution-System** | Low engagement on specific format | Adjust content strategy, create more/less of that format |
| **Analytics-System** | Content performance below threshold | Initiate performance review and optimization |
| **Automation-System** | Schedule check | Verify content pipeline is on track for publishing deadlines |

---

## 4. Scheduled Jobs

| Job | Schedule | Description |
|---|---|---|
| SEO Rank Check | Daily 8:00 AM | Check keyword positions, alert on drops |
| Content Performance Update | Daily 10:00 AM | Update all content KPIs from analytics |
| Repurposing Pipeline | Per content publish | Auto-convert and schedule repurposed assets |
| Social Media Batch | Daily 9:00 AM | Format and schedule next day's social content |
| Editorial Calendar Sync | Weekly Monday 8:00 AM | Generate weekly calendar from backlog |
| Hook Database Update | Weekly Friday 4:00 PM | Analyze past week's hook performance |
| Content Freshness Audit | Monthly 1st | Flag outdated content for refresh |
| Brand Voice Check | Per publish | Automated scan before publishing |

---

## 5. Error Handling

| Error Pattern | Detection | Auto-Recovery | Escalation |
|---|---|---|---|
| SEO ranking collapse | Daily rank check | Flag for content refresh, notify operator | Alert if >30% drop |
| Content quality flagged | Pre-publish QA | Hold from publishing, flag for human review | Operator notified |
| Publishing platform failure | Post-attempt error | Queue content, retry with escalating backoff | Alert after 3 failures |
| Plagiarism detected | Automated scan | Block publishing, flag for investigation | Immediate operator alert |
| Brand voice violation | Auto-scan | Tag for review, require human approval | Flag to operator |
