# 🛠️ Daily Report Agent — Tools

## Available Tools

| Tool | Purpose | Required |
|------|---------|----------|
| Read | Read agent output files, reports, and logs across departments | ✅ Yes |
| Grep | Search for specific metrics, errors, or status across files | ✅ Yes |
| Glob | Discover output files and report artifacts | ✅ Yes |
| WebSearch | Supplementary research for report context | Optional |
| WebFetch | Fetch public data for report enrichment | Optional |
| CronCreate | Schedule daily report delivery at 9:00 PM | ✅ Yes |
| PushNotification | Alert owner on critical escalations | ✅ Yes |

## Data Sources

| Source | Path Pattern | What to Read |
|--------|-------------|--------------|
| Department SOPs | `Businesses/Digital-Products-Business/department-*.md` | Department structure |
| Content posts | `Businesses/Digital-Products-Business/content-posts.md` | Content pipeline |
| Platform rules | `Businesses/Digital-Products-Business/Research/platform-rules.md` | Compliance |
| Automation logs | `Businesses/Digital-Products-Business/daily_automation.py` (run output) | Execution status |
| Agent configs | `Agents/*/config.json` | Agent health |
| Agent memory | `Agents/*/memory.md` | Per-agent status |
| System work log | `Dashboard/active-agents.md` | Overall status |
| WoopSocial API | Via MCP `social_account_posts_list` | Post delivery status |

## Dependencies

- All agents must produce machine-readable output in their memory.md or a `Reports/` directory
- Automation-Agent must log execution results to a known path
- WoopSocial MCP must be accessible for delivery status checks
