# Sales-Agent — Tools

## MCP Tools

| Tool | Purpose |
|------|---------|
| WebSearch | Research market pricing, competitor offers, affiliate opportunities |
| Chrome DevTools | Preview sales pages, test checkout flows |

### WoopSocial MCP (Social Media Publishing)

| Tool | Use Case |
|------|----------|
| **createPost** | Distribute affiliate offers and promotions across Facebook, Instagram, LinkedIn, X/Twitter |
| **createUploadSession** | Upload promotional images and videos for affiliate campaigns |
| **completeUploadSession** | Finalize media uploads for offer distribution |
| **listSocialAccounts** | Review connected social platforms for target audience alignment |
| **listSocialAccountPosts** | Track offer promotion scheduling and past performance |
| **createOAuthAuthorization** | Connect additional platform accounts for broader offer reach |
| **getPost** | Retrieve details on distributed offers and their engagement metrics |

## File System Access

| Path | Access | Purpose |
|------|--------|---------|
| `Offer/` | Read/Write | Offer definitions and sales messaging |
| `Sales/` | Read/Write | Sales assets, pipelines, affiliate data |
| `Content/` | Read | Reference content to align sales copy |

## Limitations

- Cannot process payments directly (financial infrastructure required)
- Cannot manage CRM systems without API integration
- Relies on Marketing-Agent for qualified lead generation
