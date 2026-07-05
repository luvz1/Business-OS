# NVIDIA_AUDIT.md — NVIDIA Integration Audit

> **Purpose:** Complete audit of all NVIDIA-related integrations, models, configuration, and usage.
> **Owner:** Engineering
> **Date:** 2026-06-25

---

## Executive Summary

**Status: CONFIGURED BUT NOT ACTIVE**

- All API keys exist in `.env` but are **never loaded** into the process environment
- Root cause: `provider.py` does not call `load_dotenv()`
- No LLM model has ever been successfully called from the Creative Department
- All 7 task types have per-provider model assignments — none have executed
- GLM, GPT-OSS, Qwen, Mistral models are **NOT configured** in `provider.py` at all
- Fix: **one line** — add `load_dotenv()` to `provider.py`

---

## Provider Architecture

File: `Businesses/Digital-Products-Business/Creative/provider.py` (244 lines)

### Provider Chain Order

```
1. NVIDIA NIM (Primary)     → integrate.api.nvidia.com/v1
2. OpenRouter (Secondary)   → openrouter.ai/api/v1
3. Gemini (Tertiary)        → generativelanguage.googleapis.com/v1beta/openai
```

Each provider is iterated in order. First provider with a configured key is used for all requests. Only if that provider fails after all retries does it fall through to the next.

### Key Discovery: load_dotenv() Missing

```
provider.py: line 80:  os.environ.get("NVIDIA_API_KEY")      ← Reads from env
provider.py: line 88:  os.environ.get("OPENROUTER_API_KEY")   ← Reads from env
provider.py: line 96:  os.environ.get("GEMINI_API_KEY")       ← Reads from env
provider.py: line 122: os.environ.get("NVIDIA_API_KEY")       ← Reads from env
provider.py: line 130: os.environ.get("NVIDIA_API_KEY")       ← Reads from env
provider.py: line 160: os.environ.get("NVIDIA_API_KEY")       ← Reads from env

provider.py: line 1-244: load_dotenv() ← NEVER CALLED
```

The `.env` file EXISTS with all keys configured:
```
NVIDIA_API_KEY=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
OPENROUTER_API_KEY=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
GEMINI_API_KEY=AIzaSyA-WVMSDjtlgxCySKsoEWr4u1kFMEpm-xo
```

`get_available_providers()` returns `[]` (empty list) because `os.environ.get()` returns `None` for all keys. This causes every LLM-dependent feature to silently degrade to fallback mode.

**Compare:** `publisher.py` (line 53) DOES call `load_dotenv()` — which is why WoopSocial/Buffer publishing actually works.

---

## Model Configuration Table

### TASK_MODELS from provider.py (lines 36-72)

| Task Type | NVIDIA Model | OpenRouter Model | Gemini Model |
|-----------|-------------|-----------------|--------------|
| `strategy` | `nvidia/nemotron-3-ultra-550b` | `openai/gpt-4o-2024-11-20` | `gemini/gemini-2.0-flash-exp` |
| `scripting` | `nvidia/nemotron-3-ultra-550b` | `openai/gpt-4o-2024-11-20` | `gemini/gemini-2.0-flash-exp` |
| `research` | `deepseek-ai/deepseek-v4-pro` | `deepseek/deepseek-v4-pro` | `gemini/gemini-2.0-flash-exp` |
| `hooks` | `deepseek-ai/deepseek-v4-pro` | `deepseek/deepseek-v4-pro` | `gemini/gemini-2.0-flash-exp` |
| `audience` | `kimi-ai/kimi-2.5` | `kimi-ai/kimi-2.5` | `gemini/gemini-2.0-flash-exp` |
| `transcription` | `nvidia/whisper-large-v3` | `None` | `None` |
| `default` | `nvidia/nemotron-3-ultra-550b` | `openai/gpt-4o-2024-11-20` | `gemini/gemini-2.0-flash-exp` |

### Detailed Model Audit

