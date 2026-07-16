# Motion System

> **Purpose:** Complete motion design language for Blueprint Studios — animation patterns, scroll-triggered reveals, page transitions, loading states, and micro-interactions.
> **Owner:** Brand & Design Department

---

## 1. Motion Design Principles

1. **Purposeful, not decorative** — Every animation serves a function (direct attention, provide feedback, convey hierarchy). If it doesn't help the user, remove it.
2. **Natural, not jarring** — Use the brand easing curves to mimic natural physics. No linear motion for UI elements.
3. **Fast, not slow** — UI animations are 150-300ms. Longer animations (400-800ms) are reserved for page transitions and scroll reveals.
4. **Accessible, not exclusionary** — `prefers-reduced-motion` must be respected. Animations must not cause nausea or disorientation.
5. **Consistent, not chaotic** — Use the defined duration and easing tokens. Never invent new timing values.

---

## 2. Duration & Easing Reference

### Duration Scale

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-motion-duration-instant` | 100ms | Color transitions, opacity changes |
| `--bp-motion-duration-fast` | 150ms | Hover states, micro-interactions |
| `--bp-motion-duration-normal` | 200ms | Button hover, link hover, focus rings |
| `--bp-motion-duration-slow` | 300ms | Fade in/out, toggle animations, element reveals |
| `--bp-motion-duration-reveal` | 400ms | Section entrance, card entrance, modal open |
| `--bp-motion-duration-scroll` | 600ms | Scroll-triggered reveals, hero animations |
| `--bp-motion-duration-page` | 800ms | Page transitions, loading sequences |

### Easing Curves

| Token | Curve | Feel |
|-------|-------|------|
| `--bp-motion-ease-out` | `cubic-bezier(0.16, 1, 0.3, 1)` | **Default.** Natural deceleration. Use for entrances and reveals. |
| `--bp-motion-ease-in` | `cubic-bezier(0.4, 0, 0.68, 0.06)` | Natural acceleration. Use for exits. |
| `--bp-motion-ease-in-out` | `cubic-bezier(0.4, 0, 0.2, 1)` | Smooth hover transitions and interactive feedback. |
| `--bp-motion-ease-spring` | `cubic-bezier(0.34, 1.56, 0.64, 1)` | Overshoot effect. Playful/celebratory moments only. |
| `--bp-motion-ease-linear` | `linear` | Progress bars, loading spinners, continuous motion. |

---

## 3. Animation Keyframes

All keyframes are defined in `tokens/_variables.css` and available globally.

### Fade In/Out
```css
.bp-animate-fade-in {
  animation: bp-fade-in var(--bp-motion-duration-slow) var(--bp-motion-ease-out) both;
}
/* Usage: any element appearing on the page */
```

### Slide Up + Fade (MOST COMMON)
```css
.bp-animate-slide-up {
  animation: bp-slide-up var(--bp-motion-duration-reveal) var(--bp-motion-ease-out) both;
}
/* Usage: cards, sections, feature lists entering viewport */
```

### Slide Down + Fade
```css
.bp-animate-slide-down {
  animation: bp-slide-down var(--bp-motion-duration-slow) var(--bp-motion-ease-out) both;
}
/* Usage: dropdown menus, mobile nav panels */
```

### Scale In
```css
.bp-animate-scale-in {
  animation: bp-scale-in var(--bp-motion-duration-slow) var(--bp-motion-ease-out) both;
}
/* Usage: modals, hero elements, featured content */
```

### Side Slides
```css
.bp-animate-slide-left {  /* from right → center (fresh content entering) */
  animation: bp-slide-left var(--bp-motion-duration-reveal) var(--bp-motion-ease-out) both;
}
.bp-animate-slide-right { /* from left → center */
  animation: bp-slide-right var(--bp-motion-duration-reveal) var(--bp-motion-ease-out) both;
}
/* Usage: side panels, step wizards, carousel slides */
```

---

## 4. Staggered Animations

When revealing a grid of items (feature cards, team members, pricing tiers), use the stagger pattern:

```html
<div class="bp-stagger">
  <div class="card">Item 1</div>
  <div class="card">Item 2</div>
  <div class="card">Item 3</div>
</div>
```

Stagger uses 100ms delay per item, up to 10 items (capped at 900ms total). Items beyond 10 animate together at 900ms.

```css
.bp-stagger > * {
  animation: bp-slide-up var(--bp-motion-duration-reveal) var(--bp-motion-ease-out) both;
}
.bp-stagger > *:nth-child(1)  { animation-delay: 0ms; }
.bp-stagger > *:nth-child(2)  { animation-delay: 100ms; }
/* ... up to 10 */
```

### Stagger Rules
- Only stagger items in the **same visual group** (a features grid, a testimonial carousel)
- Never stagger across page sections (each section reveals independently)
- Max stagger delay: 900ms (10 items). Beyond that, group them.
- Stagger direction: left-to-right, top-to-bottom (natural reading order)

---

## 5. Scroll-Triggered Reveals

For sections that animate on scroll into viewport:

### Implementation Pattern (Intersection Observer)

```javascript
const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('bp-animate-slide-up');
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.15 });

