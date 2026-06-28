# 🧠 KIE-Agent — Memory

> **Purpose:** Persistent context and learned information
> **Owner:** Operations
> **Last Updated:** 2026-06-18

---

## MCP Configuration

**Package:** `@felores/kie-ai-mcp-server@3.5.0`
**Run command:** `npx -y @felores/kie-ai-mcp-server`
**API key:** `KIE_AI_API_KEY` in `.env`
**Tools available:** 29 (all enabled)

## Auth Status

| Item | Status | Details |
|------|--------|---------|
| API Key | ✅ Configured | Stored in `.env` |
| MCP Server Connection | ✅ Verified | Starts with 29 tools loaded |
| Tool Filtering | All enabled | No tool restrictions set |

## Known Models (by Category)

### Image Generation
- Nano Banana, Midjourney, GPT Image 2, Flux, Recraft, Ideogram

### Video Generation
- Veo 3, Kling, Runway, Wan, Hailuo, ByteDance

### Music/Audio
- Suno (music), ElevenLabs (speech/TTS)

### Other
- Topaz (upscaling), HappyHorse (animation)

## Cost Model

*To be documented as models are tested and costs discovered.*

## Usage Notes

- The server caches tool configurations on first start
- All 29 tools are accessible via the standard MCP interface
- No OAuth setup required — only the API key
- Free API key tier available at https://kie.ai/api-key
