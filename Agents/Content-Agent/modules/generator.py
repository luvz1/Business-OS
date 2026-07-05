"""
generator.py — Core content generation engine

Uses assembled prompts (from prompt_assembler.py) to generate content
via LLM calls. Produces MasterContent records and platform-specific bundles
(PlatformPackages) ready for the Media Agent and Publishing Agent.

**Architecture:**
  - MasterContent: One per topic — the canonical source-of-truth.
    Contains hooks, body_copy, and CTA per platform.
    No additional LLM calls needed for platform adaptation.
  - PlatformPackage: One per active platform — derived from MasterContent.
    Contains platform-specific formatting, media requirements, and publish config.

**MasterContent Pattern:**
  The content agent generates one MasterContent per topic that contains
  platform-specfic hooks, body_copy, and CTAs in a single output. The
  strategy engine then splits this into individual PlatformPackages per
  platform with zero additional LLM calls.
"""

import json
import logging
import os
import time
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)


# ── Output dataclasses ─────────────────────────────────────────────────────


@dataclass
class PlatformContentPiece:
    """A single piece of content for one platform on one topic."""

    hook: str
    body: str
    cta: str
    hashtags: list[str] = field(default_factory=list)
    media_prompt: str = ""
    notes: str = ""


@dataclass
class PlatformContent:
    """All content pieces for one platform on one topic."""

    platform: str
    topic: str
    pieces: list[PlatformContentPiece] = field(default_factory=list)


@dataclass
class MasterContent:
    """Canonical source-of-truth for one topic across all platforms."""

    topic: str
    core_message: str
    target_emotion: str
    content_type: str
    metadata: dict[str, str]
    platform_content: dict[str, PlatformContent] = field(default_factory=dict)

    # SEO data (populated for SEO-relevant platforms)
    seo_title: str = ""
    seo_keywords: list[str] = field(default_factory=list)
    seo_description: str = ""

    # Generation metadata
    generated_at: str = ""
    generation_id: str = ""
    model_used: str = ""


@dataclass
class MediaRequirements:
    """What media the Media Agent needs to create for a platform bundle."""

    media_required: bool = False
    asset_type: str = "none"
    specs: dict[str, Any] = field(default_factory=dict)
    prompt: str = ""


