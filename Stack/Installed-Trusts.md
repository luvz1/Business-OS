# 🔐 Installed Trusts

> **Purpose:** Registry of third-party platforms, services, and APIs that this Business-OS trusts with authentication, data access, or automated operations.
> **Owned By:** Infrastructure-Agent · **Last Updated:** 2026-07-21

---

## Active Trusts

| Trust | Type | Purpose | Status | Credential Location |
|---|---|---|---|---|
| GitHub | OAuth / Token | Code repository, CI/CD, PR management | 🟢 Active | `.env` → `GITHUB_TOKEN` |
| Firecrawl | API Key | Web scraping & search | 🟢 Active | `.env` → `FIRECRAWL_API_KEY` |
| WoopSocial | API Key | Social media publishing | 🟢 Active | `.env` → `WOOPSOCIAL_API_KEY` |
| Google Search Console | OAuth | Search analytics & indexing | 🟢 Active | OAuth consent / `.env` |
| Pollinations | API Key | AI image & text generation | 🟢 Active | `.env` → `POLLINATIONS_API_KEY` |
| NotebookLM | Cookie | Research notebook querying | 🟢 Active | Session cookie (auto-managed) |
| Google Cloud | API Key | Gemini, Cloud Storage | 🟢 Active | `.env` → `GOOGLE_API_KEY` |
| Gumroad | OAuth | Product sales & licensing | 🟢 Active | `.env` → `GUMROAD_CLIENT_ID`/`SECRET` |

---

## Trust Grading

| Grade | Meaning |
|---|---|
| 🟢 Active | Fully configured and operational |
| 🟡 Limited | Some features restricted or degraded |
| 🔴 Revoked | Access removed or expired |

---

## Security Notes

- All credentials stored in `.env` (not committed to git)
- OAuth tokens auto-refreshed where supported
- API keys rotated via `Operations/API-Management/key_rotator.py`
- Access audit logged via `Operations/Security/audit_trail.py`
