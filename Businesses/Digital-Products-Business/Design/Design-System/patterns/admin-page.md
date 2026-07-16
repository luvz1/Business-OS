# Admin Page Layout

> **Purpose:** Backend administration, settings, and management interfaces.
> **Owner:** Operations

---

## Layout Structure

```
┌──────────────────────────────────────┐
│          Slim Nav Bar                 │  ← minimal, breadcrumbs
├────────┬─────────────────────────────┤
│        │  Page Header + Actions       │
│        │  ┌──────────┐┌──────────┐   │
│        │  │ Sidebar  ││ Content  │   │  ← nested navigation
│        │  │ Settings ││ Area     │   │
│        │  │ Sections ││          │   │
│        │  │          ││          │   │
│        │  └──────────┘└──────────┘   │
│ Side   │  ┌──────────────────────┐   │
│ bar    │  │     Activity Log      │   │  ← bottom widget
│ (64px) │  └──────────────────────┘   │
│ icons  │                              │
└────────┴──────────────────────────────┘
```

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Sidebar | Icon-only (`64px`) with tooltips |
| Inner nav | Settings sidebar (`220px`) |
| Content padding | `32px` |
| Max-width | Fluid |
| Background | `--bp-color-off-white` |

---

## Admin-Specific Patterns

### Settings Form Layout
```css
.admin-settings { display: flex; gap: 32px; }
.admin-settings__nav { width: 220px; flex-shrink: 0; }
.admin-settings__content { flex: 1; max-width: 640px; }
@media (max-width: 1023px) { .admin-settings { flex-direction: column; }
  .admin-settings__nav { width: 100%; } }
```

### Action Bar
```css
.action-bar { display: flex; align-items: center;
  justify-content: space-between; padding: 16px 0; gap: 16px; }
.action-bar__filters { display: flex; gap: 8px; align-items: center; }
.action-bar__search { width: 280px; }
```

### Empty State
```css
.empty-state { text-align: center; padding: 60px 24px; }
.empty-state__icon { width: 48px; height: 48px; margin-bottom: 16px;
  color: var(--bp-color-text-secondary); opacity: 0.4; }
.empty-state__title { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h3); margin-bottom: 8px;
  color: var(--bp-color-text-primary); }
.empty-state__text { font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-secondary); margin-bottom: 24px; }
```

### Confirm Delete Modal
```css
.delete-confirm { text-align: center; }
.delete-confirm__icon { width: 48px; height: 48px; margin-bottom: 16px;
  color: var(--bp-color-danger); }
```

---

## Usage Rules

- Admin layout uses icon-only sidebar (64px) — primary navigation via tooltips
- Settings pages use a nested nav structure: left sidebar for settings sections, right panel for content
- Action bars contain filters, search, and bulk actions at the top of data tables
- Empty states are required for every list view (no data yet / no results)
- Delete confirmations use modals with danger-styled buttons
- Admin forms use the wide container (640px max-width)
- Table rows use 24px padding for easier scanning
- Search inputs in admin use the search variant (pill style, see inputs.md)
