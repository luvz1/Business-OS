# Tooltips

> **Purpose:** Short contextual information revealed on hover or focus.
> **States:** hidden, visible

---

## Tooltip

| Property | Value |
|----------|-------|
| Background | `--bp-color-text-primary` (#2D2A26) |
| Text color | `#FFFFFF` |
| Font size | `12px` |
| Padding | `6px 10px` |
| Radius | `4px` |
| Arrow | `4px` triangle |
| Z-Index | `--bp-z-tooltip` (800) |
| Animation | `fade-in 150ms ease-out` |

```html
<button class="tooltip-trigger" aria-describedby="tooltip-1">
  Hover me
  <span class="tooltip" id="tooltip-1" role="tooltip">This is a tooltip</span>
</button>
```

```css
.tooltip-trigger {
  position: relative;
}

.tooltip {
  position: absolute; bottom: calc(100% + 6px); left: 50%;
  transform: translateX(-50%);
  background: var(--bp-color-text-primary);
  color: white;
  font-size: 12px;
  font-family: var(--bp-font-family-body);
  font-weight: var(--bp-font-weight-normal);
  padding: 6px 10px;
  border-radius: var(--bp-radius-sm);
  white-space: nowrap;
  pointer-events: none;
  z-index: var(--bp-z-tooltip);
  opacity: 0;
  transition: opacity var(--bp-motion-duration-fast) var(--bp-motion-ease-out);
}
.tooltip::after {
  content: ''; position: absolute; top: 100%; left: 50%;
  transform: translateX(-50%);
  border: 4px solid transparent; border-top-color: var(--bp-color-text-primary);
}

.tooltip-trigger:hover .tooltip,
.tooltip-trigger:focus-visible .tooltip { opacity: 1; }

/* Positions */
.tooltip--top { bottom: calc(100% + 6px); left: 50%; transform: translateX(-50%); }
.tooltip--bottom { top: calc(100% + 6px); left: 50%; transform: translateX(-50%); }
.tooltip--bottom::after { top: auto; bottom: 100%;
  border-top-color: transparent; border-bottom-color: var(--bp-color-text-primary); }
.tooltip--left { top: 50%; right: calc(100% + 6px); left: auto;
  bottom: auto; transform: translateY(-50%); }
.tooltip--left::after { top: 50%; left: 100%; transform: translateY(-50%);
  border-top-color: transparent; border-left-color: var(--bp-color-text-primary); }
.tooltip--right { top: 50%; left: calc(100% + 6px); bottom: auto;
  transform: translateY(-50%); }
.tooltip--right::after { top: 50%; left: auto; right: 100%; transform: translateY(-50%);
  border-top-color: transparent; border-right-color: var(--bp-color-text-primary); }
```

---

## Usage Rules

- Tooltips are for short text only (1-5 words) — never paragraphs or formatted content
- Use `role="tooltip"` for accessibility
- Use `aria-describedby` on the trigger element
- Tooltips must not contain interactive content (no buttons, no links)
- Show on hover and focus-visible; hide on blur/mouseout
- Keep tooltip text under 60 characters
- 150ms fade-in only (no delay for show, no fade for hide — instant removal)
- Use bottom positioning by default; avoid if it clips the viewport
- For rich content, use a popover instead of a tooltip
