"""Platform Optimizer — Per-Platform Content Adaptation.

Adapts generated content for each platform's specific requirements:
  - Text length limits and formatting
  - Hashtag generation and optimization
  - Posting time recommendations
  - Platform-specific rules (emojis, line breaks, CTA placement)

Usage:
    from platform_optimizer import PlatformOptimizer

    optimizer = PlatformOptimizer()
    optimized = optimizer.optimize(content, platform="tiktok")
"""

from __future__ import annotations

import json
import os
import re
import sys
import random
from datetime import datetime
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import call_llm_json, PLATFORM_CONFIGS, now_iso, short_id

# ── Platform Constraints ───────────────────────────────────────────────────────

PLATFORM_CONSTRAINTS = {
    "tiktok": {
        "caption_max_chars": 2200,
        "ideal_caption_length": 100,
        "max_hashtags": 5,
        "emoji_ok": True,
        "link_support": "bio_only",
        "cta_style": "quick_verbal",
        "best_times": ["07:00", "12:00", "19:00", "22:00"],
        "format": "short_form_video",
        "notes": "Hooks in first 1-2 seconds. Fast cuts. Trending audio helps.",
    },
    "instagram_reel": {
        "caption_max_chars": 2200,
        "ideal_caption_length": 150,
        "max_hashtags": 30,
        "emoji_ok": True,
        "link_support": "bio_only",
        "cta_style": "bio_link",
        "best_times": ["06:00", "10:00", "13:00", "21:00"],
        "format": "reel",
        "notes": "Aesthetic thumbnails. First 3 seconds critical.",
    },
    "youtube_short": {
        "caption_max_chars": 500,
        "ideal_caption_length": 80,
        "max_hashtags": 3,
        "emoji_ok": True,
        "link_support": "description",
        "cta_style": "subscribe_reminder",
        "best_times": ["08:00", "14:00", "20:00"],
        "format": "short",
        "notes": "Title is critical for search. Thumbnail matters.",
    },
    "pinterest": {
        "caption_max_chars": 500,
        "ideal_caption_length": 200,
        "max_hashtags": 20,
        "emoji_ok": True,
        "link_support": "direct_pin_link",
        "cta_style": "save_and_visit",
        "best_times": ["08:00", "12:00", "15:00", "20:00"],
        "format": "pin",
        "notes": "Keyword-rich descriptions. Vertical images (2:3 ratio).",
    },
    "reddit": {
        "caption_max_chars": 40000,
        "ideal_caption_length": 300,
        "max_hashtags": 0,
        "emoji_ok": False,
        "link_support": "post_body",
        "cta_style": "conversational",
        "best_times": ["06:00", "12:00", "18:00"],
        "format": "text_post",
        "notes": "No hashtags. Conversational tone. Value-first.",
    },
    "quora": {
        "caption_max_chars": 5000,
        "ideal_caption_length": 500,
        "max_hashtags": 3,
        "emoji_ok": False,
        "link_support": "answer_body",
        "cta_style": "resource_link",
        "best_times": ["08:00", "14:00", "20:00"],
        "format": "answer",
        "notes": "Answer format. Credibility markers. Detailed value.",
    },
    "bluesky": {
        "caption_max_chars": 300,
        "ideal_caption_length": 200,
        "max_hashtags": 3,
        "emoji_ok": True,
        "link_support": "inline",
        "cta_style": "thread_link",
        "best_times": ["08:00", "12:00", "17:00", "21:00"],
        "format": "post",
        "notes": "Thread-supported. Link unfurls work. Community-driven.",
    },
    "medium": {
        "caption_max_chars": 99999,
        "ideal_caption_length": 1000,
        "max_hashtags": 5,
        "emoji_ok": True,
        "link_support": "inline",
        "cta_style": "embedded_link",
        "best_times": ["08:00", "12:00", "19:00"],
        "format": "article",
        "notes": "Title + subtitle format. Read time 4-7 min ideal.",
    },
    "facebook": {
        "caption_max_chars": 63206,
        "ideal_caption_length": 150,
        "max_hashtags": 30,
        "emoji_ok": True,
        "link_support": "post_body",
        "cta_style": "bio_link",
        "best_times": ["07:00", "12:00", "15:00", "20:00"],
        "format": "reel",
        "notes": "Vertical video. First 3 seconds critical for retention. Facebook Groups cross-post potential.",
    },
    "x": {
        "caption_max_chars": 4000,
        "ideal_caption_length": 200,
        "max_hashtags": 3,
        "emoji_ok": True,
        "link_support": "inline",
        "cta_style": "thread_link",
        "best_times": ["07:00", "12:00", "17:00", "20:00"],
        "format": "short_video",
        "notes": "Short video + text thread. Hashtags help discoverability. Quote tweets amplify reach.",
    },
}

