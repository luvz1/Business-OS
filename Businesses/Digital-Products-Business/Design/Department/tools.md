# Design Department Tools

> **Purpose:** Registry of design tools, libraries, and skills available to the Design Department.
> **Owner:** Design Department

---

## Installed Tools

### 1. Motion (motiondivision/motion)

| Field | Value |
|-------|-------|
| **Type** | Animation library for React |
| **Source** | https://github.com/motiondivision/motion |
| **Purpose** | Professional web animations, micro-interactions, scroll animations, conversion-focused UI |
| **Use Cases** | Landing page animations, product reveals, CTA animations, scroll-triggered reveals |
| **Status** | 📦 Available for landing page implementation |

**Usage Guidelines:**
- Use for fade-in animations on scroll (replacing current `IntersectionObserver` fade-in)
- Product feature reveals with staggered entrance
- CTA button micro-interactions (hover, pulse, attention)
- Trust badge and testimonial card entrance animations

### 2. UI-UX-Pro-Max-Skill

| Field | Value |
|-------|-------|
| **Type** | Design skill framework |
| **Source** | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill |
| **Purpose** | Landing page optimization, Gumroad optimization, product presentation, brand consistency |
| **Scope** | Design Department only (not installed globally) |
| **Status** | 📦 Available for design workflow |

**Application Areas:**
- Landing page visual hierarchy optimization
- Gumroad product page styling improvements
- Product presentation and cover design guidance
- Conversion-focused layout recommendations
- Brand consistency enforcement across platforms

### 3. Brand Style Guide

| Field | Value |
|-------|-------|
| **File** | `Design/brand_style.json` |
| **Type** | JSON specification |
| **Status** | ✅ Active |
| **Reference** | Single source of truth for all visual decisions |

## Design Assets Directory

| Path | Purpose |
|------|---------|
| `Design/brand_style.json` | Brand identity (colors, typography, voice, platforms) |
| `Design/Department/` | Department structure and workflows |
| `Assets/Creatives/` | Generated creative assets (organized by platform) |
| `Products/Assets/` | Product-specific design files (covers, thumbnails) |
