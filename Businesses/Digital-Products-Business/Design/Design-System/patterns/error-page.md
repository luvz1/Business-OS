# Error Page Layout

> **Purpose:** 404, 500, and other error/status pages.
> **Owner:** Product

---

## Layout Structure

```
┌─────────────────────────────────┐
│           Nav Bar               │
├─────────────────────────────────┤
│                                 │
│      ┌───────────────────┐      │
│      │    Error Icon     │      │
│      │                   │      │
│      │  Error Code       │      │
│      │  Error Title      │      │
│      │  Error Message    │      │
│      │                   │      │
│      │  [ Go Home ]      │      │
│      │                   │      │
│      └───────────────────┘      │
│                                 │
├─────────────────────────────────┤
│          Footer                │
└─────────────────────────────────┘
```

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Layout | Centered single column |
| Max-width | `480px` |
| Error code | `--bp-font-size-display` (72px), bold, teal |
| Title | Playfair Display, `--bp-font-size-h2` |
| Message | Inter, `--bp-font-size-body`, text-secondary |
| Alignment | Center |

```html
<div class="error-page">
  <div class="error-page__content">
    <span class="error-page__code">404</span>
    <h1 class="error-page__title">Page Not Found</h1>
    <p class="error-page__message">The page you're looking for doesn't exist or has been moved.</p>
    <a href="/" class="btn btn-primary">Go Home</a>
  </div>
</div>
```

```css
.error-page {
  display: flex; align-items: center; justify-content: center;
  min-height: calc(100vh - 64px - 200px); /* nav - footer */
  padding: 60px 24px;
}
.error-page__content { text-align: center; max-width: 480px; }

.error-page__code {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-display);
  font-weight: 800;
  color: var(--bp-color-brand-primary);
  line-height: 1;
  display: block;
  margin-bottom: 8px;
}
.error-page__title {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h2);
  color: var(--bp-color-text-primary);
  margin-bottom: 12px;
}
.error-page__message {
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-secondary);
  margin-bottom: 32px;
  line-height: 1.6;
}
```

---

## Error Page Types

| Code | Title | Message |
|------|-------|---------|
| 404 | Page Not Found | "The page you're looking for doesn't exist or has been moved." |
| 500 | Server Error | "Something went wrong on our end. Please try again." |
| 403 | Access Denied | "You don't have permission to access this page." |
| 401 | Unauthorized | "Please sign in to access this page." |
| 429 | Too Many Requests | "You've made too many requests. Please wait." |
| 503 | Service Unavailable | "We're undergoing maintenance. Be back soon." |

---

## Usage Rules

- Error pages are centered both vertically and horizontally
- Error code is large (72px+ display text) in teal brand color
- Title in Playfair Display, message in Inter
- Single CTA: "Go Home" or "Go Back" depending on context
- 500+ errors should include a "Try Again" button alongside "Go Home"
- No sidebar, no complex layout — just centered content
- Footer is present but minimal (copyright only)
- Include a contact support link for persistent errors
- Error icon (optional): subtle illustration matching the tone of the brand
