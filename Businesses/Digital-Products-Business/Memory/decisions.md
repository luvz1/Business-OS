# Architectural Decisions

> **Purpose:** Record of architectural and strategic decisions for the Digital-Products-Business.
> **Last Updated:** 2026-06-22

---

## ADR-001: Platform Isolation

**Date:** 2026-06-22
**Status:** Accepted
**Context:** The business needs clear platform-specific strategies to effectively target different audiences across channels.
**Decision:** Each platform (TikTok, Instagram, Pinterest, Reddit, Quora, Bluesky, Medium) has its own directory under Marketing/ with a dedicated strategy.md file.
**Consequences:** Content must be platform-adapted, not copied. More management overhead but higher engagement per platform.

## ADR-002: WoopSocial as Primary Publishing Tool

**Date:** 2026-06-22
**Status:** Accepted
**Context:** Need a unified publishing interface for social platforms.
**Decision:** WoopSocial MCP handles TikTok, Instagram, Pinterest. Playwright MCP handles Reddit, Quora, Bluesky, Medium (platforms without WoopSocial support).
**Consequences:** Two publishing paths to maintain. WoopSocial provides scheduling and analytics; Playwright is manual/scripted.

## ADR-003: engine.py Deprecated

**Date:** 2026-06-22
**Status:** Accepted
**Context:** engine.py has a 56.5% fabricated content contamination rate — unreliable for production.
**Decision:** Engine.py is disabled. Both orchestrators (Systems/Execution-Engine/orchestrator.py and Scripts/run.py) need to be replaced or bypassed. Content generation will use direct MCP tool calls.
**Consequences:** No content generation pipeline exists until a replacement is built. Immediate blocker.
