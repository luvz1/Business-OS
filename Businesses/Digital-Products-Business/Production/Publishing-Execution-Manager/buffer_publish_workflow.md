# Buffer MCP Publishing Workflow

> **Purpose:** Document how Claude Code picks up buffer-outbox items and publishes them via the Buffer MCP.
> **Owner:** Publishing Execution Manager
> **Last Updated:** 2026-07-07

---

## Overview

The Content Factory routes YouTube Shorts and Bluesky posts to a `buffer-outbox/`
directory as structured JSON files. Claude Code reads these files and publishes
them through the official Buffer MCP server at `https://mcp.buffer.com/mcp`.

## Platform Division

| Publishing Channel | Platforms | Method |
|-------------------|-----------|--------|
| **WoopSocial** | TikTok, Instagram, Pinterest | `publishing_bridge.py` → REST API |
| **Buffer MCP** | YouTube Shorts, Bluesky | `buffer-outbox/` → Buffer MCP |
| **Manual** | Reddit, Quora, Medium | Saved to `pending-publishes/` |

---

## How Content Lands in the Buffer Outbox

1. Content Factory generates a video or post
2. `publishing_bridge.publish(platform="youtube"|"bluesky")` is called
3. The bridge detects it's a Buffer-routed platform
4. A structured JSON file is written to `output/buffer-outbox/`
5. The file contains: text, hashtags, media path, platform-specific metadata,
   and hints for the Buffer MCP call

## Buffer MCP Tools

After a session restart with the updated `.mcp.json`, the Buffer MCP provides:

| Tool | Purpose |
|------|---------|
| `listOrganizations` | List Buffer accounts |
| `listChannels` | List connected social channels per org |
| `createPost` | Create and publish/schedule posts |
| `listPosts` | List existing posts |
| `getPost` | Get post details |
| `deletePost` | Remove a post |
| `createIdea` | Create an idea for later |

---

## Step-by-Step: Publishing Buffer Outbox Items

### 1. Check pending items

```bash
python cli.py buffer-outbox
```

Or for raw JSON:

```bash
python cli.py buffer-outbox --json
```

### 2. Get Buffer organization and channels

Use the Buffer MCP tools directly:

```
mcp__buffer__listOrganizations({})
mcp__buffer__listChannels({organizationId: "<org-id>"})
```

### 3. Read each outbox item

Read the JSON file at the path shown by `buffer-outbox`.

### 4. Post via Buffer MCP

**YouTube Shorts** — requires a video URL and YouTube metadata:

```
mcp__buffer__createPost({
  channelId: "<youtube-channel-id>",
  text: "<description>",
  schedulingType: "automatic",
  mode: "addToQueue",  # or "shareNow" for immediate
  assets: [{video: {url: "<public-video-url>"}}],
  metadata: {
    youtube: {
      title: "<video title>",
      categoryId: "22",
      privacy: "public"
    }
  }
})
```

> **Note:** Buffer requires a **public URL** for video uploads. If the video
> is local-only, you'll need to host it temporarily or use a different approach.
> For now, Claude Code will note this requirement when it encounters local media.

**Bluesky** — text-only post (or text + image):

```
mcp__buffer__createPost({
  channelId: "<bluesky-channel-id>",
  text: "<post text with hashtags>",
  schedulingType: "automatic",
  mode: "addToQueue",  # or "shareNow"
})
```

### 5. Archive processed items

After successful publishing, delete or move the outbox JSON file to prevent
double-posting. Claude Code handles this automatically.

---

## Error Handling

- **No Buffer organizations**: The MCP returns `"Unauthorized"` — the API token
  needs to be refreshed from https://publish.buffer.com/settings/api
- **No YouTube channel in Buffer**: The user needs to connect a YouTube account
  in Buffer's web UI first
- **No Bluesky channel in Buffer**: The user needs to connect a Bluesky account
  in Buffer's web UI first
- **Video too large**: Buffer has a 1 GB limit for video uploads

---

## Outbox JSON Format

### YouTube
```json
{
  "platform": "youtube",
  "timestamp": "2026-07-07T12-00-00.000000",
  "bridger_id": "abc12345",
  "content": {
    "text": "Description with hashtags",
    "title": "Video Title",
    "privacy": "public",
    "category": "22",
    "tags": ["mindfulness", "anxiety"],
    "description": "Full description text"
  },
  "media": {
    "video_path": "renders/video.mp4",
    "local_path": "renders/video.mp4",
    "needs_upload": true
  },
  "buffer_mcp": {
    "action": "createPost",
    "hint": "Use Buffer MCP createPost with video asset..."
  }
}
```

### Bluesky
```json
{
  "platform": "bluesky",
  "timestamp": "2026-07-07T12-00-00.000000",
  "bridger_id": "abc12345",
  "content": {
    "text": "Post text (≤300 chars) #hashtag",
    "max_chars": 300
  },
  "media": {},
  "buffer_mcp": {
    "action": "createPost",
    "hint": "Use Buffer MCP createPost with text content"
  }
}
```

---

## Verification

After publishing via Buffer MCP, verify by:
1. Checking `listPosts` with the channel ID
2. Visiting the YouTube/Bluesky channel directly
3. Running `python cli.py stats --days 1` to see published counts
