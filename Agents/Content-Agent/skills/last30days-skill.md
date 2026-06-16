---
name: last30days-skill
origin: External — Community
source: https://github.com/mvanhorn/last30days-skill
reference: npx skills add mvanhorn/last30days-skill -g
purpose: Content ideation from social engagement signals, hook discovery from high-performing posts, real-world examples and evidence for content, trending topic briefs for timely content production
agent: Content-Agent
priority: high
---

# last30days-skill

> **Agent-Local Skill Definition** — last30days-skill mapped for Content-Agent operations.

## Purpose

As the Content-Agent, use last30days-skill to discover content ideas that are already validated by social engagement, find hooks and angles from high-performing Reddit posts and X threads, collect real-world examples and evidence from YouTube transcripts and GitHub discussions, and produce trending-topic content briefs that ride rising waves of attention.

## Workflow

1. **Content ideation** — run `npx skills invoke last30days-skill "<content niche>"` to surface what audiences are actively engaging with
2. **Hook discovery** — review "Best Takes" section of briefs for proven hook angles (humor, hot take, data point, story)
3. **Evidence collection** — extract real-world examples, quotes, case studies from YouTube transcripts and Reddit comment threads
4. **Trend brief production** — compile findings into timely content briefs for Content-Agent's editorial calendar
5. **Platform-specific adaptation** — use cross-source cluster merging to see how the same topic performs differently per platform
6. **Hook testing** — run competitor comparison queries to find engagement gaps Content-Agent can fill
7. **Lead magnet content** — use trending topics to inform lead magnet topics with proven audience interest

## Dependencies

- Brave Search API key (`BRAVE_API_KEY`)
- yt-dlp for YouTube content extraction
- Optional: OpenRouter API key for Perplexity Sonar depth

## Related Skills

- ECC: article-writing (turn trend briefs into full articles)
- ECC: content-engine (structure trend content for SEO and engagement)
- ECC: brand-voice (ensure trend-jacking content stays on-brand)
