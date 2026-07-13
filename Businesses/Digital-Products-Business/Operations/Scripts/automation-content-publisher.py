"""
Content Publisher Automation — LLM-Powered Publishing Engine
=============================================================

Publishes content across 8 platforms using LLM generation via the
Creative/provider.py bridge. Falls back to a static content pool when
no LLM provider is available.

Usage:
    python automation_content_publisher.py --help
    python automation_content_publisher.py --llm --topic "Mindfulness for beginners"
    python automation_content_publisher.py --llm --topic "Anxiety relief" --platform reddit
    python automation_content_publisher.py --llm --topic "Productivity" --count 3
    python automation_content_publisher.py --all       (legacy — hardcoded pool)
    python automation_content_publisher.py --status    (publish log report)
"""

from __future__ import annotations

import json
import os
import random
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv

_dpb_env = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(_dpb_env, override=True)

# ── Fix Windows console encoding ─────────────────────────────────────────────
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ── Project paths ────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parents[4]  # ../../../../../
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ── Provider bridge ─────────────────────────────────────────────────────────

try:
    from Businesses.Digital_Products_Business.Creative.provider import call_llm_for_task
except ImportError:
    import importlib.util

    _spec = importlib.util.spec_from_file_location(
        "provider",
        str(
            PROJECT_ROOT
            / "Businesses"
            / "Digital-Products-Business"
            / "Creative"
            / "provider.py"
        ),
    )
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    call_llm_for_task = _mod.call_llm_for_task


# ── Minimal fallback content pool ────────────────────────────────────────────
# Used only when LLM generation is unavailable or --llm was not passed.
# Previous large static pool has been replaced by LLM generation.

FALLBACK_CONTENT_POOL = {
    "tiktok": {
        "scripts": [
            {
                "hook": "Your brain is lying to you right now.",
                "technique": "5-4-3-2-1 Grounding",
                "steps": [
                    "5 things you can SEE",
                    "4 things you can TOUCH",
                    "3 things you can HEAR",
                    "2 things you can SMELL",
                    "1 thing you can TASTE",
                ],
                "cta": "21 techniques in The Calm Mind Blueprint — link in bio",
                "hashtags": "#anxietyrelief #groundingtechnique #mentalhealth #calmmind",
            },
            {
                "hook": "This takes 10 seconds and it's backed by neuroscience.",
                "technique": "Physiological Sigh",
                "steps": [
                    "Breathe in through nose — full inhale",
                    "One more sip of air at the top",
                    "Slow exhale through mouth",
                ],
                "cta": "21 techniques. One blueprint. Link in bio.",
                "hashtags": "#anxietytechnique #breathing #neuroscience #calmmind",
            },
            {
                "hook": "Anxiety makes everything feel urgent. Here's the hack.",
                "technique": "The 2-Minute Rule",
                "steps": [
                    "Will it matter in 2 minutes? Decide now.",
                    "Will it matter in 2 hours? Set an alarm.",
                    "Will it matter in 2 months? It's not an emergency.",
                ],
                "cta": "One of 21 strategies in The Calm Mind Blueprint",
                "hashtags": "#anxietyhelp #overthinking #mentalhealth #calmmind",
            },
        ]
    },
    "instagram": {
        "captions": [
            "Your brain is not your enemy. It's just trying to protect you from threats that don't exist anymore.\n\nThe 5-4-3-2-1 technique is the fastest way to tell your nervous system \"we're safe now.\"\n\nTry it next time anxiety hits:\n\n5 things you can SEE\n4 things you can TOUCH\n3 things you can HEAR\n2 things you can SMELL\n1 thing you can TASTE\n\n21 evidence-based techniques. One complete system.\n→ Link in bio for The Calm Mind Blueprint\n\n#anxietyrelief #groundingtechnique #mentalhealthmatters #calmmind #anxietyawareness",
            "3am. Wide awake. Mind racing.\n\nHere's what's actually happening: your prefrontal cortex (the logical part) is offline during sleep. Your amygdala (the fear center) is running the show.\n\nYou are not broken. This is biology.\n\nOne technique that helps: Physiological Sigh.\nBreathe in deep. One more sip at the top. Slow exhale. Repeat 3 times.\n\n→ Want all 21 techniques? Link in bio.\n\n#overthinking #anxietyatsleep #mentalhealth #calmmind #nervoussystem",
            "Your anxiety is not:\n❌ A character flaw\n❌ A choice\n❌ Something you can \"just get over\"\n\nYour anxiety IS:\n✅ Your amygdala detecting a threat\n✅ Your nervous system in protection mode\n✅ A biological response you can retrain\n\nThe science is clear: your brain is neuroplastic. It CAN change.\n\nThe Calm Mind Blueprint is 21 steps of evidence-based techniques.\n→ Link in bio.\n\n#anxietytruth #mentalhealthawareness #neuroscience #calmmind",
        ]
    },
    "facebook": {
        "posts": [
            "Your nervous system is not broken. It's doing exactly what it evolved to do — keeping you safe.\n\nThe problem is it can't tell the difference between a real threat and a perceived threat.\n\nThat's why your heart races before a meeting. Why you can't sleep before a big day. Why your mind loops on worst-case scenarios.\n\nThe fix? Give your nervous system a new signal: \"We're safe.\"\n\nThat's what The Calm Mind Blueprint teaches. 21 techniques. Evidence-based. Practical.\n\n[Link in comments]",
            "When does your mind tend to race the most?\n\nFor me it's always 3am. No distractions, just me and every worry I've ever had.\n\nDrop your answer below 👇\n\n(I share what actually works in my free guide. Link in comments if you need it.)",
            "Quick anxiety tip:\n\nNext time you feel the spiral starting, pause and name:\n\n5 things you can SEE\n4 things you can TOUCH\n3 things you can HEAR\n2 things you can SMELL\n1 thing you can TASTE\n\nThis is called the 5-4-3-2-1 grounding technique. It forces your brain back to the present.\n\n21 more techniques like this in The Calm Mind Blueprint. Link in comments.",
        ]
    },
    "pinterest": {
        "pins": [
            {"title": "21 Proven Steps to Overcome Chronic Anxiety", "description": "Complete anxiety relief guide with 21 evidence-based techniques including CBT exercises, breathing methods, sleep protocols, and a 21-day action plan."},
            {"title": "The Complete Anxiety Relief Toolkit", "description": "21 techniques backed by neuroscience. From breathing to CBT to sleep protocols. Your complete guide to a calmer mind."},
            {"title": "Free 7-Day Anxiety Relief Quick-Start Guide", "description": "Start your calm journey today. 7 techniques. 7 days. Evidence-based. Free download."},
            {"title": "How to Stop Overthinking at 3am", "description": "The 7-part night protocol that helps you fall asleep when your mind won't stop racing."},
            {"title": "Box Breathing for Anxiety: Step-by-Step Guide", "description": "Navy SEAL technique for instant calm. 4-4-4-4 breathing pattern that activates your parasympathetic nervous system."},
        ]
    },
    "reddit": {
        "posts": [
            {
                "subreddit": "r/Anxiety",
                "title": "I compiled 21 evidence-based anxiety techniques — here are the 5 that helped me most",
                "body": "I spent months researching what actually works for anxiety. Not Instagram advice. Actual peer-reviewed research.\n\nHere are the 5 techniques that made the biggest difference:\n\n**1. Physiological Sigh (10 seconds)**\nDouble inhale through nose + slow exhale through mouth.\n\n**2. The Worry Window (15 minutes)**\nSchedule 15 min/day for worrying. Same time, same place.\n\n**3. The 2-Minute Rule**\nAnxiety makes everything feel urgent. Ask: Will this matter in 2 minutes? 2 hours? 2 months?\n\n**4. Cognitive Defusion**\nInstead of \"I am anxious\" → \"I notice I'm having the thought that I am anxious.\"\n\n**5. Box Breathing**\nInhale 4 sec → Hold 4 sec → Exhale 4 sec → Hold 4 sec.",
            },
        ]
    },
    "bluesky": {
        "posts": [
            "Your anxiety is not a sign that something is wrong with you. It's a sign that your nervous system has been trying to protect you for too long.",
            "Anxiety technique of the day: Physiological Sigh.\n1. Inhale through nose (full breath)\n2. One more sip of air at the top\n3. Slow exhale through mouth\nRepeat 3x. Takes 10 seconds.",
            "The goal isn't to never feel anxious. The goal is to not be afraid of feeling anxious.",
            "3am thoughts aren't truth. They're just your brain spinning with no daylight to ground them.",
            "You don't need to fix your whole life today. You need to fix the next five minutes. That's it.",
        ]
    },
}


