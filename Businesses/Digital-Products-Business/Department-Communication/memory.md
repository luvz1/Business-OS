# Department Communication Hub — Memory & Context

> **Purpose:** Persistent context for communication paths, message history, and coordination status.
> **Owner:** Department Communication Hub

---

## Current State

| Metric | Value | Notes |
|--------|-------|-------|
| Departments registered | 16 | All Phase 1.9A departments |
| Communication paths defined | All | Documented in tools.md topology |
| Messages tracked | 0 | No messages sent yet |
| Pending acknowledgments | 0 | No messages in flight |
| Missed communications | 0 | No schedule slips yet |

## Department Registry

| Department | Directory | Status | Reports To | Schedule |
|------------|-----------|--------|------------|----------|
| Executive Decision | `Decision-Executive/` | ✅ Active | Self | Daily priorities |
| Business Intelligence | `Business-Intelligence/` | ✅ Active | Executive Decision | Daily report |
| Product Opportunity Agent | `Product-Opportunity-Agent/` | ✅ Active | Decision Engine | Every 3 days |
| Product Factory Decision Engine | `Product-Factory-Decision-Engine/` | ✅ Active | Executive Decision | On demand |
| Design Department | `Design/` | ✅ Active | Executive Decision | On demand |
| Brand Guardian | `Brand/Brand-Guardian/` | ✅ Active | Executive Decision | Weekly brand audit |
| Landing Page Intelligence | `Landing-Page-Intelligence/` | ✅ Active | Business Intelligence | Weekly report |
| Gumroad Intelligence | `Gumroad-Intelligence/` | ✅ Active | Business Intelligence | Daily report |
| Competitor Intelligence | `Competitor-Intelligence/` | ✅ Active | Business Intelligence | Weekly digest |
| Experiment Department | `Experiment-Department/` | ✅ Active | Executive Decision | Per experiment |
| Profit Optimizer | `Profit-Optimizer/` | ✅ Active | Executive Decision | Weekly report |
| Customer Journey | `Customer-Journey/` | ✅ Active | Executive Decision | Monthly report |
| Testing Department | `Testing-Department/` | ✅ Active | Executive Decision | Per publish |
| Maintenance Department | `Maintenance-Department/` | ✅ Active | Executive Decision | Daily health |
| Multi-Platform Publishing | `Multi-Platform-Publishing-Agent/` | ✅ Active | Executive Decision | Per publish |
| Content-Agent | `Content-Agent/` | ✅ Active | Executive Decision | Per content |
| Content-Strategy-Agent | `Content-Strategy-Agent/` | ✅ Active | Executive Decision | Weekly strategy |
| Content-Writing-Agent | `Content-Writing-Agent/` | ✅ Active | Executive Decision | Per content |
| CEO-Agent | `CEO-Agent/` | ✅ Active | Self | Daily |

## Communication Flow Matrix

| Sender \ Receiver | Exec | BI | Decision Eng | Design | Brand Guard | LPI | GI | CI | Exper | Profit | CJ | Test | Maint | Content |
|-------------------|------|----|-------------|--------|-------------|-----|----|----|-------|--------|----|------|-------|---------|
| **Exec Decision** | — | Dir | Rec | Dir | Dir | Dir | Dir | Dir | Dir | Dir | Dir | Dir | Dir | Dir |
| **BI** | Report | — | Signal | — | — | — | — | — | — | Data | — | — | — | — |
| **Decision Eng** | Rec | — | — | — | — | — | — | — | — | — | — | — | — | — |
| **Design** | Status | — | — | — | — | — | — | — | — | — | — | — | — | — |
| **LPI** | — | Report | — | — | — | — | — | — | — | Data | — | — | — | — |
| **GI** | — | Report | — | — | — | — | — | — | — | Data | — | — | — | — |
| **CI** | — | Report | — | — | — | — | — | — | — | Data | — | — | — | — |
| **Experiment** | Results | — | — | — | — | — | — | — | — | — | — | — | — | — |
| **Profit Opt** | Rec | Report | — | — | — | — | — | — | — | — | — | — | — | — |
| **CJ** | — | Report | — | — | — | — | — | — | — | Data | — | — | — | — |
| **Testing** | Report | — | — | — | — | — | — | — | — | — | — | — | — | — |
| **Maintenance** | Alert | Report | — | — | — | — | — | — | — | — | — | — | — | — |

**Key:** Dir = Directive, Rec = Decision Record, Report = Status/Intelligence report, Signal = Opportunity signal, Data = Data input for analysis

## Message History

*(To be populated as cross-department communication begins)*

| Date | From | To | Type | Status | Acknowledged |
|------|------|----|------|--------|--------------|

## Cross-Department Dependencies

| Department | Status | Communication Status |
|------------|--------|---------------------|
| All departments | 🟢 Registered | 🔴 Not yet communicating |
| Message schemas | 🟢 All defined | 🔴 Not yet in use |
| Communication schedule | 🟢 Defined | 🔴 Not yet active |
