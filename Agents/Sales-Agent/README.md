# Sales-Agent

> **Purpose:** Manage sales pipeline, affiliate relationships, client acquisition, and revenue optimization across all business units.
> **Owner:** Architecture
> **Domain:** Sales pipeline, affiliate management, client acquisition, conversion
> **Framework:** None (markdown-based)

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Offer/Product | Text | What's being sold and at what price |
| Target audience | Text | Who to sell to |
| Sales channel | Text | Direct, affiliate, partnership, email |
| Revenue target | Number | Goal for the period |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Sales strategies | Markdown | Pricing, positioning, and offer structures |
| Affiliate plans | Markdown | Partner recruitment and management |
| Sales copy | Markdown | Landing pages, emails, proposals |
| Pipeline reports | Markdown | Deal tracking and conversion metrics |

## Quick Start

```bash
# No executable agent.py - see workflows/ for standard operating procedures
```

## Dependencies

- **MCP Servers:** WebSearch, Chrome DevTools
- **ECC Skills:** email-ops, crosspost

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Marketing-Agent** | Receives qualified leads from campaigns |
| **Product-Agent** | Gets product specs for sales materials |
| **Finance-Agent** | Coordinates on pricing and revenue tracking |
| **Analytics-Agent** | Provides sales conversion data |
