# Grid System

> **Purpose:** Consistent layout grid system for all page types.
> **Token Pattern:** `--bp-grid-{property}`

---

## Grid Configuration

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-grid-columns` | `12` | Total column count |
| `--bp-grid-gutter` | `24px` | Gap between columns |
| `--bp-grid-gutter-sm` | `16px` | Gap on mobile |
| `--bp-grid-margin` | `24px` | Page-level margin |
| `--bp-grid-margin-sm` | `20px` | Page margin on mobile |

## Column Widths

In a 12-column grid:

| CSS Class | Columns | Desktop Width | Usage |
|-----------|---------|---------------|-------|
| `.col-12` | 12 | 100% | Full-width sections |
| `.col-8` | 8 | 66.66% | Main content |
| `.col-6` | 6 | 50% | Two-column splits |
| `.col-4` | 4 | 33.33% | Sidebars, three-column grids |
| `.col-3` | 3 | 25% | Four-column grids |

## Grid Patterns

### Standard Page Layout
```
┌─────────────────────────────┐
│         Header              │  full-width
├─────────────────────────────┤
│       Hero Section          │  full-width
├─────────────────────────────┤
│  ┌─────────┬──────────────┐ │
│  │ Sidebar │  Main Content │ │  3-col + 9-col
│  │  3/12   │    9/12      │ │
│  └─────────┴──────────────┘ │
├─────────────────────────────┤
│         Footer              │  full-width
└─────────────────────────────┘
```

### Feature Grid (3 columns)
```
┌──────────┬──────────┬──────────┐
│ Feature  │ Feature  │ Feature  │  repeats, auto-fit
│ Card     │ Card     │ Card     │
└──────────┴──────────┴──────────┘
```

### Two-Column Content
```
┌─────────────────┬─────────────────┐
│   Content       │    Content      │  50/50 split
└─────────────────┴─────────────────┘
```

## Implementation

```css
.grid {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: var(--bp-grid-gutter);
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 var(--bp-grid-margin);
}

.grid-2 {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--bp-grid-gutter);
}

.grid-3 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--bp-grid-gutter);
}

.grid-4 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--bp-grid-gutter);
}

/* Mobile overrides */
@media (max-width: 767px) {
  .grid { grid-template-columns: 1fr; gap: var(--bp-grid-gutter-sm); }
  .grid-2 { grid-template-columns: 1fr; }
  .grid-3 { grid-template-columns: 1fr; }
  .grid-4 { grid-template-columns: repeat(2, 1fr); }
}

@media (min-width: 768px) and (max-width: 1199px) {
  .grid-3 { grid-template-columns: repeat(2, 1fr); }
  .grid-4 { grid-template-columns: repeat(2, 1fr); }
}
```

## Usage Rules

- The grid is a layout tool, not a constraint — sections can be full-width (hero, nav, footer) without a grid container
- Use `auto-fit` + `minmax()` for responsive card grids — don't manually set column counts for each breakpoint
- Gutters are always `gap`, never margin on children
- On mobile (< 768px): all multi-column grids collapse to single column (except 4-column grids which collapse to 2)
