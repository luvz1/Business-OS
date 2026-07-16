# Motion Tokens

> **Purpose:** Consistent animation durations, easing curves, and timing for all motion in the design system.
> **Token Pattern:** `--bp-motion-{property}-{role}`

---

## Duration Tokens

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-motion-duration-fast` | `150ms` | Hover states, micro-interactions, color transitions |
| `--bp-motion-duration-normal` | `200ms` | Button hover, link hover, focus rings |
| `--bp-motion-duration-slow` | `300ms` | Fade in/out, element reveals, toggle animations |
| `--bp-motion-duration-reveal` | `400ms` | Section entrance, card entrance |
| `--bp-motion-duration-scroll` | `600ms` | Scroll-triggered reveals, hero animations |
| `--bp-motion-duration-page` | `800ms` | Page transitions, loading sequences |

## Easing Tokens

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-motion-ease-out` | `cubic-bezier(0.16, 1, 0.3, 1)` | Entrance animations, reveals — natural deceleration |
| `--bp-motion-ease-in` | `cubic-bezier(0.4, 0, 0.68, 0.06)` | Exit animations — natural acceleration |
| `--bp-motion-ease-in-out` | `cubic-bezier(0.4, 0, 0.2, 1)` | Hover transitions, interactive feedback |
| `--bp-motion-ease-spring` | `cubic-bezier(0.34, 1.56, 0.64, 1)` | Overshoot effects, playful animations |
| `--bp-motion-ease-linear` | `linear` | Progress bars, loading indicators |

## Animation Patterns

### Fade In
```css
animation: bp-fade-in var(--bp-motion-duration-slow) var(--bp-motion-ease-out);

@keyframes bp-fade-in {
  from { opacity: 0; }
  to   { opacity: 1; }
}
```

### Slide Up + Fade
```css
animation: bp-slide-up var(--bp-motion-duration-reveal) var(--bp-motion-ease-out);

@keyframes bp-slide-up {
  from { opacity: 0; transform: translateY(20px); }
  to   { opacity: 1; transform: translateY(0); }
}
```

### Scale In (hero elements)
```css
animation: bp-scale-in var(--bp-motion-duration-slow) var(--bp-motion-ease-out);

@keyframes bp-scale-in {
  from { opacity: 0; transform: scale(0.95); }
  to   { opacity: 1; transform: scale(1); }
}
```

### Stagger Delay
Elements in a list or grid should stagger entrance by `100ms` per item:
```css
.card:nth-child(1) { animation-delay: 0ms; }
.card:nth-child(2) { animation-delay: 100ms; }
.card:nth-child(3) { animation-delay: 200ms; }
/* ... up to 10 items max — beyond 10, cap delay at 1000ms */
```