| Model Family | Model Name | Configured in provider.py? | API Key Present? | Tested? | Working? | Used in Production? |
|-------------|-----------|--------------------------|-----------------|---------|----------|-------------------|
| **Nemotron** | `nvidia/nemotron-3-ultra-550b` | ✅ Yes (strategy, scripting, default tasks) | ✅ NVIDIA_API_KEY in .env | ❌ No | ❌ (load_dotenv missing) | ❌ No |
| **DeepSeek** | `deepseek-ai/deepseek-v4-pro` | ✅ Yes (research, hooks tasks) | ⚠️ Via NVIDIA key (NVIDIA NIM) | ❌ No | ❌ (load_dotenv missing) | ❌ No |
| **DeepSeek** | `deepseek/deepseek-v4-pro` | ✅ Yes (research, hooks via OpenRouter) | ✅ OPENROUTER_API_KEY in .env | ❌ No | ❌ (load_dotenv missing) | ❌ No |
| **Kimi** | `kimi-ai/kimi-2.5` | ✅ Yes (audience task) | ⚠️ Via NVIDIA/OpenRouter keys | ❌ No | ❌ (load_dotenv missing) | ❌ No |
| **Whisper** | `nvidia/whisper-large-v3` | ✅ Yes (transcription task) | ⚠️ Via NVIDIA key | ❌ No | ❌ (load_dotenv missing) | ❌ No |
| **GLM** | `glm-4` or similar | ❌ NOT configured | N/A | ❌ No | N/A | ❌ No |
| **GPT-OSS** | Any GPT-OSS model | ❌ NOT configured | N/A | ❌ No | N/A | ❌ No |
| **Qwen** | Any Qwen model | ❌ NOT configured | N/A | ❌ No | N/A | ❌ No |
| **Mistral** | Any Mistral model | ❌ NOT configured | N/A | ❌ No | ❌ No | ❌ No |
| **GPT-4o** | `openai/gpt-4o-2024-11-20` | ✅ Yes (via OpenRouter) | ✅ OPENROUTER_API_KEY | ❌ No | ❌ (load_dotenv missing) | ❌ No |
| **Gemini 2.0 Flash** | `gemini/gemini-2.0-flash-exp` | ✅ Yes (all tasks fallback) | ✅ GEMINI_API_KEY | ❌ No | ❌ (load_dotenv missing) | ❌ No |

---

## Model Family Verification

### Nemotron Series
- **Nemotron-3-Ultra-550B** configured as primary model for strategy, scripting, and default tasks
- Routed via NVIDIA NIM (`integrate.api.nvidia.com/v1`)
- Would use `nvidia/nemotron-3-ultra-550b` model ID on the NVIDIA NIM API
- **Never invoked** due to missing load_dotenv()

### DeepSeek Models
- **DeepSeek V4 Pro** configured for research and hooks tasks
- Dual-routed: via NVIDIA NIM (`deepseek-ai/deepseek-v4-pro`) and OpenRouter (`deepseek/deepseek-v4-pro`)
- Provides fallback if one provider fails
- **Never invoked** due to missing load_dotenv()

### Kimi Models
- **Kimi 2.5** configured for audience analysis task
- Routed via NVIDIA NIM (`kimi-ai/kimi-2.5`) and OpenRouter (`kimi-ai/kimi-2.5`)
- Used for audience segmentation and targeting
- **Never invoked** due to missing load_dotenv()

### Whisper Models
- **Whisper Large V3** configured for transcription task
- ONLY available via NVIDIA NIM (no OpenRouter or Gemini fallback for transcription)
- Would be used for audio/video transcription in content pipeline
- **Never invoked** due to missing load_dotenv()

### Models NOT Configured

The following model families are referenced in `.env.example` as model overrides but are **NOT configured** in `provider.py`:

| Model Family | Reason Not Configured |
|-------------|----------------------|
| **GLM** (GLM-4, ChatGLM) | No reference in provider.py or .env.example for GLM-specific API key |
| **GPT-OSS** | No reference in provider.py — no "open source GPT" models defined |
| **Qwen** (Qwen 2.5, etc.) | No reference in provider.py — no Qwen-specific endpoint or key |
| **Mistral** (Mistral Large, etc.) | No reference in provider.py — could be added via OpenRouter or dedicated key |

These models are **not wired anywhere** in the codebase. The NVIDIA Cloud API does offer them, but `provider.py` does not include them in the routing table.

