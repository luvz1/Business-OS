# Google Search Console Integration

> **Purpose:** GSC integration for SEO analytics and search performance tracking.
> **Owner:** Analytics Agent
> **Status:** ❌ REMOVED — MCP runtime env conflict on Windows

---

## Integration Status

**GSC MCP server (`suganthan-gsc-mcp@2.2.2`) has been removed from active configuration.**

| Issue | Detail |
|-------|--------|
| Root Cause | MCP runtime on Windows does not propagate `.mcp.json` `env` block vars to spawned Node.js processes |
| Attempted Fixes | Batch wrapper (env var propagation), Node.js wrapper (direct require), spawn-based wrapper (all 92 env vars + overrides), auth.js disk patch, Windows user-level env var |
| Outcome | All wrapper strategies fail because the MCP runtime caches the server process/modules. Only a full Claude Code restart would pick up disk-level patches. |
| OS Notes | This server is confirmed functional on macOS/Linux. The Windows MCP runtime has a module caching issue. |
| Data | GSC property: `sc-domain:blueprintstudios.site`. OAuth client configured. No data was ever queried. |
