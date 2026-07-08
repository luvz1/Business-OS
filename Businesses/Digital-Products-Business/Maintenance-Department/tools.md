# Maintenance Department — Tools & Capabilities

> **Purpose:** Maintenance tools, health checks, and infrastructure management methods.
> **Owner:** Maintenance Department

---

## Health Check Capabilities

| Capability | Description | Tool/Method |
|------------|-------------|-------------|
| **MCP Server Health** | Verify each MCP server is responding | Manual check, MCP-HEALTHCHECK.md |
| **Config Boundary Validation** | Verify no MCP definitions leak into ~/.claude.json | `Scripts/validate_config_boundary.py` |
| **Integration Status** | Verify cross-department communication channels | Check schema references, data flows |
| **Automation Verification** | Confirm automations trigger correctly | Log review, manual test |
| **Repository Size Check** | Track git repo size, identify bloat | `git count-objects`, `du` |
| **Archive Management** | Archive old queues, analytics, session files | File move/cleanup operations |
| **Credential Rotation Check** | Remind when API keys or tokens are due for rotation | Calendar-based tracking |

## Data Inputs

| Source | Data Provided | Frequency | Department |
|--------|--------------|-----------|------------|
| MCP/MCP-HEALTHCHECK.md | MCP server status | On demand | Infrastructure |
| Business-OS/.mcp.json | MCP server configurations | On demand | Repository |
| ~/.claude.json | Global Claude config | On demand | Claude Code |
| Automations/ | Automation definitions | On demand | Operations |
| Analytics/ | Data storage overview | Monthly | Operations |
| Queue/ | Queue directory listing | Monthly | Operations |

## Maintenance Schedule

| Task | Window | Duration | Impact |
|------|--------|----------|--------|
| MCP daily health check | 07:00 daily | <5 min | None |
| Config boundary validation | 08:00 Monday | <2 min | None |
| Integration check | 08:00 Monday | <10 min | None |
| Archive old data | First weekend of month | <30 min | None |
| Repository cleanup | Second weekend of month | <15 min | None |
| Automation review | Third week of month | <20 min | None |
| Credential review | Quarterly | <15 min | None |

## Outputs

| Output | Format | Recipient | Trigger |
|--------|--------|-----------|---------|
| Health Check Report | JSON | Business Intelligence + Executive Decision | Daily |
| Maintenance Log | JSON | Business Intelligence | Per action |
| Archive Record | JSON | Business Intelligence | Monthly |
| Config Validation Report | JSON | Executive Decision | Weekly |

## Schema References

| Schema | Location |
|--------|----------|
| Health Check Report | `schemas/health-check-report.json` |
| Maintenance Log | `schemas/maintenance-log.json` |
