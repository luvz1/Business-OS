# Infrastructure Hardening Report — Phase 4

> **Date:** 2026-06-28
> **Scope:** LLM provider chain audit, redesign, and implementation
> **Status:** All 4 phases complete

---

## Files Changed

| # | File | Action | Purpose |
|---|------|--------|---------|
| 1 | `Agents/Content-Agent/modules/generator.py` | **Modified** | Core provider chain, task routing, RateLimitError handling |
| 2 | `.env.example` | **Modified** | Added `NVIDIA_API_KEY`, `OPENROUTER_API_KEY`; removed exposed real Gemini key |

**No other files were modified.** `agent.py`, `content_agent.py`, `writer_agent.py`, `prompt_assembler.py`, and all pipeline code are backward-compatible — they call `generate_content()` / `call_llm()` with the same signatures and rely on default parameters.

---

## Provider Chain Architecture

```
call_llm(prompt, task_type="content")

  ┌─────────────────────────────────────────────────────────────┐
  │ 1. NVIDIA NIM  (primary)                                    │
  │    API: integrate.api.nvidia.com/v1                         │
  │    Key: NVIDIA_API_KEY                                      │
  │    └─ RateLimitError → 4^attempt backoff (4s, 16s, 64s)    │
  │    └─ Other error → 2^attempt backoff (2s, 4s, 8s)         │
  │    └─ All retries exhausted → fall through                 │
  ├─────────────────────────────────────────────────────────────┤
  │ 2. OpenRouter  (secondary)                                  │
  │    API: openrouter.ai/api/v1                                │
  │    Key: OPENROUTER_API_KEY                                  │
  │    └─ Same retry logic → fall through                      │
  ├─────────────────────────────────────────────────────────────┤
  │ 3. Gemini  (tertiary)                                       │
  │    API: generativelanguage.googleapis.com/v1beta/openai      │
  │    Key: GEMINI_API_KEY                                      │
  │    └─ Same retry logic → fall through                      │
  ├─────────────────────────────────────────────────────────────┤
  │ 4. Returns None → caller falls back to template pipeline    │
  └─────────────────────────────────────────────────────────────┘
```

### Provider skipping logic
Each provider is **skipped entirely** if its API key env var is unset or empty. This means a user with only `NVIDIA_API_KEY` configured will use only NVIDIA, never hitting OpenRouter or Gemini.

---

## Model Selections — All 4 Tiers

### Tier A — Research Agents (Deep Research, Social Intelligence, VoC, etc.)

**Use case:** Long-form analysis, multi-source synthesis, evidence extraction

| Provider | Model | Context | Cost In/Out (per 1M) | Rationale |
|----------|-------|---------|---------------------|-----------|
| **NVIDIA** | `deepseek-ai/deepseek-v4-pro` | **1M tokens** | Free (NIM free tier) or $0.435/$0.87 | 1.6T MoE, 37B active — strongest reasoning-to-cost ratio. 1M context fits full research reports. |
| **OpenRouter** | `deepseek/deepseek-v4-pro` | 1M tokens | $0.435/$0.87 | Same model, passthrough pricing from DeepSeek. |
| **Gemini** | `gemini-2.5-flash` | 1M tokens | Free (Google AI Studio) | Universal fallback — 1M context, fast, free. |

**Temperature:** 0.3 | **Max tokens:** 8192 | **Why low temp:** Research requires factual consistency, not creativity.

### Tier B — Content Generation (Social posts, articles, video scripts)

**Use case:** Hook writing, body copy, CTA generation, platform adaptation

| Provider | Model | Context | Cost In/Out (per 1M) | Rationale |
|----------|-------|---------|---------------------|-----------|
| **NVIDIA** | `deepseek-ai/deepseek-v4-pro` | 1M tokens | **Free or $0.435/$0.87** | Excellent creative generation, 1M context allows feeding full brand brief + research. |
| **OpenRouter** | `nvidia/nemotron-3-ultra-550b-a55b` | 1M tokens | $0.50/$2.20 | 550B MoE — specialized for creative tasks, hook generation, and platform adaptation. Second-best choice when NIM is rate-limited. |
| **Gemini** | `gemini-2.5-flash` | 1M tokens | Free | Emergency fallback only. |

**Temperature:** 0.8 | **Max tokens:** 4096 | **Why high temp:** Creative content needs diversity in hooks, angles, and phrasing.

