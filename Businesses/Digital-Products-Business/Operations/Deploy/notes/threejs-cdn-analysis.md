# Three.js CDN — MED-013 Analysis

> **Purpose:** Document the Three.js CDN dependency and self-hosting recommendation
> **Date:** 2026-07-13

---

## Current State

Three.js v128 is loaded from CDN in 2 files:

| File | Line | CDN URL |
|------|------|---------|
| `Operations/Deploy/index.html` | 1274 | `https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js` |
| `Operations/Deploy/components/hero-section.html` | 316 | `https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js` |

Both files have a graceful fallback: if the CDN fails to load, the 3D canvas is hidden and a console warning is emitted.

## Risk

1. **CDN dependency** — If cdnjs is blocked, slow, or down, the hero section degrades without the 3D particle effect
2. **Version pinned** — `r128` is several major versions behind current (r175+)
3. **No bundling** — No package.json or npm dependency tracking for Three.js version management
4. **Duplicated load code** — The `loadThree()` function is defined identically in both files

## Recommendation

### Option A: Self-host (recommended)
1. Create `Operations/Deploy/vendor/three.min.js` (or download at build time)
2. Update `loadThree()` in both files to load from local path first, CDN as fallback

### Option B: Upgrade + Bundle
1. Add `three` to `package.json` in a future build pipeline
2. Bundle with esbuild/webpack
3. Use ES module imports instead of script tag

### Option C: Keep CDN with fallback (current — acceptable)
The graceful fallback (`canvasContainer.style.display = 'none'`) means the page still works without 3D.

**Priority:** Medium — the site functions without Three.js, but the hero section is the first thing visitors see.
