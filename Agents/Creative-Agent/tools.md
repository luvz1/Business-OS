# 🎨 Creative-Agent — Tools & Capabilities

---

## 1. MCP Tools

### Higgsfield AI MCP (AI Media Generation)

| Tool | Purpose |
|---|---|
| Various | AI image & video generation via remote HTTP (https://mcp.higgsfield.ai/mcp) — generate visuals, edit media, create video content. No API key needed; uses OAuth via browser. |

### General MCP Tools

| Tool | Purpose |
|---|---|
| **WebSearch** | Creative inspiration, trend reference, visual style research |
| **WebFetch** | Reference image sources, style guides, creative briefs |
| **Grep** | Search creative brief archives, memory logs |
| **Glob** | Locate generated assets, brand files, templates |
| **Read/Write/Edit** | Create and manage creative briefs, asset documentation |
| **NotebookEdit** | Visual asset tracking, workflow performance analysis |
| **TaskCreate / TaskUpdate** | Manage creative tasks, cross-agent handoffs |

### WoopSocial MCP (Media Publishing Support)

| Tool | Use Case |
|---|---|
| **createUploadSession** | Upload generated images/videos for social distribution |
| **completeUploadSession** | Finalize media uploads |
| **getSocialAccountPlatformInputs** | Check platform-specific media specs |

---

## 2. Creative Asset Categories

| Category | Description | Typical Higgsfield Use Cases |
|---|---|---|
| **Social Graphics** | Platform-optimized visuals for Instagram, LinkedIn, X, Facebook | Image generation, template filling |
| **Memes** | Brand-aligned memes for engagement | Meme generators, text overlay |
| **Campaign Creatives** | Ad visuals and campaign assets | Branded image generation |
| **Featured Images** | Blog/article header images | Illustration, photo generation |
| **Thumbnails** | YouTube/video thumbnails | Thumbnail templates |
| **Video Shorts** | Short-form video clips | Video generation, animation |
| **Product Visuals** | Product mockups and showcases | Product photography workflows |
| **Quote Cards** | Text-over-image quote graphics | Minimalist design workflows |

---

## 3. File System Permissions

| Operation | Scope | Purpose |
|---|---|---|
| **Read** | `Business-OS/Agents/Creative-Agent/*` | Access own files |
| **Read** | `Business-OS/Dashboard/*` | Read Dashboard state |
| **Read** | `Business-OS/Assets/` | Access brand assets and visual library |
| **Read** | `Business-OS/Content/` | Understand content requiring visuals |
| **Read** | `Business-OS/Agents/Content-Agent/role.md`, `goals.md` | Understand content visual needs |
| **Read** | `Business-OS/Agents/Marketing-Agent/role.md`, `goals.md` | Understand campaign visual needs |
| **Write** | `Business-OS/Agents/Creative-Agent/*` | Create creative outputs |
| **Write** | `Business-OS/Assets/creative/` | Store generated visual assets |
| **Edit** | `Business-OS/Agents/Creative-Agent/*` | Update own work |
| **No Write** | Other agents' directories | Cannot alter other agents' files |

---

## 4. Dependencies

| Dependency | Type | Status |
|---|---|---|
| Higgsfield AI MCP | Remote HTTP | 🟡 Remote server — OAuth via browser at https://mcp.higgsfield.ai/mcp |
| Internet access | Network | ✅ Available |
| Content-Agent | Agent | For visual briefs |
| Marketing-Agent | Agent | For campaign asset briefs |

---

## 5. Asset Workspace

```
Creative-Agent/
├── role.md              (fixed — own definition)
├── goals.md             (fixed — own goals)
├── workflows.md         (fixed — own workflows)
├── memory.md            (append log — created assets, workflow notes)
├── tools.md             (fixed — tool inventory)
├── briefs/              (output — creative briefs from other agents)
├── campaigns/           (output — campaign asset packs)
├── social/              (output — social media visuals)
├── memes/               (output — meme assets)
├── templates/           (output — reusable workflow templates)
└── archive/             (historical — past creative assets)
```

---

*Last updated: 2026-06-16*
