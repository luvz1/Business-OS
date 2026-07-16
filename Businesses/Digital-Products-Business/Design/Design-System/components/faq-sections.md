# FAQ Sections

> **Purpose:** Frequently asked question sections using the accordion pattern.
> **States:** N/A (uses accordion states)

---

## FAQ Section

| Property | Value |
|----------|-------|
| Max-width | `720px` |
| Padding | `80px 24px` |
| Title | Section header with Playfair Display |
| Component | Accordion (see accordions.md) |

```html
<section class="faq-section">
  <div class="container">
    <div class="section-header section-header--centered">
      <h2 class="section-header__title">Frequently Asked Questions</h2>
      <p class="section-header__description">Everything you need to know about Calm Mind.</p>
    </div>
    <div class="faq-section__accordion accordion accordion--faq">
      <div class="accordion__item">
        <button class="accordion__trigger" aria-expanded="false" aria-controls="faq1">
          <span class="accordion__question">What is included in the Pro plan?</span>
          <svg class="accordion__icon" width="16" height="16" viewBox="0 0 16 16">
            <path d="M4 6l4 4 4-4" stroke="currentColor" stroke-width="2" fill="none"/>
          </svg>
        </button>
        <div class="accordion__content" id="faq1" role="region" hidden>
          <p class="accordion__answer">The Pro plan includes everything in Basic plus priority support, unlimited projects, and detailed analytics.</p>
        </div>
      </div>
    </div>
    <div class="faq-section__more">
      <p>Still have questions? <a href="/contact">Contact our team</a></p>
    </div>
  </div>
</section>
```

```css
.faq-section {
  padding: var(--bp-space-13) var(--bp-space-8);
}

.faq-section__accordion {
  max-width: 720px;
  margin: 0 auto;
}

/* 2-column FAQ grid (for extensive FAQ pages) */
.faq-section--grid .faq-section__accordion {
  display: grid; grid-template-columns: 1fr 1fr; gap: 0 40px;
  max-width: 100%;
}
@media (max-width: 767px) {
  .faq-section--grid .faq-section__accordion { grid-template-columns: 1fr; }
}

.faq-section__more {
  text-align: center;
  margin-top: 40px;
  font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-secondary);
}
.faq-section__more a { color: var(--bp-color-brand-primary);
  font-weight: var(--bp-font-weight-medium); text-decoration: none; }
.faq-section__more a:hover { text-decoration: underline; }
```

---

## FAQ Schema

FAQs with structured data (JSON-LD) for SEO:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [{
    "@type": "Question",
    "name": "What is included in the Pro plan?",
    "acceptedAnswer": {
      "@type": "Answer",
      "text": "The Pro plan includes everything in Basic plus priority support, unlimited projects, and detailed analytics."
    }
  }]
}
</script>
```

## Usage Rules

- FAQ sections combine `section-header` + `accordion--faq` patterns
- Questions in Playfair Display font via the accordion--faq variant
- Max-width 720px for standard FAQ sections
- 2-column grid for extensive FAQ pages (10+ questions)
- Include a "Still have questions?" prompt below the accordion
- Always add FAQPage structured data for SEO
- 6-10 questions is the ideal range for an FAQ section
- Group related questions and use clear section headers if needed
