# Footers

> **Purpose:** Site-wide footer with navigation, legal links, and branding.
> **States:** N/A (static)

---

## Footer

| Property | Value |
|----------|-------|
| Background | `--brand-charcoal` (#2D2A26) |
| Text color | `rgba(255, 255, 255, 0.7)` |
| Link color | `rgba(255, 255, 255, 0.7)` |
| Link hover | `#FFFFFF` |
| Padding | `60px 24px 40px` |
| Max-width inner | `1200px` |

```html
<footer class="footer" role="contentinfo">
  <div class="container">
    <div class="footer__grid">
      <div class="footer__col footer__brand">
        <a href="/" class="footer__logo">
          <img src="/logo.svg" alt="Blueprint Studios" height="28" />
        </a>
        <p class="footer__tagline">Building tools for a calmer mind.</p>
      </div>
      <div class="footer__col">
        <h4 class="footer__heading">Product</h4>
        <a href="/features" class="footer__link">Features</a>
        <a href="/pricing" class="footer__link">Pricing</a>
        <a href="/about" class="footer__link">About</a>
      </div>
      <div class="footer__col">
        <h4 class="footer__heading">Resources</h4>
        <a href="/blog" class="footer__link">Blog</a>
        <a href="/faq" class="footer__link">FAQ</a>
        <a href="/support" class="footer__link">Support</a>
      </div>
      <div class="footer__col">
        <h4 class="footer__heading">Legal</h4>
        <a href="/privacy" class="footer__link">Privacy</a>
        <a href="/terms" class="footer__link">Terms</a>
      </div>
    </div>
    <div class="footer__bottom">
      <p class="footer__copyright">&copy; 2026 Blueprint Studios. All rights reserved.</p>
    </div>
  </div>
</footer>
```

```css
.footer {
  background: var(--brand-charcoal);
  padding: var(--bp-space-13) var(--bp-space-8) var(--bp-space-10);
  color: rgba(255, 255, 255, 0.7);
}

.footer__grid {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr 1fr;
  gap: var(--bp-grid-gutter);
  margin-bottom: 40px;
}

.footer__logo { display: inline-block; margin-bottom: 12px; }
.footer__logo img { height: 28px; display: block; }
.footer__tagline { font-size: var(--bp-font-size-body-sm);
  line-height: 1.6; margin: 0; }

.footer__heading {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h5);
  color: white;
  margin-bottom: 16px;
}
.footer__link {
  display: block;
  font-size: var(--bp-font-size-body-sm);
  color: rgba(255, 255, 255, 0.7);
  text-decoration: none;
  padding: 4px 0;
  transition: color var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}
.footer__link:hover { color: white; }

.footer__bottom {
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  padding-top: 24px;
  text-align: center;
}
.footer__copyright { font-size: var(--bp-font-size-caption); margin: 0; }

/* Mobile */
@media (max-width: 767px) {
  .footer__grid { grid-template-columns: 1fr 1fr; }
  .footer__brand { grid-column: 1 / -1; }
}

@media (max-width: 479px) {
  .footer__grid { grid-template-columns: 1fr; }
}
```

---

## Simple Footer Variant

For landing pages and minimal sites:

```css
.footer--simple { padding: var(--bp-space-8); text-align: center; }
.footer--simple .footer__grid { display: flex; justify-content: center;
  gap: 24px; margin-bottom: 0; }
.footer--simple .footer__bottom { border-top: none; padding-top: 0; }
.footer--simple .footer__link { display: inline; }
```

---

## Usage Rules

- Footer uses branded charcoal background — not a neutral gray
- Content is divided into a grid: brand column (2x width) + link columns
- On tablet: 2x2 grid; on mobile: single column
- Brand column includes logo + short tagline only (no description block)
- Link columns: 4-6 links max per column, organized by category
- Copyright line is centered with a subtle top border
- Footer links should be simple text links — no buttons or icons
- Includes `role="contentinfo"` for accessibility
- Social media icons can be added to the brand column (optional)
