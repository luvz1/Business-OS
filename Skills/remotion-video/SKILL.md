# 🎬 Remotion Video Skill

> **Purpose:** Programmatic video creation using the Remotion React framework with AI-assisted documentation lookup
> **Owner:** Remotion-Agent

---

## 1. Overview

The Remotion Video skill enables creating programmatic, data-driven videos using the Remotion framework (React-based video creation). The Remotion MCP indexes Remotion's documentation into a vector database, allowing natural language queries for API usage, code examples, and best practices.

**MCP Server:** `remotion` — stdio via `npx @remotion/mcp@latest`
**Auth:** None required (public access, test phase)

## 2. Tools & Capabilities

| Capability | Description |
|---|---|
| Documentation Query | Search Remotion's documentation via vector database |
| Code Examples | Retrieve code examples for Remotion components |
| Composition Design | Create and modify Remotion compositions in TypeScript/React |
| Render Pipeline | Render compositions to MP4 via Remotion CLI |

## 3. Agent Mapping

| Agent | Access | Use Case |
|---|---|---|
| **Remotion-Agent** | ✅ Primary | Video composition and render workflows |
| **Video-Agent** | ✅ Recommended | Programmatic video pipeline alongside traditional video |
| **Creative-Agent** | 🔄 Secondary | Asset animation via Remotion |
| **Content-Agent** | 🔄 Secondary | Animated content for lead magnets and social |

## 4. Usage

### 4.1 Documentation Query
Ask questions about Remotion's API, components, and best practices.

**Usage:** `How do I create a [specific effect] in Remotion?`

### 4.2 Video Composition
Create programmatic video content using Remotion components.

**Usage:** `Create a video composition that [description]`

### 4.3 Template Creation
Design reusable video templates with parameterized props.

**Usage:** `Create a reusable template for [video type]`

## 5. Setup

1. The `remotion` MCP server is configured in `.mcp.json`
2. No API key required
3. Node.js + npm required for rendering
