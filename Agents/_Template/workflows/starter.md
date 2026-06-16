# Starter Workflow for %%AGENT_NAME%%

> **Purpose:** Example workflow demonstrating the agent template.
> **Owner:** %%OWNER%%

---

## Workflow

```yaml
name: starter-workflow
description: Example starter workflow for the %AGENT_NAME% agent
phases:
  - title: Initialize
    detail: Load configuration and context
  - title: Execute
    detail: Perform the primary operation
  - title: Report
    detail: Document results
```

### Phase 1: Initialize

1. Load `config.json` for runtime settings
2. Check `memory.md` for relevant past context
3. Verify required tools and MCP servers are available

### Phase 2: Execute

1. Perform the primary operation
2. Handle errors gracefully with documented fallbacks
3. Log intermediate results to `memory.md`

### Phase 3: Report

1. Format output according to `README.md` output specifications
2. Deliver output to the designated destination
3. Update `memory.md` with completion record
