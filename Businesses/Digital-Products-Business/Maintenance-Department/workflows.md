# Maintenance Department — Workflows

> **Purpose:** Standard operating workflows for infrastructure maintenance and health monitoring.
> **Owner:** Maintenance Department

---

## Workflow 1: Daily MCP Health Check (07:00)

```
Trigger: Time-based (07:00 daily)
Inputs:
  ├── MCP/MCP-HEALTHCHECK.md — reference health status
  └── Known server list (github, playwright, firecrawl, chrome-devtools, notebooklm, gsc, woopsocial)

Process:
  1. Verify each MCP server is available and responding:
     a. github — check API access
     b. playwright — verify browser automation available
     c. firecrawl — check web scraping endpoint
     d. chrome-devtools — verify DevTools connectivity
     e. notebooklm — check NotebookLM health
     f. gsc — verify Google Search Console connection
     g. woopsocial — check social media API
  2. Identify any non-responsive servers
  3. Compare against previous day's status
  4. If any server is down → note severity and possible cause
  5. Generate health check report (schema)
  6. If critical failures → alert Executive Decision immediately

Output: health-check-report.json → Business Intelligence + Executive Decision
```

## Workflow 2: Weekly Config Boundary Validation (Monday 08:00)

```
Trigger: Time-based (08:00 Monday)
Inputs:
  ├── Businesses/Digital-Products-Business/.mcp.json
  └── ~/.claude.json

Process:
  1. Read ~/.claude.json and check for mcpServers entries
  2. If mcpServers contains anything except {} (empty object):
     a. Log all inline MCP definitions found
     b. Mark as CONFIG BOUNDARY BREACH
     c. Determine migration path for each definition to .mcp.json
     d. Report to Executive Decision for remediation
  3. If mcpServers is {} (clean):
     a. Mark as CONFIG BOUNDARY CLEAN
  4. Run python Scripts/validate_config_boundary.py if available
  5. Generate validation report (schema)
  6. Route to Executive Decision + Infrastructure documentation

Output: config validation report → Executive Decision
```

## Workflow 3: Monthly Archive & Cleanup (First Weekend)

```
Trigger: Time-based (first weekend of month)
Inputs:
  ├── Analytics/ directory contents
  ├── Queue/ directory contents (completed items)
  ├── Any temp/staging directories
  └── Session archives (Memory/sessions/)

Process:
  1. Scan directories for archive candidates:
     a. Analytics data older than 3 months
     b. Completed queue items older than 1 month
     c. Session artifacts that are stale
     d. Any orphaned or temp files
  2. For each candidate:
     a. Determine if it should be archived or deleted
     b. Archive: move to compressed storage location
     c. Delete: confirm no active references, then remove
  3. Calculate space recovered
  4. Log all actions with before/after state
  5. Generate archive record
  6. Route to Business Intelligence

Output: archive record + cleanup log → Business Intelligence
```

## Workflow 4: Monthly Integration Verification (Third Week)

```
Trigger: Time-based (third week of month)
Inputs:
  ├── Current integration list
  ├── API keys and status (from .env / infrastructure docs)
  └── Any recent error logs

Process:
  1. Verify each integration point:
     a. Gumroad API — test connection
     b. GSC — verify data access
     c. WoopSocial — verify posting capability
     d. Buffer — verify scheduling access
     e. Any other connected services
  2. Check credential expiration dates
  3. Test one sample operation per integration
  4. Log working integrations and any failures
  5. Flag expiring credentials (within 30 days → warning, within 7 days → critical)
  6. Route integration status to Business Intelligence + Executive Decision

Output: integration status → Business Intelligence + Executive Decision
```
