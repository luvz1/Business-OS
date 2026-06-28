# Reddit Division — Memory

> **Purpose:** Persistent context and learned information for the Reddit Division.
> **Owner:** Marketing Architecture

---

## Architecture Context

- Reddit Division is a **Marketing division**, not an agent directory under `Agents/`.
- It lives at `Marketing/divisions/reddit/` alongside the PDE package structure.
- It enriches PDE PlatformDecisions with Reddit-specific strategy — it does NOT generate content.
- The output (`reddit_content_brief.json`) feeds into the Content-Agent pipeline.
- Import chain: `Marketing.pde` → `Marketing/divisions/reddit/agent.py` → `Scripts.platform_rules`

## Known Design Decisions

| Decision | Rationale | Date |
|----------|-----------|------|
| Division is a Python module, not a Claude Code agent | The Reddit Division runs autonomously via CLI — it does not need a Claude-level agent persona | 2026-06-26 |
| Content type is the primary branching dimension | Subreddit suggestions, post types, flairs, and engagement strategies all branch on content_type first | 2026-06-26 |
| No LLM dependency for strategy generation | All Reddit strategy data is hardcoded lookup tables (deterministic, zero API cost) | 2026-06-26 |
| Placeholder patterns in subreddit templates | `<topic>` and `<product>` in subreddit names get resolved at runtime — keeps data DRY | 2026-06-26 |
| PDE import is optional (try/except) | Division can operate with a pre-loaded PlatformDecision even if PDE is not importable | 2026-06-26 |

## Subreddit Template Patterns

Subreddit names use placeholder syntax resolved at runtime:
- `<topic>` → replaced with `topic.lower().replace(" ", "")` — e.g., "Second Brain" → "secondbrain"
- `<product>` → replaced with `product_name.lower().replace(" ", "")` — e.g., "NotionBrain" → "notionbrain"

## Content Type Map

| Content Type | Primary Subreddit Pattern | Post Type | Engagement Goal |
|-------------|--------------------------|-----------|-----------------|
| discovery | r/learn<topic>, r/explainlikeimfive | text | Discussion and questions |
| education | r/<topic>, r/learn<topic>, r/howto | text | Saves and follow-up questions |
| product | r/<topic>, r/SideProject, r/SaaS | mixed | Clicked-through and trial signups |
| trust | r/<topic>, r/<niche>community | text | Community building and long-term trust |
| entertainment | r/<topic>memes, r/interestingasfuck | image_video | Shares and upvotes |
| community | r/<topic>, r/<industry> | text | Comment volume and participation |

## Posting Times

- **Weekdays**: 07:00 ET, 12:00 ET, 17:00 ET
- **Weekends**: 09:00 ET, 14:00 ET, 20:00 ET

## Reddit Community Rules

These are critical — non-compliance destroys credibility:
1. Read and follow each subreddit's rules before posting
2. Self-promotion must stay within 10% of total activity (reddit-wide rule)
3. Be transparent about affiliation — no astroturfing
4. Engage authentically in comments — redditors can spot marketing speak
5. Never delete a post that gains traction — let it ride
6. Do not post the same content to multiple subreddits simultaneously

## Title Guidelines (Hard Constraints)

- Max 300 characters
- Front-load key hook in first 60 characters
- Avoid ALL CAPS and clickbait
- No emoji in serious subreddits
- Question format works best for educational/community content

## Contract Compliance

Output brief contract (Contract 6 in CONTRACT-AUDIT.md) — 16 required properties:
- brief_id, created_at, source, platform, format, content_type, content_angle, core_angle, key_points, hook_direction, cta, cta_intent, target_audience, tone, distribution_strategy, reddit_strategy

`reddit_strategy` sub-object (8 required sub-properties):
- suggested_subreddits, post_type_guide, suggested_flairs, best_posting_times, title_guidelines, community_guidelines, engagement_strategy, flair_recommendations
