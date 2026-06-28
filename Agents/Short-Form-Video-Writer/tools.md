# Short-Form-Video-Writer — Tools

> **Purpose:** Tools and capabilities available to the Short-Form-Video-Writer.
> **Owner:** Content-Agent (Strategy Director)

## File System

| Action | Scope | Description |
|--------|-------|-------------|
| Read intake/ | `Agents/Short-Form-Video-Writer/intake/` | Read incoming content briefs |
| Write output/ | `Agents/Short-Form-Video-Writer/output/` | Write completed script drafts |
| Read | `Memory/state/` | Consult persistent memory |
| Read | `Knowledge-Base/` | Access brand voice, platform rules, references |

## No External Tools

The Short-Form-Video-Writer operates exclusively through file system interaction. It does not use APIs, MCP servers, or external services directly. All content generation is performed by the writer's language model capabilities.

## Communication

- **Input:** Content-Agent deposits `content_brief.json` in `intake/`
- **Output:** Writer deposits `script_draft.json` in `output/`
- **Escalation:** Flag issues in output metadata for Content-Agent review

## Dependencies

| Dependency | Purpose |
|------------|---------|
| Content-Agent | Provides validated content briefs |
| Memory/state/ | Persistent context and learned patterns |
| Knowledge-Base/ | Brand voice references, platform rules |
