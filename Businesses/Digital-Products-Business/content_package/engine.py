"""
Content Engine — Derives platform packages from a single MasterContent.

Key design:
  - Pure transformations: no AI calls, no media generation, no API calls
  - Reads brand_style.json for brand values — never duplicates them
  - Produces PlatformPackages that are publisher-agnostic
  - Media prompts are structured specs, not generated files

Usage:
    from content_package import ContentEngine, MasterContent

    engine = ContentEngine("path/to/brand_style.json")
    master = MasterContent(topic="...", core_message="...", ...)
    packages = engine.derive_all(master)
    engine.save_to_queue(packages, "Queue/DAY-012-2026-06-23")
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from .schema import (
    PlatformType,
    MediaAssetPrompt,
    PublishConfig,
    MasterContent,
    PlatformPackage,
    SerializedPlatformPackage,
)


class ContentEngine:
    """Derives platform packages from a single MasterContent object.

    Architecture:
        MasterContent
            │
            ├── PlatformPackage(tiktok)          ← video-first
            ├── PlatformPackage(instagram)       ← carousel + reel
            ├── PlatformPackage(youtube_short)   ← vertical video
            ├── PlatformPackage(youtube_longform)← horizontal video
            ├── PlatformPackage(pinterest)       ← 2:3 pin
            ├── PlatformPackage(facebook)        ← community post
            ├── PlatformPackage(reddit)          ← value post
            ├── PlatformPackage(quora)           ← answer
            ├── PlatformPackage(medium)          ← article
            └── PlatformPackage(bluesky)         ← short post
    """

    def __init__(self, brand_style_path: Optional[Path | str] = None):
        self._brand_style: dict = {}
        if brand_style_path:
            self.load_brand_style(brand_style_path)

    # ── Brand Style Loading ───────────────────────────────────────

    def load_brand_style(self, path: Path | str) -> dict:
        """Load brand_style.json — called once at init."""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Brand style file not found: {path}")
        self._brand_style = json.loads(path.read_text(encoding="utf-8"))
        return self._brand_style

    @property
    def brand(self) -> dict:
        """Shortcut to brand block."""
        return self._brand_style.get("brand", {})

    @property
    def voice(self) -> dict:
        return self._brand_style.get("voice", {})

    @property
    def platform_adaptations(self) -> dict:
        return self._brand_style.get("platform_adaptations", {})

    # ── Master Derivation ─────────────────────────────────────────

    def derive_all(self, master: MasterContent) -> list[PlatformPackage]:
        """Derive platform packages for all supported platforms."""
        packages = []
        for platform in PlatformType.legacy_platforms():
            pkg = self.derive(master, platform)
            if pkg:
                packages.append(pkg)
        return packages

    def derive_selected(
        self, master: MasterContent, platforms: list[PlatformType]
    ) -> list[PlatformPackage]:
        """Derive platform packages only for the given platforms."""
        return [pkg for p in (self.derive(master, p) for p in platforms) if pkg]

    def derive(self, master: MasterContent, platform: PlatformType) -> Optional[PlatformPackage]:
        """Derive a single platform package from master content."""
        platform_key = platform.value
        adaptations = self.platform_adaptations.get(platform_key, {})

        # Resolve content from master (with fallbacks)
        hook = master.hooks.get(platform_key, master.hooks.get("default", master.core_message))
        body = master.body_copy.get(platform_key, master.body_copy.get("default", master.core_message))
        cta_text = master.cta.get(platform_key, master.cta.get("default", ""))

        # Resolve SEO title
        seo_title = master.seo_title or hook
        if platform in (PlatformType.PINTEREST, PlatformType.YOUTUBE_LONGFORM, PlatformType.YOUTUBE_SHORT):
            seo_title = self._optimize_seo_title(hook, master.seo_keywords, platform)

        # Determine content type
        content_type = self._content_type_for(platform)

        # Build media requirements (structured prompts only)
        media_requirements = self._build_media_requirements(master, platform, adaptations)

        # Build publish config (agnostic)
        publish_config = master.publish_configs.get(
            platform_key,
            self._default_publish_config(platform),
        )

        # Build SEO description
        seo_description = self._build_seo_description(body, master, platform)

        # Enforce body length limits
        max_len = platform.max_body_length
        if max_len and body and len(body) > max_len:
            body = body[:max_len].rsplit(" ", 1)[0] + "..."

        return PlatformPackage(
            platform=platform_key,
            source_topic=master.topic,
            content_type=content_type,
            hook=hook,
            body=body,
            cta=cta_text,
            seo_title=seo_title,
            seo_description=seo_description,
            hashtags=self._resolve_hashtags(master, platform),
            references=master.references,
            media_requirements=media_requirements,
            publish_config=publish_config,
        )

    # ── Platform-Specific Derivation Helpers ──────────────────────

    def _content_type_for(self, platform: PlatformType) -> str:
        """Map platform to its primary content type."""
        mapping = {
            PlatformType.TIKTOK: "video",
            PlatformType.INSTAGRAM: "carousel",
            PlatformType.FACEBOOK: "post",
            PlatformType.REDDIT: "post",
            PlatformType.QUORA: "answer",
            PlatformType.MEDIUM: "article",
            PlatformType.BLUESKY: "post",
            PlatformType.PINTEREST: "pin",
            PlatformType.YOUTUBE_SHORT: "video",
            PlatformType.YOUTUBE_LONGFORM: "video",
        }
        return mapping.get(platform, "post")

    def _optimize_seo_title(self, hook: str, keywords: list[str], platform: PlatformType) -> str:
        """Build an SEO-optimized title for search-driven platforms."""
        base = hook[:80].rstrip(".!")
        if platform == PlatformType.PINTEREST:
            if keywords:
                kw_suffix = f" — {keywords[0]}"
                if len(base) + len(kw_suffix) < 100:
                    base += kw_suffix
            base += " | Calm Mind Blueprint"
        elif platform == PlatformType.YOUTUBE_LONGFORM:
            base = base[:60]
            if keywords:
                base = f"{base} | {keywords[0]}"
        elif platform == PlatformType.YOUTUBE_SHORT:
            base = base[:50]
        return base

    def _build_seo_description(self, body: str, master: MasterContent, platform: PlatformType) -> str:
        """Build a platform-appropriate SEO description."""
        if platform == PlatformType.PINTEREST:
            return (body[:300] + "...") if len(body) > 300 else body
        elif platform == PlatformType.YOUTUBE_LONGFORM:
            desc = f"{master.core_message}\n\n"
            if master.seo_keywords:
                desc += f"Keywords: {', '.join(master.seo_keywords[:10])}\n\n"
            desc += (body[:200] + "...") if len(body) > 200 else body
            return desc
        elif platform == PlatformType.YOUTUBE_SHORT:
            return master.core_message[:150]
        return master.core_message[:200]

    def _resolve_hashtags(self, master: MasterContent, platform: PlatformType) -> list[str]:
        """Resolve hashtags per platform from brand style + master."""
        tags = list(master.hashtags) if master.hashtags else []

        # Add brand-style cluster hashtags if available
        clusters = self._brand_style.get("content_style", {}).get("hashtag_clusters", {})
        if platform == PlatformType.TIKTOK:
            tags.extend(clusters.get("awareness", [])[:2])
            tags.extend(clusters.get("technique", [])[:2])
        elif platform == PlatformType.INSTAGRAM:
            tags.extend(clusters.get("awareness", [])[:3])
            tags.extend(clusters.get("community", [])[:2])
        elif platform == PlatformType.PINTEREST:
            tags.extend(clusters.get("education", [])[:2])

        # De-duplicate and limit
        seen = set()
        unique = []
        for t in tags:
            t_clean = t.lstrip("#")
            if t_clean not in seen:
                seen.add(t_clean)
                unique.append(f"#{t_clean}")

        # Platform-specific limits
        limits = {
            PlatformType.TIKTOK: 5,
            PlatformType.INSTAGRAM: 10,
            PlatformType.PINTEREST: 5,
            PlatformType.YOUTUBE_SHORT: 3,
            PlatformType.YOUTUBE_LONGFORM: 5,
        }
        return unique[:limits.get(platform, 5)]

    # ── Media Requirements ────────────────────────────────────────

    def _build_media_requirements(
        self,
        master: MasterContent,
        platform: PlatformType,
        adaptations: dict,
    ) -> list[MediaAssetPrompt]:
        """Build structured media asset prompts (not generated media).

        Each prompt is a spec that the media execution layer (e.g.,
        Higgsfield MCP, Remotion, Canva API) consumes to produce assets.
        """
        prompts: list[MediaAssetPrompt] = []
        base_concept = master.media_concept or master.core_message

        # Use any existing prompts from master that match this platform
        existing = [p for p in master.media_asset_prompts if p.platform == platform.value]
        prompts.extend(existing)

        # If no existing prompts, generate sensible defaults per platform
        if not existing:
            if platform.is_video_first:
                prompts.extend(self._video_prompts(platform, base_concept, master.topic))
            elif platform == PlatformType.INSTAGRAM:
                prompts.extend(self._carousel_prompts(base_concept, master.topic))
            elif platform == PlatformType.PINTEREST:
                prompts.append(self._pin_prompt(base_concept, master.topic))
            elif platform == PlatformType.FACEBOOK:
                prompts.append(self._default_image_prompt(platform, base_concept, master.topic))

        return prompts

    def _video_prompts(self, platform: PlatformType, concept: str, topic: str) -> list[MediaAssetPrompt]:
        """Generate video asset prompts for video-first platforms."""
        dims = "1080×1920" if platform.aspect_ratio == "9:16" else "1920×1080"
        duration = 60.0 if platform == PlatformType.YOUTUBE_SHORT else 600.0 if platform == PlatformType.YOUTUBE_LONGFORM else 30.0

        return [
            MediaAssetPrompt(
                asset_type="video",
                platform=platform.value,
                purpose="hook_and_intro",
                dimensions=dims,
                style_reference="talking_head with text overlays, warm teal background",
                text_overlay=topic[:80],
                duration_seconds=min(duration * 0.15, 15.0),
                prompt_text=f"Video intro: {concept}. Hook the viewer in the first 2 seconds with text overlay '{topic}' on warm teal background.",
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform=platform.value,
                purpose="main_content",
                dimensions=dims,
                style_reference="animated text-on-screen with calm background music",
                text_overlay=None,
                duration_seconds=duration * 0.7,
                prompt_text=f"Main content video for '{topic}': explain the technique with text-on-screen animations. Warm teal and off-white color scheme.",
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform=platform.value,
                purpose="end_card_cta",
                dimensions=dims,
                style_reference="brand end card with product URL",
                text_overlay="Link in bio — Calm Mind Blueprint",
                duration_seconds=max(duration * 0.15, 10.0),
                prompt_text=f"End card: dark teal background with '{topic}' summary and CTA overlay. Brand logo bottom-right.",
            ),
        ]

    def _carousel_prompts(self, concept: str, topic: str) -> list[MediaAssetPrompt]:
        """Generate carousel slide prompts for Instagram."""
        prompts = []
        slide_titles = [
            f"Hook: {topic}",
            "The Problem",
            "The Science",
            "Step 1",
            "Step 2",
            "Step 3",
            "The Result",
            "CTA — Get the Blueprint",
        ]
        for i, title in enumerate(slide_titles):
            prompts.append(
                MediaAssetPrompt(
                    asset_type="carousel_slide",
                    platform="instagram",
                    purpose=f"carousel_slide_{i+1}",
                    dimensions="1080×1350",
                    style_reference="clean minimal, warm off-white background, teal accents",
                    text_overlay=title,
                    prompt_text=f"Carousel slide {i+1}/8 for '{topic}': {title}. "
                               f"Warm off-white background, Calm Mind teal accents, minimalist design.",
                )
            )
        return prompts

    def _pin_prompt(self, concept: str, topic: str) -> MediaAssetPrompt:
        """Generate a Pinterest pin prompt."""
        return MediaAssetPrompt(
            asset_type="image",
            platform="pinterest",
            purpose="product_pin",
            dimensions="1000×1500",
            style_reference="vertical pin with text overlay, teal + amber palette",
            text_overlay=concept[:120],
            prompt_text=f"Pinterest pin for '{topic}': warm teal background with white serif text overlay. "
                       f"Clean, aspirational style. 2:3 vertical format.",
        )

    def _default_image_prompt(self, platform: PlatformType, concept: str, topic: str) -> MediaAssetPrompt:
        dims = PlatformType.aspect_ratio.fget(platform).replace(":", "×")
        return MediaAssetPrompt(
            asset_type="image",
            platform=platform.value,
            purpose="social_post_image",
            dimensions=dims,
            style_reference="warm neutral background, teal accents",
            prompt_text=f"Social media image for '{topic}': {concept}. "
                       f"Brand colors: calm teal, warm amber, off-white.",
        )

    # ── Default Publish Config ────────────────────────────────────

    def _default_publish_config(self, platform: PlatformType) -> PublishConfig:
        """Create a publisher-agnostic default publish config per platform."""
        base = PublishConfig(
            platform=platform.value,
            allow_comments=True,
        )

        if platform == PlatformType.TIKTOK:
            base.allow_duet = True
            base.allow_stitch = True
            base.auto_add_music = True
            base.post_mode = "DIRECT_POST"
        elif platform == PlatformType.YOUTUBE_SHORT:
            base.allow_comments = True
        elif platform == PlatformType.YOUTUBE_LONGFORM:
            base.allow_comments = True

        return base

    # ── Queue Output ──────────────────────────────────────────────

    def save_to_queue(
        self,
        packages: list[PlatformPackage],
        queue_dir: Path | str,
        master: Optional[MasterContent] = None,
    ) -> Path:
        """Save derived packages to the Queue directory structure.

        Each platform gets its own subdirectory with JSON package files,
        matching the existing queue convention but using the new schema.

        The publishing layer reads these JSON files — whether it publishes
        via MCP (current) or REST API (future), the package schema is the same.
        """
        queue_dir = Path(queue_dir)
        queue_dir.mkdir(parents=True, exist_ok=True)

        for pkg in packages:
            platform_dir = queue_dir / pkg.platform.replace("youtube_", "youtube-")
            platform_dir.mkdir(parents=True, exist_ok=True)
            pkg.save(platform_dir / f"content-{datetime.now().strftime('%H%M%S')}.json")

        # Write bundle
        bundle = SerializedPlatformPackage(
            packages=packages,
            master_topic=master.topic if master else packages[0].source_topic if packages else "",
        )
        bundle.save_batch(queue_dir / "_packages")

        # Write manifest
        manifest = {
            "generated_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "total_platforms": len(packages),
            "platforms": [p.platform for p in packages],
            "source_topic": master.topic if master else "",
        }
        (queue_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))

        return queue_dir

    # ── Validation ────────────────────────────────────────────────

    def validate(self, master: MasterContent) -> list[str]:
        """Validate that a MasterContent is ready for derivation.

        Returns a list of warnings/errors. Empty list = ready.
        """
        issues: list[str] = []

        if not master.topic:
            issues.append("MasterContent.topic is required")
        if not master.core_message:
            issues.append("MasterContent.core_message is required")
        if not master.hooks and not master.body_copy:
            issues.append("MasterContent needs at least hooks or body_copy")

        # Check each platform has content
        for pt in PlatformType.legacy_platforms():
            key = pt.value
            has_hook = key in master.hooks or "default" in master.hooks
            has_body = key in master.body_copy or "default" in master.body_copy
            if not has_hook and not has_body:
                issues.append(f"No hook or body for {pt.value} (use 'default' key)")

        return issues

    # ── Master Content Generator Helper ───────────────────────────

    @staticmethod
    def blank_master(topic: str, core_message: str) -> MasterContent:
        """Create a blank MasterContent with default structure for AI filling."""
        master = MasterContent(
            topic=topic,
            core_message=core_message,
            hooks={},
            body_copy={},
            cta={},
        )
        # Add empty slots for all platforms so the AI knows where to write
        for pt in PlatformType:
            key = pt.value
            master.hooks[key] = ""
            master.body_copy[key] = ""
            master.cta[key] = ""
        return master

    @staticmethod
    def master_fill_template() -> str:
        """Return a JSON template that an AI can fill in."""
        master = ContentEngine.blank_master(
            topic="[TOPIC: e.g., Physiological Sigh Technique]",
            core_message="[ONE SENTENCE: the core message]",
        )
        return master.to_json()
