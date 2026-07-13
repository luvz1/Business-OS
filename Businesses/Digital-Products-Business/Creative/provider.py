"""
AI Production Department — Provider Chain

Multi-provider LLM fallback chain: NVIDIA → OpenRouter → Gemini
With model routing for different task types:
    - Strategy & Scripting     → Nemotron-3-Ultra-550B (NVIDIA) / gpt-4o (OpenRouter)
    - Research & Hooks         → DeepSeek V4 Pro / deepseek/deepseek-v4-pro
    - Audience Intelligence    → Kimi 2.5 / kimi-2.5
    - Transcription/Captions   → Whisper Large V3

Usage:
    from .provider import call_llm, call_llm_for_task

    # Generic call
    response = call_llm("Write a TikTok hook about...")
    print(response)

    # Task-specific call (model routing)
    strategy = call_llm_for_task(
        prompt="What format should this content use?",
        task="strategy",
    )
"""

from __future__ import annotations

import logging
import os
import time
from typing import Optional

from pathlib import Path

from dotenv import load_dotenv
_dpb_env = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_dpb_env, override=True)

logger = logging.getLogger(__name__)

# ── Task → Recommended Model Mappings ──────────────────────────────────

# ── NVIDIA Model Fallback Chains ──────────────────────────────────────────
#
# Each task type defines an ORDERED LIST of NVIDIA models.
# If the primary model fails (rate limit, overload, error), the next is tried
# automatically — no single point of failure.
#
# Models available via this NVIDIA key (tested 2026-07-11):
#   - nvidia/nemotron-3-ultra-550b-a55b       — Best reasoning, strategy
#   - nvidia/llama-3.1-nemotron-ultra-253b-v1 — Nemotron variant
#   - nvidia/llama-3.3-nemotron-super-49b-v1.5 — Fast, strong general
#   - deepseek-ai/deepseek-v4-pro              — Research / knowledge tasks
#   - meta/llama-4-maverick-17b-128e-instruct  — Meta's latest
#   - mistralai/mistral-large-3-675b-instruct-2512  — Large Mistral
#   - moonshotai/kimi-k2.6                     — Long context, audience
#
# Other providers (OpenRouter, Gemini) keep a single model per task.

TASK_MODELS = {
    "strategy": {
        "nvidia": [
            "nvidia/nemotron-3-ultra-550b-a55b",
            "nvidia/llama-3.1-nemotron-ultra-253b-v1",
            "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "meta/llama-4-maverick-17b-128e-instruct",
        ],
        "openrouter": "openai/gpt-4o-2024-11-20",
        "gemini": "gemini-2.5-flash",
    },
    "scripting": {
        "nvidia": [
            "nvidia/nemotron-3-ultra-550b-a55b",
            "nvidia/llama-3.1-nemotron-ultra-253b-v1",
            "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "meta/llama-4-maverick-17b-128e-instruct",
        ],
        "openrouter": "openai/gpt-4o-2024-11-20",
        "gemini": "gemini-2.5-flash",
    },
    "research": {
        "nvidia": [
            "deepseek-ai/deepseek-v4-pro",
            "mistralai/mistral-large-3-675b-instruct-2512",
            "meta/llama-4-maverick-17b-128e-instruct",
        ],
        "openrouter": "deepseek/deepseek-v4-pro",
        "gemini": "gemini-2.5-flash",
    },
    "hooks": {
        "nvidia": [
            "deepseek-ai/deepseek-v4-pro",
            "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "meta/llama-4-maverick-17b-128e-instruct",
        ],
        "openrouter": "deepseek/deepseek-v4-pro",
        "gemini": "gemini-2.5-flash",
    },
    "audience": {
        "nvidia": [
            "moonshotai/kimi-k2.6",
            "meta/llama-4-maverick-17b-128e-instruct",
        ],
        "openrouter": "moonshotai/kimi-k2.6",
        "gemini": "gemini-2.5-flash",
    },
    "transcription": {
        "nvidia": ["nvidia/whisper-large-v3"],
        "openrouter": None,
        "gemini": None,
    },
    "default": {
        "nvidia": [
            "nvidia/nemotron-3-ultra-550b-a55b",
            "nvidia/llama-3.3-nemotron-super-49b-v1.5",
            "meta/llama-4-maverick-17b-128e-instruct",
        ],
        "openrouter": "openai/gpt-4o-2024-11-20",
        "gemini": "gemini-2.5-flash",
    },
}

# ── Provider Configuration ─────────────────────────────────────────────

PROVIDERS = [
    {
        "name": "NVIDIA",
        "env_key": "NVIDIA_API_KEY",
        "base_url": os.environ.get(
            "NVIDIA_BASE_URL",
            "https://integrate.api.nvidia.com/v1",
        ),
    },
    {
        "name": "OpenRouter",
        "env_key": "OPENROUTER_API_KEY",
        "base_url": os.environ.get(
            "OPENROUTER_BASE_URL",
            "https://openrouter.ai/api/v1",
        ),
    },
    {
        "name": "Gemini",
        "env_key": "GEMINI_API_KEY",
        "base_url": os.environ.get(
            "GEMINI_BASE_URL",
            "https://generativelanguage.googleapis.com/v1beta/openai",
        ),
    },
]


