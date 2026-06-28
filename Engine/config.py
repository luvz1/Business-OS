"""
Global configuration for the orchestration engine.
All environment-specific values in one place.
"""

import os
from pathlib import Path

# Resolve from Engine/ -> repo root
ROOT = Path(__file__).resolve().parent.parent

# Load .env from repo root at import time so env vars are available
# to all engine modules without explicit load_dotenv() calls.
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

# Agent script paths (absolute from repo root)
AGENT_PATHS = {
    "Research-Agent": str(ROOT / "Agents/Research-Agent/agent.py"),
    "Content-Agent": str(ROOT / "Agents/Content-Agent/agent.py"),
    "Media-Agent": str(ROOT / "Agents/Media-Agent/agent.py"),
    "Publishing-Agent": str(ROOT / "Agents/Publishing-Agent/agent.py"),
    "Analytics-Agent": str(ROOT / "Agents/Analytics-Agent/agent.py"),
}

# Working directories
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
ANALYTICS_DIR = ROOT / "Analytics"
RESEARCH_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research"
DASHBOARD_DIR = ROOT / "Dashboard"

# Schedule configuration
SCHEDULE = {
    "posts_per_platform": 3,
    "default_post_count": 3,
    "media_timeout_s": 300,
}

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY_S = 30  # Base delay for exponential backoff

# WoopSocial social account IDs — loaded from environment variables.
# Set WOOPSOCIAL_{PLATFORM}_ACCOUNT_ID in .env for each connected account.
WOOPSOCIAL_ENV_VARS: dict[str, str] = {
    "instagram": "WOOPSOCIAL_INSTAGRAM_ACCOUNT_ID",
    "pinterest": "WOOPSOCIAL_PINTEREST_ACCOUNT_ID",
    "tiktok": "WOOPSOCIAL_TIKTOK_ACCOUNT_ID",
}

def get_woopsocial_accounts() -> dict[str, str]:
    """Load WoopSocial account IDs from environment variables.

    Returns a dict mapping platform name to account ID.
    Skips platforms whose env vars are unset or empty.
    """
    accounts: dict[str, str] = {}
    for platform, var in WOOPSOCIAL_ENV_VARS.items():
        value = os.getenv(var)
        if value:
            accounts[platform] = value.strip()
    return accounts


# Platform dispatch map
# Maps platform -> (publisher_type, publisher_module, requires_media, requires_auth)
PLATFORM_DISPATCH = {
    "tiktok": ("api", "woopsocial", True, True),
    "instagram": ("api", "woopsocial", True, True),
    "instagram_story": ("api", "woopsocial", True, True),
    "pinterest": ("api", "woopsocial", True, True),
    "reddit": ("browser", "browser_reddit", False, True),
    "bluesky": ("browser", "browser_bluesky", False, True),
    "quora": ("browser", "browser_quora", False, True),
    "medium": ("api", None, False, True),          # NOT IMPLEMENTED
    "youtube": ("api", None, True, True),           # NOT IMPLEMENTED
    "x_twitter": ("api", None, False, True),        # NOT IMPLEMENTED
}

# Active platforms (those with working publishers)
ACTIVE_PLATFORMS = [p for p, (_, mod, _, _) in PLATFORM_DISPATCH.items() if mod is not None]
