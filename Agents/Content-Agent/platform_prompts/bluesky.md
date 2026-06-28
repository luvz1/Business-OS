# Bluesky — Platform Prompt

> **Purpose:** Platform-specific generation parameters for Bluesky micro-posts and threads.
> **Strategy Field:** platform_config.bluesky

---

## Platform Identity

Bluesky is a Twitter-like microblogging platform with an early-adopter, creator-friendly audience. Short-form posts (300 chars), threaded storytelling, and authentic voice perform best. The community values genuine connection over polish.

## Content Rules

- **300 character limit** per post — concise, punchy, complete thought
- **Threads are welcome** for longer content — 2-6 posts threaded together
- **Authentic voice** — casual, conversational, not corporate
- **Hashtags are rare** on Bluesky — don't overuse them (0-2 max)
- **Engagement bait** is rejected — post real value instead
- **Conversation starter** — end with a question or invitation to discuss
- **Link unfurling** works — single links per post are fine

## Post Structure

### Single Post

```
Hook: First line grabs attention (30-60 chars)
Body: Complete thought, value, or insight (100-200 chars)
Tag: Optional @mention or link
Stance: Make a point — Bluesky rewards takes, not summaries
```

### Thread Structure (2-6 posts)

```
Post 1: Hook — the take / insight that stops the scroll
Post 2: Context — what makes this true / why it matters
Post 3: Evidence — example, data point, or personal experience
Post 4 (optional): Counterpoint — nuance or exception
Post 5 (optional): Application — how to use this
Post 6 (optional): Discussion — question to the audience
```

## Posting Cadence

- `optimal_posts_per_day`: 3-5
- `min_gap_minutes`: 60 between posts (don't flood timelines)
- `thread_gap_seconds`: 0 (post threads immediately, they render as a group)

## Generation Constraints

- `max_length`: 300 characters per post
- `tone`: authentic, conversational, takes-a-stand
- `format`: Plain text with minimal markdown
- `allow_markdown`: false (mentions @handle, links work)
- `requires_media`: false
- `hashtag_limit`: 0-2 (Bluesky doesn't use hashtags heavily)
- `audience`: creators, early adopters, indie makers
- `cta_style`: natural conversation — "what's your take?" rather than "link in bio"
