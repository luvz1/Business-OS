# Hero Sections

> **Purpose:** Primary landing page hero with headline, subtext, CTA, and optional media.
> **States:** N/A (static)

---

## Hero Section

| Property | Value |
|----------|-------|
| Background | `--gradient-hero` (135deg, #4A9E8E, #2D2A26) |
| Min height | `40vh` |
| Padding | `120px 24px 80px` |
| Text alignment | `center` |
| Max-width content | `720px` |

```html
<section class="hero">
  <div class="hero__content">
    <h1 class="hero__title">Find Your Calm <br/>in a Busy World</h1>
    <p class="hero__subtitle">Guided meditations, breathing exercises, and mindfulness tools designed for modern life.</p>
    <div class="hero__actions">
      <a href="/get-started" class="btn btn-cta btn-lg">Start Free Trial</a>
      <a href="/learn-more" class="btn btn-ghost btn-lg hero__ghost">Learn More</a>
    </div>
    <div class="hero__badge">
      <span>★ 4.9/5 from 10,000+ reviews</span>
    </div>
  </div>
</section>
```

```css
.hero {
  min-height: 40vh;
  display: flex; align-items: center; justify-content: center;
  background: var(--gradient-hero);
  padding: var(--bp-space-15) var(--bp-space-8) var(--bp-space-12);
  text-align: center;
}

.hero__content { max-width: 720px; }

.hero__title {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-display);
  font-weight: 800;
  color: white;
  margin-bottom: 20px;
  line-height: 1.2;
}

.hero__subtitle {
  font-size: var(--bp-font-size-body-lg);
  color: rgba(255, 255, 255, 0.85);
  margin-bottom: 36px;
  line-height: 1.6;
}

.hero__actions {
  display: flex; align-items: center; justify-content: center;
  gap: 16px; flex-wrap: wrap;
}

.hero__ghost {
  color: rgba(255,255,255,0.9) !important;
  border-color: rgba(255,255,255,0.3) !important;
}
.hero__ghost:hover {
  background: rgba(255,255,255,0.1) !important;
  border-color: rgba(255,255,255,0.5) !important;
}

.hero__badge {
  margin-top: 32px;
  font-size: var(--bp-font-size-caption);
  color: rgba(255, 255, 255, 0.7);
}
```

---

## Hero Variations

### With Image/Media
```css
.hero--media { display: grid; grid-template-columns: 1fr 1fr;
  gap: 40px; text-align: left; min-height: 50vh; }
.hero--media .hero__content { max-width: 540px; }
.hero--media .hero__media { display: flex; align-items: center;
  justify-content: center; }
.hero--media img { max-width: 100%; border-radius: var(--bp-radius-lg);
  box-shadow: var(--bp-shadow-lg); }

@media (max-width: 1023px) {
  .hero--media { grid-template-columns: 1fr; text-align: center;
    min-height: auto; }
  .hero--media .hero__content { max-width: 720px; margin: 0 auto; }
}
```

### Minimal Hero (smaller, for inner pages)
```css
.hero--minimal { min-height: 25vh; padding: 80px 24px 48px; }
.hero--minimal .hero__title { font-size: var(--bp-font-size-h1); }
.hero--minimal .hero__subtitle { font-size: var(--bp-font-size-body); }
```

### Dashboard/App Hero (no gradient, simple)
```css
.hero--app {
  background: transparent;
  min-height: auto; padding: 32px 0 0;
  text-align: left;
}
.hero--app .hero__title { color: var(--bp-color-text-primary);
  font-size: var(--bp-font-size-h2); }
.hero--app .hero__subtitle { color: var(--bp-color-text-secondary); }
```

---

## Usage Rules

- Primary hero uses `--gradient-hero` (teal-to-charcoal) — the brand signature look
- Headline is 1-2 lines max, Playfair Display 800 weight, white
- Subtitle is 1-2 sentences max, white at 85% opacity
- Primary CTA is the button-cta variant (amber/gold — see buttons.md)
- Secondary CTA is a ghost button with white border/text
- Social proof badge below CTAs is optional but recommended
- Media variant splits the hero 50/50 for product screenshots or illustrations
- Minimal hero for inner pages (smaller text, less padding)
- App hero for dashboard/logged-in pages (no gradient, simple title)
- Heroes should never have `overflow: hidden` — they need to blend with sections below