document.querySelectorAll('.reveal').forEach(el => observer.observe(el));
```

### Scroll Reveal Rules
- **Threshold:** 15% visible before triggering (prevents premature reveals on fast scroll)
- **One-time only:** Elements reveal once, then unobserve (no re-triggering)
- **Offset:** Elements should be 20-40px below their final position before revealing
- **Group reveals:** Use parent-level observer + stagger on children (not per-child observers)
- **Delay chain:** Same-group items stagger by 100ms (hero: 0ms, CTA: 200ms, social proof: 400ms)

### Section Reveal Timing
| Section | Animation | Delay | Duration |
|---------|-----------|-------|----------|
| Hero content | slide-up | 0ms | 600ms |
| Hero badge | fade-in | 300ms | 400ms |
| Feature cards | stagger slide-up | per card 0-500ms | 400ms |
| Testimonial | slide-up | 0ms | 400ms |
| CTA section | scale-in | 0ms | 400ms |
| Footer | fade-in | 200ms | 300ms |

---

## 6. Hover & Interactive States

### Button Hover
```css
.btn { transition: all var(--bp-motion-duration-normal) var(--bp-motion-ease-in-out); }
/* 200ms — fast enough to feel responsive, slow enough to see the transition */
```

### Card Hover (interactive cards)
```css
.card--interactive { transition: all var(--bp-motion-duration-reveal) var(--bp-motion-ease-out); }
/* 400ms — slower, feels premium, prevents accidental trigger feel */
```

### Link Hover
```css
.nav-link { transition: color var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out); }
/* 150ms — fast, minimal, doesn't distract */
```

### Image Zoom on Card Hover
```css
.card__image img { transition: transform var(--bp-motion-duration-slow) var(--bp-motion-ease-out); }
.card--interactive:hover .card__image img { transform: scale(1.05); }
/* 300ms — smooth zoom with 150ms delay before starting (prevent accidental triggers) */
```

### Focus Ring
```css
:focus-visible { transition: outline-offset var(--bp-motion-duration-instant) linear; }
/* 100ms — instant enough for keyboard users to see the feedback */
```

---

## 7. Page Transitions

### Between Pages (SPA)
```css
.page-enter {
  animation: bp-slide-up var(--bp-motion-duration-page) var(--bp-motion-ease-out) both;
}
.page-exit {
  animation: bp-fade-out var(--bp-motion-duration-slow) var(--bp-motion-ease-in) both;
}
```

### Page transition sequence:
1. Current page: `bp-fade-out` (300ms)
2. Switch content
3. New page: `bp-slide-up` (800ms)

Total transition time: ~1100ms. For faster navigation, skip the exit animation and just use entrance slide-up (600ms).

### Route Change (same section navigation)
Use `bp-fade-in` only (300ms) — no slide. Content-changing interactions should feel seamless, not animated.

---

## 8. Loading States

### Spinner
```css
.bp-spinner {
  width: 24px; height: 24px;
  border: 3px solid var(--bp-color-border-light);
  border-top-color: var(--bp-color-brand-primary);
  border-radius: 50%;
  animation: bp-spin 600ms var(--bp-motion-ease-linear) infinite;
}
```

### Skeleton Loading
```css
.bp-skeleton {
  background: linear-gradient(
    90deg,
    var(--bp-color-surface-tertiary) 25%,
    var(--bp-color-surface-secondary) 50%,
    var(--bp-color-surface-tertiary) 75%
  );
  background-size: 200% 100%;
  animation: bp-shimmer 1.5s var(--bp-motion-ease-linear) infinite;
  border-radius: var(--bp-radius-sm);
}
```

### Progress Bar
```css
.bp-progress-bar {
  height: 4px;
  background: var(--bp-color-border-light);
  border-radius: var(--bp-radius-full);
  overflow: hidden;
}
.bp-progress-bar__fill {
  height: 100%;
  background: var(--bp-color-brand-primary);
  border-radius: var(--bp-radius-full);
  transition: width var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}
