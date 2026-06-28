# Planner & Analyst Agent — Tools

## MCP Tools

| Tool | Purpose |
|------|---------|
| WebSearch | Research platform best posting times, content calendar best practices |
| Read | Review performance reports, queue status, idea bank, agent capacity |
| Write | Create content calendar entries, reports, schedule files |
| Edit | Update schedules, optimize timing, adjust priorities |
| Glob | Browse Queue/, Content/, Dashboard/ for pipeline state |
| Grep | Find content by date, platform, agent, status |

## File System Access

| Path | Access | Purpose |
|------|--------|---------|
| `Agents/Planner-Analyst-Agent/` | Read/Write | Own agent files and calendar data |
| `Queue/` | Read/Write | Manage daily task queue |
| `Content/` | Read | Review content production status |
| `Dashboard/` | Read/Write | Update system health and pipeline metrics |
| `Agents/Ideas-Agent/` | Read | Review idea bank and priorities |
| `Analytics/` | Read | Consume performance data |
| `Knowledge-Base/` | Read | Platform strategies and audience insights |

## Output Capabilities

- Structured content calendar files (JSON/Markdown)
- Performance reports with actionable recommendations
- Pipeline health dashboards
- Posting schedule optimization suggestions
- Resource allocation plans

## Limitations

- Cannot create content or publish posts
- No direct access to social platform APIs
- Performance data is sourced from Analytics-Agent (read-only)
- Calendar is advisory — execution agents handle final production scheduling
