"""
Content Generator — Produces a fully-populated MasterContent per topic.

.. deprecated::
    Use platform-specific generators from content_package.generators instead.
    This module is kept for backward compatibility and will be removed once
    all platform-specific generators pass verification.

Takes a topic idea and produces platform-differentiated hooks, body copy,
CTAs, and media prompts — drawing from the content-hooks.md library and
brand_style.json. Each platform gets UNIQUE content, not the same hook
repeated with different formatting.

Usage:
    from content_package.generator import ContentGenerator
    gen = ContentGenerator()
    master = gen.generate("Box Breathing")
    print(master.hooks["tiktok"])   # "Try this 30-second brain reset."
    print(master.hooks["pinterest"])# "Box Breathing for Anxiety: Step-by-Step Guide"

    # New way (preferred):
    from content_package.generators import GeneratorRegistry
    pkgs = GeneratorRegistry.generate_all("Box Breathing")
"""

from __future__ import annotations

import warnings

warnings.warn(
    "ContentGenerator is deprecated. Use platform-specific generators "
    "from content_package.generators instead.",
    DeprecationWarning,
    stacklevel=2,
)

import json
import re
from pathlib import Path
from typing import Optional

from .schema import (
    PlatformType,
    MediaAssetPrompt,
    PublishConfig,
    MasterContent,
    PlatformPackage,
)

# ── Platform → content-hooks.md section mapping ──────────────────────

PLATFORM_HOOK_SECTIONS: dict[str, str] = {
    "tiktok": "tiktok",
    "instagram": "instagram_carousel",
    "pinterest": "pinterest",
    "facebook": "facebook",
    "reddit": "reddit",
    "quora": "quora",
    "medium": "youtube_longform",   # long-form article hooks fit Medium
    "bluesky": "bluesky",
    "youtube_short": "youtube_short",
    "youtube_longform": "youtube_longform",
}

# CTA patterns per platform (from brand + platform rules)
CTA_PATTERNS: dict[str, list[str]] = {
    "tiktok": [
        "Follow @thecalmmindz for more science-backed anxiety tips.",
        "Save this for your next anxious moment. Follow for more.",
        "Try this next time your mind races. More techniques at the link in bio.",
    ],
    "instagram": [
        "Save this carousel for your anxiety toolkit. Which step will you try first?",
        "Tag someone who needs this technique today. Save for later.",
        "Drop a 🌿 if you're ready to break the anxiety cycle.",
    ],
    "pinterest": [
        "Save this pin for your anxiety relief toolkit.",
        "Pin this for later — your future calm self will thank you.",
        "Add this to your 'Anxiety Tools' board. Share with someone who needs it.",
    ],
    "facebook": [
        "What technique works for you? Drop it in the comments.",
        "Tag a friend who could use this today. Share your experience below.",
        "Save this post — come back to it when you need a reset.",
    ],
    "reddit": [""],  # Reddit: no CTA in post body (platform rules)
    "quora": [
        "For more science-backed techniques, check out my profile for the full guide.",
        "I cover this in more detail in my free guide — link on my profile.",
    ],
    "medium": [
        "Ready to go deeper? The full 21-technique blueprint is available here.",
        "This is one of 21 techniques in The Calm Mind Blueprint. Get the complete system.",
        "If this helped, consider following for more evidence-based anxiety tools.",
    ],
    "bluesky": [
        "Follow @calmmindz.bsky.social for daily anxiety relief techniques.",
        "Repost if this helps. More techniques at the link in my profile.",
        "Save this for your next spiral. You've got this.",
    ],
    "youtube_short": [
        "Subscribe for more 60-second anxiety relief techniques.",
        "Like and follow for daily calm. Drop a comment with your experience.",
        "Share this with someone who needs to hear it. Subscribe for more.",
    ],
    "youtube_longform": [
        "Subscribe and hit the bell for weekly science-backed anxiety techniques.",
        "Full 21-technique blueprint linked in the description. Like if this helped.",
        "Comment below: which technique are you going to try first? Subscribe for more.",
    ],
}

