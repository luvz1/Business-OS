# 🏢 Business-OS — Memory Status

> **Memory Health, Freshness & Cross-Agent Knowledge Tracking** — Metric Schema Specification
> **Status:** Data source not yet connected — values below are metric definitions, not live data

---

## 1. Global Memory Summary

| Metric | Value | Target | Schema |
|---|---|---|---|
| **Total Memory Entries** | `{{total_entries}}` | — | **Formula:** `sum(agent_memory_entry_count)` across all agents |
| **Total Memory Size** | `{{total_kb}} KB` | `≤ {{memory_limit_kb}} KB` | **Formula:** `sum(entry_size_bytes) / 1024` — **Source:** Agent memory stores |
| **Active Entries (< 90 days)** | `{{active_entry_count}}` | `≥ {{active_target}}%` | **Formula:** `count(entry where updated_at >= now - 90d)` — **Goal:** ≥ 90% active |
| **Stale Entries (> 90 days)** | `{{stale_entry_count}}` | `≤ {{stale_target}}%` | **Formula:** `count(entry where updated_at < now - 90d AND archived == false)` — **Goal:** ≤ 10% stale |
| **Archived Entries** | `{{archived_count}}` | — | **Formula:** `count(entry where archived == true)` — **Source:** Archival log |
| **Pending Archive** | `{{pending_archive_count}}` | — | **Formula:** `count(entry where stale > 90d AND archived == false)` — review for archival |
| **Correction Entries** | `{{correction_count}}` | — | **Formula:** `count(entry where type == "correction")` — all-time count |
| **Cross-Agent Handoffs** | `{{handoff_count}}` | — | **Formula:** `count(entry where type == "handoff")` — all-time count |
| **Knowledge Gap Entries** | `{{gap_entry_count}}` | — | **Formula:** `count(entry where type == "knowledge_gap")` — all-time count |

---

## 2. Per-Agent Memory Breakdown Schema

| Agent | Active Entries | Stale | Size (est.) | Freshness | Last Entry | Archived | Health |
|---|---|---|---|---|---|---|---|
| 🔬 **Research-Agent** | `{{research.active_entries}}` | `{{research.stale_entries}}` | `{{research.kb}} KB` | `{{research.freshness}}` | `{{research.last_entry_at}}` | `{{research.archived}}` | `{{research.health}}` |
| 🛠️ **Product-Agent** | `{{product.active_entries}}` | `{{product.stale_entries}}` | `{{product.kb}} KB` | `{{product.freshness}}` | `{{product.last_entry_at}}` | `{{product.archived}}` | `{{product.health}}` |
| ✍️ **Content-Agent** | `{{content.active_entries}}` | `{{content.stale_entries}}` | `{{content.kb}} KB` | `{{content.freshness}}` | `{{content.last_entry_at}}` | `{{content.archived}}` | `{{content.health}}` |
| 📣 **Marketing-Agent** | `{{marketing.active_entries}}` | `{{marketing.stale_entries}}` | `{{marketing.kb}} KB` | `{{marketing.freshness}}` | `{{marketing.last_entry_at}}` | `{{marketing.archived}}` | `{{marketing.health}}` |
| ⚙️ **Operations-Agent** | `{{operations.active_entries}}` | `{{operations.stale_entries}}` | `{{operations.kb}} KB` | `{{operations.freshness}}` | `{{operations.last_entry_at}}` | `{{operations.archived}}` | `{{operations.health}}` |
| 🤖 **Automation-Agent** | `{{automation.active_entries}}` | `{{automation.stale_entries}}` | `{{automation.kb}} KB` | `{{automation.freshness}}` | `{{automation.last_entry_at}}` | `{{automation.archived}}` | `{{automation.health}}` |

**Field Definitions:**

| Field | Formula |
|---|---|
| **Active Entries** | `count(entry where agent == this AND updated_at >= now - 90d)` |
| **Stale Entries** | `count(entry where agent == this AND updated_at < now - 90d AND archived == false)` |
| **Size (est.)** | `sum(entry_size_bytes where agent == this) / 1024` |
| **Freshness** | `active_entries / (active_entries + stale_entries) × 100` |
| **Last Entry** | `max(entry.created_at where agent == this)` |
| **Archived** | `count(entry where agent == this AND archived == true)` |
| **Health** | 🟢 if freshness ≥ 90% · 🟡 if freshness 70-89% · 🔴 if freshness < 70% |

---

## 3. Memory Category Distribution Schema

### Per-Agent Category Breakdown

| Category | Count | Fresh | Stale | Last Entry |
|---|---|---|---|---|
| `{{category_name}}` | `{{category_count}}` | `{{category_fresh}}` | `{{category_stale}}` | `{{category_last_entry_at}}` |

**Categories by Agent:**
- **Research-Agent:** Competitor profiles, Market intelligence, Trend analysis, Keyword data, Source citations
- **Product-Agent:** Feature specs, Roadmap items, User feedback, Pricing history, Integration docs
- **Content-Agent:** Content inventory, Hook database, SEO targets, Brand voice rules, Templates
- **Marketing-Agent:** Campaign history, Audience segments, Channel performance, Ad creatives
- **Operations-Agent:** Process docs, SLA records, Compliance logs, Escalation history
- **Automation-Agent:** Automation configs, Integration auth, Error patterns, Recovery playbooks

---

## 4. Memory Metrics

| Metric | Definition | Formula | Source | Frequency |
|---|---|---|---|---|
| **Entry Count** | Total stored memory entries | `count(all entries)` | Memory store | Real-time |
| **Freshness Ratio** | % entries updated within 90 days | `active / (active + stale) × 100` | Memory store | Daily |
| **Memory Utilization** | Current size vs capacity limit | `current_bytes / limit_bytes × 100` | Memory store | Real-time |
| **Entry Churn** | New entries per day | `count(created_at >= 24h_ago)` | Memory store | Daily |
| **Correction Rate** | Corrections as % of total | `correction_count / total × 100` | Memory store | Weekly |
| **Handoff Frequency** | Cross-agent handoffs per week | `count(type == "handoff" AND created_at >= 7d_ago)` | Memory store | Weekly |
| **Knowledge Gap Rate** | Gaps as % of entries | `gap_count / total × 100` | Memory store | Weekly |
| **Archive Rate** | % eligible entries archived | `archived / (archived + stale_not_archived) × 100` | Memory store | Monthly |

---

## 5. Archival Policy

| Staleness Duration | Action | Trigger |
|---|---|---|
| > 90 days | Flag as stale — tag for review | Daily scan |
| > 120 days | Auto-archive to long-term storage | Weekly archival job |
| > 1 year | Move to cold storage (compress) | Monthly archival job |
| > 2 years | Delete (unless retention policy applies) | Yearly cleanup |

**Archival Rules:**
- Archived entries are preserved in compressed format, excluded from agent active context
- Critical entries (auth configs, integration credentials, compliance records) never auto-archived
- Recovery: Archived entries can be restored on demand (2-5 second latency)

---

## 6. Data Collection Pipeline (Required)

1. **Memory Store API** — `GET /memory/stats` → returns per-agent and global memory stats
2. **Entry Churn Listener** — Event: `memory_entry_created`, `memory_entry_updated`, `memory_entry_archived`
3. **Freshness Calculator** — Scheduled daily scan: compares last_updated against 90-day threshold
4. **Archival Manager** — Weekly job: identifies stale entries, applies archival policy, logs archived count
5. **Health Composite** — Combines freshness, utilization, and error rate into per-agent health score

**Implementation Status:** 🔴 Not implemented — all values currently show `{{placeholder}}`