```

### Loading Rules
- Spinners for buttons: 16px, white for primary buttons, brand color for ghost/secondary
- Skeleton loaders for content areas: match the approximate shape of the content
- Progress for multi-step operations: indeterminate for unknown duration, determinate for known
- Never show a loading state for operations under 300ms (use a minimum display time)

---

## 9. Micro-Interactions

### Toggle Switch
```css
.toggle__thumb { transition: transform var(--bp-motion-duration-normal) var(--bp-motion-ease-spring); }
/* 200ms with spring ease — the slight overshoot feels tactile */
```

### Accordion
```css
.accordion__content {
  transition: height var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}
/* 300ms — slides open/closed. No fade, just height */
```

### Tooltip
```css
.tooltip {
  transition: opacity var(--bp-motion-duration-fast) var(--bp-motion-ease-out),
              transform var(--bp-motion-duration-fast) var(--bp-motion-ease-out);
}
/* 150ms — instant enough to feel connected to the hover, not delayed */
```

### Toast Notification
```css
.toast {
  animation: bp-slide-left var(--bp-motion-duration-reveal) var(--bp-motion-ease-out) both;
}
.toast--exit {
  animation: bp-fade-out var(--bp-motion-duration-slow) var(--bp-motion-ease-in) both;
}
/* Entry: 400ms slide in. Exit: 300ms fade out. Auto-dismiss after 5s. */
```

### Modal
```css
.modal {
  animation: bp-modal-in var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}
/* Scale + fade in at 300ms. No slide. Modals should feel grounded, not flying. */
```

---

## 10. Entire-Page Animation Map

```
Page Load Sequence (hero section):
  0ms     ├── Hero title + subtitle  (slide-up, 600ms)
  200ms   ├── Hero CTA buttons       (slide-up, 400ms)
  400ms   ├── Hero social proof      (fade-in, 300ms)

Scroll Reveal (sections below hero):
  on scroll to 15% ── Section content (slide-up, 400ms)
  staggered         ── Items within section (100ms delay each)

Navigation:
  Nav link hover  ── color change (150ms)
  Mobile menu     ── slide-down (300ms)
  Dropdown        ── fade-in + slide-down (200ms)

Interactive:
  Button hover    ── background + shadow (200ms)
  Button active   ── scale 0.98 (100ms)
  Card hover      ── lift + shadow (400ms)
  Toggle          ── thumb slide + spring (200ms)
  Accordion       ── height expand (300ms)
  Tooltip         ── fade + slide (150ms)

Feedback:
  Success toast   ── slide in (400ms) → hold 5s → fade out (300ms)
  Error alert     ── fade in (200ms)
  Loading button  ── show spinner (no animation, immediate)

Transitions:
  Page change     ── fade out (300ms) → content switch → slide up (800ms)
  Tab switch      ── fade in (200ms, no slide)
```

---

## 11. Performance Rules

- **Always use `transform` and `opacity` for animations** — they are GPU-composited and won't trigger layout or paint
- **Never animate `width`, `height`, `top`, `left`, `margin`, `padding`** — they trigger layout reflows
- **Use `will-change: transform, opacity`** sparingly — only on elements you are actively animating
- **Limit concurrent animations** — no more than 10 simultaneous animated elements on screen
- **Avoid animating large areas** — full-page parallax backgrounds should use `transform: translateZ(0)` for GPU acceleration

### Good (GPU-composited)
```css
.element { transition: transform 200ms ease, opacity 200ms ease; }
```

### Bad (triggers layout)
```css
.element { transition: width 200ms ease, height 200ms ease, left 200ms ease; }
```

---

## 12. Reduced Motion

All animations must respect `prefers-reduced-motion`:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

**Additional requirements:**
- Entrances become instant (opacity 1, no slide)
- Hover effects become instant (no transition delay)
- Scroll reveals show all content immediately
- Loading spinners show static icon
- Parallax effects become static

---

## 13. Motion Cheat Sheet

| Action | Duration | Easing | Property |
|--------|----------|--------|----------|
| Button hover | 200ms | ease-in-out | background, box-shadow |
| Button active (press) | 100ms | ease-in-out | transform: scale |
| Card hover (lift) | 400ms | ease-out | transform, box-shadow |
| Link color change | 150ms | ease-in-out | color |
| Focus ring | 100ms | linear | outline-offset |
| Modal enter | 300ms | ease-out | opacity, transform: scale |
| Toast enter | 400ms | ease-out | opacity, transform: translateX |
| Accordion open | 300ms | ease-out | height |
| Toggle switch | 200ms | spring | transform: translateX |
| Tooltip show | 150ms | ease-out | opacity, transform: translateY |
| Section reveal | 400ms | ease-out | opacity, transform: translateY |
| Page enter | 800ms | ease-out | opacity, transform: translateY |
| Page exit | 300ms | ease-in | opacity |
| Progress bar fill | 300ms | ease-out | width |
| Spinner | 600ms | linear | transform: rotate |
| Skeleton shimmer | 1500ms | linear | background-position |
