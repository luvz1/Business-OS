# Test Automation Engineer Agent — Memory & Context

> **Purpose:** Persistent context for test suite status and flake history.
> **Owner:** Test Automation Engineer Agent

---

## Current State

No test suites built yet. Initial setup in progress.

## Tooling Preference

Playwright as primary framework (already available via MCP).

## Selector Priority

1. `getByRole` / `getByLabel` — survives redesigns
2. `getByTestId` — escape hatch when semantics can't reach
3. CSS selectors — never (brittle, refactor-sensitive)
