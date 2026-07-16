# Performance Benchmarker — Workflows

> **Purpose:** Standard operating workflows for design system performance.
> **Owner:** Brand & Design Department

## Workflow 1: Performance Baseline and Requirements

### Step 1: Establish Baseline
- Run Lighthouse audit on all brand landing pages
- Capture current Core Web Vitals metrics
- Measure total page weight, request count, render-blocking resources
- Document current scores in performance report

### Step 2: Define Requirements
- Set performance SLA targets with stakeholder alignment
- Identify critical user journeys and high-impact scenarios
- Create performance budgets for assets (total JS, CSS, images, fonts)

### Step 3: Set Up Monitoring
- Configure synthetic monitoring for continuous tracking
- Establish alerting thresholds for performance regressions
- Document current baselines for future comparison

## Workflow 2: Optimization Cycle

1. Run full performance audit (Lighthouse + DevTools trace)
2. Identify top 3 bottlenecks by impact
3. Implement optimization (image compression, code splitting, font loading, etc.)
4. Re-run audit and compare before/after metrics
5. Document optimization impact in performance report
6. Update performance budgets if targets are consistently met

## Workflow 3: Quality Gate Enforcement

1. Run `color_validator.py --json` — check color compliance score
2. Run `brand_compliance.py --json` — check asset compliance score
3. Run Lighthouse audit — check Core Web Vitals thresholds
4. If any check fails, identify and document the regression
5. Block deployment if performance budgets are exceeded
6. Log results to `Brand/Continuous-Learning/brand_score_tracker.py --record`

## Workflow 4: Performance Regression Investigation

1. Identify the regression from monitoring or CI pipeline
2. Compare before/after builds using DevTools trace
3. Isolate the change that caused regression (bundle diff, new image, CSS change)
4. Create optimization fix or revert the change
5. Verify fix with before/after performance comparison
6. Document root cause and prevention strategy