---

## Env File vs Code Key Alignment Audit

| Expected Key (in code) | Actual Key in .env | Match? |
|------------------------|-------------------|--------|
| `NVIDIA_API_KEY` | `NVIDIA_API_KEY` | ✅ Match |
| `OPENROUTER_API_KEY` | `OPENROUTER_API_KEY` | ✅ Match |
| `GEMINI_API_KEY` | `GEMINI_API_KEY` | ✅ Match |
| `KIE_API_KEY` (code: kie_integration.py:151,227) | `KIE_AI_API_KEY` (in .env) | ❌ MISMATCH |
| `NVIDIA_BASE_URL` | Not in .env (has default) | ⚠️ Uses default |
| `OPENROUTER_BASE_URL` | Not in .env (has default) | ⚠️ Uses default |
| `GEMINI_BASE_URL` | Not in .env (has default) | ⚠️ Uses default |

### KIE_API_KEY / KIE_AI_API_KEY Mismatch Detail

This is a **dual inconsistency**:

| Source | Key Name Used |
|--------|--------------|
| `.env` (actual) | `KIE_AI_API_KEY` |
| `.env.example` | `KIE_API_KEY` |
| `kie_integration.py` (line 151) | `KIE_API_KEY` |
| `kie_integration.py` (line 227) | `KIE_API_KEY` |
| `Skills/kie-ai-generation/SKILL.md` | `KIE_AI_API_KEY` |
| `Agents/KIE-Agent/README.md` | `KIE_AI_API_KEY` |

**Fix options:**
1. Rename `.env` entry from `KIE_AI_API_KEY` to `KIE_API_KEY` (aligns with code)
2. Or rename code references from `KIE_API_KEY` to `KIE_AI_API_KEY` (aligns with docs and .env)

---

## call_llm() Provider Chain Logic

File: `provider.py`, function `call_llm()` (lines 135-206)

```
PROVIDERS = [
    { name: "nvidia",  key: NVIDIA_API_KEY,  base_url: integrate.api.nvidia.com/v1 },
    { name: "openrouter", key: OPENROUTER_API_KEY,  base_url: openrouter.ai/api/v1 },
    { name: "gemini",  key: GEMINI_API_KEY,   base_url: generativelanguage.googleapis.com/v1beta/openai },
]

For each provider (in order):
    if key is None or empty → skip
    for attempt in range(max_retries):
        try:
            client = openai.OpenAI(api_key=key, base_url=url)
            response = client.chat.completions.create(...)
            return response.choices[0].message.content
        except Exception:
            exponential backoff, retry
    mark provider as failed
Return None (all providers exhausted)
```

**Current behavior:** All three `os.environ.get()` calls return `None` → all providers skipped → `call_llm()` returns `None` immediately. No API calls are made, no errors are thrown.

---

## Summary

| Metric | Value |
|--------|-------|
| Providers configured | 3 (NVIDIA, OpenRouter, Gemini) |
| Models mapped in TASK_MODELS | 6 unique models across 7 task types |
| Working today | **0** (load_dotenv missing) |
| Fix complexity | **1 line** (`load_dotenv()` in provider.py) |
| API keys present in .env | 3 of 3 (NVIDIA, OpenRouter, Gemini) |
| Key name bugs | 1 (KIE_API_KEY vs KIE_AI_API_KEY) |
| Models available but unwired | GLM, GPT-OSS, Qwen, Mistral |
| Production usage | **Zero** — no LLM call has ever succeeded |

### Priority Fix

**#1 (CRITICAL):** Add `load_dotenv()` to `Businesses/Digital-Products-Business/Creative/provider.py`

```python
from dotenv import load_dotenv
load_dotenv()
```

This single change unblocks:
- Video Director Agent (LLM format selection)
- Asset Generator Agent (LLM manifest generation)
- Script Writer (LLM-powered scripts)
- Research / hooks / audience analysis
- All 7 TASK_MODELS across all 3 providers

**#2 (HIGH):** Fix `KIE_API_KEY` → `KIE_AI_API_KEY` alignment (or rename env var to match code).