@dataclass
class PublishConfig:
    """Configuration for how a platform bundle should be published."""

    platform: str
    publish_now: bool = True
    schedule_at: str = ""
    privacy_level: str = "PUBLIC_TO_EVERYONE"
    allow_comments: bool = True
    allow_duet: bool = True
    allow_stitch: bool = True
    is_brand_content: bool = False
    auto_add_music: bool = False
    post_mode: str = "DIRECT_POST"
    social_account_id: str = ""
    pinterest_board_id: str = ""
    youtube_privacy: str = "public"
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class PlatformPackage:
    """Derived content bundle for one platform — sent to Publishing Agent."""

    platform: str
    source_topic: str
    content_type: str
    category: str
    hook: str
    body: str
    cta: str
    hashtags: list[str] = field(default_factory=list)
    seo: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, str] = field(default_factory=dict)
    media_requirements: MediaRequirements = field(default_factory=MediaRequirements)
    publish_config: PublishConfig = field(default_factory=PublishConfig)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dict for JSON output."""
        result = asdict(self)
        result["media_requirements"] = asdict(self.media_requirements)
        result["publish_config"] = asdict(self.publish_config)
        return result


# ── Platform media specs ───────────────────────────────────────────────────

PLATFORM_MEDIA_SPECS: dict[str, dict[str, Any]] = {
    "tiktok": {
        "asset_type": "video",
        "specs": {"aspect_ratio": "9:16", "width": 1080, "height": 1920, "format": "mp4", "max_duration_s": 60},
    },
    "instagram": {
        "asset_type": "image",
        "specs": {"aspect_ratio": "1:1", "width": 1080, "height": 1080, "format": "jpg"},
    },
    "instagram_story": {
        "asset_type": "video",
        "specs": {"aspect_ratio": "9:16", "width": 1080, "height": 1920, "format": "mp4", "max_duration_s": 15},
    },
    "pinterest": {
        "asset_type": "image",
        "specs": {"aspect_ratio": "2:3", "width": 1000, "height": 1500, "format": "jpg"},
    },
    "youtube": {
        "asset_type": "image",
        "specs": {"aspect_ratio": "16:9", "width": 1280, "height": 720, "format": "jpg"},
    },
    "youtube_short": {
        "asset_type": "video",
        "specs": {"aspect_ratio": "9:16", "width": 1080, "height": 1920, "format": "mp4", "max_duration_s": 60},
    },
    "medium": {
        "asset_type": "image",
        "specs": {"aspect_ratio": "16:9", "width": 1400, "height": 788, "format": "jpg"},
    },
    "reddit": {"asset_type": "none", "specs": {}},
    "bluesky": {"asset_type": "none", "specs": {}},
    "quora": {"asset_type": "none", "specs": {}},
    "x_twitter": {
        "asset_type": "image",
        "specs": {"aspect_ratio": "16:9", "width": 1200, "height": 675, "format": "jpg"},
    },
}

PLATFORMS_REQUIRING_MEDIA = {
    "tiktok", "instagram", "instagram_story", "pinterest", "youtube", "youtube_short", "medium", "x_twitter"
}

PLATFORMS_WITH_SEO = {"pinterest", "medium", "youtube"}


# ── Task-specific model routing ────────────────────────────────────────────
#
# Each task_type maps to a model per provider in the fallback chain:
#   NVIDIA NIM → OpenRouter → Gemini → Template fallback
#
# Model selection rationale (Phase E benchmark, June 2026):
#   Research:       DeepSeek V4 Pro — 1M context, 80.6% SWE-bench, fast AVG
#   Content:        Llama 3.1 70B — 128K ctx, 10.5 tok/s, best creative output
#   Strategy:       Llama 4 Maverick 17B — 128K ctx, 31.2 tok/s, high speed
#   Classification: Llama 3.1 8B — 128K ctx, 25.4 tok/s, low latency
#
# NVIDIA free tier: ~40 RPM, 1000+ req/day
# AVG = best verified model on Nvidia: 3.84s / 7.8 tok/s

TASK_MODELS: dict[str, dict[str, str]] = {
    "research": {
        "nvidia": "deepseek-ai/deepseek-v4-pro",
        "openrouter": "deepseek/deepseek-v4-pro",
        "gemini": "gemini-2.5-flash",
    },
    "content": {
        "nvidia": "meta/llama-3.1-70b-instruct",
        "openrouter": "nvidia/nemotron-3-ultra-550b-a55b",
        "gemini": "gemini-2.5-flash",
    },
    "strategy": {
        "nvidia": "meta/llama-4-maverick-17b-128e-instruct",
        "openrouter": "deepseek/deepseek-v4-pro",
        "gemini": "gemini-2.5-flash",
    },
    "classification": {
        "nvidia": "meta/llama-3.1-8b-instruct",
        "openrouter": "mistralai/mistral-small-3.2-24b-instruct",
        "gemini": "gemini-2.5-flash",
    },
}

TASK_PARAMS: dict[str, dict[str, Any]] = {
    "research": {"temperature": 0.3, "max_tokens": 8192},
    "content": {"temperature": 0.8, "max_tokens": 4096},
    "strategy": {"temperature": 0.3, "max_tokens": 4096},
    "classification": {"temperature": 0.1, "max_tokens": 1024},
}

# Provider chain definition (NVIDIA → OpenRouter → Gemini)
_PROVIDER_DEFS: list[dict[str, Any]] = [
    {
        "key_var": "NVIDIA_API_KEY",
        "base_url_var": "NVIDIA_BASE_URL",
        "base_url_default": "https://integrate.api.nvidia.com/v1",
        "key_attr": "nvidia",
        "label": "NVIDIA NIM",
    },
    {
        "key_var": "OPENROUTER_API_KEY",
        "base_url_var": "OPENROUTER_BASE_URL",
        "base_url_default": "https://openrouter.ai/api/v1",
        "key_attr": "openrouter",
        "label": "OpenRouter",
    },
    {
        "key_var": "GEMINI_API_KEY",
        "base_url_var": "GEMINI_BASE_URL",
        "base_url_default": "https://generativelanguage.googleapis.com/v1beta/openai",
        "key_attr": "gemini",
        "label": "Gemini",
    },
]


# ── LLM generation ─────────────────────────────────────────────────────────


def call_llm(
    prompt: str,
    model: str = "",
    task_type: str = "content",
    max_retries: int = 3,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
) -> Optional[str]:
    """Call the LLM and return the response text.

    Provider fallback chain (all OpenAI-compatible APIs):
      1. NVIDIA NIM (NVIDIA_API_KEY) — task-optimised model
      2. OpenRouter (OPENROUTER_API_KEY) — task-optimised model
      3. Gemini (GEMINI_API_KEY) — gemini-2.5-flash
      4. Returns None → caller falls back to template pipeline

    Task-aware routing:
      - ``task_type`` selects the model per provider from ``TASK_MODELS``
      - ``temperature`` and ``max_tokens`` default from ``TASK_PARAMS``
      - ``model`` override bypasses task routing and uses this model
        for every provider that has the key configured

    Args:
        prompt: The prompt to send.
        model: If set, bypasses task routing and uses this model everywhere.
        task_type: One of "research", "content", "strategy", "classification".
        max_retries: Retries per provider (3 = 1 try + 2 retries).
        temperature: Override the task default temperature.
        max_tokens: Override the task default max_tokens.

    Returns:
        Response text, or None if all providers exhausted.
    """
    import openai
    from openai import RateLimitError

    # Resolve task-specific parameters
    task_params = TASK_PARAMS.get(task_type, TASK_PARAMS["content"])
    temp = temperature if temperature is not None else task_params["temperature"]
    tok = max_tokens if max_tokens is not None else task_params["max_tokens"]

    # If an explicit model was passed, build a flat provider list using it
    if model:
        providers: list[dict[str, Any]] = []
        env_model = model or os.environ.get("LLM_MODEL", "")
        for pd in _PROVIDER_DEFS:
            key = os.environ.get(pd["key_var"])
            if not key:
                continue
            providers.append({
                "key": key,
                "base_url": os.environ.get(pd["base_url_var"], pd["base_url_default"]),
                "model": env_model,
                "label": pd["label"],
            })
    else:
        # Task-type routing: one model per provider
        task_entry = TASK_MODELS.get(task_type, TASK_MODELS["content"])
        providers = []
        for pd in _PROVIDER_DEFS:
            key = os.environ.get(pd["key_var"])
            if not key:
                continue
            model_name = task_entry.get(pd["key_attr"])
            if not model_name:
                continue
            providers.append({
                "key": key,
                "base_url": os.environ.get(pd["base_url_var"], pd["base_url_default"]),
                "model": model_name,
                "label": pd["label"],
            })

    for provider in providers:
        client = openai.OpenAI(api_key=provider["key"],
                               base_url=provider["base_url"])

        for attempt in range(max_retries):
            try:
                response = client.chat.completions.create(
                    model=provider["model"],
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temp,
                    max_tokens=tok,
                )
                return response.choices[0].message.content

            except RateLimitError:
                wait = 4 ** attempt  # Long backoff for rate limits
                logger.warning(
                    "Rate limited on %s (%s), retry %d/%d in %.0fs",
                    provider["label"], provider["model"],
                    attempt + 1, max_retries, wait,
                )
                if attempt < max_retries - 1:
                    time.sleep(wait)
                continue

            except Exception as exc:
                logger.warning(
                    "LLM call attempt %d/%d via %s (%s) failed: %s",
                    attempt + 1, max_retries,
                    provider["label"], provider["model"], exc,
                )
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                continue

        logger.warning("All %d retries exhausted for %s (%s)",
                       max_retries, provider["label"], provider["model"])

    logger.error("All LLM providers exhausted — returning None for template fallback")
    return None


# ── Response parsing ───────────────────────────────────────────────────────


def parse_generated_content(raw: str, topic: str, platform: str) -> Optional[PlatformContent]:
    """Parse the LLM response into structured PlatformContent.

    Expects the LLM to return JSON with a "content" array where each
    item has: hook, body, cta, hashtags, media_prompt.

    Falls back to text-based parsing if JSON parsing fails.
    """
    # Try JSON extraction first
    json_data = _extract_json(raw)
    if json_data:
        pieces_raw = json_data.get("content", [])
        pieces = []
        for pr in pieces_raw:
            pieces.append(PlatformContentPiece(
                hook=pr.get("hook", ""),
                body=pr.get("body", ""),
                cta=pr.get("cta", ""),
                hashtags=pr.get("hashtags", []),
                media_prompt=pr.get("media_prompt", ""),
                notes=pr.get("notes", ""),
            ))
        if pieces:
            return PlatformContent(platform=platform, topic=topic, pieces=pieces)

    # Fallback: try to parse as a dict with piece keys
    if isinstance(json_data, dict):
        pieces = []
        for key, val in json_data.items():
            if isinstance(val, dict):
                pieces.append(PlatformContentPiece(
                    hook=val.get("hook", ""),
                    body=val.get("body", ""),
                    cta=val.get("cta", ""),
                    hashtags=val.get("hashtags", []),
                    media_prompt=val.get("media_prompt", ""),
                ))
        if pieces:
            return PlatformContent(platform=platform, topic=topic, pieces=pieces)

    # Last resort: wrap the raw text as a single piece
    logger.warning("Could not parse structured content for %s/%s, wrapping as text", platform, topic)
    return PlatformContent(
        platform=platform,
        topic=topic,
        pieces=[PlatformContentPiece(
            hook=raw[:150],
            body=raw,
            cta="",
            hashtags=[],
        )],
    )


def _extract_json(text: str) -> Optional[dict]:
    """Extract JSON from text, handling markdown code fences."""
    # Remove markdown code fences
    text = text.strip()
    if text.startswith("```"):
        # Find the first and last ```
        first = text.find("\n")
        last = text.rfind("```")
        if first != -1 and last != -1:
            text = text[first:last].strip()
        else:
            text = text.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try to find JSON object in the text
    import re
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    return None


# ── MasterContent construction ─────────────────────────────────────────────


def build_master_content(
    topic: str,
    metadata: dict[str, str],
    platform_contents: list[PlatformContent],
    core_message: str = "",
    target_emotion: str = "",
    seo_data: Optional[dict] = None,
    model_used: str = "",
) -> MasterContent:
    """Build a MasterContent record from generated platform content.

    The MasterContent is the canonical source-of-truth. It contains
    all platform-specific content derived from a single generation cycle.
    """
    content_dict: dict[str, PlatformContent] = {}
    for pc in platform_contents:
        content_dict[pc.platform] = pc

    mc = MasterContent(
        topic=topic,
        core_message=core_message or f"Content about {topic}",
        target_emotion=target_emotion or "curiosity",
        content_type=metadata.get("content_type", "educational"),
        metadata={
            "goal": metadata.get("goal", ""),
            "pain": metadata.get("pain", ""),
            "desired_outcome": metadata.get("desired_outcome", ""),
            "objection": metadata.get("objection", ""),
            "category": metadata.get("category", "education"),
        },
        platform_content=content_dict,
        generated_at=datetime.now(timezone.utc).isoformat(),
        generation_id=uuid.uuid4().hex[:12],
        model_used=model_used,
    )

    if seo_data:
        mc.seo_title = seo_data.get("title", "")
        mc.seo_keywords = seo_data.get("keywords", [])
        mc.seo_description = seo_data.get("description", "")

    return mc


# ── PlatformPackage derivation ────────────────────────────────────────────


def derive_platform_packages(master: MasterContent) -> list[PlatformPackage]:
    """Derive PlatformPackages from a MasterContent.

    One PlatformPackage per platform. This operation does NOT call
    the LLM — it splits the MasterContent's existing platform content
    into standalone bundles, adding media requirements and publish config.
    """
    packages: list[PlatformPackage] = []

    for platform_name, platform_content in master.platform_content.items():
        for piece in platform_content.pieces:
            media_specs = PLATFORM_MEDIA_SPECS.get(platform_name, {})
            requires_media = platform_name in PLATFORMS_REQUIRING_MEDIA

            seo = {}
            if platform_name in PLATFORMS_WITH_SEO:
                seo = {
                    "title": master.seo_title or piece.hook[:70],
                    "description": piece.body[:300] if piece.body else "",
                    "tags": piece.hashtags[:10] if piece.hashtags else [],
                }

            media_req = MediaRequirements(
                media_required=requires_media,
                asset_type=media_specs.get("asset_type", "none"),
                specs=media_specs.get("specs", {}),
                prompt=piece.media_prompt or f"Visual for {platform_name} content about {master.topic}",
            )

            publish_cfg = PublishConfig(
                platform=platform_name,
                publish_now=True,
            )

            package = PlatformPackage(
                platform=platform_name,
                source_topic=master.topic,
                content_type=master.content_type,
                category=master.metadata.get("category", "education"),
                hook=piece.hook,
                body=piece.body,
                cta=piece.cta,
                hashtags=piece.hashtags,
                seo=seo,
                metadata=master.metadata,
                media_requirements=media_req,
                publish_config=publish_cfg,
            )
            packages.append(package)

    return packages


# ── Output writing ─────────────────────────────────────────────────────────


def write_master_content(master: MasterContent, output_dir: Path) -> Path:
    """Write MasterContent to disk as JSON.

    Args:
        master: MasterContent to write.
        output_dir: Directory to write to (created if needed).

    Returns:
        Path to the written file.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    file_path = output_dir / "master-content.json"

    # Convert platform_content dict to serializable format
    data = asdict(master)
    # Convert platform_content keys from PlatformContent -> dict
    data["platform_content"] = {
        k: asdict(v) for k, v in master.platform_content.items()
    }

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    logger.info("Written MasterContent to %s", file_path)
    return file_path


