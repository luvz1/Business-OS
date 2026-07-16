# Accessibility Guidelines

> **Purpose:** WCAG AA compliance requirements for all components and patterns.
> **Owner:** Product / Engineering

---

## Standards

All Blueprint Studios digital products MUST meet **WCAG 2.2 AA** as the minimum standard.

| Standard | Requirement | Verification |
|----------|-------------|-------------|
| WCAG 2.2 AA | Perceivable, Operable, Understandable, Robust | Automated + manual audit |
| Section 508 | US federal accessibility standard | Required for government contracts |
| EN 301 549 | EU accessibility standard | Required for EU market |

---

## Color & Contrast

### Minimum Contrast Ratios

| Element | Ratio | Applies To |
|---------|-------|------------|
| Normal text | 4.5:1 | Body, captions, labels, small text |
| Large text (18px+ bold or 24px+ regular) | 3:1 | Headings, display text |
| UI components | 3:1 | Button borders, input borders, focus indicators |
| Icons | 3:1 | Standalone icons (no adjacent text) |
| Placeholder text | Escaped from requirement | Must still meet 3:1 if conveying information |

### Critical Color Pairings (Verified)

| Foreground | Background | Ratio | Passes AA? |
|-----------|------------|-------|------------|
| `--bp-color-text-primary` (#2D2A26) | White (#FFFFFF) | 14.2:1 | ✓ |
| `--bp-color-text-primary` (#2D2A26) | Off-white (#F7F5F0) | 12.1:1 | ✓ |
| `--bp-color-text-secondary` (#6B6865) | White (#FFFFFF) | 5.8:1 | ✓ |
| `--bp-color-text-secondary` (#6B6865) | Off-white (#F7F5F0) | 4.9:1 | ✓ |
| White (#FFFFFF) | `--bp-color-brand-primary` (#4A9E8E) | 4.6:1 | ✓ |
| White (#FFFFFF) | `--bp-color-brand-amber` (#E8A87C) | 3.5:1 | ✗ (Large text only) |
| `--bp-color-brand-primary` (#4A9E8E) | White (#FFFFFF) | **2.7:1** | **✗ — DO NOT USE** |
| `--bp-color-danger` (#CF3636) | White (#FFFFFF) | 5.1:1 | ✓ |

### Rules

1. **Never use Calm Teal (#4A9E8E) as text on white or light backgrounds** — the 2.7:1 ratio fails WCAG AA. Use it only as a background color with white text, or as a UI accent that does not convey information.
2. **CTA buttons (amber) must use white text** and should only be used at 18px+ or 16px bold+ to meet the 3:1 large-text threshold.
3. **Do not use color alone to convey information** — always pair with text labels, icons, or patterns.
4. **Link text must have 3:1 contrast against surrounding body text** — teal links on secondary text (#6B6865) fail this. Ensure links in body copy use bold weight or underlines.
5. **Focus indicators must be 3:1 against the component background.** Use a 2px teal (#4A9E8E) outline ring as the default focus style.

---

## Focus & Keyboard

### Focus Indicators
```css
:focus-visible {
  outline: 2px solid var(--bp-color-brand-primary);
  outline-offset: 2px;
  border-radius: var(--bp-radius-sm);
}
/* Remove focus for mouse clicks only */
:focus:not(:focus-visible) { outline: none; }
```

### Keyboard Navigation Requirements

| Requirement | Implementation |
|-------------|---------------|
| All interactive elements focusable | Use native HTML elements (button, a, input, select, textarea) |
| Logical tab order | tabindex="0" for custom interactive elements only |
| Visible focus indicator | 2px outline + 2px offset on :focus-visible |
| Skip navigation link | Skip to main content link as first focusable element |
| No keyboard traps | ESC closes modals/drawers/dropdowns |
| Arrow key navigation | Tabs, radio groups, menu bars |
| Enter/Space activates | All buttons and controls |

### Skip Navigation Link
```html
<a href="#main-content" class="skip-link">Skip to main content</a>
```

```css
.skip-link {
  position: absolute; top: -100%; left: 16px;
  padding: 8px 16px; background: var(--bp-color-brand-primary);
  color: white; z-index: 9999; border-radius: var(--bp-radius-sm);
  font-size: var(--bp-font-size-body-sm);
}
.skip-link:focus { top: 16px; }
```

---

## ARIA & Semantics

### Landmarks
```html
<header role="banner"> <!-- Site header / nav --> </header>
<main id="main-content" role="main"> <!-- Primary content --> </main>
<aside role="complementary"> <!-- Sidebar / related content --> </aside>
<footer role="contentinfo"> <!-- Site footer --> </footer>
<nav aria-label="Main navigation"> <!-- Navigation --> </nav>
<form aria-label="Search"> <!-- Forms --> </form>
```

### Required ARIA Patterns

| Component | Pattern | Key Attributes |
|-----------|---------|---------------|
| Navigation | `role="navigation"` + `aria-label` | `aria-current="page"` on active link |
| Tabs | `role="tablist"`, `tab`, `tabpanel` | `aria-selected`, `aria-controls`, `aria-labelledby` |
| Accordion | `button[aria-expanded]` + `region[aria-labelledby]` | `aria-controls` on button |
| Modal | `role="dialog"` + `aria-modal="true"` | `aria-labelledby` (title), `aria-describedby` (description) |
| Tooltip | `role="tooltip"` | `aria-describedby` on trigger |
| Alert | `role="alert"` | `aria-live="assertive"` |
| Status/toast | `role="status"` | `aria-live="polite"` |
| Progress bar | `role="progressbar"` | `aria-valuenow`, `aria-valuemin`, `aria-valuemax` |
| Switch/toggle | `role="switch"` | `aria-checked` |
| Table sort | `aria-sort` on header | `aria-label` on sort buttons |

---

## Forms & Labels

### Label Requirements
```html
<!-- Every input MUST have a label -->
<label for="email">Email address</label>
<input id="email" type="email" />

<!-- Or use aria-label for icon-only inputs -->
<input type="search" aria-label="Search" />

<!-- aria-describedby for help text -->
<label for="password">Password</label>
<input id="password" type="password" aria-describedby="password-hint" />
<p id="password-hint">Must be at least 8 characters.</p>
```

### Error Messages
```html
<!-- Error messages use aria-describedby + aria-invalid -->
<label for="email">Email address</label>
<input id="email" type="email" aria-invalid="true"
       aria-describedby="email-error" />
<p id="email-error" role="alert">Please enter a valid email address.</p>
```

### Required Fields
```html
<label for="name">Full name <span aria-hidden="true">*</span></label>
<input id="name" required aria-required="true" />
```

---

## Motion & Animation

### Reduced Motion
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

### Motion Guidelines
- All animations must be under 400ms unless part of an intentional reveal pattern
- No flashing content (violates WCAG 2.3.1 — three flashes or below)
- Parallax effects must have a static fallback
- Auto-playing videos must have a pause button
- Animated transitions must not cause nausea or disorientation

---

## Touch Targets

| Requirement | Value |
|-------------|-------|
| Minimum touch target | 44×44px |
| Exception | Inline links within text blocks |
| Spacing between targets | 8px minimum (prevents accidental taps) |

```css
/* Apply to all interactive elements */
button, a, input, select, textarea, [role="button"] {
  min-height: 44px;
  min-width: 44px;
}
```

---

## Screen Reader Support

### Dynamic Content
```html
<!-- Live region for dynamic updates -->
<div aria-live="polite" aria-atomic="true">
  <!-- Cart count, search results, notifications -->
</div>
```

### Status Announcements
```html
<div role="status" aria-live="polite">
  <!-- Success messages, loading state changes -->
</div>
```

---

## Testing Requirements

| Test | Frequency | Tool |
|------|-----------|------|
| Automated audit | Every PR | axe-core, Lighthouse |
| Color contrast | Every PR | Contrast checker |
| Keyboard navigation | Every PR | Manual tab-through |
| Screen reader | Weekly | VoiceOver (Mac), NVDA (Windows) |
| Reduced motion | Weekly | DevTools emulation |
| Zoom to 200% | Every PR | Browser zoom |
| Touch targets | Every PR | Mobile emulation |

### Automated Testing
```bash
# Run axe-core checks
npx axe --exit --url https://staging.example.com

# Check color contrast in CI
npx contrast-checker --path ./dist/**/*.css
```

---

## Accessibility Checklist

### Per Page
- [ ] Skip navigation link present as first focusable element
- [ ] Page has a unique, descriptive `<title>`
- [ ] Heading hierarchy is logical (h1 → h2 → h3, no skips)
- [ ] All images have meaningful `alt` text (or `alt=""` for decorative)
- [ ] Landmark regions are properly identified
- [ ] Color is not the sole means of conveying information
- [ ] All contrast ratios meet WCAG AA minimum
- [ ] All form inputs have associated labels
- [ ] Error messages are associated with their inputs

### Per Interactive Component
- [ ] Keyboard operable (Tab, Enter, Escape, Arrow keys)
- [ ] Visible focus indicator (2px outline + 2px offset)
- [ ] Proper ARIA roles and attributes
- [ ] Touch target is minimum 44×44px
- [ ] State changes are announced to screen readers
- [ ] Reduced motion respected for all animations
