# Dashboard Page Layout

> **Purpose:** Data-dense application interface for logged-in users.
> **Owner:** Product

---

## Layout Structure

```
┌──────────────────────────────────────────────┐
│  Nav Bar                                      │  ← slim app nav
├────────┬─────────────────────────────────────┤
│        │  Page Header                         │
│        │  ┌──────┐ ┌──────┐ ┌──────┐         │  ← stat cards row
│        │  │ Stat │ │ Stat │ │ Stat │         │
│ Side   │  └──────┘ └──────┘ └──────┘         │
│ bar    │  ┌─────────────────────────────┐     │
│ (260px)│  │                             │     │  ← main content area
│        │  │       Content Area          │     │
│        │  │                             │     │
│        │  └─────────────────────────────┘     │
│        │  ┌──────────┐ ┌──────────┐          │  ← optional widgets
│        │  │ Widget   │ │ Widget   │          │
│        └──┴──────────┴──────────┴──────────┘ │
└──────────────────────────────────────────────┘
```

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Layout | Sidebar + main content |
| Sidebar width | `260px` (can collapse to `64px`) |
| Main padding | `32px` |
| Content max-width | `100%` (fluid) |
| Stat card min-width | `200px` |
| Background | `--bp-color-off-white` (#F7F5F0) |

```html
<div class="dashboard-layout">
  <aside class="sidebar" role="navigation" aria-label="Dashboard navigation">
    <!-- sidebar content -->
  </aside>
  <main class="dashboard-main">
    <header class="page-header">
      <!-- page header -->
    </header>
    <div class="dashboard-main__content">
      <!-- content -->
    </div>
  </main>
</div>
```

```css
.dashboard-layout { display: flex; min-height: 100vh;
  padding-top: 64px; /* nav bar height */ }

.dashboard-main { flex: 1; min-width: 0; padding: 32px;
  background: var(--bp-color-off-white); }
```

---

## Dashboard Components

### Stat Cards Row
```css
.stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
  margin-bottom: 32px;
}
```

### Content Card (Dashboard Widget)
```css
.dashboard-card {
  background: var(--bp-color-surface-primary);
  border-radius: var(--bp-radius-lg);
  padding: 24px;
  box-shadow: var(--bp-shadow-sm);
}
```

### Two-Column Widget Layout
```css
.dashboard-widgets {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}
@media (max-width: 1023px) { .dashboard-widgets { grid-template-columns: 1fr; } }
```

---

## Usage Rules

- Dashboard uses a sidebar + main content layout — never full-width single column
- Sidebar is 260px on desktop, collapses to icon-only (64px) on toggle, slides in on mobile
- Content area is fluid (no max-width constraint)
- Background is off-white (#F7F5F0) — not white — to distinguish content cards
- Stat cards use `auto-fit` + `minmax(200px, 1fr)` for responsive distribution
- Widgets are 2-column on desktop, single column on tablet/mobile
- Dashboard cards are white with subtle shadow on the off-white background
- Data tables inside dashboard cards use the table component with full border-radius
- All dashboard content scrolls independently of the sidebar