# Media prompt templates per platform (distinct visual directions)
MEDIA_PROMPTS: dict[str, list[dict]] = {
    "tiktok": [
        {
            "asset_type": "video",
            "purpose": "hook_and_intro",
            "dimensions": "1080×1920",
            "style": "fast-paced text-on-screen, warm teal background, bold white text",
            "duration": 5.0,
            "prompt": "Hookup intro: bold white text on warm teal background. Quick cuts, high energy. Text appears with typewriter effect.",
        },
        {
            "asset_type": "video",
            "purpose": "main_content",
            "dimensions": "1080×1920",
            "style": "talking head or text overlay, calm teal tones, soft ambient music",
            "duration": 25.0,
            "prompt": "Talking head or text-on-screen demonstration. Warm lighting, calm teal color scheme, soft piano background.",
        },
        {
            "asset_type": "video",
            "purpose": "end_card_cta",
            "dimensions": "1080×1920",
            "style": "brand end card, dark teal, logo bottom-right",
            "duration": 5.0,
            "prompt": "End card: dark teal background with technique summary, 'Follow for more' text, brand logo bottom-right corner.",
        },
    ],
    "instagram": [
        {
            "asset_type": "carousel_slide",
            "purpose": "title_slide",
            "dimensions": "1080×1350",
            "style": "clean minimal, warm off-white, teal accent heading",
            "prompt": "Title slide: warm off-white background, calm teal heading in serif font. Minimalist. No clutter.",
        },
        {
            "asset_type": "carousel_slide",
            "purpose": "problem_slide",
            "dimensions": "1080×1350",
            "style": "relatable, warm, empathetic tone",
            "prompt": "Problem slide: name the struggle. Warm off-white background with soft amber accent. One short line of text centered.",
        },
        {
            "asset_type": "carousel_slide",
            "purpose": "science_slide",
            "dimensions": "1080×1350",
            "style": "clean data visualization style, teal + white",
            "prompt": "Science slide: one key fact or statistic. Clean layout, teal numbers, brief explanation below. Brand colors.",
        },
        {
            "asset_type": "carousel_slide",
            "purpose": "step_slides",
            "dimensions": "1080×1350",
            "style": "step-by-step, numbered, teal accents",
            "prompt": "Step slide: numbered technique instruction. Calm teal number, short instruction below. Clean sans-serif.",
        },
        {
            "asset_type": "carousel_slide",
            "purpose": "cta_slide",
            "dimensions": "1080×1350",
            "style": "brand CTA, dark teal background, white text",
            "prompt": "CTA slide: dark teal background, white 'Save this post' text, brand logo. Minimal.",
        },
    ],
    "pinterest": [
        {
            "asset_type": "image",
            "purpose": "product_pin",
            "dimensions": "1000×1500",
            "style": "vertical pin, text overlay, teal+amber palette, aspirational",
            "prompt": "Pinterest pin: warm teal gradient background with large white serif headline. Clean, aspirational, 2:3 vertical. Keyword-rich title overlaid. Brand accent in amber.",
        },
    ],
    "facebook": [
        {
            "asset_type": "image",
            "purpose": "social_post_image",
            "dimensions": "1200×630",
            "style": "1.91:1 landscape, warm neutral, text overlay",
            "prompt": "Facebook post image: warm off-white background with calm teal accent bar. Single line of text centered. Clean, community-feel. 1.91:1.",
        },
    ],
    "youtube_short": [
        {
            "asset_type": "video",
            "purpose": "short_hook",
            "dimensions": "1080×1920",
            "style": "high energy, bold text, bright teal",
            "duration": 3.0,
            "prompt": "YouTube Short hook: bold text on bright teal background. High energy. First 2 seconds must grab attention. Large emoji optional.",
        },
        {
            "asset_type": "video",
            "purpose": "short_content",
            "dimensions": "1080×1920",
            "style": "fast-paced demo, text overlays, calm music",
            "duration": 42.0,
            "prompt": "Short content: demonstrate technique step-by-step. Text overlays for each step. Fast cuts, engaging. Warm teal + off-white colors.",
        },
        {
            "asset_type": "video",
            "purpose": "short_cta",
            "dimensions": "1080×1920",
            "style": "subscribe end card, teal+white, logo",
            "duration": 5.0,
            "prompt": "Subscribe end card: teal background, 'Subscribe for more' text, channel logo, bell icon. Clean.",
        },
    ],
    "youtube_longform": [
        {
            "asset_type": "video",
            "purpose": "longform_intro",
            "dimensions": "1920×1080",
            "style": "cinematic, warm lighting, talking head or B-roll",
            "duration": 30.0,
            "prompt": "Video intro: 16:9 horizontal. Warm lighting, calm environment. Talking head or relevant B-roll. Hook viewer in first 15 seconds.",
        },
        {
            "asset_type": "video",
            "purpose": "longform_explanation",
            "dimensions": "1920×1080",
            "style": "educational graphics, brain diagrams, calm narration",
            "duration": 300.0,
            "prompt": "Educational segment: clean graphics, brain/nervous system diagrams on teal background. Calm narration. Key terms appear as text overlays.",
        },
        {
            "asset_type": "video",
            "purpose": "longform_demo",
            "dimensions": "1920×1080",
            "style": "step-by-step demonstration, on-screen timer",
            "duration": 180.0,
            "prompt": "Technique demonstration: show the technique step-by-step with on-screen timer. Calm demo, clear instructions. Warm lighting.",
        },
        {
            "asset_type": "video",
            "purpose": "longform_end_card",
            "dimensions": "1920×1080",
            "style": "brand end screen, subscribe + product link",
            "duration": 20.0,
            "prompt": "End screen: dark teal with subscribe button, video suggestions, product link overlay. Brand logo. 'Subscribe for more anxiety relief techniques.'",
        },
    ],
    "reddit": [],
    "quora": [],
    "medium": [],
    "bluesky": [],
}


