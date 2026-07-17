"""Content Factory Configuration and LLM Bridge.

Provides a unified LLM bridge into the Creative/provider.py infrastructure
and all pipeline configuration constants.
"""

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent
PRODUCTION_DIR = FACTORY_DIR.parent
BUSINESS_DIR = PRODUCTION_DIR.parent
ROOT_DIR = BUSINESS_DIR.parent.parent
CREATIVE_DIR = BUSINESS_DIR / "Creative"
MPT_DIR = PRODUCTION_DIR / "MoneyPrinterTurbo"
MPT_PYTHON = MPT_DIR / ".venv" / "Scripts" / "python.exe"

OUTPUT_DIR = FACTORY_DIR / "output"
SCENES_DIR = OUTPUT_DIR / "scenes"
SCRIPTS_DIR = OUTPUT_DIR / "scripts"
VIDEOS_DIR = OUTPUT_DIR / "videos"
REPORTS_DIR = OUTPUT_DIR / "reports"
LOGS_DIR = OUTPUT_DIR / "logs"

for d in [OUTPUT_DIR, SCENES_DIR, SCRIPTS_DIR, VIDEOS_DIR, REPORTS_DIR, LOGS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Initialise structured logging
from log import init_logging
init_logging(LOGS_DIR)

# ── LLM Bridge ─────────────────────────────────────────────────────────────
_llm_module = None


def _ensure_llm():
    """Lazy-import the Creative/provider.py LLM infrastructure."""
    global _llm_module
    if _llm_module is not None:
        return _llm_module

    sys.path.insert(0, str(CREATIVE_DIR.parent))
    try:
        import Creative.provider as p
        _llm_module = p
        return p
    except ImportError as exc:
        print(f"[FACTORY] WARNING: could not import Creative.provider: {exc}")
        print(f"[FACTORY] CREATIVE_DIR={CREATIVE_DIR}")
        print(f"[FACTORY] sys.path includes: {[p for p in sys.path if 'Business' in p]}")
        raise


def call_llm(prompt: str, task: str = "strategy", temperature: float = 0.7,
             max_tokens: int = 4096) -> Optional[str]:
    """Call the LLM via Creative/provider.py's provider chain.

    Returns the response text, or None if all providers fail.
    """
    llm = _ensure_llm()
    try:
        # Try the task-routed version first
        return llm.call_llm_for_task(
            prompt=prompt,
            task=task,
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except Exception:
        pass
    try:
        return llm.call_llm(
            prompt=prompt,
            temperature=temperature,
            max_tokens=max_tokens,
        )
    except Exception as exc:
        print(f"[FACTORY] LLM call failed: {exc}")
        return None


def call_llm_json(prompt: str, task: str = "strategy", temperature: float = 0.5,
                  max_tokens: int = 4096) -> Optional[dict]:
    """Call LLM and parse response as JSON. Returns dict or None."""
    raw = call_llm(prompt, task=task, temperature=temperature, max_tokens=max_tokens)
    if not raw:
        return None

    # Strip markdown fences if present
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        # Remove ```json ... ``` or ``` ... ```
        cleaned = cleaned.split("\n", 1)[-1]
        cleaned = cleaned.rsplit("```", 1)[0].strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        print(f"[FACTORY] JSON parse failed: {exc}")
        print(f"[FACTORY] Raw response (first 500 chars): {cleaned[:500]}")
        return None


# ── Platform Config ────────────────────────────────────────────────────────

PLATFORM_CONFIGS = {
    "tiktok": {
        "aspect": "9:16",
        "max_duration_s": 60,
        "voice_name": "en-US-JennyNeural",
        "subtitle_position": "bottom",
        "offer_types": ["gumroad_cta", "ebook_cta", "toolkit_cta", "newsletter_cta"],
        "concat_mode": "sequential",
        "clip_duration": 3,
    },
    "youtube_short": {
        "aspect": "9:16",
        "max_duration_s": 60,
        "voice_name": "en-US-JennyNeural",
        "subtitle_position": "bottom",
        "offer_types": ["gumroad_cta", "ebook_cta", "toolkit_cta", "newsletter_cta"],
        "concat_mode": "sequential",
        "clip_duration": 3,
    },
    "instagram_reel": {
        "aspect": "9:16",
        "max_duration_s": 60,
        "voice_name": "en-US-JennyNeural",
        "subtitle_position": "bottom",
        "offer_types": ["gumroad_cta", "ebook_cta", "lead_magnet_cta", "newsletter_cta"],
        "concat_mode": "sequential",
        "clip_duration": 3,
    },
    "pinterest": {
        "aspect": "9:16",
        "max_duration_s": 30,
        "voice_name": "en-US-JennyNeural",
        "subtitle_position": "bottom",
        "offer_types": ["gumroad_cta", "ebook_cta", "lead_magnet_cta", "toolkit_cta"],
        "concat_mode": "sequential",
        "clip_duration": 3,
    },
    # ── Expanded platforms (Phase C) ─────────────────────────────────────────
    "facebook": {
        "aspect": "9:16",
        "max_duration_s": 60,
        "voice_name": "en-US-JennyNeural",
        "subtitle_position": "bottom",
        "offer_types": ["gumroad_cta", "newsletter_cta", "toolkit_cta"],
        "concat_mode": "sequential",
        "clip_duration": 3,
    },
    "x": {
        "aspect": "9:16",
        "max_duration_s": 30,
        "voice_name": "en-US-JennyNeural",
        "subtitle_position": "bottom",
        "offer_types": ["gumroad_cta", "newsletter_cta"],
        "concat_mode": "sequential",
        "clip_duration": 3,
    },
    "reddit": {
        "aspect": "1:1",
        "max_duration_s": 0,
        "voice_name": "",
        "subtitle_position": "",
        "offer_types": ["resource_link"],
        "format": "text",
    },
    "quora": {
        "aspect": "1:1",
        "max_duration_s": 0,
        "voice_name": "",
        "subtitle_position": "",
        "offer_types": ["resource_link"],
        "format": "text",
    },
    "bluesky": {
        "aspect": "1:1",
        "max_duration_s": 0,
        "voice_name": "",
        "subtitle_position": "",
        "offer_types": ["newsletter_cta"],
        "format": "text",
    },
    "medium": {
        "aspect": "1:1",
        "max_duration_s": 0,
        "voice_name": "",
        "subtitle_position": "",
        "offer_types": ["newsletter_cta", "gumroad_cta"],
        "format": "article",
    },
}

# ── Quality Gate Thresholds ────────────────────────────────────────────────

PUBLISH_THRESHOLD = 8.0
REWRITE_MAX_ATTEMPTS = 3

QUALITY_DIMENSIONS = [
    "hook_strength",
    "curiosity",
    "retention",
    "emotional_impact",
    "shareability",
    "purchase_intent",
    "authority",
    "product_relevance",
    "conversion_potential",
]

DIMENSION_WEIGHTS = {
    "hook_strength": 0.20,
    "curiosity": 0.10,
    "retention": 0.15,
    "emotional_impact": 0.10,
    "shareability": 0.10,
    "purchase_intent": 0.10,
    "authority": 0.10,
    "product_relevance": 0.05,
    "conversion_potential": 0.10,
}

# ── Offers ─────────────────────────────────────────────────────────────────

OFFERS = {
    "toolkit_cta": {
        "text": "Get the free Nervous System Regulation Toolkit -> blueprintstudios.site/free-toolkit",
        "gumroad_link": "https://blueprintstudios.gumroad.com/l/nsr-toolkit",
    },
    "lead_magnet_cta": {
        "text": "Download the 5-Minute Anxiety Reset Guide -> blueprintstudios.site/anxiety-guide",
        "gumroad_link": "https://blueprintstudios.gumroad.com/l/anxiety-reset-guide",
    },
    "newsletter_cta": {
        "text": "Get science-backed calm in your inbox every week -> blueprintstudios.site/newsletter",
        "gumroad_link": "",
    },
    "gumroad_cta": {
        "text": "Full Nervous System Regulation Course -> blueprintstudios.gumroad.com/l/nsr-course",
        "gumroad_link": "https://blueprintstudios.gumroad.com/l/nsr-course",
    },
    "ebook_cta": {
        "text": "Download the Free Nervous System Regulation eBook -> blueprintstudios.site/nsr-ebook",
        "gumroad_link": "https://blueprintstudios.gumroad.com/l/nsr-ebook",
    },
}

# ── Pricing / Revenue ──────────────────────────────────────────────────────

MONETIZATION = {
    "toolkit_cta": {"type": "free_lead_magnet", "value": 0, "conversion_target": "newsletter"},
    "lead_magnet_cta": {"type": "free_lead_magnet", "value": 0, "conversion_target": "email"},
    "newsletter_cta": {"type": "free_subscription", "value": 0, "conversion_target": "newsletter_growth"},
    "gumroad_cta": {"type": "paid_product", "value": 27.00, "conversion_target": "sale"},
    "ebook_cta": {"type": "free_lead_magnet", "value": 0, "conversion_target": "email"},
}


# ── Publishing (WoopSocial) ──────────────────────────────────────────────────

WOOP_PROJECT_ID = "137078984872558592"
WOOP_ACCOUNTS = {
    "tiktok":    "141093572425285632",   # thecalmmindz (verified live 2026-07-06)
    "instagram": "141831129308069888",   # dcalmmind (verified live 2026-07-06)
    "pinterest": "141088766566596608",   # thecalmmindz (verified live 2026-07-06)
}

# ── MagicHour ─────────────────────────────────────────────────────────────────

MAGICHOUR_KEYS_FILE = ROOT_DIR / "magichour_keys.json"
MAGICHOUR_OUTPUT_DIR = OUTPUT_DIR / "magichour"

# ── Analytics ─────────────────────────────────────────────────────────────────

ANALYTICS_DIR = ROOT_DIR / "Analytics"
PERFORMANCE_CSV = ANALYTICS_DIR / "content-performance.csv"
LIVE_METRICS_JSON = ANALYTICS_DIR / "live-metrics.json"

# ── Platform Optimizer ───────────────────────────────────────────────────────

# Which platforms get WoopSocial publishing (others saved for manual dispatch)
WOOP_PLATFORMS = {"tiktok", "instagram", "pinterest", "facebook", "x"}

# Default schedule: stagger posts across [best_times]
DEFAULT_SCHEDULE_OFFSET_HOURS = 4  # Space multi-platform posts by 4 hours


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:12]


def safe(text: str) -> str:
    """Strip or replace characters that crash Windows cp1252 console."""
    if not text:
        return text
    # Replace common typographic/non-ASCII chars with ASCII equivalents
    replacements = {
        '‘': "'", '’': "'",  # curly single quotes
        '“': '"', '”': '"',  # curly double quotes
        '–': '-', '—': '-',  # en dash, em dash
        '…': '...',               # ellipsis
        ' ': ' ',                 # narrow no-break space
        ' ': ' ',                 # no-break space
        'é': 'e',                 # é
        '©': '(c)',               # ©
        '®': '(R)',               # ®
        '™': '(TM)',              # ™
        '': '-',                 # bullet
        '•': '-',                 # bullet
        '‐': '-',                 # hyphen
        '‑': '-',                 # non-breaking hyphen
        '‒': '-',                 # figure dash
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    # Fall back: encode to ASCII with 'replace' for anything we missed
    return text.encode('ascii', errors='replace').decode('ascii')
