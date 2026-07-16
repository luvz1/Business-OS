# Tabs

> **Purpose:** Horizontal tab navigation for switching between grouped content sections.
> **States:** default, hover, active, focus, disabled

---

## Tabs

| Property | Value |
|----------|-------|
| Tab padding | `10px 20px` |
| Tab font | `14px` Inter, 500 weight |
| Border (inactive) | `transparent` |
| Border (active) | `2px solid --bp-color-brand-primary` (bottom) |
| Color (inactive) | `--bp-color-text-secondary` |
| Color (hover) | `--bp-color-text-primary` |
| Color (active) | `--bp-color-brand-primary` |
| Panel padding | `24px 0` |
| Transition | `all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out)` |

```html
<div class="tabs">
  <div class="tabs__nav" role="tablist" aria-label="Product features">
    <button class="tabs__tab tabs__tab--active" role="tab" aria-selected="true" aria-controls="panel-1" id="tab-1">
      Overview
    </button>
    <button class="tabs__tab" role="tab" aria-selected="false" aria-controls="panel-2" id="tab-2">
      Features
    </button>
    <button class="tabs__tab" role="tab" aria-selected="false" aria-controls="panel-3" id="tab-3">
      Pricing
    </button>
  </div>
  <div class="tabs__panel" role="tabpanel" id="panel-1" aria-labelledby="tab-1">
    <p>Overview content here.</p>
  </div>
  <div class="tabs__panel" role="tabpanel" id="panel-2" aria-labelledby="tab-2" hidden>
    <p>Features content here.</p>
  </div>
  <div class="tabs__panel" role="tabpanel" id="panel-3" aria-labelledby="tab-3" hidden>
    <p>Pricing content here.</p>
  </div>
</div>
```

```css
.tabs__nav {
  display: flex; gap: 0;
  border-bottom: 1px solid var(--bp-color-border-light);
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}

.tabs__tab {
  flex-shrink: 0;
  padding: var(--bp-space-5) var(--bp-space-7);
  background: none; border: none; cursor: pointer;
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body-sm);
  font-weight: var(--bp-font-weight-medium);
  color: var(--bp-color-text-secondary);
  border-bottom: 2px solid transparent;
  transition: all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
  white-space: nowrap;
}
.tabs__tab:hover { color: var(--bp-color-text-primary); }
.tabs__tab--active { color: var(--bp-color-brand-primary);
  border-bottom-color: var(--bp-color-brand-primary); }
.tabs__tab:focus-visible { outline: 2px solid var(--bp-color-brand-primary);
  outline-offset: -2px; border-radius: 4px; }
.tabs__tab:disabled { opacity: var(--bp-opacity-disabled); cursor: not-allowed; }

.tabs__panel { padding: var(--bp-space-8) 0; }
.tabs__panel[hidden] { display: none; }
```

---

## Pills Tab Variant

Use for settings, configuration, or filter-style tab groups:

```css
.tabs--pills .tabs__nav { border-bottom: none; gap: 4px; }
.tabs--pills .tabs__tab {
  border: 1px solid var(--bp-color-border);
  border-radius: var(--bp-radius-full);
  padding: 6px 16px;
  font-size: var(--bp-font-size-caption);
}
.tabs--pills .tabs__tab--active {
  background: var(--bp-color-brand-primary);
  color: white; border-color: var(--bp-color-brand-primary);
}
```

---

## JavaScript Behavior

```javascript
tabs.forEach(tab => {
  tab.addEventListener('click', () => {
    // Deactivate all tabs
    tabs.forEach(t => { t.classList.remove('tabs__tab--active');
      t.setAttribute('aria-selected', 'false'); });
    // Hide all panels
    panels.forEach(p => p.hidden = true);
    // Activate clicked tab and its panel
    tab.classList.add('tabs__tab--active');
    tab.setAttribute('aria-selected', 'true');
    document.getElementById(tab.getAttribute('aria-controls')).hidden = false;
  });
});
```

## Usage Rules

- Must use `role="tablist"`, `role="tab"`, `role="tabpanel"` for accessibility
- `aria-selected` on tabs, `aria-controls` linking to panel `id`
- `aria-labelledby` on panels linking back to tab `id`
- Hidden panels use `hidden` attribute, not display:none directly
- Active tab indicator is the bottom border (2px teal)
- Horizontal scroll on mobile (swipeable tab strip)
- Max 7 tabs — more should use a "More" dropdown or nav pattern