def _load_hooks_database(path: str | Path) -> dict[str, list[str]]:
    """Parse content-hooks.md into {section_name: [hook, hook, ...]}."""
    path = Path(path)
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    sections: dict[str, list[str]] = {}
    current_section = "general"
    current_hooks: list[str] = []

    for line in text.splitlines():
        stripped = line.strip()
        # Detect section headers: "## Section Name" or "### Subsection"
        if stripped.startswith("## ") or stripped.startswith("### "):
            if current_hooks:
                sections[current_section] = current_hooks
                current_hooks = []
            heading = stripped.lstrip("#").strip().lower()

            # ### sub-sections always inherit their parent ## section key
            if stripped.startswith("### "):
                continue

            # Map ## headings to known platform keys
            if "tiktok" in heading or "reels" in heading:
                current_section = "tiktok"
            elif "carousel" in heading:
                current_section = "instagram_carousel"
            elif "pinterest" in heading:
                current_section = "pinterest"
            elif "facebook" in heading:
                current_section = "facebook"
            elif "reddit" in heading:
                current_section = "reddit"
            elif "quora" in heading:
                current_section = "quora"
            elif "bluesky" in heading or "x short" in heading:
                current_section = "bluesky"
            elif "longform" in heading or "first 15" in heading:
                current_section = "youtube_longform"
            elif "youtube short" in heading or "first 2 seconds" in heading.lower():
                current_section = "youtube_short"
            else:
                current_section = heading.replace(" ", "_").replace("/", "_")
            continue
        # Collect numbered list items
        if stripped and re.match(r"^\d+[\.\)]\s", stripped):
            hook_text = re.sub(r"^\d+[\.\)]\s*", "", stripped).strip()
            if hook_text and len(hook_text) > 10:
                current_hooks.append(hook_text)

    if current_hooks:
        sections[current_section] = current_hooks

    return sections


def _select_cta(platform: str, topic: str, rotation: int = 0) -> str:
    """Select a platform-appropriate CTA. Returns empty string for Reddit."""
    patterns = CTA_PATTERNS.get(platform, [])
    if not patterns:
        return ""
    # Rotate through available CTAs
    idx = (hash(topic) + rotation) % len(patterns)
    return patterns[idx]


