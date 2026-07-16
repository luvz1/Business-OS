# Product Factory — Full Department Inventory

> **Purpose:** Complete inventory of all Product Factory components, files, and assets
> **Owner:** Product Factory Department
> **Audit Date:** 2026-07-12

---

## 1. Pipeline Components

### Content-Factory Pipeline (15 Steps)

| # | Component | Path | Type | Status |
|---|-----------|------|------|--------|
| 1 | Pipeline Runner | Production/Content-Factory/pipeline.py | Python | 🟢 1244 lines |
| 2 | Config | Production/Content-Factory/config.py | Python | 🟢 Platform configs |
| 3 | Quality Gate | Production/Content-Factory/quality_gate.py | Python | 🟢 620 lines |
| 4 | Viral Script Writer | Production/Content-Factory/viral_script_writer.py | Python | 🟢 173 lines |
| 5 | Offer Injection | Production/Content-Factory/offer_injection.py | Python | 🟢 121 lines |
| 6 | Platform Optimizer | Production/Content-Factory/platform_optimizer.py | Python | 🟢 200 lines |
| 7 | Analytics Consumer | Production/Content-Factory/analytics_consumer.py | Python | 🟢 80 lines |
| 8 | Learning Loop | Production/Content-Factory/learning_loop.py | Python | 🟢 249 lines |
| 9 | Cleanup Agent | Production/Content-Factory/cleanup_agent.py | Python | 🟢 200 lines |
| 10 | Creative Director | Production/Content-Factory/creative_director.py | Python | 🟢 ViMax scene plans |
| 11 | Publishing Bridge | Production/Content-Factory/publishing_bridge.py | Python | 🟢 WoopSocial |

### Products/Factory Pipeline

| # | Component | Path | Type | Status |
|---|-----------|------|------|--------|
| 1 | Product Factory | Products/Factory/product_factory.py | Python | 🟢 1103 lines |
| 2 | Generation Pipeline | Products/Factory/generation_pipeline.py | Python | 🟢 574 lines |

### LLM Infrastructure

| # | Component | Path | Type | Status |
|---|-----------|------|------|--------|
| 1 | Provider Bridge | Creative/provider.py | Python | 🟢 326 lines |

---

## 2. Agents

| Agent | Path | Type | Status | Lines |
|-------|------|------|--------|-------|
| Product-Agent | Agents/Product-Agent/agent.py | CrewAI | 🟡 Functional | ~320 |
| Product-Builder-Agent | Agents/Product-Builder-Agent/ | Documentation only | 🔴 No code | N/A |
| Product-Opportunity-Agent | Agents/Product-Opportunity-Agent/ | Documentation only | 🔴 No code | N/A |

### Agent Documentation Files

| Agent | role.md | goals.md | memory.md | tools.md | workflows.md | agent.py |
|-------|---------|----------|-----------|---------|-------------|----------|
| Product-Agent | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Product-Builder-Agent | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| Product-Opportunity-Agent | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |

---

## 3. Product Catalog

### Product Types (16)

| # | Type | Est. Price | Est. Pages | Template |
|---|------|-----------|------------|----------|
| 1 | workbook | $17.00 | 30-50 | ✅ |
| 2 | planner | $14.00 | 25-40 | ✅ |
| 3 | checklist | $7.00 | 10-15 | ✅ |
| 4 | journal | $12.00 | 60-90 | ✅ |
| 5 | prompt_pack | $9.00 | 20-30 | ✅ |
| 6 | printable | $5.00 | 5-10 | ✅ |
| 7 | canva_template | $15.00 | 10-20 | ✅ |
| 8 | notion_template | $19.00 | 5-10 | ✅ |
| 9 | business_template | $27.00 | 15-25 | ✅ |
| 10 | tracker | $8.00 | 15-25 | ✅ |
| 11 | cheat_sheet | $5.00 | 3-5 | ✅ |
| 12 | mini_guide | $7.00 | 15-25 | ✅ |
| 13 | digital_toolkit | $22.00 | 40-60 | ✅ |
| 14 | swipe_file | $12.00 | 20-30 | ✅ |
| 15 | lead_magnet | $0.00 | 10-15 | ✅ |
| 16 | course_outline | $10.00 | 10-20 | ✅ |

### Product Metadata Files (29)

| # | Product | Metadata | Content | Gumroad |
|---|---------|----------|---------|---------|
| 1-3 | 3 products | ✅ | ✅ | Not listed |
| 4-29 | 26 products | ✅ | ❌ | Not listed |

---

## 4. Renderers

| Renderer | Role | Priority | Status |
|----------|------|----------|--------|
| MagicHour | Text-to-video, talking head, cinematic | PRIMARY | 🟢 |
| MoneyPrinter Turbo | Stock footage, motion graphics | SECONDARY | 🟡 Dependency |
| KiE.ai | Fallback renderer | FALLBACK | 🟢 |
| ViMax (new role) | Creative Director — scene plans | PHASE 1.6 | 🟢 Migrated |

---

## 5. Platforms (9)

| Platform | Optimizer | Publisher | Status |
|----------|-----------|-----------|--------|
| TikTok | platform_optimizer.py | WoopSocial | 🟢 |
| Instagram | platform_optimizer.py | WoopSocial | 🟢 |
| Pinterest | platform_optimizer.py | WoopSocial | 🟢 |
| YouTube | platform_optimizer.py | Not connected | 🟡 |
| Facebook | platform_optimizer.py | Not connected | 🟡 |
| Twitter/X | platform_optimizer.py | Not connected | 🟡 |
| LinkedIn | platform_optimizer.py | Not connected | 🟡 |
| Snapchat | platform_optimizer.py | Not connected | 🟡 |
| Reddit | platform_optimizer.py | Not connected | 🟡 |

---

## 6. LLM Provider Configuration (7 Models)

| Task | Primary | Fallback | Last Resort |
|------|---------|----------|-------------|
| Script Writing | NVIDIA (Nemotron-3) | OpenRouter | Gemini |
| Quality Scoring | NVIDIA (DeepSeek V4 Pro) | OpenRouter | Gemini |
| Hook Generation | NVIDIA (Kimi K2.6) | OpenRouter | Gemini |
| Market Research | NVIDIA | OpenRouter | Gemini |
| Scene Planning | NVIDIA | OpenRouter | Gemini |
| Product Generation | NVIDIA | OpenRouter | Gemini |
| Analytics | NVIDIA | OpenRouter | Gemini |

---

## 7. Integration Points

| Integration | Protocol | Direction | Status |
|-------------|----------|-----------|--------|
| WoopSocial API | REST | Outbound | 🟢 |
| Decision-Executive Dispatch | File | Bidirectional | 🟢 |
| Research Pipeline | File | Inbound | 🟢 |
| Analytics CSV | File | Outbound | 🟢 |
| KPI History JSON | File | Outbound | 🟢 |
| Platform Config | File | Inbound | 🟢 |

---

## 8. Output Artifacts

| Artifact | Frequency | Format | Retention |
|----------|-----------|--------|-----------|
| Pipeline result files | Per run | JSON | 14 days |
| Published content | Per run | Video | 14 days |
| Analytics CSV | Per run | CSV | Indefinite |
| KPI history | Per run | JSON | Indefinite |
| Quality reports | Per run | JSON | 14 days |
| Cleanup archive | Per cleanup | Files | 14 days |
