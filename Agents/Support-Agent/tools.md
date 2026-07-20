# Support Agent — Tools

> **Purpose:** Available tools and integrations for customer support operations.
> **Owner:** Support-Agent
> **Last Updated:** 2026-07-20

---

## MCP Servers

| Tool | Purpose | Status |
|------|---------|--------|
| WebSearch | Research common support issues and resolution guides | ✅ Ready |
| WebFetch | Fetch Gumroad product pages and order references | ✅ Ready |

## API Keys & Environment

| Variable | Purpose | Status |
|----------|---------|--------|
| `RESEND_API_KEY` | Transactional email via Resend Python SDK | ⚠️ Configured in business .env |
| `RESEND_FROM_EMAIL` | Sender address for support replies (`hello@blueprintstudios.site`) | ⚠️ Pending setup |
| `RESEND_FROM_NAME` | Sender display name for support replies | ⚠️ Pending setup |

## Python Packages

| Package | Purpose |
|---------|---------|
| `resend` | Send support emails, canned responses, follow-ups |

## Supporting Files

| File | Purpose |
|------|---------|
| `Businesses/Digital-Products-Business/Customer/overview.md` | Support SLA targets, channel status |
| `Businesses/Digital-Products-Business/Customer/SOPs/support-templates.md` | Response templates |
| `Agents/Support-Agent/memory.md` | Persistent product and customer context |

## Communication Channels

| Channel | Method | Tooling |
|---------|--------|---------|
| Email (hello@blueprintstudios.site) | Resend API via Python | `resend` package |
| Gumroad Messages | Gumroad dashboard (manual) | WebFetch for reading |
| Social Comments | Manual monitoring | WebSearch for alerts |

## Future Tools Required

| Tool | Purpose | Priority |
|------|---------|----------|
| Resend MCP Server | First-class email via MCP instead of raw Python | High |
| Gumroad API | Order verification and refund processing | High |
| Support Ticketing | Ticket tracking and SLA monitoring | Medium |
| CSAT Survey | Post-resolution satisfaction surveys | Medium |
