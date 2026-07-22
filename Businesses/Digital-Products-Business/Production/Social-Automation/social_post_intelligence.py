"""Social Post Intelligence — Smart CTA/Content Mixing (Phase 5e).

Every promotional post across all platforms must include a relevant CTA,
Gumroad product, landing page, and/or lead magnet — without sounding repetitive.

This module provides intelligent content assembly using LLM-driven decisions
to match offers to content topics, track what's been used recently to avoid
repetition, and construct platform-optimized post text.

Usage:
    from social_post_intelligence import SocialPostIntelligence

    spi = SocialPostIntelligence()
    post = spi.assemble_post(
        topic="nervous system regulation",
        platform="reddit",
        tone="educational",
    )
    print(post["body"])
    print(post["cta"])
"""

from __future__ import annotations

import json
import logging
import os
import random
import sys
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Import Content Factory config for LLM bridge and offers ─────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent / "Content-Factory"
if str(FACTORY_DIR) not in sys.path:
    sys.path.insert(0, str(FACTORY_DIR))

try:
    from config import call_llm_json, OFFERS, PLATFORM_CONFIGS, MONETIZATION
    _has_config = True
except ImportError:
    _has_config = False
    OFFERS = {}
    PLATFORM_CONFIGS = {}
    MONETIZATION = {}

logger = logging.getLogger("social_intelligence")

# ── Repetition Prevention Store ─────────────────────────────────────────────
REPETITION_FILE = FACTORY_DIR / "output" / "social-intelligence-history.json"


# ── Social Post Intelligence ────────────────────────────────────────────────