# ── Trending/Industry Hashtags (refreshed periodically) ─────────────────────────

DEFAULT_HASHTAGS = {
    "tiktok": [
        "mentalhealth", "anxietyrelief", "nervoussystem",
        "calm", "mindfulness", "selfcare", "mentalhealthmatters",
        "anxietytips", "stressrelief", "wellness",
        "breathingtechniques", "anxietysupport", "grounding",
    ],
    "instagram": [
        "mentalhealth", "anxietyrelief", "nervoussystemregulation",
        "calm", "mindfulness", "selfcare", "anxietywarrior",
        "stressrelief", "wellnessjourney", "mentalwellness",
        "breathwork", "anxietyhelp", "groundingtechniques",
        "somatichealing", "emotionalwellness",
    ],
    "youtube_short": [
        "shorts", "mentalhealth", "anxiety", "stressrelief",
        "calm", "wellness", "selfimprovement",
    ],
    "pinterest": [
        "anxietyrelief", "nervoussystemregulation", "calmtips",
        "mentalhealth", "stressmanagement", "selfcareideas",
        "groundingtechniques", "breathwork", "mindfulness",
        "wellness", "anxietyhelp", "emotionalregulation",
    ],
}

TOPIC_SPECIFIC_HASHTAGS = {
    "nervous system regulation": ["vagusnerve", "nervoussystem", "regulation", "somatic"],
    "anxiety relief": ["anxietyrelief", "panicattack", "anxietytips", "calmanxiety"],
    "breathing techniques": ["breathwork", "breathingexercise", "pranayama", "breath"],
    "sleep": ["sleeptips", "insomnia", "bettersleep", "sleephygiene"],
    "stress": ["stressmanagement", "stressrelief", "burnout", "overwhelm"],
    "grounding": ["groundingtechniques", "groundingexercise", "54321", "earthing"],
    "overthinking": ["overthinking", "racingthoughts", "mentalclarity", "anxiousthoughts"],
    "calm": ["calm", "innerpeace", "peaceofmind", "serenity"],
    "meditation": ["meditation", "guidedmeditation", "mindfulnessmeditation"],
    "focus": ["focus", "concentration", "productivity", "attention"],
}


