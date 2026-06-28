# 🛠️ Publishing Agent — Tools

> **Purpose:** Declared tools, APIs, and systems available to the Publishing Agent.
> **Owner:** Infrastructure-Agent

---

## MCP Servers

| Server | Purpose |
|--------|---------|
| WoopSocial | Social media publishing (TikTok, Instagram, Pinterest) via `posts_create` |
| Playwright | Browser automation for Reddit, Bluesky, Quora posting |

## Direct Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Runtime |
| playwright | 1.50+ | Browser automation for publishing |
| python-dotenv | 1.0+ | Environment management |
| requests | 2.32+ | HTTP fallback (if needed) |

## Publisher Modules

| Module | Method | Platforms | Dependency |
|--------|--------|-----------|------------|
| `modules/publishers/woopsocial.py` | WoopSocial API | tiktok, instagram, pinterest | WoopSocial MCP |
| `modules/publishers/browser_reddit.py` | Playwright | reddit | Playwright |
| `modules/publishers/browser_bluesky.py` | Playwright | bluesky | Playwright |
| `modules/publishers/browser_quora.py` | Playwright | quora | Playwright |
| `modules/publishers/medium_api.py` | REST API | medium | Not yet implemented |
| `modules/publishers/youtube_api.py` | YouTube Data API | youtube | Not yet implemented |
| `modules/publishers/twitter_api.py` | X API | x_twitter | Not yet implemented |

## State Files

| File | Format | Purpose |
|------|--------|---------|
| `state/cycles.jsonl` | JSONL | Cycle completion tracking |
| `state/publish-log.jsonl` | JSONL | Publish result log |
| `state/browser_state/` | Directory | Persistent browser auth state |
