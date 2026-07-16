# Headers

> **Purpose:** Page-level headers with title, description, and optional actions.
> **States:** N/A (static)

---

## Page Header

| Property | Value |
|----------|-------|
| Padding | `48px 0 32px` |
| Bottom margin | `32px` |
| Border bottom | `1px solid --bp-color-border-light` (optional) |
| Title font | Playfair Display `--bp-font-size-h2` |
| Description font | Inter `--bp-font-size-body` |
| Actions | Right-aligned button group (optional) |

```html
<header class="page-header">
  <div class="container">
    <div class="page-header__content">
      <div>
        <h1 class="page-header__title">Dashboard</h1>
        <p class="page-header__description">Welcome back, Sarah. Here's your overview.</p>
      </div>
      <div class="page-header__actions">
        <button class="btn btn-primary">New Project</button>
      </div>
    </div>
  </div>
</header>
```

```css
.page-header {
  padding: 48px 0 32px;
  margin-bottom: 32px;
}
.page-header--border { border-bottom: 1px solid var(--bp-color-border-light); }

.page-header__content {
  display: flex; align-items: flex-start; justify-content: space-between;
  gap: 16px;
}
.page-header__title {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h2);
  color: var(--bp-color-text-primary);
  margin-bottom: 8px;
}
.page-header__description {
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-secondary);
  margin: 0;
  max-width: 600px;
}
.page-header__actions {
  display: flex; align-items: center; gap: 8px;
  flex-shrink: 0;
}

/* With breadcrumbs */
.page-header--with-breadcrumbs { padding-top: 32px; }
.page-header__breadcrumbs {
  font-size: var(--bp-font-size-caption);
  color: var(--bp-color-text-secondary);
  margin-bottom: 12px;
}
.page-header__breadcrumbs a { color: var(--bp-color-text-secondary);
  text-decoration: none; }
.page-header__breadcrumbs a:hover { color: var(--bp-color-brand-primary); }
.page-header__breadcrumbs .separator { margin: 0 6px; opacity: 0.4; }

/* Centered header (for content pages) */
.page-header--centered { text-align: center; }
.page-header--centered .page-header__content { flex-direction: column;
  align-items: center; }
.page-header--centered .page-header__description { margin: 0 auto; }

/* Mobile */
@media (max-width: 767px) {
  .page-header { padding: 32px 0 24px; }
  .page-header__content { flex-direction: column; }
  .page-header__actions { width: 100%; }
  .page-header__actions .btn { flex: 1; }
}
```

---

## Section Header

For sub-sections within a page:

```html
<div class="section-header">
  <h2 class="section-header__title">Features</h2>
  <p class="section-header__description">Everything you need to build your business.</p>
  <a href="#" class="section-header__link">View all &rarr;</a>
</div>
```

```css
.section-header {
  margin-bottom: 32px;
}
.section-header--centered { text-align: center; }
.section-header--with-link { display: flex; align-items: flex-end;
  justify-content: space-between; }

.section-header__title {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h3);
  margin-bottom: 8px;
  color: var(--bp-color-text-primary);
}
.section-header__description {
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-secondary);
  max-width: 600px;
  margin: 0;
}
.section-header--centered .section-header__description { margin: 0 auto; }

.section-header__link {
  font-size: var(--bp-font-size-body-sm);
  font-weight: var(--bp-font-weight-medium);
  color: var(--bp-color-brand-primary);
  text-decoration: none;
  flex-shrink: 0;
}
.section-header__link:hover { text-decoration: underline; }
```

---

## Usage Rules

- Page headers: top-level header with title + description + optional actions
- Section headers: sub-headers within a page for content grouping
- Use centered variant for content/marketing pages (blog, about)
- Use border variant when the header needs visual separation from content
- Actions are right-aligned on desktop, full-width stacked on mobile
- Breadcrumbs + page title for deep navigation pages (docs, dashboard)
- Section header with link pattern: title + description on one side, "View all" on the other
- Keep descriptions to 1-2 sentences max
