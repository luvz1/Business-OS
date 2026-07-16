# Publishing

> **Purpose:** Unified publishing pipeline — schedule, execute, and verify all platform posts.
> **Owner:** Automation Agent
> **Status:** 🟡 Initialized

---

## Publishing Tools

| Tool | Use For | Status |
|------|---------|--------|
| WoopSocial MCP | TikTok, Instagram, Pinterest | ✅ Ready |
| Playwright MCP | Reddit, Quora, Medium | 🟡 Manual |
| **Buffer MCP** | **YouTube, Bluesky** | **✅ Ready** |
| Schedule Config | Cron triggers in `Schedule/` | 🟡 Needs setup |

## Publishing Pipeline

```
Content Queue → Platform-Specific Formatting → WoopSocial/Buffer/Playwright → Verification → Logs
```

## Directory Structure

| Directory | Purpose |
|-----------|---------|
| `WoopSocial/` | WoopSocial post definitions, account configs, delivery logs |
| `Buffer/` | Buffer MCP config, outbox processing, publishing workflows |
| `Playwright/` | Playwright browser scripts for manual platforms |
| `Schedule/` | Daily posting schedule configuration |
| `Logs/` | Publishing logs, success/failure tracking |