class PlatformOptimizer:
    """Adapts content for optimal performance on each platform."""

    def __init__(self):
        self.id = short_id()
        self.optimization_log = []

    def optimize(
        self,
        content: dict,
        platform: str,
        content_type: str = "educational",
        topic: str = "",
    ) -> dict:
        """Apply all platform-specific optimizations to content.

        Args:
            content: Dict with keys: hook, body/caption/full_script, cta, etc.
            platform: Target platform key.
            content_type: Type of content (educational, product, etc.).
            topic: Content topic for hashtag generation.

        Returns:
            Enhanced content dict with platform-optimized fields.
        """
        constraints = PLATFORM_CONSTRAINTS.get(platform, PLATFORM_CONSTRAINTS["tiktok"])
        optimized = dict(content)

        # 1. Optimize caption/body length
        caption = optimized.get("body", "") or optimized.get("caption", "") or \
                  optimized.get("full_script", "")
        optimized["caption"] = self._truncate_text(
            caption, constraints["ideal_caption_length"], constraints["caption_max_chars"]
        )

        # 2. Optimize hook length for platform
        hook = optimized.get("hook", "")
        if hook:
            optimized["hook"] = self._truncate_text(
                hook, 80, constraints["caption_max_chars"]
            )

        # 3. Generate platform-relevant hashtags
        hashtags = self._select_hashtags(
            topic=topic,
            platform=platform,
            content_type=content_type,
            max_count=constraints["max_hashtags"],
        )
        optimized["hashtags"] = hashtags

        # 4. Build platform-formatted caption with hashtags
        caption_body = optimized["caption"]
        if hashtags and constraints["max_hashtags"] > 0:
            tag_str = " ".join(f"#{t}" for t in hashtags)
            optimized["formatted_caption"] = f"{caption_body}\n\n{tag_str}"
        else:
            optimized["formatted_caption"] = caption_body

        # 5. Recommend posting time
        optimized["best_post_times"] = constraints["best_times"]
        optimized["recommended_time"] = constraints["best_times"][
            self._choose_time_index(constraints["best_times"])
        ]

        # 6. Set platform metadata
        optimized["platform_metadata"] = {
            "platform": platform,
            "constraints": constraints,
            "optimized_at": now_iso(),
            "optimizer_id": self.id,
        }

        # 7. Platform-specific CTA formatting
        if "cta" in optimized:
            optimized["cta"] = self._format_cta(
                optimized["cta"],
                platform,
                constraints["cta_style"],
            )

        # 8. Sanitize social handles for text-heavy platforms
        if platform in ("medium", "bluesky", "reddit", "quora"):
            for field in ("caption", "formatted_caption", "cta", "full_script", "body"):
                val = optimized.get(field)
                if val:
                    optimized[field] = self.sanitize_content(val, platform)

        # Log the optimization
        self._log_optimization(platform, topic, len(hashtags))

        return optimized

    # ── Social Handle Sanitization ────────────────────────────────────────────

    INSTAGRAM_HANDLE_RE = re.compile(r'(?<!\w)@([a-zA-Z]\w{2,29})(?![\w@])')

    WEBSITE_URL = "blueprintstudios.site"

    @classmethod
    def sanitize_content(cls, text: str, platform: str) -> str:
        """Replace social media handles with the website URL.

        Scans text for @handle patterns (Instagram-style social handles) and
        replaces them with the business website URL. Only applies to platforms
        where text is rendered as standalone content (Medium, Bluesky).

        Args:
            text: The content text to sanitize.
            platform: Target platform key.

        Returns:
            Sanitized text with handles replaced, or original if no change.
        """
        if not text or platform not in ("medium", "bluesky", "quora", "reddit"):
            return text

        replacements_found = cls.INSTAGRAM_HANDLE_RE.findall(text)
        if not replacements_found:
            return text

        result = cls.INSTAGRAM_HANDLE_RE.sub(cls.WEBSITE_URL, text)
        print(f"  [PLATFORM OPTIMIZER] Replaced {len(replacements_found)} social "
              f"handle(s) with {cls.WEBSITE_URL} for {platform}")
        return result

    # ── Text Optimization ──────────────────────────────────────────────────────

    def _truncate_text(self, text: str, ideal: int, max_chars: int) -> str:
        """Truncate text to fit platform limits while preserving meaning."""
        if not text:
            return text
        if len(text) <= max_chars:
            return text
        # Try to truncate at nearest sentence boundary
        truncated = text[:max_chars]
        last_period = truncated.rfind(".")
        if last_period > ideal:
            return truncated[:last_period + 1]
        return truncated[:max_chars - 3] + "..."

    # ── Hashtag Strategy ──────────────────────────────────────────────────────

    def _select_hashtags(
        self,
        topic: str,
        platform: str,
        content_type: str,
        max_count: int,
    ) -> list[str]:
        """Select optimal hashtags for this content."""
        if max_count == 0:
            return []

        tags = []

        # 1. Topic-specific tags (highest relevance)
        topic_lower = topic.lower()
        for topic_key, topic_tags in TOPIC_SPECIFIC_HASHTAGS.items():
            if topic_key in topic_lower:
                tags.extend(topic_tags)

        # 2. Platform-specific trending tags
        platform_key = platform
        if platform == "instagram_reel":
            platform_key = "instagram"
        platform_tags = DEFAULT_HASHTAGS.get(platform_key, [])
        tags.extend(platform_tags)

        # 3. Remove duplicates, keep order
        seen: set[str] = set()
        unique_tags: list[str] = []
        for t in tags:
            t_clean = t.lower().strip()
            if t_clean not in seen:
                seen.add(t_clean)
                unique_tags.append(t)

        # 4. Select top N
        selected = unique_tags[:max_count]

        # If we need more, generate from topic
        if len(selected) < max_count:
            extra = self._llm_generate_hashtags(
                topic, platform, content_type, max_count - len(selected)
            )
            for t in extra:
                t_clean = t.lower().strip().lstrip("#")
                if t_clean not in seen and len(selected) < max_count:
                    seen.add(t_clean)
                    selected.append(t_clean)

        return selected[:max_count]

    def _llm_generate_hashtags(self, topic: str, platform: str,
                                content_type: str, count: int) -> list[str]:
        """Generate hashtags using LLM."""
        prompt = f"""Generate {count} relevant hashtags for this content.

Topic: {topic}
Platform: {platform}
Content Type: {content_type}

Rules:
- Each hashtag = one word or joined phrase (no spaces)
- Relevant to nervous system regulation / anxiety relief niche
- Platform-appropriate for {platform}
- High search volume keywords

Output JSON:
{{"hashtags": ["tag1", "tag2", "tag3"]}}

Return ONLY valid JSON, no markdown."""
        result = call_llm_json(prompt, task="hooks", temperature=0.5, max_tokens=512)
        if result and "hashtags" in result:
            return [h.lstrip("#") for h in result["hashtags"]]
        return ["anxietyrelief"]

    # ── CTA Formatting ────────────────────────────────────────────────────────

    def _format_cta(self, cta_text: str, platform: str, cta_style: str) -> str:
        """Apply platform-specific CTA formatting."""
        if not cta_text:
            return cta_text

        if platform in ("tiktok", "youtube_short"):
            # Short-form: quick, direct, link in bio
            cta = cta_text.split("→")[0].strip() if "→" in cta_text else cta_text
            cta = cta.rstrip(".!?")
            return f"{cta} — link in bio."
        elif platform == "instagram_reel":
            return f"{cta_text.rstrip('.!?')} — link in bio."
        elif platform == "pinterest":
            return f"Save this pin for later. {cta_text}"
        elif platform == "reddit":
            return f"Hope this helps someone. {cta_text}"
        elif platform == "bluesky":
            return cta_text
        elif platform == "medium":
            return f"\n\n---\n*{cta_text}*"
        elif platform == "quora":
            return f"\n\nI hope this helps! {cta_text}"
        return cta_text

    # ── Posting Time ──────────────────────────────────────────────────────────

    def _choose_time_index(self, times: list[str]) -> int:
        """Choose a posting time index (weighted toward optimal)."""
        # Use current hour to suggest a time soon
        current_hour = datetime.now().hour
        hours = [int(t.split(":")[0]) for t in times]

        # Find the next optimal posting time
        for h in sorted(hours):
            if h > current_hour:
                return hours.index(h)

        # If all times have passed, use the last one or random
        return 0

    # ── Logging ───────────────────────────────────────────────────────────────

    def _log_optimization(self, platform: str, topic: str, hashtag_count: int):
        self.optimization_log.append({
            "timestamp": now_iso(),
            "platform": platform,
            "topic": topic,
            "hashtags_added": hashtag_count,
        })

    def optimization_summary(self) -> str:
        lines = ["=== Platform Optimizer Log ==="]
        for entry in self.optimization_log:
            lines.append(
                f"  {entry['timestamp']}: {entry['topic']} -> "
                f"{entry['platform']} ({entry['hashtags_added']} hashtags)"
            )
        return "\n".join(lines) if self.optimization_log else "No optimizations yet."