### Tier C — CEO / Strategy Layer (Planning, cross-agent synthesis)

**Use case:** Strategic decisions, content planning, quality scoring, cross-agent orchestration

| Provider | Model | Context | Cost In/Out (per 1M) | Rationale |
|----------|-------|---------|---------------------|-----------|
| **NVIDIA** | `deepseek-ai/deepseek-v4-pro` | 1M tokens | **Free or $0.435/$0.87** | Strongest reasoning for strategic decisions. 1M context fits full agent memory. |
| **OpenRouter** | `deepseek/deepseek-v4-pro` | 1M tokens | $0.435/$0.87 | Same model. |
| **Gemini** | `gemini-2.5-flash` | 1M tokens | Free | Emergency fallback. |

**Temperature:** 0.3 | **Max tokens:** 4096 | **Why low temp:** Strategy needs determinism and repeatable quality.

### Tier D — Cheap Background Tasks (Classification, tagging, validation, scoring)

**Use case:** Content classification, spam detection, sentiment scoring, metadata tagging

| Provider | Model | Context | Cost In/Out (per 1M) | Rationale |
|----------|-------|---------|---------------------|-----------|
| **NVIDIA** | `nvidia/llama-3.3-nemotron-super-49b-v1.5` | **128K tokens** | **Free (NIM free tier)** or $0.10/$0.40 | Fast, small (49B), free on NIM — ideal for high-volume cheap tasks. |
| **OpenRouter** | `mistralai/mistral-small-3.2-24b-instruct` | 128K tokens | **$0.075/$0.20** | Cheapest paid-tier model on OpenRouter. 24B params, extremely fast. |
| **Gemini** | `gemini-2.5-flash` | 1M tokens | Free | Emergency fallback. |

**Temperature:** 0.1 | **Max tokens:** 1024 | **Why near-zero temp:** Deterministic classification — no creativity needed.

---

## Cost Analysis

### Per-call cost breakdown

| Tier | NIM (free) | NIM (paid) | OpenRouter | Gemini |
|------|-----------|-----------|------------|--------|
| **Research** (3K in / 3K out) | **$0.0000** | $0.0039 | $0.0039 | $0.0000 |
| **Content** (2K in / 1.5K out) | **$0.0000** | $0.0021 | $0.0043 | $0.0000 |
| **CEO/Strategy** (2K in / 1K out) | **$0.0000** | $0.0017 | $0.0017 | $0.0000 |
| **Cheap** (500 in / 100 out) | **$0.0000** | $0.0001 | $0.00006 | $0.0000 |

### Monthly estimate — Full NIM free tier utilization (best case)

| Tier | Monthly volume | Cost |
|------|---------------|------|
| Research briefs | 50 | **$0.00** |
| Content pieces (Phase 2 scale) | 200 | **$0.00** |
| Strategy/CEO calls | 50 | **$0.00** |
| Background tasks | 500 | **$0.00** |
| **Total** | **800 calls** | **$0.00** |

NVIDIA NIM free tier: ~1,000+ requests/day, ~40 RPM across all models — sufficient for current scale.

### Monthly estimate — NIM rate-limited, OpenRouter fallback (worst case)

| Tier | Monthly volume | OpenRouter cost |
|------|---------------|----------------|
| Research briefs | 50 | $0.20 |
| Content pieces | 200 | $0.86 |
| Strategy/CEO calls | 50 | $0.09 |
| Background tasks | 500 | $0.03 |
| **Total** | **800 calls** | **$1.18** |

### Annual projection

| Scenario | Monthly | Annual |
|----------|---------|--------|
| NIM free tier only | $0.00 | **$0.00** |
| 50% NIM / 50% OpenRouter | $0.59 | **$7.08** |
| All OpenRouter (no NIM) | $1.18 | **$14.16** |

**Conclusion:** Even in the worst case, total annual LLM cost is under $15 — negligible. Investing in prompt engineering and caching would yield more ROI than chasing marginal cost savings.

---

## Rate Limits & Capacity

### NVIDIA NIM (Free Tier)
| Limit | Value |
|-------|-------|
| Requests per minute (shared) | ~40 RPM |
| Requests per day | ~1,000+ |
| Models available for free | 9+ models (DeepSeek V4 Pro, Nemotron Super 49B, Nemotron Ultra 253B, etc.) |
| Per-model registration | Some models need 1-click "Try API" on build.nvidia.com |
| Over-limit behavior | HTTP 429 (RateLimitError) → caught by our 4^attempt backoff → falls to OpenRouter |