def _build_body(hook: str, core_message: str, platform: str, topic: str, tone: str) -> str:
    """Build a platform-adapted body copy from hook + core_message + tone."""
    if platform == "tiktok":
        return f"{hook} {core_message[:80]}. Try it now — 10 seconds, real relief. #AnxietyRelief #CalmMind"
    elif platform == "instagram":
        return (f"{hook}\n\n{core_message}\n\n"
                f"✨ Step-by-step in the slides above. Save this post for your next anxious moment.\n\n"
                f"Which technique works for you? Drop it in the comments.")
    elif platform == "pinterest":
        return (f"{core_message[:150]}\n\n"
                f"Pin this to your anxiety relief board for quick access. "
                f"Perfect for {topic.lower()} practice.")
    elif platform == "facebook":
        return (f"{hook}\n\n{core_message}\n\n"
                f"Have you tried this technique? Share your experience below — "
                f"your story might help someone else who's struggling today.")
    elif platform == "reddit":
        return (f"{hook}\n\n"
                f"I've been researching this pretty extensively, and here's what I found actually works.\n\n"
                f"{core_message}\n\n"
                f"Has anyone else tried this? What was your experience?\n\n"
                f"(Full disclosure: I run a resource site with more techniques — no pressure, "
                f"just sharing what's helped me.)")
    elif platform == "quora":
        return (f"**Short answer:** Yes, {topic.lower()} is one of the most effective techniques.\n\n"
                f"{core_message}\n\n"
                f"The key is consistency — practicing daily for even 30 seconds builds the neural pathway.\n\n"
                f"{tone}")
    elif platform == "medium":
        return (f"# {hook}\n\n"
                f"{core_message}\n\n"
                f"## The Science Behind It\n\n"
                f"{tone}\n\n"
                f"## How to Practice\n\n"
                f"1. Find a comfortable position\n"
                f"2. Follow the technique step by step\n"
                f"3. Practice for 30-60 seconds\n"
                f"4. Notice the shift in your nervous system\n\n"
                f"## Key Takeaways\n\n"
                f"- This technique works because {tone[:80].lower()}...\n"
                f"- Daily practice builds lasting change\n"
                f"- Combine with other techniques for best results")
    elif platform == "bluesky":
        return f"{hook}\n\n{core_message[:150]}"
    elif platform == "youtube_short":
        return (f"{hook}\n\n"
                f"{core_message[:100]}\n\n"
                f"🔥 Try this right now — it takes 10 seconds.")
    elif platform == "youtube_longform":
        return (f"In this video, we're diving deep into {topic.lower()} — "
                f"what the science says, exactly how to do it, and when it works best.\n\n"
                f"{core_message}\n\n"
                f"📌 Timestamps:\n"
                f"0:00 — What we're covering\n"
                f"1:30 — The science behind it\n"
                f"4:00 — Step-by-step tutorial\n"
                f"8:00 — Common mistakes\n"
                f"10:00 — When to use this technique\n"
                f"12:00 — Summary & next steps")
    return core_message


class HooksLibrary:
    """Loads content-hooks.md and provides per-platform hook selection."""

    def __init__(self, hooks_path: str | Path = "content-hooks.md"):
        self._path = Path(hooks_path)
        self._sections: dict[str, list[str]] = {}
        self._load_count: dict[str, int] = {}
        if self._path.exists():
            self._sections = _load_hooks_database(self._path)
        else:
            print(f"[HooksLibrary] Warning: {hooks_path} not found — using fallback hooks")

    def get_hooks(self, platform: str, count: int = 2) -> list[str]:
        """Return count hooks for platform, cycling through available ones."""
        section_key = PLATFORM_HOOK_SECTIONS.get(platform, platform)
        pool = self._sections.get(section_key, [])
        if not pool:
            return [f"Try this technique: {platform}"] * count

        # Rotation to select different hooks each call
        rot = self._load_count.get(platform, 0)
        self._load_count[platform] = rot + 1

        selected = []
        for i in range(count):
            idx = (rot + i) % len(pool)
            selected.append(pool[idx])
        return selected