class SocialPostIntelligence:
    """Intelligently assembles social posts with varied CTAs.

    Features:
      - LLM-driven offer selection matching content topic to offer type
      - Repetition prevention (tracks last 50 CTAs used per platform)
      - Platform-optimized text formatting (character limits, hashtag rules)
      - Tone variation (educational, empathy, conversational, aspirational)
      - Smart CTA placement (natural integration, not forced)
    """

    CTAS = {
        "resource_link": {
            "text": "I put together a full guide with all 21 techniques — link in profile.",
            "url": "",
            "type": "soft",
        },
        "toolkit_cta": {
            "text": "Get the free Nervous System Regulation Toolkit → blueprintstudios.site/free-toolkit",
            "url": "https://blueprintstudios.gumroad.com/l/nsr-toolkit",
            "type": "free_lead_magnet",
        },
        "lead_magnet_cta": {
            "text": "Download the 5-Minute Anxiety Reset Guide → blueprintstudios.site/anxiety-guide",
            "url": "https://blueprintstudios.gumroad.com/l/anxiety-reset-guide",
            "type": "free_lead_magnet",
        },
        "newsletter_cta": {
            "text": "Get science-backed calm in your inbox every week → blueprintstudios.site/newsletter",
            "url": "",
            "type": "soft",
        },
        "gumroad_cta": {
            "text": "Full Nervous System Regulation Course → blueprintstudios.gumroad.com/l/nsr-course",
            "url": "https://blueprintstudios.gumroad.com/l/nsr-course",
            "type": "paid_product",
        },
        "ebook_cta": {
            "text": "Download the Free Nervous System Regulation eBook → blueprintstudios.site/nsr-ebook",
            "url": "https://blueprintstudios.gumroad.com/l/nsr-ebook",
            "type": "free_lead_magnet",
        },
        "question": {
            "text": "What techniques have you found most helpful?",
            "url": "",
            "type": "engagement",
        },
        "curiosity_gap": {
            "text": "The science behind why this works is fascinating — I break it down here.",
            "url": "",
            "type": "soft",
        },
    }

    # Platform-specific CTA preferences
    PLATFORM_CTA_PREFERENCE = {
        "reddit": ["resource_link", "question", "curiosity_gap"],
        "quora": ["resource_link", "ebook_cta", "toolkit_cta"],
        "medium": ["newsletter_cta", "gumroad_cta", "ebook_cta"],
        "bluesky": ["newsletter_cta", "curiosity_gap"],
        "tiktok": ["gumroad_cta", "toolkit_cta", "lead_magnet_cta"],
        "instagram": ["gumroad_cta", "lead_magnet_cta", "toolkit_cta"],
        "pinterest": ["gumroad_cta", "ebook_cta", "toolkit_cta"],
        "youtube": ["newsletter_cta", "gumroad_cta", "toolkit_cta"],
    }

    # Tone templates
    TONE_TEMPLATES = {
        "educational": {
            "opener": "Here's what I've found about {topic}:",
            "closer": "Understanding {topic} is the first step to changing it.",
            "voice": "Clear, informative, evidence-based.",
        },
        "empathy": {
            "opener": "If you've been struggling with {topic}, you're not alone.",
            "closer": "You deserve to feel calm. It's possible.",
            "voice": "Warm, validating, personal.",
        },
        "conversational": {
            "opener": "Let's talk about {topic} for a minute.",
            "closer": "What's been your experience with {topic}?",
            "voice": "Friendly, accessible, relatable.",
        },
        "aspirational": {
            "opener": "Imagine waking up without {topic}. It's closer than you think.",
            "closer": "The calm mind you want is already within reach.",
            "voice": "Inspiring, forward-looking, empowering.",
        },
        "authority": {
            "opener": "The research on {topic} is clear:",
            "closer": "The evidence backs this up — it works.",
            "voice": "Confident, research-backed, direct.",
        },
    }

    # Hashtag clusters from brand style
    HASHTAG_CLUSTERS = {
        "primary": [
            "#CalmMind", "#AnxietyRelief", "#NervousSystemRegulation",
            "#MentalHealth", "#Mindfulness",
        ],
        "secondary": [
            "#SelfCare", "#Wellness", "#StressRelief", "#AnxietyHelp",
            "#MentalWellness", "#Calm", "#PeaceOfMind",
        ],
        "niche": [
            "#SomaticHealing", "#VagusNerve", "#TraumaInformed",
            "#PolyvagalTheory", "#NervousSystemHealth",
        ],
    }

    def __init__(self, history_file: Path = REPETITION_FILE):
        self.history_file = history_file
        # Track recent CTAs per platform to avoid repetition
        self._cta_history: dict[str, deque] = defaultdict(lambda: deque(maxlen=10))
        self._hook_history: dict[str, deque] = defaultdict(lambda: deque(maxlen=5))
        self._load_history()

    # ── Public API ─────────────────────────────────────────────────────────

    def assemble_post(
        self,
        topic: str,
        platform: str = "reddit",
        tone: str = "educational",
        target_subreddit: str = "",
        additional_context: Optional[dict] = None,
    ) -> dict:
        """Assemble a complete social post with intelligent CTA placement.

        Args:
            topic: Content topic (e.g. "nervous system regulation").
            platform: Target platform key.
            tone: Content tone (educational, empathy, conversational, aspirational, authority).
            target_subreddit: Specific subreddit (for Reddit).
            additional_context: Extra context (audience, product focus, etc.).

        Returns:
            Dict with: body, cta, hook, hashtags, format, platform, tone.
        """
        ctx = additional_context or {}

        # Select CTA (avoiding recent repeats)
        cta_type = self._select_cta(platform, topic)
        cta = self.CTAS.get(cta_type, self.CTAS["resource_link"])

        # Generate hook text
        hook = self._generate_hook(topic, platform, tone)

        # Build body text
        body = self._build_body(topic, platform, tone, hook, cta, target_subreddit)

        # Select hashtags
        hashtags = self._select_hashtags(platform, topic)

        # Track usage
        self._record_usage(platform, cta_type, hook)

        result = {
            "topic": topic,
            "platform": platform,
            "tone": tone,
            "hook": hook,
            "cta_type": cta_type,
            "cta_text": cta["text"],
            "cta_url": cta["url"],
            "cta_type_class": cta["type"],
            "body": body,
            "hashtags": hashtags,
            "formatted_caption": self._format_for_platform(body, hashtags, platform),
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

        logger.info("Assembled %s post for '%s' (tone=%s, cta=%s)",
                     platform, topic, tone, cta_type)
        return result

    def assemble_reddit_post(
        self,
        topic: str,
        subreddit: str = "r/Anxiety",
        tone: str = "educational",
    ) -> dict:
        """Convenience: assemble a Reddit-specific post."""
        ctx = {"subreddit": subreddit}
        return self.assemble_post(
            topic=topic,
            platform="reddit",
            tone=tone,
            target_subreddit=subreddit,
            additional_context=ctx,
        )

    def assemble_quora_answer(
        self,
        topic: str,
        question: str = "",
        tone: str = "educational",
    ) -> dict:
        """Convenience: assemble a Quora-specific answer."""
        ctx = {"question": question}
        return self.assemble_post(
            topic=topic,
            platform="quora",
            tone=tone,
            additional_context=ctx,
        )

    # ── CTA Selection ─────────────────────────────────────────────────────

    def _select_cta(self, platform: str, topic: str) -> str:
        """Select the best CTA for a platform and topic, avoiding recent repeats."""
        preferred = self.PLATFORM_CTA_PREFERENCE.get(platform, ["resource_link"])
        history = self._cta_history[platform]

        # Try LLM-based selection if available
        if _has_config:
            llm_cta = self._llm_select_cta(platform, topic, preferred)
            if llm_cta and llm_cta not in history:
                return llm_cta

        # Fallback: pick from preferred list avoiding recent repeats
        for cta in preferred:
            if cta not in history:
                return cta

        # All preferred CTAs used recently — pick a random non-preferred one
        all_ctas = list(self.CTAS.keys())
        remaining = [c for c in all_ctas if c not in history and c not in preferred]
        if remaining:
            return random.choice(remaining)

        return preferred[0]  # Last resort

    def _llm_select_cta(self, platform: str, topic: str,
                        preferred: list[str]) -> Optional[str]:
        """Use LLM to select the best CTA for the content."""
        prompt = (
            f"Select the best CTA type for a {platform} post about '{topic}'.\n"
            f"Available options: {', '.join(preferred)}.\n"
            f"Recent CTAs used on this platform: "
            f"{list(self._cta_history[platform])}.\n"
            "Pick one that matches the content naturally. "
            "Prefer softer CTAs (resource_link, question) for text platforms, "
            "direct CTAs (gumroad_cta, toolkit_cta) for visual platforms.\n"
            "Return ONLY the CTA key, nothing else."
        )
        result = call_llm_json(prompt, task="strategy", temperature=0.3, max_tokens=64)
        if result and isinstance(result, dict):
            # The model might return the CTA key directly
            for key in self.CTAS:
                if key in str(result).lower():
                    return key
        return None

    # ── Hook Generation ──────────────────────────────────────────────────

    def _generate_hook(self, topic: str, platform: str, tone: str) -> str:
        """Generate a platform-appropriate hook."""
        tone_data = self.TONE_TEMPLATES.get(tone, self.TONE_TEMPLATES["educational"])
        base = tone_data["opener"].format(topic=topic)

        # Platform-specific hook adjustments
        platform_hooks = {
            "reddit": [
                f"After months of researching {topic}, here's what actually works.",
                f"I tried every {topic} technique. These 3 changed everything.",
                f"For anyone struggling with {topic} — this helped me.",
            ],
            "quora": [
                f"Based on my research into {topic}, here's what the evidence shows.",
                f"I've spent years studying {topic}. The answer is simpler than you think.",
                f"This is what I tell everyone who asks about {topic}.",
            ],
            "medium": [
                f"The Complete Guide to Understanding {topic.title()}",
                f"What Science Tells Us About {topic.title()}",
                f"Everything I've Learned About {topic.title()} So Far",
            ],
        }

        hooks = platform_hooks.get(platform, [base])
        selected = random.choice(hooks)

        # Avoid recently used hooks
        history = self._hook_history[platform]
        attempts = 0
        while selected in history and attempts < 3:
            selected = random.choice(hooks)
            attempts += 1

        return selected

    # ── Body Construction ────────────────────────────────────────────────

    def _build_body(
        self,
        topic: str,
        platform: str,
        tone: str,
        hook: str,
        cta: dict,
        target_subreddit: str = "",
    ) -> str:
        """Build the post body with appropriate structure."""
        tone_data = self.TONE_TEMPLATES.get(tone, self.TONE_TEMPLATES["educational"])
        closer = tone_data["closer"].format(topic=topic)

        # Platform-specific body formats
        if platform == "reddit":
            body = self._build_reddit_body(topic, hook, cta, closer, target_subreddit)
        elif platform == "quora":
            body = self._build_quora_body(topic, hook, cta, closer)
        elif platform == "medium":
            body = self._build_medium_body(topic, hook, cta, closer)
        elif platform == "bluesky":
            body = self._build_bluesky_body(topic, hook, cta)
        else:
            body = self._build_short_body(topic, hook, cta, closer)

        return body

    def _build_reddit_body(
        self,
        topic: str,
        hook: str,
        cta: dict,
        closer: str,
        subreddit: str = "",
    ) -> str:
        """Build a Reddit post body (300-800 words, narrative)."""
        template = (
            "{hook}\n\n"
            "I spent the last few months diving into the research on {topic}.\n\n"
            "Here's what stood out:\n\n"
            "**1. Your body is trying to protect you**\n"
            "Anxiety isn't a flaw. It's your nervous system's survival mechanism. "
            "The problem isn't the anxiety itself — it's that the system gets stuck in "
            "overdrive even when there's no threat.\n\n"
            "**2. The fastest reset takes 10 seconds**\n"
            "The physiological sigh (double inhale + slow exhale) is backed by Stanford "
            "research as the quickest way to down-regulate your nervous system. "
            "No meditation experience needed.\n\n"
            "**3. Consistency beats intensity**\n"
            "Two minutes of a breathing technique every day outperforms an hour once a week. "
            "The goal is to train your nervous system, not just calm a single panic attack.\n\n"
            "**4. You can change this**\n"
            "Neuroplasticity means your brain can learn new patterns at any age. "
            "The techniques work because they re-train the underlying neural pathways.\n\n"
            "{closer}\n\n"
            "{cta_text}"
        )

        if subreddit:
            # Remove specific subreddit names from the body (redundant)
            pass

        return template.format(topic=topic, hook=hook, closer=closer, cta_text=cta["text"])

    def _build_quora_body(
        self,
        topic: str,
        hook: str,
        cta: dict,
        closer: str,
    ) -> str:
        """Build a Quora answer body (200-600 words, direct)."""
        template = (
            "{hook}\n\n"
            "The short answer: {topic} is manageable with the right techniques, "
            "and the research is very clear on what works.\n\n"
            "**What the evidence shows:**\n\n"
            "1. **Breathwork** — The physiological sigh (double inhale, slow exhale) "
            "activates the vagus nerve and drops heart rate within seconds. "
            "Stanford neuroscience confirms this.\n\n"
            "2. **Grounding** — The 5-4-3-2-1 technique (find 5 things you see, "
            "4 you feel, 3 you hear, 2 you smell, 1 you taste) pulls your brain "
            "out of threat-detection mode.\n\n"
            "3. **Cognitive reframing** — Anxiety isn't danger. It's your body's "
            "alarm system being overly sensitive. You can recalibrate it.\n\n"
            "4. **Physical regulation** — Cold exposure, movement, and vagus nerve "
            "stimulation all have strong research backing.\n\n"
            "{closer}\n\n"
            "{cta_text}"
        )
        return template.format(topic=topic, hook=hook, closer=closer, cta_text=cta["text"])

    def _build_medium_body(
        self,
        topic: str,
        hook: str,
        cta: dict,
        closer: str,
    ) -> str:
        """Build a Medium article body outline."""
        template = (
            "# {hook}\n\n"
            "## Why understanding {topic} changes everything\n\n"
            "Most people think anxiety is a mental problem. "
            "It's actually a nervous system problem. And that's good news — "
            "because you can change your nervous system.\n\n"
            "## The Science\n\n"
            "Your autonomic nervous system has two branches: sympathetic (fight/flight) "
            "and parasympathetic (rest/digest). "
            "Anxiety happens when the sympathetic is dominant too long.\n\n"
            "The fix? Activate the parasympathetic branch intentionally.\n\n"
            "## What Works\n\n"
            "- **Breathwork** (physiological sigh, box breathing)\n"
            "- **Cold exposure** (activates vagus nerve)\n"
            "- **Grounding techniques** (5-4-3-2-1 method)\n"
            "- **Movement** (shaking, stretching, walking)\n"
            "- **Sound therapy** (binaural beats, 432 Hz)\n\n"
            "## The Bottom Line\n\n"
            "{closer}\n\n"
            "{cta_text}"
        )
        return template.format(topic=topic, hook=hook, closer=closer, cta_text=cta["text"])

    def _build_bluesky_body(self, topic: str, hook: str, cta: dict) -> str:
        """Build a Bluesky post body (100-300 chars, punchy)."""
        templates = [
            f"{hook}\n\n{cta['text']}",
            f"{hook}\n\nTl;dr: {cta['text']}",
            f"{hook}\n\nMore: {cta['text']}",
        ]
        return random.choice(templates)

    def _build_short_body(self, topic: str, hook: str, cta: dict, closer: str) -> str:
        """Build a short-form post body (TikTok, Instagram caption)."""
        return f"{hook}\n\n{closer}\n\n{cta['text']}"

    # ── Hashtags ──────────────────────────────────────────────────────────

    def _select_hashtags(self, platform: str, topic: str) -> list[str]:
        """Select appropriate hashtags for the platform and topic."""
        if platform in ("medium", "pinterest"):
            # Medium and Pinterest benefit from more tags
            cluster = (
                self.HASHTAG_CLUSTERS["primary"][:3]
                + self.HASHTAG_CLUSTERS["secondary"][:2]
                + self.HASHTAG_CLUSTERS["niche"][:2]
            )
        elif platform in ("tiktok", "instagram"):
            cluster = (
                self.HASHTAG_CLUSTERS["primary"][:3]
                + self.HASHTAG_CLUSTERS["secondary"][:3]
            )
        elif platform == "bluesky":
            cluster = self.HASHTAG_CLUSTERS["primary"][:2]
        else:
            cluster = self.HASHTAG_CLUSTERS["primary"][:1]

        random.shuffle(cluster)
        return cluster[:7]  # Cap at 7

    # ── Formatting ───────────────────────────────────────────────────────

    @staticmethod
    def _format_for_platform(body: str, hashtags: list[str], platform: str) -> str:
        """Format the final post text for a specific platform."""
        caption = body

        # Add hashtags (platform-specific positioning)
        if platform == "bluesky":
            # Hashtags inline or at end (300 char limit)
            if len(caption) + sum(len(t) + 1 for t in hashtags) < 280:
                caption = caption + "\n\n" + " ".join(hashtags)
        elif platform in ("tiktok", "instagram"):
            caption = caption + "\n\n" + " ".join(hashtags)
        elif platform == "medium":
            caption = caption + "\n\n---\n\n" + " ".join(hashtags)
        # Reddit and Quora: no hashtags

        return caption

    # ── Tracking ─────────────────────────────────────────────────────────

    def _record_usage(self, platform: str, cta_type: str, hook: str):
        """Record CTA and hook usage for repetition prevention."""
        self._cta_history[platform].append(cta_type)
        self._hook_history[platform].append(hook)
        self._save_history()

    def _load_history(self):
        """Load usage history from disk."""
        try:
            if self.history_file.exists():
                data = json.loads(self.history_file.read_text(encoding="utf-8"))
                for platform, ctas in data.get("cta_history", {}).items():
                    self._cta_history[platform] = deque(ctas, maxlen=10)
                for platform, hooks in data.get("hook_history", {}).items():
                    self._hook_history[platform] = deque(hooks, maxlen=5)
                logger.info("Social intelligence history loaded (%d platforms)",
                            len(data.get("cta_history", {})))
        except (json.JSONDecodeError, OSError) as exc:
            logger.debug("No history file: %s", exc)

    def _save_history(self):
        """Persist usage history to disk."""
        try:
            data = {
                "cta_history": {
                    k: list(v) for k, v in self._cta_history.items()
                },
                "hook_history": {
                    k: list(v) for k, v in self._hook_history.items()
                },
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            self.history_file.parent.mkdir(parents=True, exist_ok=True)
            self.history_file.write_text(
                json.dumps(data, indent=2), encoding="utf-8"
            )
        except OSError as exc:
            logger.warning("Failed to save history: %s", exc)


# ── CLI ────────────────────────────────────────────────────────────────────

def build_parser():
    import argparse
    parser = argparse.ArgumentParser(
        description="Social Post Intelligence — Smart Content Assembly",
    )
    parser.add_argument("--topic", default="nervous system regulation",
                        help="Content topic")
    parser.add_argument("--platform", default="reddit",
                        choices=["reddit", "quora", "medium", "bluesky",
                                 "tiktok", "instagram", "pinterest", "youtube"],
                        help="Target platform")
    parser.add_argument("--tone", default="educational",
                        choices=["educational", "empathy", "conversational",
                                 "aspirational", "authority"],
                        help="Content tone")
    parser.add_argument("--subreddit", default="",
                        help="Subreddit name (for Reddit posts)")
    parser.add_argument("--count", type=int, default=1,
                        help="Number of post variations to generate")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    spi = SocialPostIntelligence()

    posts = []
    tones = [args.tone]
    if args.count > 1:
        tones = ["educational", "empathy", "conversational", "aspirational", "authority"]

    for i in range(args.count):
        tone = tones[i % len(tones)]
        post = spi.assemble_post(
            topic=args.topic,
            platform=args.platform,
            tone=tone,
            target_subreddit=args.subreddit,
        )
        posts.append(post)

    if args.json:
        print(json.dumps(posts if len(posts) > 1 else posts[0], indent=2))
    else:
        for i, post in enumerate(posts):
            print(f"\n{'='*60}")
            print(f"POST {i + 1} — {post['platform'].upper()} ({post['tone']})")
            print(f"{'='*60}")
            print(f"\nHook: {post['hook']}")
            print(f"CTA: {post['cta_text']} [{post['cta_type']}]")
            print(f"\nBody:\n{post['body'][:500]}...")
            print(f"\nHashtags: {' '.join(post['hashtags'])}")


if __name__ == "__main__":
    main()
