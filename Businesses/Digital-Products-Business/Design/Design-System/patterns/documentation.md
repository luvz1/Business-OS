# Documentation Page Layout

> **Purpose:** API docs, user guides, and technical documentation.
> **Owner:** Product

---

## Layout Structure

```
┌──────────────────────────────────────────────┐
│            Nav Bar                             │
├──────────┬───────────────────────────────────┤
│          │  Page Header + Breadcrumbs         │
│ Sidebar  │  ┌─────────────────────────────┐   │
│ (260px)  │  │   Content Area              │   │
│          │  │   ┌──────────────────┐      │   │
│ Sections │  │   │  Article Content │      │   │
│          │  │   │                  │      │   │
│          │  │   ├──────────────────┤      │   │
│          │  │   │  Prev / Next     │      │   │
│          │  └─────────────────────┘       │   │
└──────────┴───────────────────────────────────┘
┌──────────────────────────────────────────────┐
│                   Footer                      │
└──────────────────────────────────────────────┘
```

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Sidebar | `260px`, navigation tree |
| Content max-width | `800px` |
| Body font size | `16px` |
| Body line height | `1.8` |
| Code font | JetBrains Mono, `14px` |
| Prev/Next nav | Bottom of content |

```css
.docs-layout { display: flex; padding-top: 64px; }
.docs-sidebar { width: 260px; flex-shrink: 0;
  border-right: 1px solid var(--bp-color-border-light);
  padding: 24px 0; height: calc(100vh - 64px); overflow-y: auto;
  position: sticky; top: 64px; }
.docs-content { flex: 1; max-width: 800px; padding: 40px 48px; }
@media (max-width: 1023px) {
  .docs-sidebar { display: none; }
  .docs-content { max-width: 100%; padding: 24px 20px; }
}
```

---

## Documentation-Specific Patterns

### Table of Contents (in-page)
```css
.docs-toc { background: var(--bp-color-surface-secondary);
  border-radius: var(--bp-radius-md); padding: 20px 24px; margin-bottom: 32px; }
.docs-toc__title { font-size: var(--bp-font-size-body-sm);
  font-weight: var(--bp-font-weight-semibold); margin-bottom: 12px; }
.docs-toc__list { list-style: none; padding: 0; margin: 0;
  display: flex; flex-direction: column; gap: 6px; }
.docs-toc__link { font-size: var(--bp-font-size-caption);
  color: var(--bp-color-brand-primary); text-decoration: none; }
```

### Code Block Title
```css
.code-title { background: var(--bp-color-text-primary);
  color: rgba(255,255,255,0.7); font-size: 12px; padding: 8px 16px;
  border-radius: var(--bp-radius-md) var(--bp-radius-md) 0 0; }
.code-title + pre { margin-top: 0; border-radius: 0 0 var(--bp-radius-md) var(--bp-radius-md); }
```

### Callout / Info Block
```css
.callout { display: flex; gap: 12px; padding: 16px;
  border-radius: var(--bp-radius-md); margin: 24px 0; }
.callout--info { background: rgba(74, 158, 142, 0.08);
  border-left: 4px solid var(--bp-color-brand-primary); }
.callout--warning { background: rgba(242, 180, 68, 0.08);
  border-left: 4px solid rgb(242, 180, 68); }
.callout--danger { background: rgba(207, 54, 54, 0.08);
  border-left: 4px solid rgb(207, 54, 54); }
```

---

## Usage Rules

- Documentation sidebar is a navigation tree (like the sidebar component with expandable groups)
- Content max-width is 800px (wider than blog articles for code examples)
- Every page should have an auto-generated table of contents
- Code blocks are the most important documentation element — use JetBrains Mono, dark background
- Prev/Next navigation at the bottom for sequential reading
- Sticky sidebar for section navigation on desktop; hidden on mobile with hamburger TOC
- Callout blocks for tips, warnings, and notes interspersed in content
- Code titles for showing file names above code blocks
- Mobile: sidebar becomes a drawer triggered by a "Menu" button at the top
