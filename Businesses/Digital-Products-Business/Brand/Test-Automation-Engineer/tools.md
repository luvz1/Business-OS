# Test Automation Engineer Agent — Tools

> **Purpose:** Tools and infrastructure for test automation.
> **Owner:** Test Automation Engineer Agent

---

## Automation Tools

| Tool | Purpose | Status |
|------|---------|--------|
| Playwright | Browser-level E2E testing | Available via MCP |
| Chrome DevTools | DevTools Protocol | Available via MCP |

## CI Infrastructure

- GitHub Actions (available for CI pipelines)
- Playwright trace viewer (for failure debugging)

## Testing Standards

- Always use role-based selectors (`getByRole`, `getByLabel`)
- No `waitForTimeout` or hard sleeps
- API-based test data setup
- Worker-scoped auth for parallel runs
- Trace on first retry for CI
