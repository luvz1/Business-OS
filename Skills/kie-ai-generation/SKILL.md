# 🤖 KIE.ai Generation Skill

> **Purpose:** Unified AI content generation across 45+ image, 70+ video, music, and speech models via kie.ai MCP
> **Owner:** KIE-Agent

---

## 1. Overview

The KIE.ai Generation skill connects to the `@felores/kie-ai-mcp-server` MCP, enabling generation across a wide range of AI models through a single unified API. It covers image generation, video creation, music composition, text-to-speech, and more.

**MCP Server:** `kie-ai` — stdio via `npx -y @felores/kie-ai-mcp-server`
**Auth:** API key in `KIE_AI_API_KEY` env variable
**Tools Available:** 29

## 2. Tools & Capabilities

| Capability | Description |
|---|---|
| Image Generation | Nano Banana, Midjourney, GPT Image 2, Flux, Recraft, Ideogram, etc. |
| Video Generation | Veo 3, Kling, Runway, Wan, Hailuo, ByteDance, etc. |
| Music Generation | Suno music generation |
| Speech Generation | ElevenLabs TTS |
| Upscaling | Topaz video/image enhancement |

## 3. Agent Mapping

| Agent | Access | Use Case |
|---|---|---|
| **KIE-Agent** | ✅ Primary | All generation workflows |
| **Creative-Agent** | ✅ Recommended | Alternative to Higgsfield when specific model needed or credits low |
| **Content-Agent** | ✅ Recommended | Visual assets for content pipeline |
| **Video-Agent** | ✅ Recommended | Video clips, voiceovers, background music |
| **Marketing-Agent** | ✅ Recommended | Campaign creatives, ad videos |

## 4. Usage

### 4.1 Image Generation
Generate images using any of the supported image models.

**Usage:** `Generate an image of [description] using [model] via kie.ai`

### 4.2 Video Generation
Create video content from text prompts or image references.

**Usage:** `Generate a video of [description] via kie.ai`

### 4.3 Audio Generation
Generate music tracks or speech/voiceover audio.

**Usage:** `Generate [music/speech] for [purpose] via kie.ai`

## 5. Setup

1. Add `KIE_AI_API_KEY` to `.env` (get a free key at https://kie.ai/api-key)
2. The `kie-ai` MCP server is configured in `.mcp.json`
3. 29 tools are loaded on server start
