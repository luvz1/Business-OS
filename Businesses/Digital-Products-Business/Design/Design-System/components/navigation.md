# Navigation

> **Purpose:** Site-wide navigation bar with mobile responsiveness.
> **States:** default, sticky, mobile (hamburger), active link, hover

---

## Nav Bar

| Property | Value |
|----------|-------|
| Background | `rgba(45, 42, 38, 0.95)` |
| Backdrop | `blur(8px)` |
| Position | `fixed` top |
| Width | `100%` |
| Z-Index | `--bp-z-sticky` (100) |
| Padding | `16px 24px` |
| Shadow | `--bp-shadow-sm` |
| Display | `flex`, space-between |
| Max-width | `1200px`, centered |
| Height | `64px` (desktop), `60px` (mobile) |

```html
<nav class="nav-bar" role="navigation" aria-label="Main navigation">
  <div class="nav-bar__inner container">
    <a href="/" class="nav-bar__logo" aria-label="Home">
      <img src="/logo.svg" alt="Blueprint Studios" height="32" />
    </a>
    <button class="nav-bar__hamburger" aria-label="Toggle menu" aria-expanded="false">
      <span></span><span></span><span></span>
    </button>
    <div class="nav-bar__menu" role="menubar">
      <a href="/features" class="nav-bar__link" role="menuitem">Features</a>
      <a href="/pricing" class="nav-bar__link" role="menuitem">Pricing</a>
      <a href="/about" class="nav-bar__link" role="menuitem">About</a>
      <a href="/blog" class="nav-bar__link" role="menuitem">Blog</a>
      <a href="/get-started" class="btn btn-cta nav-bar__cta">Get Started</a>
    </div>
  </div>
</nav>
```

```css
.nav-bar {
  position: fixed; top: 0; left: 0; width: 100%;
  background: rgba(45, 42, 38, 0.95);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  z-index: var(--bp-z-sticky);
  box-shadow: var(--bp-shadow-sm);
  height: 64px;
}
.nav-bar__inner {
  display: flex; align-items: center; justify-content: space-between;
  max-width: 1200px; margin: 0 auto;
  padding: 16px 24px;
  height: 100%;
}

.nav-bar__logo { display: flex; align-items: center; text-decoration: none; }
.nav-bar__logo img { height: 32px; display: block; }

.nav-bar__menu { display: flex; align-items: center; gap: 32px; }
.nav-bar__link {
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body-sm);
  font-weight: var(--bp-font-weight-medium);
  color: rgba(255, 255, 255, 0.85);
  text-decoration: none;
  letter-spacing: var(--bp-font-tracking-wide);
  transition: color var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}
.nav-bar__link:hover { color: var(--bp-color-brand-primary); }
.nav-bar__link[aria-current="page"] { color: var(--bp-color-brand-primary); }

/* Hamburger (hidden on desktop) */
.nav-bar__hamburger { display: none; background: none; border: none; cursor: pointer;
  padding: 4px; }
.nav-bar__hamburger span { display: block; width: 24px; height: 2px;
  background: rgba(255,255,255,0.85); margin: 5px 0;
  transition: all var(--bp-motion-duration-normal) var(--bp-motion-ease-in-out); }
.nav-bar__hamburger[aria-expanded="true"] span:nth-child(1) { transform: rotate(45deg) translate(5px, 5px); }
.nav-bar__hamburger[aria-expanded="true"] span:nth-child(2) { opacity: 0; }
.nav-bar__hamburger[aria-expanded="true"] span:nth-child(3) { transform: rotate(-45deg) translate(5px, -5px); }

/* Mobile */
@media (max-width: 1023px) {
  .nav-bar__hamburger { display: block; }
  .nav-bar__menu {
    position: fixed; top: 60px; left: 0; right: 0;
    background: rgba(45, 42, 38, 0.98);
    backdrop-filter: blur(12px);
    flex-direction: column; gap: 0; padding: 12px 24px 24px;
    transform: translateY(-100%); opacity: 0;
    transition: all var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
  }
  .nav-bar__menu--open { transform: translateY(0); opacity: 1; }
  .nav-bar__link { padding: 12px 0; width: 100%; border-bottom: 1px solid rgba(255,255,255,0.06); }
  .nav-bar__cta { margin-top: 16px; width: 100%; text-align: center; }
}

@media (min-width: 1024px) {
  .nav-bar__hamburger { display: none !important; }
  .nav-bar__menu { display: flex !important; /* always visible */ }
}
```

---

## Mobile Nav Drawer Alternative

For more complex mobile navigation, use a full-screen drawer instead of a dropdown menu:
- Same background (`rgba(45,42,38,0.98)`)
- Full viewport height
- Links are vertically stacked with larger padding (16px top/bottom)
- CTA at the bottom of the drawer
- Close button (X) in top-right
- Slide-in animation from right: `300ms ease-out`
- See `drawers.md` for implementation details

---

## Usage Rules

- Nav bar is `position: fixed` — all pages must have `padding-top: 64px`
- CTA button is always visible on all breakpoints (even when nav links are hidden)
- Icon-only nav items (search, profile) should have `aria-label`
- Logo links to homepage — don't use a logo with alt text that isn't the brand name
- Active page link gets `aria-current="page"` attribute
- Dropdown sub-navigation uses `--bp-z-dropdown` (z-index: 200) if needed
- Max 6 nav items on desktop — more should go in a "More" dropdown
