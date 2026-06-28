# 📊 Social Intelligence Skill

> **Purpose:** Cross-platform social media analytics using the Social Analytics MCP
> **Owner:** Social-Intelligence-Agent

---

## 1. Overview

The Social Intelligence skill provides real-time social media analytics across major platforms (Instagram, LinkedIn, TikTok, X, Facebook). It enables profile analysis, engagement scoring, trend detection, and hashtag research — delivering actionable social intelligence for marketing, content, and strategy decisions.

## 2. Tools & Dependencies

| Tool | Source | Purpose |
|---|---|---|
| `analyze_profile` | Social Analytics MCP | Profile & brand analysis |
| `score_engagement` | Social Analytics MCP | Engagement scoring & benchmarking |
| `detect_trends` | Social Analytics MCP | Trend detection & monitoring |
| `research_hashtags` | Social Analytics MCP | Hashtag research & recommendations |
| WebSearch | Built-in | Platform research, benchmarks |
| WebFetch | Built-in | Deep-dive competitor content |

## 3. Agent Mapping

| Agent | Access | Use Case |
|---|---|---|
| **Social-Intelligence-Agent** | ✅ Primary | Social intelligence workflows |
| **Marketing-Agent** | ✅ Recommended | Campaign intelligence, audience insights |
| **Content-Agent** | ✅ Recommended | Trend-informed content strategy |
| **Reddit-Agent** | ✅ Optional | Cross-platform trend cross-reference |

## 4. Skills

### 4.1 Profile Analysis

Analyze any public social media profile for posting patterns, content themes, audience indicators, and growth recommendations.

**Usage:** `Run analyze_profile with target [platform] [profile handle/URL]`

### 4.2 Engagement Scoring

Score social media engagement rates, benchmark against industry averages, and identify content effectiveness patterns.

**Usage:** `Run score_engagement with target [platform] [profile handle/URL]`

### 4.3 Trend Detection

Detect emerging trends, viral content patterns, and sentiment shifts across platforms.

**Usage:** `Run detect_trends to find trending topics in [topic/niche/industry]`

### 4.4 Hashtag Research

Research hashtag effectiveness with popularity estimates, related tags, and tiered recommendations.

**Usage:** `Run research_hashtags for [topic] on [platform]`

## 5. Configuration

| Variable | Required | Source |
|---|---|---|
| `SOCIAL_ANALYTICS_API_KEY` | Yes | social.ezbizservices.com/signup (free: 10 requests/month) |

## 6. Rate Limits

| Tier | Requests/Month | Cost |
|---|---|---|
| Free | 10 | $0 |
| Starter | 200 | $19/mo |
| Pro | 1,000 | $49/mo |
| Business | 5,000 | $99/mo |

---

*Skill version: 1.0.0 · Last updated: 2026-06-16*
