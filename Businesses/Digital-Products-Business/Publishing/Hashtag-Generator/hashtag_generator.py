"""Hashtag Generator — platform-specific hashtag strategy engine.

Generates optimized hashtag sets per platform, per topic, per audience.
Uses a combination of curated tag pools, competition tiers, and trend
awareness to produce balanced hashtag mixes that maximize reach.

Features:
  - Per-platform hashtag pools (curated by topic/category)
  - Competition-tiered mixing (high/medium/low competition tags)
  - Platform-specific count limits and formatting
  - Topic-to-hashtag mapping with relevance scoring
  - Trend-aware tag suggestion hooks
  - Historical performance tracking for self-optimization

Usage:
    from hashtag_generator import HashtagGenerator
    hg = HashtagGenerator()
    tags = hg.generate("anxiety relief", platform="instagram", count=30)
"""

from __future__ import annotations

import json
import logging
import random
from pathlib import Path
from typing import Optional, Sequence

logger = logging.getLogger(__name__)

# ── Paths ───────────────────────────────────────────────────────────────────
HASHTAG_DIR = Path(__file__).resolve().parent


# ── Platform Hashtag Config ─────────────────────────────────────────────────

PLATFORM_HASHTAG_LIMITS = {
    "instagram": {"max": 30, "format": "append"},
    "tiktok": {"max": 5, "format": "inline"},
    "twitter": {"max": 5, "format": "inline"},
    "youtube": {"max": 15, "format": "description"},
    "pinterest": {"max": 20, "format": "description"},
    "linkedin": {"max": 5, "format": "inline"},
    "bluesky": {"max": 3, "format": "inline"},
    "facebook": {"max": 5, "format": "inline"},
    "reddit": {"max": 0, "format": "none"},
    "quora": {"max": 0, "format": "none"},
    "medium": {"max": 5, "format": "inline"},
}

# ── Curated Hashtag Pools ───────────────────────────────────────────────────
# Organized by topic category. Each entry has high/medium/low competition tiers.

TOPIC_HASHTAGS: dict[str, dict[str, list[str]]] = {
    "anxiety relief": {
        "high": [
            "anxietyrelief", "anxiety", "mentalhealthmatters",
            "mentalhealth", "selfcare", "wellness",
            "cbt", "therapy", "mentalwellness",
        ],
        "medium": [
            "anxietysupport", "panicattack", "stressrelief",
            "mindfulness", "calm", "mentalhealthawareness",
            "copingwithanxiety", "breathingexercises", "grounding",
        ],
        "low": [
            "anxietytips", "anxietywarrior", "anxietyhelp",
            "anxietyrecovery", "anxietyfighter", "anxietysucks",
            "anxietyproblems", "anxietyattack", "socialanxiety",
            "healthymind", "mentalhealthtips", "selfhelptips",
        ],
    },
    "mental health": {
        "high": [
            "mentalhealth", "mentalhealthmatters", "mentalhealthawareness",
            "selfcare", "wellness", "therapy",
            "psychology", "healing", "mentalwellness",
        ],
        "medium": [
            "mentalhealthsupport", "mentalillness", "endthestigma",
            "breakthestigma", "mentalhealthrecovery", "therapyworks",
            "mentalhealthwarrior", "youarenotalone", "itsokaynottobeokay",
        ],
        "low": [
            "mentalhealthadvocate", "mentalhealthjourney", "mentalhealthtips",
            "mentalhealthblog", "mentalhealthcommunity", "mentalhealthday",
            "selflovejourney", "mentalstrength", "mindsetmatters",
            "emotionalhealth", "mentalhealthmatters", "therapyjourney",
        ],
    },
    "productivity": {
        "high": [
            "productivity", "timemanagement", "goalsetting",
            "success", "motivation", "focus",
            "efficiency", "habits", "selfimprovement",
        ],
        "medium": [
            "productivitytips", "productivityhack", "morningroutine",
            "studytips", "worksmarter", "deepwork",
            "getitdone", "taskmanagement", "dailyroutine",
        ],
        "low": [
            "productivityboost", "productivitytools", "productivitysystem",
            "productivitychallenge", "productivitycoach", "productivityhacks",
            "focusmode", "workfromhome", "timemanagementtips",
            "organizedlife", "efficiencytips", "habitbuilding",
        ],
    },
    "entrepreneurship": {
        "high": [
            "entrepreneur", "business", "startup",
            "smallbusiness", "marketing", "success",
            "entrepreneurship", "growth", "money",
        ],
        "medium": [
            "entrepreneurlife", "businessowner", "startuplife",
            "onlinemarketing", "digitalmarketing", "businesstips",
            "solopreneur", "smallbusinessowner", "hustle",
        ],
        "low": [
            "entrepreneurmindset", "businesstips", "startupgrowth",
            "scalingup", "businesstruths", "founderstory",
            "sidehustle", "passiveincome", "businesstools",
            "marketingstrategy", "brandbuilding", "growthhacking",
        ],
    },
    "self care": {
        "high": [
            "selfcare", "selflove", "wellness",
            "mentalhealth", "mindfulness", "healing",
            "loveyourself", "selfcaretips", "wellnessjourney",
        ],
        "medium": [
            "selfcareroutine", "selfcaredaily", "rest",
            "boundaries", "safespace", "me time",
            "mindful", "slowliving", "selfcarefirst",
        ],
        "low": [
            "selfcareideas", "selfcarechallenge", "selfcaresunday",
            "selfcarematters", "selfcarereminder", "selfcareclub",
            "selfcarenight", "selfcareday", "selfcaretips",
            "takecareofyourself", "youmatter", "bekindtoyourself",
        ],
    },
    "cbt": {
        "high": [
            "cbt", "cognitivebehavioraltherapy", "therapy",
            "mentalhealth", "cbtworks", "psychology",
            "therapytips", "mentalhealthmatters", "anxietyrelief",
        ],
        "medium": [
            "cbttherapy", "cbttechniques", "cbtjourney",
            "cbttools", "thinkingtraps", "cognitiverestructuring",
            "cbtskills", "behavioralactivation", "therapyworks",
        ],
        "low": [
            "cbtforanxiety", "cbtondemand", "cbtathome",
            "cbtlife", "cbttips", "cbtcoach",
            "cbtstrategies", "cbtexercises", "cbtworksheets",
            "thinkdifferent", "reframeyourmind", "changemindset",
        ],
    },
}

