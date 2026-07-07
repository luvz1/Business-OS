# Brand Department Workflows

> **Purpose:** Standard operating workflows for brand management.
> **Owner:** Brand Department

---

## Workflow 1: New Asset Brand Check

1. Load brand color palette from `Brand/guidelines/colors.md`
2. Compare asset colors against approved hex values
3. Verify typography matches `Brand/guidelines/typography.md`
4. Check voice/tone against `Brand/guidelines/voice.md`
5. Document any deviations and fix before publishing

## Workflow 2: Social Profile Branding

1. Load brand avatar from `Brand/Assets/Logo/`
2. Set profile picture — use logo on calm_teal background
3. Set header/banner — use gradient `#4A9E8E` → `#2D2A26`
4. Write bio using brand voice (check voice.md)
5. Include link to `https://blueprintstudios.gumroad.com`
6. Use `#CalmMind` or `#TheCalmMindBlueprint` as hashtag

## Workflow 3: Product Brand Consistency

1. Load product cover from `Brand/Products/<Product>/`
2. Cover must use brand color palette
3. Title in Playfair Display Bold 700
4. Tagline or subtitle in Inter Regular
5. Logo in bottom-right corner
6. Export at correct aspect ratio for marketplace
7. Upload to Gumroad

## Workflow 4: Landing Page Brand Migration

Use this when updating landing page to match brand:

1. Replace all `#1a1a2e` (legacy dark) with `#2D2A26` (Deep Charcoal)
2. Replace all `#4facfe` (legacy blue) with `#4A9E8E` (Calm Teal)
3. Replace all `#00f2fe` (legacy cyan) with `#8CBEB2` (Soft Sage)
4. Replace all `#16213e`, `#0f3460` (legacy dark blues) with `#2D2A26`
5. Add Playfair Display for all headings
6. Change CTA gradients from blue to Calm Teal + Warm Amber
7. Test on mobile, tablet, desktop
8. Deploy via Netlify
9. Verify all sections render correctly
