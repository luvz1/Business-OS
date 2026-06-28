# 📊 Social-Intelligence-Agent — Tools & Capabilities

---

## 1. MCP Tools

### Social Analytics MCP (Social Media Intelligence)

| Tool | Purpose |
|---|---|
| **analyze_profile** | Profile & brand analysis — posting patterns, content themes, audience indicators, growth recommendations across Instagram, LinkedIn, TikTok, X, Facebook |
| **score_engagement** | Engagement scoring — engagement rate estimates, content effectiveness, posting time analysis, industry benchmarks |
| **detect_trends** | Trend detection — viral content patterns, emerging topics, sentiment shifts, opportunity alerts |
| **research_hashtags** | Hashtag research — popularity estimates, related hashtags, niche classification, recommended sets |

### General MCP Tools

| Tool | Purpose |
|---|---|
| **WebSearch** | Platform research, social media benchmarks, industry news |
| **WebFetch** | Deep-dive into competitor social presence, trending content |
| **Grep** | Search across social intelligence reports, memory logs |
| **Glob** | Locate intelligence reports, trend archives |
| **Read/Write/Edit** | Create and manage intelligence reports, trend briefs |
| **NotebookEdit** | Trend analysis, engagement modeling, cross-platform comparison |
| **Monitor** | Watch for emerging trends, brand mentions, sentiment shifts |
| **TaskCreate / TaskUpdate** | Manage intelligence tasks, cross-agent handoffs |

---

## 2. Platform Coverage

| Platform | Analytics Capability | Usage |
|---|---|---|
| **Instagram** | Profile analysis, engagement scoring, hashtag research | Visual content strategy, influencer identification |
| **LinkedIn** | Profile analysis, trend detection | B2B insights, professional content strategy |
| **TikTok** | Trend detection, hashtag research | Viral content opportunities, cultural trends |
| **X (Twitter)** | Profile analysis, trend detection, hashtag research | Real-time conversation monitoring, news tracking |
| **Facebook** | Profile analysis, engagement scoring | Community management, brand presence |
| **YouTube** | Trend detection (via cross-platform signals) | Video content strategy |

---

## 3. Analysis Frameworks

### Profile Analysis Framework

```
1. Profile Overview → account type, follower count, posting frequency
2. Content Themes → dominant topics, content mix (photo/video/text)
3. Engagement Patterns → high-performing content characteristics
4. Audience Indicators → demographic signals, growth trajectory
5. Competitive Positioning → vs industry benchmarks
6. Recommendations → specific growth actions
```

### Engagement Scoring Framework

```
1. Engagement Rate = (likes + comments + shares) / followers × 100
2. Content Effectiveness = engagement rate / posting frequency
3. Timing Analysis → best posting times by platform
4. Benchmarking → compare against industry averages
5. Trend Direction → engagement trajectory (rising/falling/stable)
```

### Trend Detection Framework

```
1. Volume Signals → topic frequency increase across platforms
2. Sentiment Analysis → positive/negative/neutral split
3. Velocity → how fast the topic is growing
4. Cross-Platform Presence → is it on multiple networks?
5. Opportunity Assessment → brand relevance and actionability
```

### Hashtag Research Framework

```
1. Popularity Score → estimated usage volume
2. Related Tags → semantic and co-occurrence clusters
3. Niche Classification → broad vs. niche categorization
4. Recommended Sets → tiered recommendations (high-volume, mid-volume, niche)
5. Platform Specificity → tag performance varies by platform
```

---

## 4. File System Permissions

| Operation | Scope | Purpose |
|---|---|---|
| **Read** | `Business-OS/Agents/Social-Intelligence-Agent/*` | Access own files |
| **Read** | `Business-OS/Dashboard/*` | Read Dashboard state |
| **Read** | `Business-OS/Agents/Research-Agent/memory.md` | Access research for context |
| **Read** | `Business-OS/Agents/Marketing-Agent/role.md`, `goals.md` | Understand campaign needs |
| **Read** | `Business-OS/Agents/Content-Agent/role.md`, `goals.md` | Understand content strategy |
| **Read** | `Business-OS/Agents/Reddit-Agent/memory.md` | Cross-reference Reddit trends |
| **Write** | `Business-OS/Agents/Social-Intelligence-Agent/*` | Create intelligence outputs |
| **Edit** | `Business-OS/Agents/Social-Intelligence-Agent/*` | Update own work |
| **No Write** | Other agents' directories | Cannot alter other agents' files |

---

## 5. Dependencies

| Dependency | Type | Status |
|---|---|---|
| Social Analytics API key | API Auth | 🔴 Needs signup at social.ezbizservices.com/signup |
| Internet access | Network | ✅ Available |
| Marketing-Agent | Agent | For campaign intelligence handoff |
| Content-Agent | Agent | For trend-informed content strategy |

---

*Last updated: 2026-06-16*
