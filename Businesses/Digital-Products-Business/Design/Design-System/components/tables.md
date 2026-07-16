# Tables

> **Purpose:** Structured data display for tabular information.
> **States:** default, hover row, selected row, sortable header

---

## Table

| Property | Value |
|----------|-------|
| Font | `14px` Inter, 400 |
| Header bg | `--bp-color-surface-secondary` (#F7F5F0) |
| Header text | `--bp-color-text-secondary`, 600 weight |
| Row bg | `--bp-color-surface-primary` (#FFFFFF) |
| Row stripe | `--bp-color-surface-secondary` (alternating) |
| Border | `1px solid --bp-color-border-light` |
| Cell padding | `12px 16px` |
| Radius | `8px` (on container only) |

```html
<div class="table-wrapper">
  <table class="table">
    <thead>
      <tr>
        <th scope="col">Name</th>
        <th scope="col">Plan</th>
        <th scope="col">Status</th>
        <th scope="col">Actions</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>Sarah Johnson</td>
        <td>Pro</td>
        <td><span class="badge badge--success">Active</span></td>
        <td class="table__actions">
          <button class="btn btn-sm btn-ghost">Edit</button>
        </td>
      </tr>
    </tbody>
  </table>
</div>
```

```css
.table-wrapper { overflow-x: auto; border-radius: var(--bp-radius-lg);
  border: 1px solid var(--bp-color-border-light); }

.table { width: 100%; border-collapse: collapse;
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body-sm); }

.table th {
  padding: var(--bp-space-5) var(--bp-space-6);
  background: var(--bp-color-surface-secondary);
  color: var(--bp-color-text-secondary);
  font-weight: var(--bp-font-weight-semibold);
  text-align: left;
  white-space: nowrap;
  border-bottom: 1px solid var(--bp-color-border-light);
}

.table td {
  padding: var(--bp-space-5) var(--bp-space-6);
  color: var(--bp-color-text-primary);
  border-bottom: 1px solid var(--bp-color-border-light);
  vertical-align: middle;
}

.table tbody tr:last-child td { border-bottom: none; }

/* Row hover */
.table tbody tr:hover { background: rgba(74, 158, 142, 0.03); }

/* Striped variant */
.table--striped tbody tr:nth-child(even) { background: var(--bp-color-surface-secondary); }
.table--striped tbody tr:hover { background: rgba(74, 158, 142, 0.06); }

/* Sortable headers */
.table th[aria-sort] { cursor: pointer; }
.table th[aria-sort]::after { content: '↕'; margin-left: 4px; opacity: 0.4; }
.table th[aria-sort="ascending"]::after { content: '↑'; color: var(--bp-color-brand-primary); }
.table th[aria-sort="descending"]::after { content: '↓'; color: var(--bp-color-brand-primary); }

/* Actions column */
.table__actions { text-align: right; white-space: nowrap; }
.table__actions .btn { margin-left: 4px; }
```

---

## Responsive Table Variant

For complex tables on mobile, use a card-style layout:

```css
@media (max-width: 767px) {
  .table--responsive thead { position: absolute; width: 1px; height: 1px;
    overflow: hidden; clip: rect(0 0 0 0); }
  .table--responsive tr { display: block; padding: 16px;
    border-bottom: 1px solid var(--bp-color-border-light); }
  .table--responsive td { display: block; padding: 6px 0;
    border: none; text-align: right; }
  .table--responsive td::before { content: attr(data-label); float: left;
    font-weight: var(--bp-font-weight-semibold);
    color: var(--bp-color-text-secondary); }
}
```

## Usage Rules

- Always use `<thead>`, `<tbody>`, and `<th scope="col">` for accessibility
- Sortable headers need `aria-sort` attribute (programmatically toggled)
- Empty state: "No results found" message with optional illustration
- Loading state: show skeleton rows (3-5 rows) matching table structure
- Error state: show error message with retry button
- Horizontal scroll on overflow (wrap in `.table-wrapper`)
- Use responsive card layout on mobile for tables with 4+ columns
- Actions column is right-aligned; all others left-aligned
- Pagination for 20+ rows
