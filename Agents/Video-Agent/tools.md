# Video-Agent — Tools

## MCP Tools

| Tool | Purpose |
|------|---------|
| Playwright | Browser-based testing of video platforms |
| Chrome DevTools | Video rendering inspection |

### WoopSocial MCP (Social Media Publishing)

| Tool | Use Case |
|------|----------|
| **createPost** | Distribute UGC and produced videos across YouTube, TikTok, Instagram, Facebook, LinkedIn, Pinterest, X |
| **createUploadSession** | Upload video files to WoopSocial for platform distribution |
| **completeUploadSession** | Finalize video uploads for multi-platform publishing |
| **getSocialAccountPlatformInputs** | Check platform-specific video requirements (resolution, duration, format per platform) |
| **listSocialAccounts** | Verify which video-friendly platforms are connected |
| **listSocialAccountPosts** | Track video post performance and scheduling |
| **getPost** | Retrieve video post details and engagement metrics |

## Claude Video Vision Tools

| Tool | Purpose |
|------|---------|
| `video_watch` | Extract frames + process audio from video files |
| `video_analyze` | Analyze video structure via ffmpeg filters |
| `video_detail` | Drill into specific video moments |
| `video_info` | Get metadata without processing |
| `video_configure` | Change analysis settings |

## File System Access

| Path | Access | Purpose |
|------|--------|---------|
| `Content/` | Read | Reference written content for video adaptation |
| `Assets/` | Read/Write | Video scripts and production assets |

## Limitations

- Cannot render/edit videos (requires external editor: DaVinci Resolve, Premiere, CapCut)
- Cannot host or distribute videos (platform-specific, hand off to Marketing-Agent)
- Frame analysis limited to supported formats (.mp4, .mov, .avi, .mkv, .webm)
- YouTube analysis requires yt-dlp installed
