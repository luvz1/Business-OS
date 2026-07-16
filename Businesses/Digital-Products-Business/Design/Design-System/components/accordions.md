# Accordions

> **Purpose:** Expandable/collapsible content sections for FAQs, documentation, and feature details.
> **States:** collapsed, expanded, hover, focus

---

## Accordion

| Property | Value |
|----------|-------|
| Border | `1px solid --bp-color-border-light` (between items) |
| Padding (header) | `16px 0` |
| Padding (content) | `0 0 20px 0` |
| Radius (group) | `8px` |
| Icon | Chevron down (rotates on expand) |
| Transition | `all var(--bp-motion-duration-slow) var(--bp-motion-ease-out)` |

```html
<div class="accordion">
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
```

```css
.accordion { border-radius: var(--bp-radius-md); overflow: hidden; }

.accordion__item { border-bottom: 1px solid var(--bp-color-border-light); }
.accordion__item:last-child { border-bottom: none; }

.accordion__trigger {
  display: flex; justify-content: space-between; align-items: center;
  width: 100%; padding: var(--bp-space-6) 0;
  background: none; border: none; cursor: pointer;
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body);
  font-weight: var(--bp-font-weight-medium);
  color: var(--bp-color-text-primary);
  text-align: left;
  transition: color var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}
.accordion__trigger:hover { color: var(--bp-color-brand-primary); }
.accordion__trigger:focus-visible { outline: 2px solid var(--bp-color-brand-primary);
  outline-offset: 2px; border-radius: 4px; }

.accordion__icon { flex-shrink: 0; color: var(--bp-color-text-secondary);
  transition: transform var(--bp-motion-duration-slow) var(--bp-motion-ease-out); }
.accordion__trigger[aria-expanded="true"] .accordion__icon { transform: rotate(180deg); }

.accordion__content {
  overflow: hidden;
  transition: max-height var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}
.accordion__content[hidden] { display: none; }

.accordion__answer {
  padding: 0 0 var(--bp-space-7) 0;
  font-size: var(--bp-font-size-body-sm);
  line-height: 1.7;
  color: var(--bp-color-text-secondary);
  margin: 0;
}
```

---

## Accordion Group (FAQ Pattern)

```css
.accordion--faq { max-width: 720px; margin: 0 auto; }
.accordion--faq .accordion__question {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h5);
}
.accordion--faq .accordion__answer { font-size: var(--bp-font-size-body); }
```

---

## JavaScript Behavior

```javascript
// Toggle accordion
accordionTrigger.addEventListener('click', () => {
  const isExpanded = trigger.getAttribute('aria-expanded') === 'true';
  trigger.setAttribute('aria-expanded', !isExpanded);
  content.hidden = isExpanded;
});
```

## Usage Rules

- Use `aria-expanded` on the trigger button — toggle between "true" and "false"
- Use `aria-controls` pointing to the content panel `id`
- Use `hidden` attribute on content panels (display: none by default)
- Chevron icon rotates 180° on expand — use CSS transition for smooth rotation
- For FAQ accordions, use Playfair Display for the question text
- Allow multiple open items by default; use "one open at a time" only when explicitly requested
- Animate with max-height transition for smooth open/close
