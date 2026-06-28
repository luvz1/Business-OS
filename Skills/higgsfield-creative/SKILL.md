# 🎨 Higgsfield AI Creative Skill

> **Purpose:** AI-powered visual media generation using Higgsfield AI — image, video, and avatar creation
> **Owner:** Creative-Agent

---

## 1. Overview

The Higgsfield AI Creative skill connects to Higgsfield AI's MCP server, enabling generation of images, videos, and creative assets directly from Claude. It supports text-to-image, text-to-video, image-to-video, avatar generation, and video upscaling — turning creative briefs into visual assets.

**MCP Server:** `higgsfield` — Remote HTTP at `https://mcp.higgsfield.ai/mcp`
**Auth:** OAuth via browser (`higgsfield auth login`)

## 2. Tools & Capabilities

| Capability | Description |
|---|---|
| Text-to-Image | Generate images from text descriptions |
| Text-to-Video | Generate video clips from text prompts |
| Image-to-Video | Animate still images into video |
| Avatar Generation | Create AI avatars |
| Video Upscaling | Enhance video resolution and quality |

## 3. Agent Mapping

| Agent | Access | Use Case |
|---|---|---|
| **Creative-Agent** | ✅ Primary | Visual asset generation workflows |
| **Content-Agent** | ✅ Recommended | Blog featured images, social graphics |
| **Marketing-Agent** | ✅ Recommended | Campaign visuals, ad creatives |
| **Video-Agent** | ✅ Recommended | Video generation, thumbnails, upscaling |

## 4. Skills

### 4.1 Image Generation

Generate AI images using Higgsfield AI for social graphics, blog featured images, campaign visuals, and brand assets.

**Usage:** `Generate an image of [description] with Higgsfield`

### 4.2 Video Generation

Create short-form video content from text descriptions or animate existing images.

**Usage:** `Generate a video of [description] with Higgsfield`

### 4.3 Avatar Creation

Generate AI avatars for profiles, branding, and character designs.

**Usage:** `Create an avatar in style [style] with Higgsfield`

### 4.4 Batch Campaign Production

Generate multiple visual assets for campaigns using Higgsfield's generation models in sequence, maintaining consistent style across asset packs.

**Usage:** `Create a campaign visual pack for [campaign name] with [N] assets for [platforms]`

## 5. Configuration

| Variable | Required | Source |
|---|---|---|
| (none — OAuth via browser) | No API key needed | `! higgsfield auth login` |

## 6. Setup

```bash
# Install the Higgsfield CLI
npm install -g @higgsfield/cli

# Authenticate (opens browser)
higgsfield auth login
```

## 7. Tips

- Authenticate first via `higgsfield auth login` before using MCP tools
- Generate 2-3 variants per asset for best results
- Check platform-specific dimensions before generating
- Use image-to-video for product demonstrations
- Video upscaling works best with source resolution 720p+

---

*Skill version: 1.0.0 · Last updated: 2026-06-17*
