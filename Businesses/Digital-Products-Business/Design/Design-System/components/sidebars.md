# Sidebars

> **Purpose:** Secondary navigation panels for dashboards, documentation, and admin layouts.
> **States:** expanded, collapsed/mobile, active item, hover

---

## Sidebar

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Width (expanded) | `260px` |
| Width (collapsed) | `0` (hidden) or `64px` (icon-only) |
| Border | `1px solid --bp-color-border-light` (right edge) |
| Overflow | `auto` (scrollable) |
| Z-Index | `--bp-z-sticky` (100) |
| Transition | `width var(--bp-motion-duration-slow) var(--bp-motion-ease-out)` |

```html
<aside class="sidebar" role="navigation" aria-label="Sidebar navigation">
  <div class="sidebar__header">
    <span class="sidebar__title">Dashboard</span>
  </div>
  <nav class="sidebar__nav">
    <div class="sidebar__group">
      <span class="sidebar__group-label">Main</span>
      <a href="/dashboard" class="sidebar__link sidebar__link--active">
        <span class="sidebar__icon"><!-- icon --></span>
        <span class="sidebar__label">Overview</span>
      </a>
      <a href="/dashboard/analytics" class="sidebar__link">
        <span class="sidebar__icon"><!-- icon --></span>
        <span class="sidebar__label">Analytics</span>
      </a>
    </div>
    <div class="sidebar__group">
      <span class="sidebar__group-label">Settings</span>
      <a href="/dashboard/profile" class="sidebar__link">
        <span class="sidebar__icon"><!-- icon --></span>
        <span class="sidebar__label">Profile</span>
      </a>
    </div>
  </nav>
</aside>
```

```css
.sidebar {
  width: 260px; min-height: 100vh;
  background: var(--bp-color-surface-primary);
  border-right: 1px solid var(--bp-color-border-light);
  overflow-y: auto;
  display: flex; flex-direction: column;
  transition: width var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}

.sidebar__header { padding: 20px 16px; border-bottom: 1px solid var(--bp-color-border-light); }
.sidebar__title { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h5); color: var(--bp-color-text-primary); }

.sidebar__nav { flex: 1; padding: 12px 0; overflow-y: auto; }
.sidebar__group { margin-bottom: 8px; }
.sidebar__group-label {
  padding: 8px 16px 4px;
  font-size: var(--bp-font-size-caption);
  font-weight: var(--bp-font-weight-semibold);
  color: var(--bp-color-text-secondary);
  text-transform: uppercase; letter-spacing: 0.05em;
}

.sidebar__link {
  display: flex; align-items: center; gap: 12px;
  padding: 10px 16px;
  font-size: var(--bp-font-size-body-sm);
  font-weight: var(--bp-font-weight-medium);
  color: var(--bp-color-text-secondary);
  text-decoration: none;
  border-radius: 6px;
  margin: 2px 8px;
  transition: all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}
.sidebar__link:hover { background: rgba(74, 158, 142, 0.06); color: var(--bp-color-text-primary); }
.sidebar__link--active { background: rgba(74, 158, 142, 0.1);
  color: var(--bp-color-brand-primary); font-weight: var(--bp-font-weight-semibold); }
.sidebar__icon { width: 18px; height: 18px; flex-shrink: 0;
  color: currentColor; }
```

---

## Collapsible Sidebar Variant

For admin layouts with toggleable sidebar:

```css
.sidebar--collapsed { width: 64px; }
.sidebar--collapsed .sidebar__label,
.sidebar--collapsed .sidebar__group-label,
.sidebar--collapsed .sidebar__title { display: none; }
.sidebar--collapsed .sidebar__link { justify-content: center; padding: 10px 0; }
```

---

## Mobile Sidebar Drawer

On mobile (< 768px), the sidebar becomes a slide-in drawer from the left:

```css
@media (max-width: 767px) {
  .sidebar {
    position: fixed; top: 60px; left: 0;
    width: 280px; z-index: var(--bp-z-drawer);
    transform: translateX(-100%);
    transition: transform var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
    box-shadow: var(--bp-shadow-lg);
  }
  .sidebar--open { transform: translateX(0); }
}
```

---

## Usage Rules

- Sidebars are for secondary navigation — doesn't include the top-level nav bar
- Active link uses subtle teal background (10% opacity) — not full color
- Sidebar groups should have descriptive labels (hidden on collapsed)
- Icons are required in sidebar links (18px)
- Sidebar is hidden by default on mobile — triggered via hamburger or menu toggle
- Sidebar width transition is `300ms ease-out` (not 200ms — needs to feel smooth)
- For collapsed variant: only show icons, show tooltips on hover
- Sidebar should scroll independently of main content
