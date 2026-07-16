# Product Page Layout

> **Purpose:** Digital product description and purchase page.
> **Owner:** Product

---

## Layout Structure

```
┌─────────────────────────────────┐
│           Nav Bar               │
├─────────────────────────────────┤
│     Product Hero                │  ← 50/50 split: gallery + info
│  ┌──────────┐ ┌──────────────┐ │
│  │ Gallery  │ │ Title        │ │
│  │          │ │ Price        │ │
│  │          │ │ Description  │ │
│  │          │ │ Variants     │ │
│  │          │ │ Buy Button   │ │
│  └──────────┘ └──────────────┘ │
├─────────────────────────────────┤
│     Product Details             │  ← tabs: description, features, specs
├─────────────────────────────────┤
│     What's Included             │  ← checklist / icon list
├─────────────────────────────────┤
│     Testimonials               │  ← product-specific reviews
├─────────────────────────────────┤
│     Related Products           │  ← 3-4 product cards
├─────────────────────────────────┤
│           FAQ                  │
├─────────────────────────────────┤
│          Footer                │
└─────────────────────────────────┘
```

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Product image width | `100%`, `aspect-ratio: 4/3` or `1/1` |
| Gallery | Single image or lightbox gallery |
| Price | `--bp-font-size-h2` Playfair Display |
| Buy button | Primary CTA button, full-width on mobile |
| Max-width | `1200px` |

```html
<section class="product-hero">
  <div class="container">
    <div class="product-hero__grid">
      <div class="product-hero__gallery">
        <img src="..." alt="Product name" />
      </div>
      <div class="product-hero__info">
        <h1 class="product-hero__title">Product Name</h1>
        <p class="product-hero__price">$29</p>
        <p class="product-hero__description">Product description.</p>
        <button class="btn btn-cta btn-lg btn--full">Buy Now</button>
      </div>
    </div>
  </div>
</section>
```

```css
.product-hero__grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 48px;
  align-items: start;
}
@media (max-width: 767px) {
  .product-hero__grid { grid-template-columns: 1fr; gap: 24px; }
}

.product-hero__gallery img {
  width: 100%; border-radius: var(--bp-radius-lg);
  box-shadow: var(--bp-shadow-md);
}

.product-hero__title { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h1); margin-bottom: 12px; }
.product-hero__price { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h2); color: var(--bp-color-brand-primary);
  margin-bottom: 20px; }
.product-hero__description { font-size: var(--bp-font-size-body);
  line-height: 1.7; color: var(--bp-color-text-secondary);
  margin-bottom: 24px; }
```

---

## What's Included

```css
.included-list { display: grid; grid-template-columns: 1fr 1fr; gap: 12px;
  list-style: none; padding: 0; }
.included-list li { display: flex; align-items: center; gap: 10px;
  font-size: var(--bp-font-size-body-sm); }
.included-list li::before { content: '✓'; color: var(--bp-color-brand-primary);
  font-weight: bold; }
@media (max-width: 479px) { .included-list { grid-template-columns: 1fr; } }
```

---

## Usage Rules

- Product hero is a 50/50 split: gallery left, info right (desktop)
- On mobile, gallery stacks above info
- Buy button is the primary CTA — use `btn-cta` for high-value products
- Price uses teal color to stand out
- Related products use standard card component, max 4 items
- Product details use tabs component for organized information
- Include "What's Included" as a two-column checklist
- For digital products: show file format, size, and delivery method