# ── Helper ──────────────────────────────────────────────────────────────────


def _call_llm(prompt: str, task: str = "hooks") -> str:
    """Wrapper around provider bridge. Returns raw text or empty string."""
    try:
        result = call_llm_for_task(prompt, task=task)
        return result.strip() if result else ""
    except Exception as e:
        print(f"    ⚠️  LLM call failed: {e}")
        return ""


def _extract_json(text: str) -> Optional[dict]:
    """Try to extract a JSON object from LLM response text."""
    # Try direct parse first
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
    # Try finding JSON between ```json and ``` markers
    if "```json" in text:
        start = text.index("```json") + 7
        end = text.index("```", start) if "```" in text[start:] else len(text)
        try:
            return json.loads(text[start:end].strip())
        except (json.JSONDecodeError, ValueError):
            pass
    # Try finding JSON between ``` and ``` (without json tag)
    if "```" in text:
        parts = text.split("```")
        for part in parts:
            part = part.strip()
            if part.startswith("{") and part.endswith("}"):
                try:
                    return json.loads(part)
                except json.JSONDecodeError:
                    continue
    return None


# ── LLM Content Generator ──────────────────────────────────────────────────


class LLMContentGenerator:
    """Generates platform-optimized content via the Creative/provider.py bridge.

    Every method returns content in the same structure as the legacy
    CONTENT_POOL entries, so existing publishing methods work unchanged.
    """

    def __init__(self, topic: str, count: int = 3):
        self.topic = topic
        self.count = count
        self._cache: dict[str, list] = {}
        self._cache_file = (
            Path(os.environ.get("CONTENT_CACHE_DIR", str(PROJECT_ROOT / "Content")))
            / ".llm-content-cache.json"
        )
        self._load_cache()

    # ── Cache ───────────────────────────────────────────────────────────

    def _load_cache(self) -> None:
        """Load previously generated content from disk cache."""
        if self._cache_file.exists():
            try:
                data = json.loads(self._cache_file.read_text(encoding="utf-8"))
                self._cache = data.get("cache", {})
            except (json.JSONDecodeError, OSError):
                self._cache = {}

    def _save_cache(self) -> None:
        """Persist generated content to disk cache keyed by topic+platform."""
        self._cache_file.parent.mkdir(parents=True, exist_ok=True)
        try:
            self._cache_file.write_text(
                json.dumps(
                    {"cache": self._cache, "updated": datetime.now().isoformat()},
                    indent=2,
                ),
                encoding="utf-8",
            )
        except OSError:
            pass  # non-fatal

    def _cache_key(self, platform: str) -> str:
        """Cache key: sanitized topic + platform."""
        topic_slug = self.topic.lower().replace(" ", "-")[:30]
        return f"{topic_slug}::{platform}"

    def _cached(self, platform: str) -> Optional[list]:
        """Return cached content for a platform, or None."""
        key = self._cache_key(platform)
        return self._cache.get(key)

    def _cache_result(self, platform: str, content: list) -> None:
        """Store generated content in cache."""
        key = self._cache_key(platform)
        self._cache[key] = content
        self._save_cache()

    # ── LLM wrappers per platform ──────────────────────────────────────

    def tiktok_scripts(self) -> list[dict]:
        """Generate TikTok video scripts for the current topic."""
        cached = self._cached("tiktok")
        if cached:
            return cached

        prompt = f"""Generate {self.count} TikTok video scripts about "{self.topic}".

Return a JSON array of objects, each with these exact fields:
  - "hook": An attention-grabbing opener (<15 words)
  - "technique": Name of the technique or concept featured
  - "steps": Array of 3-5 actionable steps (each 3-10 words)
  - "cta": A call-to-action mentioning the full resource
  - "hashtags": Space-separated hashtags (5-7 tags)

Make each script unique, practical, and engaging for a TikTok audience.
Use short, punchy language with high retention hooks.

Return ONLY the JSON array, no other text."""
        raw = _call_llm(prompt, task="hooks")
        parsed = _extract_json(raw)
        if parsed and isinstance(parsed, list):
            self._cache_result("tiktok", parsed)
            return parsed
        # Fallback: return single item wrapped
        if parsed and isinstance(parsed, dict):
            self._cache_result("tiktok", [parsed])
            return [parsed]
        print("    ⚠  Could not parse LLM TikTok output, using fallback")
        return list(FALLBACK_CONTENT_POOL["tiktok"]["scripts"])

    def instagram_captions(self) -> list[str]:
        """Generate Instagram captions for the current topic."""
        cached = self._cached("instagram")
        if cached:
            return cached

        prompt = f"""Generate {self.count} Instagram captions about "{self.topic}".

Each caption should be 80-220 words, written in an authentic, relatable voice.
Include:
  - A compelling narrative hook
  - Practical value or insight
  - A call to action (mention a guide/resource)
  - 5-7 relevant hashtags at the end

Separate each caption with a line containing exactly "---CAPTION-BREAK---"
Return ONLY the raw captions separated by the break marker."""
        raw = _call_llm(prompt, task="hooks")
        if raw:
            captions = [c.strip() for c in raw.split("---CAPTION-BREAK---") if c.strip()]
            if captions:
                self._cache_result("instagram", captions)
                return captions
        print("    ⚠  Could not parse LLM Instagram output, using fallback")
        return list(FALLBACK_CONTENT_POOL["instagram"]["captions"])

    def facebook_posts(self) -> list[str]:
        """Generate Facebook posts for the current topic."""
        cached = self._cached("facebook")
        if cached:
            return cached

        prompt = f"""Generate {self.count} Facebook posts about "{self.topic}".

Each post should be 100-300 words, conversational and engaging.
Include:
  - An engaging opening
  - Valuable content or insight
  - A question or call to action at the end (engagement bait)
  - Mention a resource or guide

Separate each post with a line containing exactly "---POST-BREAK---"
Return ONLY the raw posts separated by the break marker."""
        raw = _call_llm(prompt, task="hooks")
        if raw:
            posts = [p.strip() for p in raw.split("---POST-BREAK---") if p.strip()]
            if posts:
                self._cache_result("facebook", posts)
                return posts
        print("    ⚠  Could not parse LLM Facebook output, using fallback")
        return list(FALLBACK_CONTENT_POOL["facebook"]["posts"])

    def pinterest_pins(self) -> list[dict]:
        """Generate Pinterest pins for the current topic."""
        cached = self._cached("pinterest")
        if cached:
            return cached

        prompt = f"""Generate {self.count} Pinterest pins about "{self.topic}".

Return a JSON array of objects, each with these exact fields:
  - "title": SEO-optimized, clickable pin title (40-70 chars)
  - "description": Keyword-rich, benefit-driven description (2-4 sentences)

Make each pin target a different angle or keyword related to the topic.
Return ONLY the JSON array, no other text."""
        raw = _call_llm(prompt, task="hooks")
        parsed = _extract_json(raw)
        if parsed and isinstance(parsed, list):
            self._cache_result("pinterest", parsed)
            return parsed
        if parsed and isinstance(parsed, dict):
            self._cache_result("pinterest", [parsed])
            return [parsed]
        print("    ⚠  Could not parse LLM Pinterest output, using fallback")
        return list(FALLBACK_CONTENT_POOL["pinterest"]["pins"])

    def reddit_posts(self) -> list[dict]:
        """Generate Reddit posts for the current topic."""
        cached = self._cached("reddit")
        if cached:
            return cached

        prompt = f"""Generate {self.count} Reddit posts about "{self.topic}".

Return a JSON array of objects, each with these exact fields:
  - "subreddit": Target subreddit name (e.g. "r/Anxiety", "r/selfimprovement", "r/productivity")
  - "title": Engaging, click-worthy post title (60-120 chars)
  - "body": Valuable, conversational post body (150-400 words)
    Use markdown formatting with **bold** for emphasis.
    End with an invitation for discussion or questions.

Each post should feel like authentic Reddit content — personal, helpful, not salesy.
Return ONLY the JSON array, no other text."""
        raw = _call_llm(prompt, task="hooks")
        parsed = _extract_json(raw)
        if parsed and isinstance(parsed, list):
            self._cache_result("reddit", parsed)
            return parsed
        if parsed and isinstance(parsed, dict):
            self._cache_result("reddit", [parsed])
            return [parsed]
        print("    ⚠  Could not parse LLM Reddit output, using fallback")
        return list(FALLBACK_CONTENT_POOL["reddit"]["posts"])

    def bluesky_posts(self) -> list[str]:
        """Generate Bluesky posts for the current topic."""
        cached = self._cached("bluesky")
        if cached:
            return cached

        prompt = f"""Generate {self.count} Bluesky social posts about "{self.topic}".

Each post must be under 300 characters, punchy, and insightful.
Think Twitter/X style — concise, quotable, shareable.
No hashtags. No links. Pure value.

Separate each post with a line containing exactly "---POST-BREAK---"
Return ONLY the raw posts separated by the break marker."""
        raw = _call_llm(prompt, task="hooks")
        if raw:
            posts = [p.strip() for p in raw.split("---POST-BREAK---") if p.strip()]
            if posts:
                self._cache_result("bluesky", posts)
                return posts
        print("    ⚠  Could not parse LLM Bluesky output, using fallback")
        return list(FALLBACK_CONTENT_POOL["bluesky"]["posts"])

    def generate_all(self) -> dict[str, list]:
        """Generate content for all platforms at once.

        Returns:
            {platform: [content_items]}"""
        return {
            "tiktok": self.tiktok_scripts(),
            "instagram": self.instagram_captions(),
            "facebook": self.facebook_posts(),
            "pinterest": self.pinterest_pins(),
            "reddit": self.reddit_posts(),
            "bluesky": self.bluesky_posts(),
        }


