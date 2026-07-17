# Brand Department

> **Purpose:** Owns and protects the Calm Mind Blueprint brand identity — visual, verbal, and experiential.
> **Owner:** Brand Department
> **Status:** ✅ Operational

---

## Mission

Make The Calm Mind Blueprint recognizable, trustworthy, and professional across every customer touchpoint. Everything must look and feel like one company — not a collection of random experiments.

## Brand Identity

| Attribute | Value |
|-----------|-------|
| **Brand Name** | The Calm Mind Blueprint |
| **Short Name** | Calm Mind |
| **Studio Name** | Blueprint Studios |
| **Tagline** | Science-backed anxiety relief, made practical. |
| **Founder** | Tyler Nduk |
| **Founder Handle** | @dcalmmind |

## Brand Pillars

1. **Evidence over Anecdote** — Cite the science. Trust is earned through credibility.
2. **Action over Theory** — Every asset has a takeaway. Practical > abstract.
3. **Accessibility over Jargon** — Explain, don't impress. Warm, not clinical.
4. **Consistency over Intensity** — Small daily practices. Reliable brand presence.
5. **Progress over Perfection** — Recovery isn't linear. Neither is brand building.

## URLs

| Property | URL |
|----------|-----|
| Website | https://blueprintstudios.site |
| Gumroad | https://blueprintstudios.gumroad.com |
| Instagram | https://instagram.com/dcalmmind |
| Pinterest | https://pinterest.com/thecalmmindz |
| TikTok | https://tiktok.com/@thecalmmindz |
| Bluesky | https://bsky.app/profile/calmmindz.bsky.social |
| Reddit | https://reddit.com/user/thecalmmindz |
| Quora | https://quora.com/profile/Calmmind |

---

## Cross-Department Communication

### ↔️ Design Department

The **Design Department** (`Design/`) is the primary executor of Brand visual identity — it converts brand guidelines into actual assets (covers, interiors, templates, exports, mockups, and landing pages).

| Brand Asset | Design Owner | Design Pipeline |
|---|---|---|
| Product covers | Cover-Engine | `Design/Cover-Engine/cover_engine.py` |
| Workbook/ebook interiors | Interior-Layout-Engine | `Design/Interior-Layout-Engine/` |
| Canva/PDF templates | Template-Engine | `Design/Template-Engine/template_engine.py` |
| Social media images | Export-Engine (from covers) | `Design/Export-Engine/export_engine.py` |
| Mockups | Mockup-Engine | `Design/Mockup-Engine/mockup_engine.py` |

**Canonical Brand Source:** `Design/brand_style.json` — the single source of truth for brand colors, typography, and voice.

**Quality feedback loop:** Brand-Guardian audits → findings reported to Design → Design remediates → Brand re-audits.

### 🏭 Product Factory

The **Products/Factory** (`Products/Factory/product_factory.py`) calls the **Design/Product-Factory** orchestrator to render all product assets. Products/Factory is the entry point; Design engines do the actual rendering.

| Step | Owner | Location |
|---|---|---|
| Product metadata generation | Products/Factory | `Products/Factory/product_factory.py` |
| Design rendering pipeline | Design/Product-Factory | `Design/Product-Factory/product_factory.py` |
| Quality gate (metadata + file existence) | Products/Factory | `Products/Factory/product_factory.py` |
| Dispatch tracking | Products/Factory | `Products/Factory/dispatch_log.jsonl` |
| Gumroad publishing | Gumroad Manager | `Products/Gumroad/gumroad_manager.py` |