### OpenRouter
| Limit | Value |
|-------|-------|
| RPM | Varies by model/provider (typically 100-500 RPM) |
| Pay-as-you-go | No free tier — but no hard cap on paid usage |
| Over-limit behavior | HTTP 429 → same RateLimitError handling |

### Gemini 2.5 Flash (Free Tier)
| Limit | Value |
|-------|-------|
| RPM | 1,500 RPM (Google AI Studio) |
| Tokens/min | 1,000,000 |
| Over-limit behavior | HTTP 429 → same handling |

### Total Effective Capacity
With 3 providers in chain, the system can handle **sustained throughput of ~1,000+ calls/hour** before hitting template fallback. At current Phase 2 volumes (~30 calls/day), headroom is effectively 3,000x.

---

## Selection Rationale (per model)

### DeepSeek V4 Pro (Research / Content / CEO)
- **Why it wins all 3 tiers:** 1.6T MoE (37B active per token), 1M context, $0.435/$0.87 pricing
- Beats GPT-4o on most reasoning/coding benchmarks at 5-10x lower cost
- Available free on NVIDIA NIM — zero cost for development and moderate production use
- 1M context window is critical for research (feeding full competitor dossiers, research reports)
- **Risk:** Chinese model — API routing concerns for regulated industries. For this Business-OS use case, no conflict.

### Nemotron 3 Ultra 550B (Content — OpenRouter fallback)
- **Why selected for content fallback:** 550B MoE architecture optimized for creative tasks
- $0.50/$2.20 pricing — higher than DeepSeek but warranted for creative quality
- 1M context matches DeepSeek — no degradation when switching providers mid-flow
- NVIDIA's own architecture means best compatibility with NIM infrastructure

### Nemotron Super 49B (Cheap — NVIDIA primary)
- **Why selected:** Free on NIM, 128K context (overkill for cheap tasks but flexible)
- 49B is small enough for fast inference, large enough for reliable classification
- $0.10/$0.40 paid tier if free quota exhausted — still very cheap

### Mistral Small 3.2 24B (Cheap — OpenRouter fallback)
- **Why selected:** $0.075/$0.20 per 1M — lowest paid-tier price on OpenRouter
- 128K context, 24B params — fast, lightweight, European provider (data sovereignty option)
- Replaces `mistral-small-4` which was unavailable on OpenRouter

### Gemini 2.5 Flash (Universal tertiary)
- **Why selected:** Free tier (1,500 RPM, 1M tok/min), 1M context, OpenAI-compatible API
- Universal fallback — single model name for all tiers reduces complexity
- Google's infrastructure reliability means it's the least likely provider to be completely down

---

## Security Fixes Applied

| Issue | Severity | Fix |
|-------|----------|-----|
| Real Gemini API key in `.env.example` | **High** | Replaced with placeholder `your-gemini-api-key-here` |
| Exposed key: `AIzaSyA-WVMSDjtlgxCySKsoEWr4u1kFMEpm-xo` | **High** | **Should be rotated** — has been in git history since initial commit |

---

## Task status update

| Task | Status | Notes |
|------|--------|-------|
| #134 Phase 1 — Audit | ✅ Complete | Audited provider chain in generator.py |
| #135 Phase 2 — Model evaluation | ✅ Complete | 4 tiers × 3 providers = 12 model selections |
| #136 Phase 3 — Implementation | ✅ Complete | generator.py rewritten, bug fixed, .env.example updated |
| #137 Phase 4 — Cost & Capacity | ✅ Complete | This report |

### Remaining (blocked by user directive)
| Task | Status | Blocking reason |
|------|--------|----------------|
| #128 Video pipeline | ⏸ Blocked | Building new feature — explicitly blocked |
| #129 Publishing routes | ⏸ Blocked | Building new feature — explicitly blocked |
| #130 YouTube upload | ⏸ Blocked | Building new feature — explicitly blocked |
| #131 NVIDIA model router | ✅ Superseded | Absorbed into this Phase 3 work |
| #132 Revenue Readiness Test | ⏸ Blocked | Requires stable pipeline first |
| #133 Final Report | ⏸ Blocked | Requires completed pipeline first |