# Fallback generic hashtags when topic isn't in the curated pool
FALLBACK_HASHTAGS = {
    "high": [
        "mentalhealth", "wellness", "selfcare",
        "growth", "mindset", "healing",
    ],
    "medium": [
        "mindfulness", "personalgrowth", "mentalhealthawareness",
        "selfimprovement", "therapy", "healthyhabits",
    ],
    "low": [
        "selflovejourney", "mentalhealthtips", "wellnesstips",
        "growthmindset", "dailyhabits", "mindfulliving",
        "innerpeace", "emotionalhealth", "selfawareness",
    ],
}


class HashtagGenerator:
    """Generates optimized hashtag sets per platform, topic, and audience."""

    def __init__(self, data_path: Optional[Path] = None):
        self._data_path = data_path or HASHTAG_DIR / "hashtag-data.json"
        self._history_log = HASHTAG_DIR / "hashtag-history.jsonl"
        self._performance: dict[str, dict] = {}
        self._load_performance()

    # ── Public API ──────────────────────────────────────────────────────────────

    def generate(
        self,
        topic: str,
        platform: str = "instagram",
        count: Optional[int] = None,
        include_custom: Optional[list[str]] = None,
    ) -> list[str]:
        """Generate a hashtag set optimized for this topic + platform.

        Args:
            topic: Content topic (e.g. "anxiety relief", "productivity").
            platform: Target platform key.
            count: Override the platform default count.
            include_custom: Additional mandatory hashtags to include.

        Returns:
            Sorted list of hashtag strings (without # prefix).
        """
        limit = self._get_limit(platform, count)
        if limit == 0:
            return []

        tags = self._build_tag_set(topic, limit, platform)

        # Include custom tags if provided
        if include_custom:
            custom = [t.lstrip("#") for t in include_custom]
            # Deduplicate
            for c in custom:
                if c not in tags:
                    tags.append(c)
            tags = tags[:limit]

        # Final sort by competition: high first, then medium, then low
        # Within same tier, sort alphabetically
        tier_order = self._tier_order(topic, tags)
        tags.sort(key=lambda t: (tier_order.get(t, 0), t))

        self._log_usage(topic, platform, tags)
        return tags

    def generate_text(self, topic: str, platform: str = "instagram", **kwargs) -> str:
        """Generate hashtags formatted for the platform's post body.

        Returns:
            Formatted string (e.g. "#tag1 #tag2 #tag3").
        """
        tags = self.generate(topic, platform, **kwargs)
        fmt = PLATFORM_HASHTAG_LIMITS.get(platform, {}).get("format", "inline")

        if fmt == "append":
            return "\n\n" + " ".join(f"#{t}" for t in tags)
        elif fmt == "description":
            return " ".join(f"#{t}" for t in tags)
        else:
            return " ".join(f"#{t}" for t in tags)

    # ── Performance Tracking ────────────────────────────────────────────────────

    def record_performance(
        self,
        hashtag: str,
        platform: str,
        impressions: Optional[int] = None,
        engagement: Optional[float] = None,
    ) -> None:
        """Record a hashtag's performance after publishing."""
        key = f"{platform}:{hashtag}"
        if key not in self._performance:
            self._performance[key] = {
                "hashtag": hashtag,
                "platform": platform,
                "uses": 0,
                "total_impressions": 0,
                "total_engagement": 0.0,
            }

        perf = self._performance[key]
        perf["uses"] += 1
        if impressions is not None:
            perf["total_impressions"] += impressions
        if engagement is not None:
            perf["total_engagement"] += engagement

        self._save_performance()

    def top_performing(self, platform: str, n: int = 10) -> list[dict]:
        """Get top N hashtags by engagement for a platform."""
        candidates = [
            p for p in self._performance.values()
            if p["platform"] == platform and p["uses"] > 0
        ]
        candidates.sort(
            key=lambda x: x["total_engagement"] / x["uses"],
            reverse=True,
        )
        return candidates[:n]

    # ── Internal ────────────────────────────────────────────────────────────────

    def _get_limit(self, platform: str, override: Optional[int] = None) -> int:
        """Get the max hashtag count for a platform."""
        if override is not None:
            return override
        return PLATFORM_HASHTAG_LIMITS.get(platform, {}).get("max", 5)

    def _get_pool(self, topic: str) -> dict[str, list[str]]:
        """Get the hashtag pool for a topic, falling back to generic."""
        topic_lower = topic.lower().strip()
        for key in TOPIC_HASHTAGS:
            if key in topic_lower or topic_lower in key:
                return TOPIC_HASHTAGS[key]
        return FALLBACK_HASHTAGS

    def _build_tag_set(self, topic: str, limit: int, platform: str) -> list[str]:
        """Build a mixed-competition hashtag set for the limit."""
        pool = self._get_pool(topic)

        # Ratio: 30% high, 40% medium, 30% low (approx)
        high_count = max(1, round(limit * 0.3))
        med_count = max(1, round(limit * 0.4))
        low_count = max(0, limit - high_count - med_count)

        high_pool = pool.get("high", FALLBACK_HASHTAGS["high"])
        med_pool = pool.get("medium", FALLBACK_HASHTAGS["medium"])
        low_pool = pool.get("low", FALLBACK_HASHTAGS["low"])

        # Prefer tags that historically performed well for this platform
        high = self._select_tags(high_pool, high_count, platform)
        med = self._select_tags(med_pool, med_count, platform)
        low = self._select_tags(low_pool, low_count, platform)

        result = high + med + low
        result = result[:limit]

        # Shuffle within tiers so the order isn't identical each time
        # Keep high first, then medium, then low
        random.shuffle(high)

        return result

    def _select_tags(
        self, pool: list[str], count: int, platform: str
    ) -> list[str]:
        """Select tags from a pool, preferring high-performers."""
        if count <= 0 or not pool:
            return []

        pool_copy = list(pool)
        random.shuffle(pool_copy)

        # Prefer historically high-performing tags
        scored = []
        for tag in pool_copy:
            key = f"{platform}:{tag}"
            perf = self._performance.get(key, {})
            score = perf.get("total_engagement", 0) / max(perf.get("uses", 0), 1)
            scored.append((score, tag))

        scored.sort(key=lambda x: -x[0])
        return [t for _, t in scored[:count]]

    def _tier_order(self, topic: str, tags: list[str]) -> dict[str, int]:
        """Build a mapping of tag -> tier rank (0 = high, 1 = med, 2 = low)."""
        pool = self._get_pool(topic)
        high_set = set(pool.get("high", []))
        med_set = set(pool.get("medium", []))

        order = {}
        for tag in tags:
            if tag in high_set:
                order[tag] = 0
            elif tag in med_set:
                order[tag] = 1
            else:
                order[tag] = 2
        return order

    def _log_usage(self, topic: str, platform: str, tags: list[str]) -> None:
        """Log hashtag usage to history."""
        entry = {
            "timestamp": __import__("datetime").datetime.now(
                __import__("datetime").timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "topic": topic,
            "platform": platform,
            "tags": tags,
        }
        try:
            with open(self._history_log, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except OSError:
            pass

    def _load_performance(self) -> None:
        """Load historical performance data."""
        path = self._data_path
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                self._performance = data.get("performance", {})
            except (json.JSONDecodeError, OSError):
                self._performance = {}

    def _save_performance(self) -> None:
        """Save performance data to disk."""
        data = {"performance": self._performance}
        try:
            self._data_path.write_text(
                json.dumps(data, indent=2), encoding="utf-8"
            )
        except OSError as e:
            logger.error(f"Failed to save hashtag performance: {e}")

    def reload(self) -> None:
        """Reload performance data from disk."""
        self._load_performance()


# ── CLI ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Hashtag Generator")
    parser.add_argument("topic", help="Content topic")
    parser.add_argument("--platform", default="instagram", help="Target platform")
    parser.add_argument("--count", type=int, help="Override tag count")
    parser.add_argument("--text", action="store_true",
                        help="Output formatted text (with #)")
    parser.add_argument("--custom", nargs="*", help="Custom mandatory hashtags")

    args = parser.parse_args()
    hg = HashtagGenerator()

    if args.text:
        output = hg.generate_text(args.topic, args.platform,
                                   count=args.count,
                                   include_custom=args.custom)
        print(output)
    else:
        tags = hg.generate(args.topic, args.platform,
                           count=args.count,
                           include_custom=args.custom)
        for tag in tags:
            print(f"#{tag}")
        print(f"\n--- {len(tags)} tags for {args.platform} ---")
