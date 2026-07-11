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

| Publishing Channel | Platforms | Method | Status |
|-------------------|-----------|--------|--------|
| **WoopSocial** | TikTok, Instagram, Pinterest | `publishing_bridge.py` → REST API | ✅ Active |
| **Buffer MCP** | YouTube Shorts, Bluesky | `buffer-outbox/` → Buffer MCP | ✅ Active |
| **Manual** | Reddit, Quora, Medium | Saved to `pending-publishes/` | 🟡 Manual process |

---

## How Content Lands in the Buffer Outbox

1. Content Factory generates a video or post
2. `publishing_bridge.publish(platform="youtube"|"bluesky")` is called
3. The bridge detects it's a Buffer-routed platform
4. A structured JSON file is written to `output/buffer-outbox/`
5. The file contains: text, hashtags, media path, platform-specific metadata,
   and hints for the Buffer MCP call

## Confirmed Channels (Tested 2026-07-10)

| Platform | Buffer Channel ID | Channel Name | Status |
|----------|------------------|--------------|--------|
| **YouTube** | `6a418ffb5ab6d2f106819b17` | CalmMind | ✅ Text-only ❌ / Video ✅ |
| **Bluesky** | `6a41922f5ab6d2f10681a24f` | Calmmindz | ✅ Text ✅ / Image ⚠️ (needs public URL) |

> **Org:** `6a418da6d0bf4334f89590de` — "My Organization" (calmmind540@gmail.com)
> **Token source:** `BUFFER_ACCESS_TOKEN` in `.env` (hardcoded in `.mcp.json`)

## Buffer MCP Tools

After a session restart with the updated `.mcp.json`, the Buffer MCP provides:

| MCP Tool | REST Equivalent | Purpose |
|----------|---------------|---------|
| `mcp__buffer__use_buffer_api` (action: `"listOrganizations"`) | `GET /organizations` | List Buffer accounts |
| `mcp__buffer__use_buffer_api` (action: `"listChannels"`) | `GET /channels` | List connected social channels per org |
| `mcp__buffer__use_buffer_api` (action: `"createPost"`) | `POST /posts` | Create and publish/schedule posts |
| `mcp__buffer__use_buffer_api` (action: `"listPosts"`) | `GET /posts` | List existing posts |
| `mcp__buffer__use_buffer_api` (action: `"getPost"`) | `GET /posts/{id}` | Get post details |
| `mcp__buffer__use_buffer_api` (action: `"deletePost"`) | `DELETE /posts/{id}` | Remove a post |
| `mcp__buffer__use_buffer_api` (action: `"createIdea"`) | `POST /ideas` | Create an idea for later |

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

```json
// Via MCP
mcp__buffer__use_buffer_api({action: "listOrganizations"})
mcp__buffer__use_buffer_api({
  action: "listChannels",
  payload: {organizationId: "6a418da6d0bf4334f89590de"}
})
```

> **Known org:** `6a418da6d0bf4334f89590de` — "My Organization"
> **YouTube channel:** `6a418ffb5ab6d2f106819b17` — "CalmMind"
> **Bluesky channel:** `6a41922f5ab6d2f10681a24f` — "Calmmindz"

### 3. Read each outbox item

Read the JSON file at the path shown by `buffer-outbox`.

### 4. Post via Buffer MCP

**YouTube Shorts** — requires a video URL and YouTube metadata. Uses the `use_buffer_api` wrapper with `action: "createPost"`:

```json
mcp__buffer__use_buffer_api({
  action: "createPost",
  payload: {
    channelId: "6a418ffb5ab6d2f106819b17",
    text: "Video description with #hashtags",
    schedulingType: "automatic",
    mode: "addToQueue",
    media: {video: {url: "https://example.com/video.mp4"}},
    metadata: {
      youtube: {
        title: "Video Title",
        categoryId: "22",
        privacy: "public"
      }
    }
  }
})
```

> **⚠️ Buffer requires a public URL for video uploads.** Videos generated locally
> by the Content Factory (under `Production/Videos/`) do not have public URLs.
> Options to solve this:
> 1. Upload renders to a public S3 bucket, GitHub release, or CDN
> 2. Use YouTube's own upload API directly for local files
> 3. The outbox marks `media.needs_upload: true` — a future consumer script
>    could upload and then trigger the Buffer post
>
> **Text-only YouTube posts always fail** — Buffer's API rejects them with
> "YouTube posts require a video."

**Bluesky (text-only)** — confirmed working as of 2026-07-10:

```json
mcp__buffer__use_buffer_api({
  action: "createPost",
  payload: {
    channelId: "6a41922f5ab6d2f10681a24f",
    text: "Your post content here. #hashtag",
    schedulingType: "automatic",
    mode: "addToQueue"
  }
})
```

**Bluesky (with image)** — image URL must be publicly accessible:

```json
mcp__buffer__use_buffer_api({
  action: "createPost",
  payload: {
    channelId: "6a41922f5ab6d2f10681a24f",
    text: "Post with image #hashtag",
    schedulingType: "automatic",
    mode: "addToQueue",
    media: {image: {url: "https://example.com/image.jpg"}}
  }
})
```

> **Note:** Pollinations AI generates images at public URLs (used by the Content
> Factory for TikTok/Instagram/Pinterest). Bluesky image support via Buffer MCP
> requires a public URL — the same Pollinations URLs would work here.

### 5. Archive processed items

After successful publishing, delete or move the outbox JSON file to prevent
double-posting. Claude Code handles this automatically.

---

## Error Handling

- **Unauthorized (401)**: The API token in `.mcp.json` is stale. Refresh from
  https://publish.buffer.com/settings/api and update both `.mcp.json` and
  `MCP/.mcp.json`. Kill and restart the Claude Code session for changes to take effect.
- **"YouTube posts require a video"**: Buffer rejects text-only YouTube posts. A
  public video URL is required. This is a Buffer API limitation, not a code bug.
- **No YouTube channel in Buffer**: The user needs to connect a YouTube account
  in Buffer's web UI first
- **No Bluesky channel in Buffer**: The user needs to connect a Bluesky account
  in Buffer's web UI first
- **Video too large**: Buffer has a 1 GB limit for video uploads
- **Image needs public URL**: Buffer MCP cannot accept local file paths for
  image/video assets. `needs_upload: true` in outbox signals this. The image
  must be hosted at a publicly accessible URL.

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

### Bluesky (text-only)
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
    "hint": "Use Buffer MCP createPost with text content only."
  }
}
```

### Bluesky (with image)
```json
{
  "platform": "bluesky",
  "timestamp": "2026-07-10T12-00-00.000000",
  "bridger_id": "abc12345",
  "content": {
    "text": "Post text with image #hashtag",
    "image_path": "../renders/image.jpg"
  },
  "media": {
    "image_path": "../renders/image.jpg",
    "local_path": "../renders/image.jpg",
    "needs_upload": true
  },
  "buffer_mcp": {
    "action": "createPost",
    "hint": "Use Buffer MCP createPost with image asset (image.url must be a public URL, not a local path).",
    "assets": [{"image": {"url": "<PUBLIC_URL_REQUIRED>"}}]
  }
}
```

---

## Verification

After publishing via Buffer MCP, verify by:
1. Checking `listPosts` with the channel ID
2. Visiting the YouTube/Bluesky channel directly
3. Running `python cli.py stats --days 1` to see published counts
