# 🏗️ Agency Business — Infrastructure

## Tech Stack Overview

```
┌─────────────────────────────────────────────────────────┐
│                  INFRASTRUCTURE LAYER                    │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │
│  │  Project │  │  CRM     │  │  Client  │  │  Finance│  │
│  │  Mgmt    │  │  HubSpot │  │  Portal  │  │  Xero  │   │
│  │  Asana   │  │  Pipedrive│  │  Notion  │  │  Stripe│   │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘  │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │
│  │  Content │  │  Design  │  │  Client  │  │  AI    │   │
│  │  Product │  │  Canva   │  │  Comms   │  │  Tools │   │
│  │  Writer  │  │  Figma   │  │  Slack   │  │  Claude│   │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐    │
│  │           MCP Runtime Layer                      │    │
│  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐    │    │
│  │  │Content │ │Marketing│ │Operations│Autom.  │    │    │
│  │  │ Agent  │ │ Agent  │ │ Agent   │ Agent  │    │    │
│  │  └────────┘ └────────┘ └────────┘ └────────┘    │    │
│  └──────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## Platform Components

### Project Management Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Project Mgmt | Asana / Monday.com | Task + deliverable tracking | $50-200/mo |
| Time Tracking | Toggl / Harvest | Billable hours | $10-30/mo |
| Doc Management | Notion / Confluence | SOPs + knowledge base | $10-20/mo |
| File Storage | Google Drive / Dropbox Business | Asset management | $30-60/mo |
| Client Portal | Notion (shared) / Basecamp | Client-facing access | $0-50/mo |

### CRM & Sales Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| CRM | HubSpot / Pipedrive | Lead + client management | $50-200/mo |
| Proposals | PandaDoc / Qwilr | Client proposals | $30-50/mo |
| Contracts | E-signature (DocuSign / PandaDoc) | Contract signing | $20-40/mo |
| Lead Gen | Apollo / LinkedIn Sales Navigator | Outreach | $80-150/mo |

### Content & Delivery Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Content Creation | Claude + Jasper + ChatGPT | AI copywriting | $50-200/mo |
| Design | Canva Pro / Figma / Adobe | Visual creation | $30-80/mo |
| Video Editing | CapCut / Premiere Pro | Video production | $30-60/mo |
| Social Scheduler | Buffer / Hootsuite | Social posting | $30-100/mo |
| Analytics | GA4 + Looker Studio | Performance tracking | Free |
| SEO Tools | SEMrush / Ahrefs | Keyword + content strategy | $100-200/mo |

### Client Communication Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Team Chat | Slack / Discord | Internal + client channels | $15-30/mo |
| Video Calls | Zoom / Google Meet | Client calls | $15-30/mo |
| Email | Google Workspace | Business email | $15-30/mo |
| Screen Record | Loom | Async client updates | $10-20/mo |

### Finance Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Accounting | Xero / QuickBooks | Bookkeeping | $30-60/mo |
| Invoicing | Stripe / Xero | Client billing | 2.9% + $0.30 |
| Payroll | Gusto / ADP | Team payments | $40-80/mo |
| Expenses | Expensify / Dext | Expense tracking | $10-20/mo |
| Banking | Mercury / Relay | Business banking | Free |

## Infrastructure Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Agency Digital Workspace                    │
│                                                         │
│  ┌─────────────────────────┐  ┌──────────────────┐     │
│  │    Internal Operations   │  │  Client-Facing    │     │
│  │  ┌─────┐ ┌──────┐ ┌───┐  │  │  ┌──────┐ ┌───┐   │     │
│  │  │Asana│ │Notion│ │Slk│  │  │  │Portal│ │Rep│   │     │
│  │  └─────┘ └──────┘ └───┘  │  │  └──────┘ └───┘   │     │
│  └─────────────────────────┘  └──────────────────┘     │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │              Integration Layer                    │   │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │   │
│  │  │ Zapier   │ │  Make    │ │  API Gateway     │  │   │
│  │  │ Automat. │ │ Integrat.│ │  (Custom)        │  │   │
│  │  └──────────┘ └──────────┘ └──────────────────┘  │   │
│  └──────────────────────────────────────────────────┘   │
│                                                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │              MCP Agent Layer                     │   │
│  │  Content-Agent │ Marketing-Agent │ Ops-Agent     │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## Security Infrastructure

| Measure | Implementation | Purpose |
|---------|---------------|---------|
| Client Data Isolation | Per-client workspace | Data separation |
| Access Control | Role-based (admin, member, client) | Least privilege |
| 2FA | All accounts enforced | Account security |
| VPN | Team VPN for remote access | Secure network |
| Password Manager | 1Password Teams | Credential management |
| NDA | Legal + digital signing | Confidentiality |
| Data Retention | 90-day client data retention | Clean data practices |
| Audit Logs | Workspace activity tracking | Compliance |

## DevOps & Automation

| Capability | Tool | Purpose |
|------------|------|---------|
| Workflow Automation | Zapier / Make | Cross-tool automation |
| Report Generation | Looker Studio + API | Auto-generated client reports |
| Invoice Automation | Stripe recurring + Xero | Auto-billing |
| Client Onboarding | Typeform + Zapier | Automated intake |
| Social Scheduling | Buffer / Later | Content calendar |
| Email Sequences | HubSpot sequences | Prospect nurturing |
| Time Tracking | Toggl + Asana integration | Automated logging |
| Contract Management | PandaDoc + CRM sync | Auto-proposal generation |

## Cost Structure

| Category | Monthly Cost (Startup) | Monthly Cost (Scaling) |
|----------|----------------------|----------------------|
| Project Management | $50-100 | $200-500 |
| CRM & Sales | $80-200 | $300-800 |
| Content & Design | $80-300 | $300-1,000 |
| Communication | $30-60 | $100-200 |
| Finance & Legal | $40-100 | $100-300 |
| Analytics & SEO | $100-200 | $200-500 |
| Automation | $20-50 | $100-300 |
| **Total Monthly** | **$400-1,010** | **$1,300-3,600** |

## Governance Rules

1. **Client Data Sovereignty** — Each client's data isolated in separate workspace. Cross-client data sharing prohibited.
2. **Tool Standardization** — All client projects use same core toolset. Non-standard tools require ops approval.
3. **Access Revocation** — Client access revoked within 24 hours of contract end. Team member access revoked immediately on departure.
4. **Backup Strategy** — All client work backed up daily. Project data retained 90 days post-contract.
5. **Cost Transparency** — Tool costs categorized per client. Client-specific tools billed back.
6. **SLA Infrastructure** — Critical tools (email, project mgmt, CRM) have uptime monitoring. Redundant communication channel maintained.
7. **Software Licensing** — All tools properly licensed. Unlicensed software prohibited on company devices.
8. **Integration Hygiene** — Third-party integrations audited quarterly. Unused integrations removed to reduce attack surface.
