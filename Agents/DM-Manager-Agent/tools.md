# DM Manager Agent — Tools

## MCP Tools

| Tool | Purpose |
|------|---------|
| WebSearch | Research DM best practices, outreach templates, platform DM limits |
| WebFetch | Study competitor DM strategies, social platform DM documentation |
| Read | Review audience personas, brand voice guidelines, campaign briefs |
| Write | Create message templates, DM sequences, outreach scripts |
| Edit | Refine messages, update performance tracking |
| Glob | Browse campaign files, lead tracking, Assets/Hooks/ for DM adaptations |
| Grep | Search message templates by platform, audience segment, campaign type |

## File System Access

| Path | Access | Purpose |
|------|--------|---------|
| `Agents/DM-Manager-Agent/` | Read/Write | Own agent files and DM campaign data |
| `Knowledge-Base/` | Read | Brand voice, audience personas, objection handling |
| `Sales/` | Read/Write | Lead qualification criteria, handoff protocols |
| `Content/` | Read | Align DM content with published posts |
| `Assets/Hooks/` | Read | Adapt public hooks for DM openers |
| `Queue/` | Read | Schedule DM campaigns around content calendar |

## DM Playbook Structure

- Each DM sequence organized by: campaign type, platform, audience segment, goal
- Message types: opener, follow-up, value-add, objection handler, CTA, close
- Tags: platform, audience segment, funnel stage, sentiment, conversion status
- Performance metrics tracked per sequence variant

## Limitations

- Cannot execute DM sends directly (requires platform API or manual process)
- No access to platform DM APIs — sequences are prepared for manual or automated execution
- Cannot access private DM conversations for data analysis (privacy boundary)
- Message effectiveness is reported by Analytics-Agent post-campaign
