# Deliverable 12 — Missing Departments

> **Purpose:** Identify departments that need to be created as actual directories.
> **Deliverable:** 12 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Missing Department Summary

| # | Department | Directory | Status | Action |
|---|-----------|-----------|--------|--------|
| 1 | Strategy | `Strategy/` | ❌ Does not exist | Create directory |
| 2 | Design | `Design/` | ❌ Does not exist | Create directory |
| 3 | Customer | `Customer/` | ❌ Does not exist | Create directory |
| 4 | Maintenance | `Maintenance/` | ❌ Does not exist | Create directory |

---

## 1. Strategy Department

**Target Directory:** `Businesses/Digital-Products-Business/Strategy/`

**Current State:** No Strategy directory exists. Strategy is handled inline in Content-Factory pipeline (steps 1-2) and by two root-level agents (Strategy-Agent, Content-Strategy-Agent) with memory.md only.

**Files that should reside here:**
- Outcomes from Strategy-Agent and Content-Strategy-Agent
- Strategy decisions (strategy_decision.json output)
- Content calendar strategy
- Product roadmap
- Platform strategy documents

**Creation action:**
```
Strategy/
├── README.md                    # Department overview
├── strategy_decision.json       # Output to CEO (template)
├── content-strategy/            # Content strategy documents
├── product-strategy/            # Product strategy documents
└── roadmap/                     # Roadmap documents
```

---

## 2. Design Department

**Target Directory:** `Businesses/Digital-Products-Business/Design/`

**Current State:** No Design directory exists. brand_style.json (13KB) sits at the business root. No design agent assigned.

**Files that should reside here:**
- brand_style.json (move from root)
- design_assets.json output
- Brand style guides
- Design system documentation
- Visual identity guidelines

**Creation action:**
```
Design/
├── README.md                    # Department overview
├── brand_style.json             # Moved from root
├── brand/                       # Brand identity assets
├── design-system/               # Design system docs
└── assets/                      # Design assets output
```

---

## 3. Customer Department

**Target Directory:** `Businesses/Digital-Products-Business/Customer/`

**Current State:** No Customer directory exists. Support-Agent directory exists but is empty. Email nurture sequences exist in Deploy/capture-email.js but are not live.

**Files that should reside here:**
- feedback.json output
- Support response templates
- Customer data and segmentation
- Retention sequences
- Community management docs

**Creation action:**
```
Customer/
├── README.md                    # Department overview
├── feedback/                    # Customer feedback
├── support/                     # Support templates and workflows
├── retention/                   # Retention sequences
└── community/                   # Community management
```

---

## 4. Maintenance Department

**Target Directory:** `Businesses/Digital-Products-Business/Maintenance/`

**Current State:** No Maintenance directory exists. Cleanup functionality is embedded as step 12 of the Content-Factory pipeline (cleanup_agent.py).

**Files that should reside here:**
- maintenance_report.json output
- Cleanup schedules
- Code health metrics
- Storage optimization plans

**Creation action:**
```
Maintenance/
├── README.md                    # Department overview
├── schedules/                   # Cleanup schedules
├── reports/                     # Maintenance reports
└── scripts/                     # Maintenance scripts
```

---

## Departments That Already Exist (No Action Needed)

| Department | Directory | Status | Action |
|-----------|-----------|--------|--------|
| CEO | `CEO/` | Exists at root Agents/ level | Reference only — no CEO dir at business level needed |
| Research | `Research/` | Exists with sub-agents | ✅ Already present |
| Product | `Products/` | Exists with files | ✅ But needs content in 8 empty subdirs |
| Marketing | `Marketing/` | Exists with 12 platforms | ✅ Needs consolidation |
| Creative | `Creative/` | Exists with 16 files | ✅ Most complete |
| Production | `Production/` | Exists with Content-Factory | ✅ Already present |
| Publishing | `Publishing/` | Exists with docs | ✅ Already present |
| Sales | `Sales/` | Exists with overview.md | ✅ But needs Revenue/ and Offer/ merged |
| Analytics | `Analytics/` | Exists with JSON data | ✅ Already present |
| Reporting | `Reports/` | Exists with 33 files | ✅ Already present |
| Operations | `Operations/` | Exists with overview.md | ✅ But empty — needs scripts merged |

---

## Directory Creation Priority

| Priority | Department | Reason |
|----------|-----------|--------|
| P0 | Design | Brand assets are at root level — needs immediate home |
| P1 | Strategy | Strategy decisions need proper output channel |
| P2 | Customer | Needed once sales pipeline is active |
| P3 | Maintenance | Cleanup function needs expansion beyond pipeline step 12 |