def main():
    """CLI entry point for testing."""
    import argparse
    parser = argparse.ArgumentParser(description="Platform Optimizer")
    parser.add_argument("--platform", default="tiktok", choices=list(PLATFORM_CONSTRAINTS.keys()))
    parser.add_argument("--topic", default="Nervous System Regulation")
    parser.add_argument("--hook", default="Try this 10-second anxiety reset.")
    args = parser.parse_args()

    optimizer = PlatformOptimizer()
    content = {
        "hook": args.hook,
        "body": "The physiological sigh is the fastest way to reset your nervous system. "
                "Here's how it works and why it's backed by neuroscience.",
        "cta": "Download the free Nervous System Regulation Toolkit -> blueprintstudios.site/free-toolkit",
    }

    result = optimizer.optimize(
        content=content,
        platform=args.platform,
        content_type="educational",
        topic=args.topic,
    )

    print(f"\n{'='*60}")
    print(f"PLATFORM OPTIMIZER — {args.platform.upper()}")
    print(f"{'='*60}")
    print(f"\nHook:           {result.get('hook', '')[:80]}")
    print(f"Caption:        {result.get('formatted_caption', '')[:150]}...")
    print(f"Hashtags:       {' '.join('#'+t for t in result.get('hashtags', []))}")
    print(f"Recommended at: {result.get('recommended_time', '?')}")
    print(f"CTA:            {result.get('cta', '')[:80]}")


if __name__ == "__main__":
    main()