class ContentGenerator:
    """Generates fully-populated MasterContent objects per topic.

    Each platform gets DIFFERENT hooks, body copy, CTAs, and media prompts.
    No more "same hook everywhere" problem.
    """

    def __init__(
        self,
        brand_style_path: str | Path = "brand_style.json",
        hooks_path: str | Path = "content-hooks.md",
    ):
        self._brand_style: dict = {}
        self._hooks_library = HooksLibrary(hooks_path)
        self._brand_path = Path(brand_style_path)

        if self._brand_path.exists():
            self._brand_style = json.loads(self._brand_path.read_text(encoding="utf-8"))

    @property
    def brand(self) -> dict:
        return self._brand_style.get("brand", {})

    @property
    def voice(self) -> dict:
        return self._brand_style.get("voice", {})

    @property
    def content_style(self) -> dict:
        return self._brand_style.get("content_style", {})

    # ── Public API ──────────────────────────────────────────────────

    def generate(
        self,
        topic: str,
        core_message: str = "",
        target_emotion: str = "calm",
    ) -> MasterContent:
        """Generate a fully-populated MasterContent for the given topic.

        .. deprecated::
            Use platform-specific generators from content_package.generators
            instead. This method produces MasterContent objects that are then
            derived into PlatformPackages by ContentEngine. The new generators
            produce PlatformPackages directly.

        Every platform gets different hooks, body copy, CTA, and media
        prompts. Uses the hooks library + brand style, no AI calls.
        """
        if not core_message:
            core_message = f"A simple technique to help with {topic.lower()}."

        master = MasterContent(
            topic=topic,
            core_message=core_message,
            target_emotion=target_emotion,
            hooks={},
            body_copy={},
            cta={},
            seo_keywords=[topic, "anxiety relief", "calm technique", "mental health"],
            hashtags=["#CalmMind", "#AnxietyRelief", "#MentalHealth"],
        )

        # Fill per-platform content (legacy platforms only — see PlatformType.legacy_platforms)
        for pt in PlatformType.legacy_platforms():
            key = pt.value
            hook = self._generate_hook(key, topic)
            cta = _select_cta(key, topic)

            # Get a tone indicator for body generation
            tone = self._get_tone_example(key)

            body = _build_body(hook, core_message, key, topic, tone)
            master.hooks[key] = hook
            master.body_copy[key] = body
            master.cta[key] = cta

            # Per-platform SEO title
            if pt in (PlatformType.PINTEREST, PlatformType.YOUTUBE_LONGFORM):
                master.seo_title = self._build_seo_title(key, hook, topic)

        # Build media prompts (distinct per platform)
        master.media_asset_prompts = self._build_all_media_prompts(topic)

        return master

    # ── Per-Platform Hook Generation ────────────────────────────────

    def _generate_hook(self, platform: str, topic: str) -> str:
        """Generate a platform-appropriate hook."""
        hooks = self._hooks_library.get_hooks(platform, count=1)
        if hooks and hooks[0]:
            return hooks[0]

        # Fallback hooks per platform if library fails
        fallbacks = {
            "tiktok": f"Try this 30-second brain reset for {topic.lower()}.",
            "instagram": f"Your {topic.lower()} toolkit: step by step.",
            "pinterest": f"{topic} Guide — Science-Backed Steps for Instant Calm",
            "facebook": f"I found something that actually works for {topic.lower()}.",
            "reddit": f"I've been researching {topic.lower()} — here's what the science says",
            "quora": f"How does {topic.lower()} work for anxiety?",
            "medium": f"The Science of {topic}: What Research Says About This Anxiety Technique",
            "bluesky": f"{topic}: 10 seconds that can change your nervous system.",
            "youtube_short": f"Try this RIGHT NOW for {topic.lower()}.",
            "youtube_longform": f"The Complete Guide to {topic}: Science, Practice, and Results",
        }
        return fallbacks.get(platform, f"Try {topic.lower()} for anxiety relief.")

    def _get_tone_example(self, platform: str) -> str:
        """Get a tone example for body copy generation."""
        adapt = self._brand_style.get("platform_adaptations", {}).get(platform, {})
        tone_name = adapt.get("tone", "educational")
        matrix = self.voice.get("tone_matrix", {})
        return matrix.get(tone_name, matrix.get("educational", {})).get("voice_example", "")

    # ── Media Prompts ───────────────────────────────────────────────

    def _build_all_media_prompts(self, topic: str) -> list[MediaAssetPrompt]:
        """Build structured media prompts for all legacy platforms."""
        all_prompts: list[MediaAssetPrompt] = []

        for pt in PlatformType.legacy_platforms():
            key = pt.value
            templates = MEDIA_PROMPTS.get(key, [])
            for i, tmpl in enumerate(templates):
                # Personalize the prompt with the topic
                prompt_text = tmpl["prompt"].replace("{topic}", topic) if "{topic}" in tmpl.get("prompt", "") else tmpl.get("prompt", "")
                # Fallback: append topic if not embedded
                if not prompt_text:
                    prompt_text = tmpl.get("prompt", f"Visual for {topic} on {key}")

                all_prompts.append(MediaAssetPrompt(
                    asset_type=tmpl.get("asset_type", "image"),
                    platform=key,
                    purpose=tmpl.get("purpose", "social_media"),
                    dimensions=tmpl.get("dimensions", "1080×1080"),
                    style_reference=tmpl.get("style", "brand colors, calm aesthetic"),
                    text_overlay=None,
                    duration_seconds=tmpl.get("duration", None),
                    prompt_text=prompt_text,
                ))

        return all_prompts

    # ── SEO Helpers ─────────────────────────────────────────────────

    def _build_seo_title(self, platform: str, hook: str, topic: str) -> str:
        """Build SEO title for search-driven platforms."""
        base = hook[:70].rstrip(".!")
        if platform == "pinterest":
            return f"{base} — {topic} | Calm Mind Blueprint"
        elif platform == "youtube_longform":
            return f"{base} | {topic}"
        return base
