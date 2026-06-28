# Analytics

> **Purpose:** Analytics infrastructure — performance tracking, dashboards, and reporting for the Digital-Products-Business.
> **Owner:** Analytics Agent
> **Status:** 🔴 All analytics at zero

---

## Analytics Systems

| System | Purpose | Status | Blocker |
|--------|---------|--------|---------|
| Gumroad Analytics | Sales, revenue, conversion tracking | 🔴 Not integrated | No sales data available |
| GSC (Search Console) | Search performance, organic traffic | ❌ Removed | MCP runtime env conflict on Windows |
| Social Analytics | Engagement, reach, trend detection | 🔴 Blocked | API key not set |
| Post Performance | Per-post engagement tracking | 🔴 Not set up | No publishing data |

## Analytics Sources

| Source | Integration | Status |
|--------|-------------|--------|
| Gumroad | Manual dashboard access | 🟡 Dashboard exists |
| GSC | suganthan-gsc-mcp | ❌ Removed — Windows env issue |
| WoopSocial | Built-in delivery status | 🟡 Delivery tracking only |
| Social Analytics MCP | Remote HTTP | 🔴 Needs API key |

## Current Values

| Metric | Value |
|--------|-------|
| Total Sales | 0 |
| Total Revenue | $0.00 |
| GSC Clicks | 0 |
| GSC Impressions | 0 |
| Social Followers | N/A |
| Published Posts | 14 (all test) |
| Email Subscribers | 0 |

## Goal

When all analytics systems are operational, this directory will hold:
- `Gumroad/` — Revenue and sales reports from Gumroad API
- `Social/` — Social media engagement analytics
- `GSC/` — Search console performance data
- Dashboards and performance summaries
