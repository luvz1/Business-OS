# 📊 Social-Intelligence-Agent — Workflows

> **Purpose:** Standard operating procedures for social media intelligence
> **Owner:** Social-Intelligence-Agent

---

## Workflow 1: Profile & Brand Analysis

**Trigger:** Operator request or weekly scheduled intelligence sweep
**Success Criteria:** Comprehensive profile analysis with actionable recommendations

### Steps

1. **Identify Target** — Receive profile/brand name from operator or Marketing-Agent
2. **Select Platform** — Determine which platform(s) to analyze (Instagram, LinkedIn, TikTok, X, Facebook)
3. **Run Analysis** — Call `analyze_profile` with target profile info
4. **Contextualize** — Cross-reference results with Research-Agent data, industry benchmarks
5. **Score Engagement** — If profile data includes posts, call `score_engagement` for depth analysis
6. **Draft Report** — Structure findings with executive summary, data, recommendations
7. **Store in Memory** — Log analysis in memory.md profile registry
8. **Deliver** — Send report to requesting agent (Marketing-Agent, Content-Agent) or operator

**Output Template:**
```markdown
# Social Profile Analysis: [Brand/Profile]

## Platform: [Platform]
## Date: [Date]

### Profile Overview
- Follower count, posting frequency, content mix
- Account type, verification status, link in bio

### Content Themes
- Top 3 content categories
- Content format breakdown (photo/video/text/carousel)
- Posting cadence and timing patterns

### Engagement Analysis
- Average engagement rate
- Best-performing content characteristics
- Posting time effectiveness

### Audience Indicators
- Follower growth trajectory
- Demographic signals
- Community engagement patterns

### Competitive Context
- Comparison to industry benchmarks
- Relative positioning

### Recommendations
- 3-5 specific, actionable growth recommendations
```

---

## Workflow 2: Weekly Trend Monitoring

**Trigger:** Every Monday at 09:00 (scheduled)
**Success Criteria:** Trend brief delivered to Content-Agent and Marketing-Agent

### Steps

1. **Multi-Platform Scan** — Call `detect_trends` across relevant niches/topics
2. **Cross-Reference** — Check if trends appear on ≥2 platforms (confirms significance)
3. **Velocity Assessment** — Determine how fast each trend is growing
4. **Relevance Filter** — Score each trend against business niche and brand voice
5. **Opportunity Ranking** — Rank trends by actionability (1-5 scale)
6. **Draft Trend Brief** — Executive summary with top 3-5 trends
7. **Store in Memory** — Log in trend detection log
8. **Deliver** — Send to Content-Agent (topic ideas) and Marketing-Agent (campaign opportunities)
9. **Monitor** — Set `detect_trends` watch for next 7 days

**Trend Brief Template:**
```markdown
# Weekly Trend Brief: [Week of Date]

## Top Trends
1. [Trend Name] — Velocity: [Fast/Medium/Slow] — Platforms: [Platforms]
   Relevance Score: [1-5]
   Why It Matters: [Brief description]
   Action: [Suggested content/campaign approach]

2. ...

## Emerging Signals
- [Signal 1] — Not yet mainstream, monitor closely
- [Signal 2] — Niche but growing

## Declining Topics
- [Topic] — Decreasing traction, consider sunsetting content

## Quick Wins
- [Immediate opportunity]
```

---

## Workflow 3: Hashtag Research & Optimization

**Trigger:** Content-Agent request or new content campaign
**Success Criteria:** Platform-optimized hashtag sets delivered

### Steps

1. **Receive Brief** — Topic, platform, content type from Content-Agent or Marketing-Agent
2. **Research Core Tags** — Call `research_hashtags` with topic keywords
3. **Analyze Results** — Parse popularity scores, related tags, niche classification
4. **Build Recommendation Set** — Tiered recommendation:
   - 2 high-volume tags (broad reach)
   - 3 medium-volume tags (targeted)
   - 1 niche tag (high relevance, lower competition)
5. **Platform-Specific Tuning** — Adjust for platform-specific hashtag behavior
6. **Log in Memory** — Store research in hashtag archive
7. **Deliver** — Send recommended sets to Content-Agent or Marketing-Agent
8. **Track Performance** — Follow up with engagement data if available

---

## Workflow 4: Competitive Social Intelligence

**Trigger:** Operator request, new competitor identified, or monthly competitive review
**Success Criteria:** Competitive landscape report with positioning insights

### Steps

1. **Identify Competitors** — From Research-Agent competitor database or operator
2. **Gather Profiles** — Find competitor social profiles across platforms
3. **Profile Analysis** — Run `analyze_profile` for each competitor on each platform
4. **Engagement Comparison** — Run `score_engagement` to compare effectiveness
5. **Content Gap Analysis** — Identify what competitors are doing that we aren't
6. **Trend Overlap** — Check if competitor trending topics overlap with our content
7. **Draft Competitive Report** — Structured comparison with recommendations
8. **Store in Memory** — Log analysis
9. **Deliver** — Send to Marketing-Agent, Content-Agent, and Product-Agent

---

## Collaboration

| Agent | What We Provide | What We Receive |
|---|---|---|
| **Marketing-Agent** | Social intelligence for campaigns, audience insights, competitive data | Campaign briefs, target audiences |
| **Content-Agent** | Trend data, hashtag research, content gap analysis | Topic needs, content performance data |
| **Reddit-Agent** | Cross-platform trend signals | Reddit-specific community intelligence |
| **Research-Agent** | Social competitive intelligence | Market research, competitor profiles |
| **Analytics-Agent** | Social KPIs for dashboards | Performance tracking frameworks |
| **Creative-Agent** | Trending format/visual insights | Visual content performance data |

---

*Last updated: 2026-06-16*
