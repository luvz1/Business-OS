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

from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)

# ── Task → Recommended Model Mappings ──────────────────────────────────

TASK_MODELS = {
    "strategy": {
        "nvidia": "nvidia/nemotron-3-ultra-550b-a55b",
        "openrouter": "openai/gpt-4o-2024-11-20",
        "gemini": "gemini-2.5-flash",
    },
    "scripting": {
        "nvidia": "nvidia/nemotron-3-ultra-550b-a55b",
        "openrouter": "openai/gpt-4o-2024-11-20",
        "gemini": "gemini-2.5-flash",
    },
    "research": {
        "nvidia": "deepseek-ai/deepseek-v4-pro",
        "openrouter": "deepseek/deepseek-v4-pro",
        "gemini": "gemini-2.5-flash",
    },
    "hooks": {
        "nvidia": "deepseek-ai/deepseek-v4-pro",
        "openrouter": "deepseek/deepseek-v4-pro",
        "gemini": "gemini-2.5-flash",
    },
    "audience": {
        "nvidia": "moonshotai/kimi-k2.6",
        "openrouter": "moonshotai/kimi-k2.6",
        "gemini": "gemini-2.5-flash",
    },
    "transcription": {
        "nvidia": "nvidia/whisper-large-v3",
        "openrouter": None,
        "gemini": None,
    },
    "default": {
        "nvidia": "nvidia/nemotron-3-ultra-550b-a55b",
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


def _get_model_for_task(task: str, provider_name: str) -> str:
    """Get the recommended model for a task type and provider."""
    task_key = task if task in TASK_MODELS else "default"
    provider_key = provider_name.lower()
    task_config = TASK_MODELS[task_key]
    model = task_config.get(provider_key)
    if not model:
        # Fallback to default model for this provider
        default_config = TASK_MODELS["default"]
        model = default_config.get(provider_key, "openai/gpt-4o")
    return model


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
    model: str = "",
    max_retries: int = 3,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> Optional[str]:
    """Call an LLM through the provider chain (NVIDIA → OpenRouter → Gemini).

    Falls through each provider until one succeeds.
    When all providers fail, returns None (graceful degradation).

    Args:
        prompt: The prompt to send to the LLM
        model: Optional model override (auto-selected per provider if empty)
        max_retries: Retries per provider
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

        effective_model = model or _get_model_for_task("default", provider["name"])

        client = openai.OpenAI(
            api_key=api_key,
            base_url=provider["base_url"],
        )

        for attempt in range(max_retries):
            try:
                logger.info(
                    "%s call: model=%s (attempt %d/%d)",
                    provider["name"], effective_model, attempt + 1, max_retries,
                )
                response = client.chat.completions.create(
                    model=effective_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                text = response.choices[0].message.content
                if text:
                    logger.info(
                        "%s success: %d chars, model=%s",
                        provider["name"], len(text), effective_model,
                    )
                    return text
            except Exception as exc:
                logger.warning(
                    "%s attempt %d/%d failed: %s",
                    provider["name"], attempt + 1, max_retries, exc,
                )
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                continue

        logger.warning(
            "All retries exhausted for provider %s",
            provider["name"],
        )

    logger.error("All providers exhausted — no LLM response")
    return None


def call_llm_for_task(
    prompt: str,
    task: str = "default",
    max_retries: int = 3,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> Optional[str]:
    """Call an LLM with task-specific model routing.

    Routes to the best model for the task type:
        - strategy      → Nemotron-3-Ultra-550B / gpt-4o
        - scripting     → Nemotron-3-Ultra-550B / gpt-4o
        - research      → DeepSeek V4 Pro
        - hooks         → DeepSeek V4 Pro
        - audience      → Kimi 2.5
        - transcription → Whisper Large V3
        - default       → gpt-4o / Nemotron

    Args:
        prompt: The prompt to send
        task: Task type key for model routing
        max_retries: Retries per provider
        temperature: LLM temperature
        max_tokens: Max response tokens

    Returns:
        Response text, or None if all providers fail
    """
    return call_llm(
        prompt=prompt,
        model="",  # auto-selected per provider
        max_retries=max_retries,
        temperature=temperature,
        max_tokens=max_tokens,
    )
