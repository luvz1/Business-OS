# Hook-CTA-Specialist — Tools

> **Purpose:** Tools and capabilities available to the Hook-CTA-Specialist.
> **Owner:** Content-Agent (Strategy Director)

## File System

| Action | Scope | Description |
|--------|-------|-------------|
| Read intake/ | `Agents/Hook-CTA-Specialist/intake/` | Read incoming content briefs |
| Write output/ | `Agents/Hook-CTA-Specialist/output/` | Write completed hook/CTA script drafts |
| Read | `Memory/state/` | Consult persistent memory |
| Read | `Knowledge-Base/` | Access brand voice, hook formulas, platform rules |

## No External Tools

The Hook-CTA-Specialist operates exclusively through file system interaction. It does not use APIs, MCP servers, or external services directly. All content generation is performed by the specialist's language model capabilities.

## Communication

- **Input:** Content-Agent deposits `content_brief.json` or partial script in `intake/`
- **Output:** Specialist deposits `script_draft.json` with optimized hook/CTA in `output/`
- **Escalation:** Flag unclear CTAs in output metadata for Content-Agent review

## Dependencies

| Dependency | Purpose |
|------------|---------|
| Content-Agent | Provides validated content briefs |
| Memory/state/ | Persistent context and learned patterns |
| Knowledge-Base/ | Brand voice references, hook formulas |
