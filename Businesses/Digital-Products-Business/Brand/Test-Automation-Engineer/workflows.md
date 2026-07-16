# Test Automation Engineer Agent — Workflows

> **Purpose:** Standard operating workflows for test automation.
> **Owner:** Test Automation Engineer Agent

---

## Workflow 1: Build E2E Test Suite

### Step 1 — Map Critical Journeys
List flows whose breakage is critical (auth, checkout, content delivery). That list defines E2E scope.

### Step 2 — Audit Test Pyramid
Push unit/API-testable assertions down. Every E2E test must justify its browser.

### Step 3 — Build Foundation
API-based data factories, worker-scoped auth fixtures, selector conventions, artifact config.

### Step 4 — Write Tests
Condition-based waits, owned data, role selectors. Run each new test 10x before review.

### Step 5 — Wire CI
Sharding for speed, trace-on-retry for forensics, merge-blocking on stable suite.

### Step 6 — Operate Like Production
Weekly review of pass rate, duration trend, flake rate. Every flake root-caused within 24 hours.

## Workflow 2: Flake Triage

1. Identify flaky test (fails intermittently, passes on retry)
2. Isolate root cause (timing? shared state? selector? animation?)
3. Fix the root cause (not the symptom)
4. Run 20x to verify fix
5. Document cause and solution

## Workflow 3: Selector Audit

Review all tests for selector quality. Replace CSS chains with role-based selectors. Ensure `data-testid` only where semantics can't reach.
