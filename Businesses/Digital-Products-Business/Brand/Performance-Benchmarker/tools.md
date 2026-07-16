# Performance Benchmarker — Tools

> **Purpose:** Tools and capabilities for design system performance testing.
> **Owner:** Brand & Design Department

## Performance Testing
- Lighthouse audits — accessibility, SEO, best practices, progressive web app
- Chrome DevTools performance tracing — Core Web Vitals analysis
- Performance insights — LCP breakdown, INP analysis, CLS debugging
- Synthetic monitoring via scheduled Lighthouse runs

## Quality Gate Integration
- `Brand/Quality-Gates/color_validator.py` — Brand color compliance check
- `Brand/Quality-Gates/brand_compliance.py` — Brand asset compliance check
- `Brand/Continuous-Learning/brand_score_tracker.py` — Continuous scoring

## Performance Report Template
```markdown
# [Asset/Page] Performance Analysis

## Core Web Vitals
- **LCP**: [measurement] — [status]
- **FID/INP**: [measurement] — [status]
- **CLS**: [measurement] — [status]
- **Speed Index**: [measurement]

## Asset Analysis
- **Total page weight**: [KB]
- **Request count**: [N]
- **Render-blocking resources**: [N]
- **Unused CSS/JS**: [KB]

## Bottleneck Analysis
- **Images**: [optimization opportunities]
- **Fonts**: [loading strategy issues]
- **CSS**: [unused rules, bundle size]
- **JavaScript**: [execution time, bundle size]

## Optimization Recommendations
1. [High priority] — [expected impact]
2. [Medium priority] — [expected impact]
3. [Low priority] — [expected impact]
```

## Reference Materials
- `Brand/skills/gsap-performance-SKILL.md` — GSAP performance best practices
- `Brand/references/consistency-checklist.md` — Consistency standards
- `Design/References/tokens/` — Design token documentation