def write_platform_bundles(packages: list[PlatformPackage], output_dir: Path) -> list[Path]:
    """Write PlatformPackages to disk, one file per platform.

    Args:
        packages: List of PlatformPackage objects.
        output_dir: Directory for bundle files (bundles/ subdir created).

    Returns:
        List of paths to written bundle files.
    """
    bundles_dir = output_dir / "bundles"
    bundles_dir.mkdir(parents=True, exist_ok=True)

    paths: list[Path] = []
    for pkg in packages:
        safe_name = pkg.platform.replace(" ", "_")
        file_path = bundles_dir / f"platform-bundle-{safe_name}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(pkg.to_dict(), f, indent=2, ensure_ascii=False)
        paths.append(file_path)
        logger.debug("Written bundle: %s", file_path)

    logger.info("Written %d platform bundles to %s", len(packages), bundles_dir)
    return paths


# ── Main generation flow ───────────────────────────────────────────────────


def generate_content(
    prompt: str,
    topic: str,
    platform: str,
    metadata: dict[str, str],
    output_dir: Optional[Path] = None,
    model: str = "",
    task_type: str = "content",
    core_message: str = "",
    target_emotion: str = "",
    seo_data: Optional[dict] = None,
) -> tuple[Optional[MasterContent], list[PlatformPackage]]:
    """Full generation flow: call LLM → parse → build MasterContent → derive packages.

    Args:
        prompt: The assembled generation prompt.
        topic: Content topic.
        platform: Target platform (or "all" for multi-platform).
        metadata: Strategic metadata dict.
        output_dir: If provided, write outputs to this directory.
        model: Model name override (bypasses task routing).
        task_type: One of "research", "content", "strategy", "classification".
        core_message: One-sentence core message.
        target_emotion: Target emotional response.
        seo_data: Optional SEO data dict.

    Returns:
        Tuple of (MasterContent or None, list of PlatformPackages).
    """
    raw_output = call_llm(prompt, model=model, task_type=task_type)
    if not raw_output:
        logger.error("LLM returned no output for %s/%s", platform, topic)
        return None, []

    parsed = parse_generated_content(raw_output, topic, platform)
    if not parsed:
        logger.error("Failed to parse generated content for %s/%s", platform, topic)
        return None, []

    master = build_master_content(
        topic=topic,
        metadata=metadata,
        platform_contents=[parsed],
        core_message=core_message,
        target_emotion=target_emotion,
        seo_data=seo_data,
        model_used=model,
    )

    packages = derive_platform_packages(master)

    if output_dir:
        write_master_content(master, output_dir)
        write_platform_bundles(packages, output_dir)

    return master, packages