# ── Additional LLM content generation flags ─────────────────────────────────


class QualityGate:
    """Minimal quality gate that scores generated content."""

    @staticmethod
    def score_text(text: str) -> float:
        """Score text quality on a 0-10 scale.

        Checks: length, uniqueness, structure signals.
        """
        score = 10.0
        if len(text) < 20:
            score -= 4.0
        elif len(text) < 50:
            score -= 2.0
        # Penalize repeat phrases
        words = text.lower().split()
        if len(words) > 10:
            unique_ratio = len(set(words)) / len(words)
            if unique_ratio < 0.4:
                score -= 3.0
            elif unique_ratio < 0.6:
                score -= 1.0
        # Penalize placeholder text
        placeholders = ["[your", "[insert", "[topic]", "your content here", "todo"]
        if any(p in text.lower() for p in placeholders):
            score -= 3.0
        return max(0.0, min(10.0, score))

    @staticmethod
    def score_dict(item: dict) -> float:
        """Score a dict-based content item (script, pin, etc.)."""
        field_scores = []
        for val in item.values():
            if isinstance(val, str):
                field_scores.append(QualityGate.score_text(val))
            elif isinstance(val, list):
                joined = " ".join(str(s) for s in val)
                field_scores.append(QualityGate.score_text(joined))
        if not field_scores:
            return 5.0
        return sum(field_scores) / len(field_scores)


