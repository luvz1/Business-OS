# Reddit Agent — Workflows

> **Purpose:** Standard operating workflows for Reddit engagement.
> **Owner:** Reddit-Agent

---

## Workflow 1: Content Posting

1. Research trending topics in target subreddits via Firecrawl
2. Draft value-first post (200-500 words, no direct links)
3. Open Reddit via Playwright and log in
4. Post to appropriate subreddit with relevant flair
5. Monitor first 2 hours for engagement; reply to comments
6. Log post performance in Analytics/content-memory.json

## Workflow 2: Community Monitoring

1. Scan target subreddits for questions related to anxiety, mental wellness, productivity
2. Identify high-value questions with low existing answers
3. Draft detailed, helpful comments (100-300 words)
4. Post via Playwright — link in bio only, never direct links
5. Track which questions drive profile visits
6. Report trending topics to Intelligence-Agent
