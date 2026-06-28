# Ideas Agent — Tools

## MCP Tools

| Tool | Purpose |
|------|---------|
| WebSearch | Trend discovery, competitor content scanning, audience research |
| WebFetch | Deep-read trend articles, competitor posts, platform content |
| Read | Review research briefs, trend reports, competitor analysis |
| Write | Maintain idea bank, create concept briefs |
| Edit | Update idea scoring and metadata |
| Glob | Browse Content/, Assets/Hooks/, Queue/ for existing concepts |
| Grep | Search ideas by keyword, platform, category |

## File System Access

| Path | Access | Purpose |
|------|--------|---------|
| `Agents/Ideas-Agent/` | Read/Write | Own agent files and idea bank |
| `Content/` | Read | Review existing content themes |
| `Assets/Hooks/` | Read/Write | Share validated concept hooks |
| `Research/` | Read | Consume trend reports and audience research |
| `Queue/` | Read | Check upcoming content slots |
| `Knowledge-Base/` | Read | Brand voice, audience personas, platform strategies |

## Memory Capabilities

- Store idea generation sessions with metadata (sources, filters, date)
- Track idea performance once production data is available
- Record trend signals and their conversion to concepts
- Cross-reference with Hooks-Scripts-Agent on successful hook-idea pairings

## Limitations

- Cannot produce final content — hands off to execution agents after idea validation
- No direct publishing capability
- No budget or resource allocation authority
- Idea scoring is predictive only; actual performance comes from Analytics-Agent