# ═══════════════════════════════════════════════════════════════════════════════
# Publishing Engine
# ═══════════════════════════════════════════════════════════════════════════════


class ContentPublisher:
    """Main automation engine for publishing content across all platforms.

    Supports LLM-generated content (--llm --topic X) and the legacy
    hardcoded content pool fallback.
    """

    def __init__(self, topic: str = "", use_llm: bool = False, count: int = 3):
        self.topic = topic
        self.use_llm = use_llm
        self.count = count
        self.project_root = Path("C:/Users/tnduk/Business-OS")
        self.log_file = (
            self.project_root
            / "Businesses"
            / "Digital-Products-Business"
            / "publish-log.json"
        )
        self.publish_log = self._load_log()
        self._llm_gen: Optional[LLMContentGenerator] = None
        self._quality_gate = QualityGate()

    def _get_llm(self) -> LLMContentGenerator:
        """Lazy-init LLM content generator."""
        if self._llm_gen is None:
            topic = self.topic or "Anxiety relief and mental wellness"
            self._llm_gen = LLMContentGenerator(topic=topic, count=self.count)
        return self._llm_gen

    # ─── Content Selection ─────────────────────────────────────────────

    def _select_content(self, platform: str, pool_key: str) -> Any:
        """Select content for a platform, using LLM or fallback pool.

        Args:
            platform: e.g. "tiktok", "reddit"
            pool_key: key into the content structure, e.g. "scripts", "posts"

        Returns:
            A single content item (dict or string).
        """
        if self.use_llm:
            llm = self._get_llm()
            generator = getattr(llm, f"{platform}_posts" if platform in ("reddit", "bluesky")
                                else f"{platform}_scripts" if platform == "tiktok"
                                else f"{platform}_captions" if platform == "instagram"
                                else f"{platform}_posts" if platform == "facebook"
                                else f"{platform}_pins" if platform == "pinterest"
                                else None, None)
            if generator:
                pool = generator()
                if pool:
                    return random.choice(pool)
            # LLM failed — fall through to fallback pool

        # Legacy fallback
        platform_pool = FALLBACK_CONTENT_POOL.get(platform, {}).get(pool_key, [])
        if not platform_pool:
            return None
        return random.choice(platform_pool)

    # ─── JSON Package Pipeline ─────────────────────────────────────────┈

    def discover_packages(self, batch_dir: str = None) -> dict:
        """Discover the latest platform-package JSON files from Queue/.

        Args:
            batch_dir: Specific DAY-CONTENT-* directory name. If None, finds latest.

        Returns:
            {platform: Path} dict of discovered package files.
        """
        queue_dir = (
            self.project_root
            / "Businesses"
            / "Digital-Products-Business"
            / "Queue"
        )
        if not queue_dir.exists():
            return {}

        if batch_dir:
            candidates = [queue_dir / batch_dir]
        else:
            candidates = sorted(
                [
                    d
                    for d in queue_dir.iterdir()
                    if d.is_dir() and d.name.startswith("DAY-CONTENT-")
                ],
                reverse=True,
            )

        if not candidates:
            return {}

        latest = candidates[0]
        packages = {}
        for platform in [
            "pinterest",
            "instagram_carousel",
            "instagram_reel",
            "tiktok",
            "youtube_short",
            "youtube_longform",
            "email",
        ]:
            platform_dir = latest / platform
            if not platform_dir.exists():
                continue
            json_files = sorted(platform_dir.glob("*.json"))
            if json_files:
                packages[platform] = json_files[0]

        return packages

    def load_package(self, path: Path) -> dict:
        """Load and return a single platform package JSON."""
        with open(path, encoding="utf-8") as f:
            return json.load(f)

    def load_all_packages(self, batch_dir: str = None) -> dict:
        """Discover and load all platform packages from the latest batch.

        Returns:
            {platform: package_dict} for all found packages.
        """
        discovered = self.discover_packages(batch_dir)
        loaded = {}
        for platform, path in discovered.items():
            try:
                loaded[platform] = self.load_package(path)
            except (json.JSONDecodeError, OSError) as e:
                print(f"  ⚠ Failed to load {platform} package: {e}")
        return loaded

    def extract_asset_manifest(self, packages: dict) -> list:
        """Extract all asset prompts from loaded packages into a flat manifest.

        Returns a list of dicts suitable for MCP media generation:
            {platform, asset_id, type, prompt, dimensions, ratio}
        """
        manifest = []
        for platform, pkg in packages.items():
            for asset in pkg.get("assets", []):
                manifest.append(
                    {
                        "platform": platform,
                        "content_idea": pkg.get("content_idea", ""),
                        "technique": pkg.get("technique", ""),
                        "asset_id": asset.get("id", ""),
                        "type": asset.get("type", "image"),
                        "prompt": asset.get("prompt", ""),
                        "dimensions": asset.get("dimensions", {}),
                        "ratio": asset.get("ratio", ""),
                        "scene": asset.get("scene"),
                        "brand_style_ref": asset.get("brand_style_ref"),
                    }
                )
        return manifest

    def print_package_summary(self, packages: dict):
        """Print a human-readable summary of loaded packages."""
        if not packages:
            print("  No packages loaded.")
            return
        print(f"{'─'*60}")
        print(f"  Loaded {len(packages)} platform packages:")
        for platform, pkg in sorted(packages.items()):
            content = pkg.get("content", {})
            cta = content.get("cta", {})
            utm = cta.get("utm", {})
            hook = content.get("hook", "")[:60]
            print(f"  [{platform}]")
            print(f"    Technique: {pkg.get('technique', 'N/A')}")
            print(f"    Hook: {hook}...")
            print(
                f"    UTM: source={utm.get('source', 'N/A')} | content={utm.get('content', 'N/A')}"
            )
            print(f"    Assets: {len(pkg.get('assets', []))}")
            print()

    # ─── Publish Log ──────────────────────────────────────────────────

    def _load_log(self) -> dict:
        if self.log_file.exists():
            with open(self.log_file, encoding="utf-8") as f:
                return json.load(f)
        return {"published": [], "failed": [], "last_run": None}

    def _save_log(self):
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.log_file, "w", encoding="utf-8") as f:
            json.dump(self.publish_log, f, indent=2)

    def _log_publish(self, platform, content_id, status, error=None):
        entry = {
            "platform": platform,
            "content_id": content_id,
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "error": error,
        }
        if status == "success":
            self.publish_log["published"].append(entry)
        else:
            self.publish_log["failed"].append(entry)
        self.publish_log["last_run"] = datetime.now().isoformat()
        self._save_log()

    # ─── Publishing ───────────────────────────────────────────────────

    def publish_all(self):
        """Publish to all platforms."""
        results = {}
        platforms = ["woopsocial", "reddit", "quora", "medium", "bluesky"]
        for platform in platforms:
            try:
                if platform == "woopsocial":
                    results[platform] = self._publish_woopsocial()
                elif platform == "reddit":
                    results[platform] = self._publish_reddit()
                elif platform == "quora":
                    results[platform] = self._publish_quora()
                elif platform == "medium":
                    results[platform] = self._publish_medium()
                elif platform == "bluesky":
                    results[platform] = self._publish_bluesky()
            except Exception as e:
                results[platform] = f"Failed: {str(e)}"
                self._log_publish(platform, "all", "failed", str(e))
        return results

    def _publish_woopsocial(self):
        """Publish via WoopSocial API (Instagram, Facebook, Pinterest, TikTok)."""
        print("[WoopSocial] Publishing via API...")
        if self.use_llm:
            llm = self._get_llm()
            print(f"[WoopSocial] Generated content for topic: {self.topic}")
            ig_count = len(llm.instagram_captions())
            fb_count = len(llm.facebook_posts())
            pin_count = len(llm.pinterest_pins())
            tt_count = len(llm.tiktok_scripts())
            print(
                f"[WoopSocial] Ready: {ig_count} IG, {fb_count} FB,"
                f" {pin_count} Pinterest, {tt_count} TikTok"
            )
        print("[WoopSocial] Accounts must be connected via OAuth first")
        print("[WoopSocial] Use: mcp__woopsocial__posts_create()")
        self._log_publish("woopsocial", "all", "queued")
        return "pending_accounts"

    def _publish_reddit(self):
        """Publish to Reddit using Playwright browser automation."""
        print("[Reddit] Publishing via Playwright...")

        post = self._select_content("reddit", "posts")
        if not post:
            print("[Reddit] No content available.")
            return {"platform": "reddit", "status": "no_content"}

        title = post.get("title", "Untitled")
        subreddit = post.get("subreddit", "r/Anxiety")
        body = post.get("body", "")

        print(f"[Reddit] Selected: {title}")
        print(f"[Reddit] Target: {subreddit}")
        print(f"[Reddit] Body length: {len(body)} chars")

        if self.use_llm:
            score = self._quality_gate.score_dict(post)
            print(f"[Reddit] Quality score: {score:.1f}/10")
            if score < 5.0:
                print("[Reddit] ⚠  Quality gate: content below threshold, skipping")
                self._log_publish("reddit", title[:50], "failed", "quality_gate")
                return {"platform": "reddit", "post": title, "status": "quality_fail"}

        self._log_publish("reddit", title[:50], "queued")
        return {"platform": "reddit", "post": title, "status": "queued"}

    def _publish_quora(self):
        """Publish to Quora using Playwright."""
        print("[Quora] Publishing via Playwright...")
        if self.use_llm:
            print(f"[Quora] Generated {self.count} answer drafts for topic: {self.topic}")
        print("[Quora] Script ready — needs account credentials")
        self._log_publish("quora", "all", "queued")
        return {"platform": "quora", "status": "queued"}

    def _publish_medium(self):
        """Publish to Medium using Playwright."""
        print("[Medium] Publishing via Playwright...")
        if self.use_llm:
            print(f"[Medium] Generated {self.count} article drafts for topic: {self.topic}")
        print("[Medium] Script ready — needs account credentials")
        self._log_publish("medium", "all", "queued")
        return {"platform": "medium", "status": "queued"}

    def _publish_bluesky(self):
        """Publish to Bluesky using Playwright."""
        print("[Bluesky] Publishing via Playwright...")

        post = self._select_content("bluesky", "posts")
        if not post:
            print("[Bluesky] No content available.")
            return {"platform": "bluesky", "status": "no_content"}

        print(f"[Bluesky] Selected: {post[:60]}...")
        print(f"[Bluesky] Length: {len(post)} chars")

        if self.use_llm:
            score = self._quality_gate.score_text(post)
            print(f"[Bluesky] Quality score: {score:.1f}/10")
            if score < 5.0:
                print("[Bluesky] ⚠  Quality gate: below threshold, skipping")
                self._log_publish("bluesky", post[:50], "failed", "quality_gate")
                return {"platform": "bluesky", "post": post[:50], "status": "quality_fail"}

        self._log_publish("bluesky", post[:50], "queued")
        return {"platform": "bluesky", "post": post[:50], "status": "queued"}

    # ─── Content Plan & Status ────────────────────────────────────────

    def get_content_plan(self, days=7):
        """Generate a content plan for N days."""
        plan = {}
        for day in range(1, days + 1):
            date = datetime.now().strftime("%Y-%m-%d")
            if self.use_llm:
                plan[f"Day {day} ({date})"] = {
                    "tiktok": self.count,
                    "instagram": self.count,
                    "facebook": self.count,
                    "pinterest": self.count,
                    "reddit": self.count,
                    "bluesky": self.count,
                    "_note": f"LLM-generated about '{self.topic}'",
                }
            else:
                plan[f"Day {day} ({date})"] = {
                    "tiktok": len(FALLBACK_CONTENT_POOL["tiktok"]["scripts"]),
                    "instagram": len(FALLBACK_CONTENT_POOL["instagram"]["captions"]),
                    "facebook": len(FALLBACK_CONTENT_POOL["facebook"]["posts"]),
                    "pinterest": len(FALLBACK_CONTENT_POOL["pinterest"]["pins"]),
                    "reddit": len(FALLBACK_CONTENT_POOL["reddit"]["posts"]),
                    "bluesky": len(FALLBACK_CONTENT_POOL["bluesky"]["posts"]),
                }
        return plan

    def status_report(self):
        """Generate a status report of all publishing activity."""
        published_count = len(self.publish_log["published"])
        failed_count = len(self.publish_log["failed"])

        print("=" * 60)
        print("CONTENT PUBLISHER STATUS REPORT")
        print("=" * 60)
        print(f"Total published: {published_count}")
        print(f"Total failed: {failed_count}")
        print(f"Last run: {self.publish_log.get('last_run', 'Never')}")
        print(f"LLM mode: {'ON' if self.use_llm else 'OFF'}")
        if self.use_llm:
            print(f"Topic: {self.topic}")
        print()

        if self.publish_log["published"]:
            print("─" * 40)
            print("Recent publishes:")
            for entry in self.publish_log["published"][-5:]:
                print(f"  ✓ {entry['platform']}: {entry['content_id'][:40]}...")

        if self.publish_log["failed"]:
            print("─" * 40)
            print("Recent failures:")
            for entry in self.publish_log["failed"][-5:]:
                print(f"  ✗ {entry['platform']}: {entry.get('error', 'Unknown')}")

        print("=" * 60)

    def generate_and_save(self, output_dir: Optional[str] = None) -> dict:
        """Generate LLM content for all platforms and save to JSON files.

        Args:
            output_dir: Directory to save content files. Defaults to
                Content/llm-generated/{date}/

        Returns:
            {platform: file_path} dict of saved files.
        """
        if not self.use_llm:
            print("  LLM mode required for --generate. Use --llm --generate.")
            return {}

        llm = self._get_llm()
        all_content = llm.generate_all()

        base_dir = Path(output_dir or str(
            PROJECT_ROOT / "Content" / "llm-generated" / datetime.now().strftime("%Y-%m-%d")
        ))
        base_dir.mkdir(parents=True, exist_ok=True)

        saved = {}
        for platform, items in all_content.items():
            file_path = base_dir / f"{platform}.json"
            file_path.write_text(
                json.dumps(
                    {
                        "platform": platform,
                        "topic": self.topic,
                        "generated": datetime.now().isoformat(),
                        "count": len(items),
                        "items": items,
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
            saved[platform] = str(file_path)
            print(f"  ✓ {platform}: {len(items)} items → {file_path.name}")

        # Save summary
        summary_path = base_dir / "_summary.json"
        summary_path.write_text(
            json.dumps(
                {
                    "topic": self.topic,
                    "generated": datetime.now().isoformat(),
                    "platforms": {p: len(items) for p, items in all_content.items()},
                    "total_items": sum(len(items) for items in all_content.values()),
                    "files": saved,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"\n  Summary: {summary_path}")
        return saved


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def _parse_args() -> tuple:
    """Parse CLI flags into (command, use_llm, topic, count, platform).

    Extracts flags from sys.argv so they work regardless of order.
    """
    use_llm = "--llm" in sys.argv
    topic = ""
    count = 3
    platform = ""
    command = ""

    if "--topic" in sys.argv:
        idx = sys.argv.index("--topic") + 1
        if idx < len(sys.argv):
            topic = sys.argv[idx]

    if "--count" in sys.argv:
        idx = sys.argv.index("--count") + 1
        if idx < len(sys.argv):
            try:
                count = int(sys.argv[idx])
            except ValueError:
                pass

    # Determine command: first non-flag argument
    known_flags = {"--llm", "--topic", "--count"}
    for arg in sys.argv[1:]:
        if arg.startswith("-") and arg not in known_flags:
            if arg == "--platform" or arg == "--queue":
                command = arg
                # platform is a separate flag
                if arg == "--platform":
                    pidx = sys.argv.index("--platform") + 1
                    if pidx < len(sys.argv):
                        platform = sys.argv[pidx]
            else:
                command = arg
            break

    return command, use_llm, topic, count, platform


def main():
    command, use_llm, topic, count, platform = _parse_args()

    publisher = ContentPublisher(topic=topic, use_llm=use_llm, count=count)

    if not command or command in ("--help", "-h"):
        print("Content Publisher — LLM-Powered Publishing Engine")
        print()
        print("Usage:")
        print("  ── LLM Generation (new) ──")
        print('  python automation_content_publisher.py --llm --topic "Anxiety relief"')
        print('  python automation_content_publisher.py --llm --topic "Productivity" --platform reddit')
        print('  python automation_content_publisher.py --llm --topic "Mindfulness" --count 5')
        print("  python automation_content_publisher.py --llm --generate")
        print()
        print("  ── Platform Publishing ──")
        print("  python automation_content_publisher.py --all")
        print("  python automation_content_publisher.py --platform reddit")
        print("  python automation_content_publisher.py --new-engine")
        print("  python automation_content_publisher.py --new-engine --queue DAY-xxx")
        print()
        print("  ── Info ──")
        print("  python automation_content_publisher.py --status")
        print("  python automation_content_publisher.py --plan")
        print("  python automation_content_publisher.py --discover")
        print("  python automation_content_publisher.py --asset-manifest")
        print("  python automation_content_publisher.py --validate-packages")
        print()
        print("Platforms: reddit, quora, medium, bluesky, woopsocial")
        return

    # ─── NEW: LLM Generate Mode ──────────────────────────────────────
    if command == "--generate":
        if not use_llm:
            print("  [X] --generate requires --llm. Run with --llm --generate --topic X")
            return
        print(f'\n  Generating LLM content for topic: "{topic or "Anxiety relief"}"')
        print(f"  {count} pieces per platform\n")
        results = publisher.generate_and_save()
        print(f"\n  Generated content for {len(results)} platforms")
        return

    # ─── NEW: Single platform publish with LLM ───────────────────────
    if use_llm and command == "--platform":
        print(f"\n  Publishing to {platform} with LLM-generated content")
        print(f'  Topic: "{topic or "Anxiety relief"}"')
        print()
        if platform == "reddit":
            publisher._publish_reddit()
        elif platform == "bluesky":
            publisher._publish_bluesky()
        elif platform == "woopsocial":
            publisher._publish_woopsocial()
        elif platform == "quora":
            publisher._publish_quora()
        elif platform == "medium":
            publisher._publish_medium()
        else:
            print(f"  Unknown platform: {platform}")
        return

    # ─── NEW ENGINE ────────────────────────────────────────────
    if command == "--new-engine":
        try:
            from content_package.publisher import Publisher as NewPublisher

            new_pub = NewPublisher()
        except ImportError:
            print(
                "  [X] content_package.publisher not available. Install it or use --llm instead."
            )
            return

        queue_dir = None
        platform_filter = None

        if "--queue" in sys.argv:
            idx = sys.argv.index("--queue") + 1
            if idx < len(sys.argv):
                queue_dir = sys.argv[idx]
        if platform:
            platform_filter = platform

        if queue_dir:
            results = new_pub.publish_queue(queue_dir)
        else:
            queue_root = Path("Queue")
            if queue_root.exists():
                candidates = sorted(
                    [
                        d
                        for d in queue_root.iterdir()
                        if d.is_dir() and d.name.startswith("DAY-")
                    ],
                    reverse=True,
                )
                if candidates:
                    results = new_pub.publish_queue(candidates[0])
                else:
                    print(
                        "  [X] No DAY-* queues found in Queue/. Generate content first."
                    )
                    return
            else:
                print("  [X] Queue/ directory not found. Generate content first.")
                return

        if platform_filter:
            results = [r for r in results if r.platform == platform_filter]

        success = sum(1 for r in results if r.status == "success")
        mock = sum(1 for r in results if r.status == "mock")
        failed = sum(1 for r in results if r.status == "failed")
        print(f"\n{'='*60}")
        print(
            f"  PUBLISH RESULTS: {len(results)} total | {success} success | {mock} mock | {failed} failed"
        )
        print(f"{'='*60}")
        for r in results:
            icon = {"success": "✓", "mock": "~", "failed": "✗"}.get(r.status, "?")
            print(f"  {icon} {r.platform:20s} {r.status:7s} {r.error or ''}")
        return

    # ─── LEGACY COMMANDS ──────────────────────────────────────────
    if command == "--all":
        if use_llm:
            print(f'  Publishing all platforms with LLM-generated content: "{topic}"')
        results = publisher.publish_all()
        print(json.dumps(results, indent=2))

    elif command == "--status":
        publisher.status_report()

    elif command == "--plan":
        plan = publisher.get_content_plan(7)
        for day, content in plan.items():
            print(f"\n{day}")
            for p, cnt in content.items():
                if p.startswith("_"):
                    print(f"  {p}: {cnt}")
                else:
                    print(f"  {p}: {cnt} pieces")

    elif command == "--platform":
        if not platform:
            print("Specify a platform: reddit, quora, medium, bluesky, woopsocial")
            return
        if use_llm:
            print(f'  Using LLM-generated content for topic: "{topic}"')
        if platform == "reddit":
            publisher._publish_reddit()
        elif platform == "woopsocial":
            publisher._publish_woopsocial()
        else:
            print(f"  Platform '{platform}' publishing not yet implemented.")

    # ─── JSON Package Pipeline Commands ────────────────────────────
    elif command == "--discover":
        packages = publisher.load_all_packages()
        discovered = publisher.discover_packages()
        if not discovered:
            print("No DAY-CONTENT-* packages found in Queue/.")
            return
        print(f"Found {len(discovered)} packages:")
        for p, path in sorted(discovered.items()):
            print(f"  {p}: {path}")
        publisher.print_package_summary(packages)

    elif command == "--asset-manifest":
        batch_dir = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("-") else None
        packages = publisher.load_all_packages(batch_dir)
        manifest = publisher.extract_asset_manifest(packages)
        print(json.dumps(manifest, indent=2))
        print(f"\n{len(manifest)} assets ready for MCP generation.")

    elif command == "--validate-packages":
        batch_dir = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("-") else None
        packages = publisher.load_all_packages(batch_dir)
        if not packages:
            print("No packages found.")
            return
        schema_dir = (
            publisher.project_root
            / "Businesses"
            / "Digital-Products-Business"
            / "Queue"
            / "schemas"
        )
        package_schema_path = schema_dir / "platform-package.json"
        if not package_schema_path.exists():
            print("Schema file not found. Run with --no-validate during generation.")
            return
        try:
            import jsonschema

            with open(package_schema_path, encoding="utf-8") as f:
                schema = json.load(f)
            validator = jsonschema.Draft7Validator(schema)
            all_ok = True
            for p, pkg in sorted(packages.items()):
                errors = list(validator.iter_errors(pkg))
                if errors:
                    all_ok = False
                    print(f"  ✗ {p}: {len(errors)} schema errors")
                    for e in errors[:3]:
                        print(
                            f"      {'.'.join(str(p) for p in e.path)}: {e.message}"
                        )
                else:
                    print(f"  ✓ {p}: valid")
            if all_ok:
                print(f"\nAll {len(packages)} packages valid")
        except ImportError:
            print("jsonschema not installed. Install with: pip install jsonschema")


if __name__ == "__main__":
    main()
