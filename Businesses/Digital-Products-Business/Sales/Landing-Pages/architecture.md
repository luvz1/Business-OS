# Landing Page Architecture

> **Purpose:** Architecture documentation for the Calm Mind Blueprint landing page — component system, section definitions, animation system, and migration plan.
> **Owner:** Design Department
> **Status:** 🔄 Architecture prepared, migration pending

---

## Current State

The landing page at `Operations/Deploy/index.html` is a single-file HTML with inline CSS and JS. It is deployed on Netlify at https://blueprintstudios.site.

**Current Theme Colors (LEGACY — needs migration):**

| Legacy Color | Usage | Should Be |
|-------------|-------|-----------|
| `#1a1a2e` | Hero background, dark sections | `#2D2A26` Deep Charcoal |
| `#4facfe` | CTA buttons, accents, links | `#4A9E8E` Calm Teal |
| `#00f2fe` | Gradient accent (CTA hover) | `#8CBEB2` Soft Sage |
| `#16213e`, `#0f3460` | Secondary dark backgrounds | `#2D2A26` |

## Target Architecture

```
index.html                         ← Page shell (imports components)
├── components/
│   ├── hero-section.html          ← Main hero with stats + CTA
│   ├── trust-strip.html           ← Trust badges bar
│   ├── pain-points.html           ← Pain/agitation cards
│   ├── testimonials.html          ← Social proof cards
│   ├── social-proof.html          ← Stats/numbers strip
│   ├── case-studies.html          ← Transformation stories
│   ├── endorsements.html          ← Professional endorsements
│   ├── credibility.html           ← Science/credentials grid
│   ├── what-inside.html           ← Product features
│   ├── preview.html               ← Product preview stats
│   ├── guarantee.html             ← Satisfaction guarantee
│   ├── email-capture.html         ← Lead magnet signup form
│   ├── cta-section.html           ← Final purchase CTA
│   ├── footer.html                ← Site footer
│   ├── cookie-banner.html         ← Cookie consent
│   └── brand-bar.html             ← Blueprint Studios branding
├── sections/
│   ├── _section.css               ← Shared section styles
│   ├── _variables.css             ← CSS custom properties
│   ├── _animations.css            ← Motion-based animations
│   └── _responsive.css            ← Responsive breakpoints
└── templates/
    ├── full-page.html             ← Complete page template
    ├── min-sales.html             ← Minimal sales page template
    └── lead-capture.html          ← Lead magnet landing template
```

## Component Specifications

### Hero Section
- **Purpose:** First impression — communicate value proposition and drive CTA clicks
- **Target CTR:** ≥5% on hero CTA
- **Components:** Badge, H1 with gradient text, subtitle, stats row, primary CTA button, micro-commitments
- **Animation:** Motion fade-in on load with staggered entrance (badge → title → subtitle → stats → CTA)
- **Brand Colors:** Hero background: gradient `#4A9E8E` → `#2D2A26`, CTA: `#E8A87C` Warm Amber

### Trust Strip
- **Purpose:** Build immediate credibility with trust badges
- **Components:** 5 trust items with icons
- **Animation:** Horizontal scroll or static row (mobile: 2-row grid)

### Pain Points
- **Purpose:** Agitate recognized problems → create need for solution
- **Components:** 6 pain cards (mental spiral, tension, night thoughts, numbness, startle reflex, social exhaustion)
- **Animation:** Staggered card entrance on scroll via Motion

### Testimonials
- **Purpose:** Social proof — overcome skepticism with real reader experiences
- **Components:** 5 testimonial cards with star rating, quote, author, tag
- **Animation:** Fade-in on scroll with card stagger

### Social Proof
- **Purpose:** Build credibility through numbers
- **Components:** Stat grid (pages, techniques, results)
- **Note:** Currently shows "Coming Soon" — update with real data when available

### Case Studies
- **Purpose:** Detailed transformation narratives for deep persuasion
- **Components:** 2 case studies with before/after scores
- **Animation:** Fade-in on scroll

### Endorsements
- **Purpose:** Third-party credibility (therapist endorsements)
- **Components:** 3 endorsement cards with quotes
- **Animation:** Fade-in on scroll

### Credibility Grid
- **Purpose:** Demonstrate scientific foundation
- **Components:** 8 science-backed method cards
- **Animation:** Staggered card entrance

### What's Inside
- **Purpose:** Product feature showcase — preview value
- **Components:** 9 feature cards with icons
- **Animation:** Grid stagger entrance

### Email Capture
- **Purpose:** Lead magnet signup — build email list
- **Components:** Form with UTM tracking, Netlify function submission
- **Conversion Target:** ≥3% email capture rate

### Final CTA
- **Purpose:** Close the sale — final purchase action
- **Components:** Price display, CTA button, trust badges, disclaimer
- **Target CTR:** ≥2% from landing page → Gumroad

## Animation System (Motion)

Replace current `IntersectionObserver` fade-in with Motion for production:

| Animation | Element | Motion API |
|-----------|---------|-----------|
| Staggered fade-in | Hero elements on load | `useAnimate` with stagger |
| Scroll reveal | Section entrances | `useInView` with fade + slide |
| Card stagger | Testimonial/pain cards | `staggerChildren` |
| CTA pulse | Primary CTA buttons | Keyframe pulse every 5s |
| Number counter | Stats (329 pages, 21 steps) | Animate from 0 to target |
| Hover lift | Cards on hover | `whileHover={{ y: -4 }}` |

## Responsive Breakpoints

| Breakpoint | Target | Layout Changes |
|------------|--------|----------------|
| ≥1024px | Desktop | Full multi-column grids, horizontal trust strip |
| 768-1023px | Tablet | 2-column grids, reduced hero |
| ≤767px | Mobile | Single column, stacked sections, smaller typography |

## Migration Plan

When ready to apply brand colors:

1. Replace all CSS custom properties in `_variables.css`
2. Update section backgrounds from blue to teal/charcoal
3. Change CTA gradients from `#4facfe → #00f2fe` to `#4A9E8E → #E8A87C`
4. Add Playfair Display for all headings
5. Implement Motion animations
6. Test all 3 breakpoints
7. Verify UTM parameters still work
8. Deploy to Netlify
9. Verify live URL renders correctly

## Performance Targets

| Metric | Target | Current |
|--------|--------|---------|
| Lighthouse Performance | ≥90 | Unknown |
| First Contentful Paint | <1.5s | Unknown |
| Largest Contentful Paint | <2.5s | Unknown |
| Cumulative Layout Shift | <0.1 | Unknown |
| Time to Interactive | <3s | Unknown |
