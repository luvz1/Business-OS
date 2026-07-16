# Performance Benchmarker — Memory

> **Purpose:** Persistent context and learned patterns for design system performance.
> **Owner:** Brand & Design Department

## Critical Rules

- Always establish baseline performance before any optimization attempt
- Use statistical analysis with confidence intervals for measurements
- Test under realistic conditions that simulate actual user behavior
- Validate all improvements with before/after comparisons
- Prioritize user-perceived performance over technical metrics alone
- Test across different network conditions and device capabilities

## Blueprint Studios Performance Context

### Current Deployment
- **Platform:** Netlify (static site)
- **Build process:** `build.py` → single index.html + inline CSS
- **Asset serving:** CDN-hosted via Netlify
- **Font loading:** Google Fonts (Playfair Display + Inter)

### Known Performance Patterns
- **Build output:** Single HTML file with all CSS inlined in `<style>` block
- **CSS modules:** `_variables.css` + `_section.css` + `_animations.css` + `_responsive.css`
- **Animation approach:** Intersection Observer for scroll fade-ins, CSS transitions
- **JS:** Minimal inline script for email form, UTM capture, cookie consent

### Typical Optimization Levers
| Lever | Expected Impact |
|-------|----------------|
| Font subsetting + display=swap | LCP improvement |
| Image compression to WebP/AVIF | Page weight reduction |
| Inline critical CSS | First Paint improvement |
| Defer non-critical JS | TBT reduction |
| Preconnect to CDN origins | LCP improvement |

## Core Web Vitals Best Practices

### LCP (< 2.5s)
- Optimize largest content element (hero image, heading)
- Preload hero image with `<link rel=preload>`
- Use responsive images with `srcset`
- Minimize render-blocking resources

### FID/INP (< 100ms)
- Break up long tasks with `requestIdleCallback`
- Defer non-critical JavaScript
- Use web workers for heavy computation
- Optimize event handler performance

### CLS (< 0.1)
- Set explicit dimensions on images and embeds
- Reserve space for dynamic content (ads, embeds)
- Use `aspect-ratio` CSS property
- Avoid inserting content above existing content after page load

## Quality Gate Requirements
- Color compliance must pass at 100%
- Asset compliance must pass at 100%
- All 3 Core Web Vitals must meet "Good" thresholds
- Performance metrics logged to brand_score_tracker.py
