# 🏗️ UGC Content Business — Infrastructure

## Tech Stack Overview

```
┌─────────────────────────────────────────────────────────┐
│                  INFRASTRUCTURE LAYER                    │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │
│  │  Video   │  │  Music   │  │  Caption │  │  Color  │  │
│  │  Editing │  │  Library │  │  Tools   │  │  Grade  │  │
│  │ CapCut   │  │  Epidemic│  │  Kapwing │  │  DaVinci│  │
│  │ Premiere │  │  Artlist │  │  Rev     │  │  Resolve│  │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘  │
│                                                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────┐  │
│  │  Client  │  │  Project │  │  File    │  │  Social │  │
│  │  Portal  │  │  Mgmt    │  │  Storage │  │  Post   │  │
│  │  Notion  │  │  Asana   │  │  Google  │  │  Buffer │  │
│  └──────────┘  └──────────┘  └──────────┘  └────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐    │
│  │           MCP Runtime Layer                      │    │
│  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐    │    │
│  │  │Research│ │Content │ │Operations│Autom.  │    │    │
│  │  │ Agent  │ │ Agent  │ │ Agent   │ Agent  │    │    │
│  │  └────────┘ └────────┘ └────────┘ └────────┘    │    │
│  └──────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## Platform Components

### Video Production Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Video Editing | CapCut Desktop + Premiere Pro | Primary editing | $25-60/mo |
| Advanced Editing | DaVinci Resolve (free) | Color grading | Free |
| Caption Generation | Kapwing / Rev | Auto-captions | $20-50/mo |
| Thumbnail Design | Canva Pro | Cover images | $15-30/mo |
| Screen Recording | OBS Studio (free) | Screen capture | Free |
| Audio Editing | Audacity (free) / Adobe Audition | Audio cleanup | $0-30/mo |
| Teleprompter | Teleprompter app | Script reading | Free-$10/mo |

### Music & Audio Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Music Library | Epidemic Sound / Artlist | Background music | $15-30/mo |
| SFX | Epidemic Sound / Artlist | Sound effects | Included |
| Voiceover | ElevenLabs / Descript | AI voiceovers | $20-50/mo |
| Audio Cleanup | Adobe Podcast / Krisp | Noise removal | Free-$10/mo |

### Client Management Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Project Management | Asana / Notion | Task + deliverable tracking | $10-30/mo |
| Client Portal | Notion shared / Google Drive | Client access | $0-20/mo |
| File Transfer | WeTransfer / Dropbox | Large file delivery | $10-30/mo |
| Contract Signing | PandaDoc / DocuSign | Client agreements | $20-40/mo |
| Invoicing | Stripe / FreshBooks | Client billing | 2.9% + $0.30 |
| CRM | HubSpot / Pipedrive | Client management | $0-50/mo |

### Storage & Backup Stack

| Component | Technology | Purpose | Monthly Cost |
|-----------|------------|---------|-------------|
| Hot Storage | Google Drive / Dropbox Business | Active projects | $30-60/mo |
| Cold Storage | Backblaze B2 / Amazon Glacier | Archived footage | $5-20/mo |
| Project Backup | External HDD + cloud | Secondary backup | $50-100 one-time |
| Asset Library | Airtable / Notion + Drive | Content indexing | $10-20/mo |

## Infrastructure Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Production Studio Workflow                  │
│                                                         │
│  ┌──────────────────┐    ┌──────────────────────────┐   │
│  │  Filming Setup   │───▶│  Editing Workstation     │   │
│  │  • Lighting      │    │  • CapCut / Premiere     │   │
│  │  • Camera (iPhone)│   │  • Color grading         │   │
│  │  • Microphone    │    │  • Caption generation    │   │
│  │  • Backdrop      │    │  • Music integration     │   │
│  └──────────────────┘    └──────────────────────────┘   │
│                                   │                      │
│                                   ▼                      │
│  ┌──────────────────┐    ┌──────────────────────────┐   │
│  │  Cloud Storage   │◀───│  QC & Export             │   │
│  │  • Google Drive  │    │  • Quality check         │   │
│  │  • Backblaze B2  │    │  • Multi-format export   │   │
│  │  • Client folder │    │  • Client approval send  │   │
│  └──────────────────┘    └──────────────────────────┘   │
│                                   │                      │
│                                   ▼                      │
│  ┌──────────────────────────────────────────────────┐   │
│  │              Client Delivery Pipeline             │   │
│  │  Notion Portal → Client Review → Revisions → Done │  │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## Physical Production Equipment

| Equipment | Item | Purpose | Investment |
|-----------|------|---------|------------|
| Camera | iPhone 15 Pro / Sony ZV-E10 | Primary video recording | $800-1,200 |
| Tripod | GorillaPod / Joby | Stable filming | $30-60 |
| Microphone | Rode Wireless GO II | Audio capture | $200-300 |
| Lighting | Ring Light + Softbox | Professional lighting | $100-200 |
| Backdrop | Collapsible background | Clean background | $30-50 |
| Storage | External SSD (1TB+) | Raw footage storage | $100-200 |
| Monitor | Secondary monitor | Editing efficiency | $200-400 |

## Security Infrastructure

| Measure | Implementation | Purpose |
|---------|---------------|---------|
| Client Data | Folder-level access controls | Data isolation |
| Watermarking | Preview video watermarks | Content protection |
| NDA | Signed before project start | Legal protection |
| 2FA | All accounts (Google, Notion, Stripe) | Account security |
| File Encryption | Cloud storage encryption | Data protection |
| Access Revocation | Immediate on project end | Client data security |
| Contract Templates | Standardized + reviewed | Legal consistency |

## DevOps & Automation

| Capability | Tool | Purpose |
|------------|------|---------|
| Script Generation | Claude / ChatGPT | Video script creation |
| Caption Automation | Kapwing auto-caption | Batch captioning |
| File Organization | Hazel (Mac) / Auto-sort | Automated file management |
| Backup Automation | Google Drive sync + Backblaze | Auto-backup |
| Invoice Automation | Stripe recurring | Auto-billing |
| Client Onboarding | Typeform + Zapier | Automated intake |
| Social Scheduling | Buffer | Content distribution |
| Performance Reports | Looker Studio | Auto-generated analytics |

## Cost Structure

| Category | Monthly Cost |
|----------|-------------|
| Editing Software | $25-90 |
| Music & Audio | $15-30 |
| Project Management | $10-30 |
| Storage | $35-80 |
| Client Management | $20-90 |
| Automation | $20-50 |
| Equipment (amortized) | $50-100/mo |
| **Total Monthly** | **$175-470** |
| **Setup Investment** | **$1,500-2,500** |

## Governance Rules

1. **File Organization** — All projects follow strict naming convention: `Client_Date_ContentType_Version`. No ad-hoc file names.
2. **Client Data Isolation** — Client files never mixed. Separate folders per client with access controls.
3. **Backup Discipline** — Raw footage backed up same day as filming. Archived footage deleted only after project close + 30 days.
4. **Software Licensing** — All editing software properly licensed. No cracked or unlicensed tools.
5. **Equipment Maintenance** — Production equipment cleaned and stored properly. Annual replacement budget allocated.
6. **Delivery Standards** — All exports meet platform specifications. QC checklist completed before every delivery.
7. **Contractual Data** — Client content retained per contract terms. Expired content purged automatically.
8. **Cost Optimization** — Tool subscriptions reviewed quarterly. Free alternatives preferred where quality matches paid.