def _get_models_for_task(task: str, provider_name: str) -> list[str]:
    """Get the ordered list of models for a task type and provider.

    NVIDIA returns a list (fallback chain). Other providers return a
    single-element list.  Falls back to the default task config if the
    task key is unknown.
    """
    task_key = task if task in TASK_MODELS else "default"
    provider_key = provider_name.lower()
    task_config = TASK_MODELS[task_key]
    models = task_config.get(provider_key)

    if not models:
        # Fallback to default model(s) for this provider
        default_config = TASK_MODELS["default"]
        models = default_config.get(provider_key, ["openai/gpt-4o"])

    # Normalise single-string entries to a list
    if isinstance(models, str):
        models = [models]

    return models if models else []


def check_provider_available(provider_name: str) -> bool:
    """Check if a specific provider has its API key configured."""
    name_lower = provider_name.lower()
    for provider in PROVIDERS:
        if provider["name"].lower() == name_lower:
            return bool(os.environ.get(provider["env_key"]))
    return False


def get_available_providers() -> list[str]:
    """Return list of provider names that have API keys configured."""
    available = []
    for provider in PROVIDERS:
        if os.environ.get(provider["env_key"]):
            available.append(provider["name"])
    return available


def call_llm(
    prompt: str,
    model_hint: str = "",
    task: str = "default",
    max_retries: int = 2,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> Optional[str]:
    """Call an LLM through the provider chain (NVIDIA → OpenRouter → Gemini).

    Each provider may have a **model fallback chain** — if one model fails
    (rate-limit, overload, error), the next model is tried automatically.
    Only after all models AND all retries within a provider are exhausted
    does it fall through to the next provider.

    When all providers fail, returns None (graceful degradation).

    Args:
        prompt: The prompt to send to the LLM
        model_hint: Optional hard-coded model override (skips auto-select)
        task: Task type key for model routing (ignored when model_hint is set)
        max_retries: Retries per model per provider
        temperature: LLM temperature parameter
        max_tokens: Maximum response tokens

    Returns:
        Response text, or None if all providers fail
    """
    import openai

    for provider in PROVIDERS:
        api_key = os.environ.get(provider["env_key"])
        if not api_key:
            logger.debug("Provider %s: no API key configured, skipping", provider["name"])
            continue

        # Resolve the model chain — a model_hint overrides everything
        if model_hint:
            model_chain = [model_hint]
        else:
            model_chain = _get_models_for_task(task, provider["name"])

        if not model_chain:
            logger.debug("Provider %s: no models available for task='%s', skipping", provider["name"], task)
            continue

        client = openai.OpenAI(
            api_key=api_key,
            base_url=provider["base_url"],
        )

        # ── Model Fallback Loop ──────────────────────────────────────────
        # Try each model in the chain.  Only when all models AND all retries
        # fail do we move to the next provider.
        for model_idx, model_name in enumerate(model_chain):
            for attempt in range(max_retries):
                try:
                    logger.info(
                        "%s call: model=%s (%s, attempt %d/%d)",
                        provider["name"], model_name,
                        f"model {model_idx + 1}/{len(model_chain)}",
                        attempt + 1, max_retries,
                    )
                    response = client.chat.completions.create(
                        model=model_name,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=temperature,
                        max_tokens=max_tokens,
                    )
                    text = response.choices[0].message.content
                    if text:
                        logger.info(
                            "%s success: %d chars, model=%s",
                            provider["name"], len(text), model_name,
                        )
                        return text
                except Exception as exc:
                    logger.warning(
                        "%s model=%s attempt %d/%d failed: %s",
                        provider["name"], model_name,
                        attempt + 1, max_retries, exc,
                    )
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)
                    continue

            logger.warning(
                "All retries exhausted for %s model=%s",
                provider["name"], model_name,
            )

        logger.warning(
            "All %d model(s) exhausted for provider %s",
            len(model_chain), provider["name"],
        )

    logger.error("All providers exhausted — no LLM response")
    return None


def call_llm_for_task(
    prompt: str,
    task: str = "default",
    max_retries: int = 2,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> Optional[str]:
    """Call an LLM with task-specific model routing.

    Routes to the best model chain for the task type:
        - strategy      → Nemotron-3-Ultra → Nemotron-Ultra → Super → Maverick
        - scripting     → Nemotron-3-Ultra → Nemotron-Ultra → Super → Maverick
        - research      → DeepSeek V4 Pro → Mistral Large → Maverick
        - hooks         → DeepSeek V4 Pro → Nemotron-Super → Maverick
        - audience      → Kimi K2.6 → Maverick
        - transcription → Whisper Large V3
        - default       → Nemotron-3-Ultra → Super → Maverick

    Args:
        prompt: The prompt to send
        task: Task type key for model routing
        max_retries: Retries per model per provider
        temperature: LLM temperature
        max_tokens: Max response tokens

    Returns:
        Response text, or None if all providers fail
    """
    return call_llm(
        prompt=prompt,
        task=task,
        max_retries=max_retries,
        temperature=temperature,
        max_tokens=max_tokens,
    )
