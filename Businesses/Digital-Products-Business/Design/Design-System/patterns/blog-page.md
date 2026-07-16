# Blog / Content Page Layout

> **Purpose:** Blog articles, guides, and long-form content.
> **Owner:** Content

---

## Layout Structure

```
┌─────────────────────────────────┐
│           Nav Bar               │
├─────────────────────────────────┤
│       Article Header            │  ← title, meta, featured image
├─────────────────────────────────┤
│ ┌─────────┬───────────────────┐ │
│ │  Side   │   Article Body    │ │  ← desktop: 2-column
│ │  bar    │   ┌───────────┐   │ │
│ │  Table  │   │  Content  │   │ │
│ │  of     │   │           │   │ │
│ │  Con-   │   │           │   │ │
│ │  tents  │   └───────────┘   │ │
│ │         │  Author Bio       │ │
│ └─────────┴───────────────────┘ │
├─────────────────────────────────┤
│       Related Articles          │  ← 3-card grid
├─────────────────────────────────┤
│           CTA                  │  ← content upgrade / newsletter
├─────────────────────────────────┤
│          Footer                │
└─────────────────────────────────┘
```

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Article max-width | `720px` (content) |
| Sidebar width | `220px` (table of contents) |
| Featured image | 16:9 aspect ratio, full-width |
| Body font size | `17px` (readability) |
| Body line height | `1.8` |
| Reading time | Shown in article header |

```html
<article class="article">
  <header class="article__header">
    <div class="container">
      <div class="article__meta">
        <time datetime="2026-07-11">July 11, 2026</time>
        <span>·</span>
        <span>5 min read</span>
      </div>
      <h1 class="article__title">Article Title Here</h1>
      <p class="article__excerpt">Brief description of the article.</p>
      <img class="article__image" src="..." alt="..." loading="lazy" />
    </div>
  </header>

  <div class="article__body container">
    <aside class="article__toc">
      <h4>Contents</h4>
      <nav>
        <a href="#section-1">Section 1</a>
        <a href="#section-2">Section 2</a>
      </nav>
    </aside>
    <div class="article__content">
      <p>Article content here...</p>
    </div>
  </div>
</article>
```

```css
.article__header { padding-top: 120px; margin-bottom: 40px; }
.article__meta { display: flex; gap: 8px; font-size: var(--bp-font-size-caption);
  color: var(--bp-color-text-secondary); margin-bottom: 16px; }
.article__title { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h1); margin-bottom: 12px; line-height: 1.3; }
.article__excerpt { font-size: var(--bp-font-size-body-lg);
  color: var(--bp-color-text-secondary); margin-bottom: 24px; }
.article__image { width: 100%; border-radius: var(--bp-radius-lg);
  aspect-ratio: 16/9; object-fit: cover; }

.article__body { display: flex; gap: 40px; }
.article__toc { width: 220px; flex-shrink: 0; position: sticky;
  top: 84px; max-height: calc(100vh - 100px); overflow-y: auto; }
.article__toc h4 { font-size: var(--bp-font-size-body-sm);
  font-weight: var(--bp-font-weight-semibold); margin-bottom: 12px; }
.article__toc nav { display: flex; flex-direction: column; gap: 8px; }
.article__toc a { font-size: var(--bp-font-size-caption);
  color: var(--bp-color-text-secondary); text-decoration: none; }
.article__toc a:hover { color: var(--bp-color-brand-primary); }

.article__content { flex: 1; max-width: 720px;
  font-size: 17px; line-height: 1.8; color: var(--bp-color-text-primary); }
.article__content h2 { margin-top: 40px; }
.article__content h3 { margin-top: 32px; }
.article__content p { margin-bottom: 20px; }
.article__content img { border-radius: var(--bp-radius-md); margin: 24px 0; }
.article__content blockquote { border-left: 4px solid var(--bp-color-brand-primary);
  padding: 16px 20px; margin: 24px 0; background: rgba(74,158,142,0.04);
  border-radius: 0 var(--bp-radius-sm) var(--bp-radius-sm) 0; }
.article__content blockquote p { margin: 0; }

@media (max-width: 1023px) {
  .article__body { flex-direction: column; }
  .article__toc { width: 100%; position: static; max-height: none; }
}
```

---

## Content Elements

```css
/* Inline code */
.article__content code {
  background: var(--bp-color-surface-secondary);
  padding: 2px 6px; border-radius: 4px;
  font-family: 'JetBrains Mono', monospace; font-size: 14px;
}

/* Code blocks */
.article__content pre {
  background: var(--bp-color-text-primary);
  color: #f8f8f8; padding: 20px; border-radius: var(--bp-radius-md);
  overflow-x: auto; margin: 24px 0;
}
.article__content pre code { background: none; padding: 0; color: inherit; }
```

---

## Related Articles

```css
.related-articles { padding: var(--bp-space-13) 0; }
.related-articles__grid {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px;
}
@media (max-width: 767px) {
  .related-articles__grid { grid-template-columns: 1fr; }
}
```

---

## Usage Rules

- Article max-width is 720px for optimal readability; body text at 17px with 1.8 line height
- Table of contents is sticky on desktop, collapses to top on tablet/mobile
- Featured image is 16:9 aspect ratio with `object-fit: cover`
- Reading time shown in article meta (calculated from word count)
- Author bio at article bottom with name, photo, and short description
- Related articles: 3 cards matching current tags/categories
- CTA section at bottom for newsletter signup or content upgrade
- Code blocks use dark background with light text — not the brand palette
- Blockquotes: 4px teal left border with subtle teal-tinted background
