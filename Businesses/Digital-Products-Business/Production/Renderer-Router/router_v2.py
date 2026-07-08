"""Renderer Router V2 — Intelligent Renderer Selection Engine.

Routes content to the optimal renderer based on content type, platform
constraints, and real-time renderer availability.

Architecture (Phase 1.6):
  MagicHour (PRIMARY) ← text-to-video, image-to-video, talking head,
                         avatar, lip sync, presenter, AI cinematic scenes
  MoneyPrinter Turbo   ← stock footage, educational explainers,
                         motion graphics, B-roll, animated typography
  Kie.ai (FALLBACK)    ← fallback only, never primary

  ViMax (NOT a renderer) → Creative Director (AI Film Director). The
    scene plan it produces is rendered by MagicHour.

Usage:
    from router_v2 import RendererRouterV2
    router = RendererRouterV2()
    decision = router.route(content_type="talking_head", platform="tiktok")
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import call_llm_json, now_iso, short_id


# ── Renderer Registry (Phase 1.6) ─────────────────────────────────────────────
# ViMax is deliberately excluded — it is the Creative Director, not a renderer.

RENDERER_REGISTRY = {
    "magichour": {
        "label": "MagicHour",
        "role": "PRIMARY",
        "strengths": [
            "text_to_video",
            "image_to_video",
            "talking_head",
            "avatar",
            "lip_sync",
            "presenter",
            "cinematic_scene",
            "character_animation",
            "ai_cinematic",
        ],
        "max_duration_s": 30,  # Free tier limit
        "resolution": "480p",
        "supported_platforms": [
            "tiktok", "instagram_reel", "youtube_short", "pinterest",
        ],
        "api_key_source": "magichour_keys.json (11 accounts via AccountPool)",
        "cost_per_video": 0.0,  # Credits, not direct cost
        "free_tier_credits": 212,
    },
    "money_printer_turbo": {
        "label": "MoneyPrinter Turbo",
        "role": "SECONDARY",
        "strengths": [
            "stock_footage",
            "educational_explainer",
            "motion_graphics",
            "b_roll",
            "animated_typography",
            "text_overlay",
            "subtitles",
            "screen_recording",
        ],
        "max_duration_s": 180,
        "resolution": "1080p",
        "supported_platforms": [
            "tiktok", "youtube_short", "instagram_reel", "pinterest",
        ],
        "api_key_env": "NVIDIA_API_KEY",
        "cost_per_video": 0.0,
    },
    "kie_ai": {
        "label": "Kie.ai",
        "role": "FALLBACK",  # Never primary
        "strengths": [
            "talking_head",
            "avatar",
            "lip_sync",
            "character_animation",
        ],
        "max_duration_s": 120,
        "resolution": "720p",
        "supported_platforms": [
            "tiktok", "instagram_reel", "youtube_short",
        ],
        "api_key_env": "KIE_API_KEY",
        "cost_per_video": 0.15,
        "fallback_only": True,
    },
}

# ── Content-Type → Renderer Mapping ───────────────────────────────────────────

CONTENT_TYPE_ROUTES = {
    "talking_head": {
        "primary": "magichour",
        "fallback": "kie_ai",
        "reason": "MagicHour handles talking head, avatar, and lip-sync via text-to-video. Kie.ai is fallback.",
        "required_fields": ["character_description", "dialogue"],
    },
    "cinematic_scene": {
        "primary": "magichour",
        "fallback": "money_printer_turbo",
        "reason": "MagicHour renders AI cinematic scenes from Creative Director scene plans. MPT fallback for stock-heavy scenes.",
        "required_fields": ["script", "visual_style", "shot_descriptions"],
    },
    "b_roll_educational": {
        "primary": "money_printer_turbo",
        "fallback": "magichour",
        "reason": "MPT excels at educational B-roll with stock footage, voiceover, and subtitles.",
        "required_fields": ["narration", "b_roll_terms"],
    },
    "animation": {
        "primary": "money_printer_turbo",
        "fallback": "magichour",
        "reason": "MPT supports text-overlay, motion graphics, and animated typography.",
        "required_fields": ["narration", "visual_style"],
    },
    "motion_graphics": {
        "primary": "money_printer_turbo",
        "fallback": "magichour",
        "reason": "MPT is purpose-built for motion graphics, kinetic typography, and animated explains.",
        "required_fields": ["narration", "visual_style"],
    },
    "stock_footage": {
        "primary": "money_printer_turbo",
        "fallback": "magichour",
        "reason": "MPT generates stock-footage-based videos with Pexels/Pixabay integration.",
        "required_fields": ["narration", "b_roll_terms"],
    },
    "presenter": {
        "primary": "magichour",
        "fallback": "kie_ai",
        "reason": "MagicHour supports presenter-style content with text-to-video. Kie.ai fallback for avatar presenters.",
        "required_fields": ["script", "presenter_style"],
    },
    "avatar": {
        "primary": "magichour",
        "fallback": "kie_ai",
        "reason": "MagicHour can generate avatar-style content. Kie.ai fallback for dedicated avatar generation.",
        "required_fields": ["character_description", "dialogue"],
    },
    "testimonial": {
        "primary": "magichour",
        "fallback": "kie_ai",
        "reason": "MagicHour handles testimonial-style talking head. Kie.ai fallback for avatar testimonials.",
        "required_fields": ["testimonial_text", "character_traits"],
    },
    "product_demo": {
        "primary": "magichour",
        "fallback": "money_printer_turbo",
        "reason": "MagicHour for AI-generated product scenes. MPT fallback for screen-recording-style demos.",
        "required_fields": ["product_features", "demo_script"],
    },
}


class RendererRouterV2:
    """Intelligent renderer selection engine for Phase 1.6 pipeline.

    Routes content to the optimal renderer based on content type analysis,
    platform constraints, and real-time renderer availability. Never routes
    to ViMax (Creative Director) — that role produces scene plans, not video.
    Kie.ai is fallback-only; never selected as primary.
    """

    def __init__(self):
        self.id = short_id()
        self.decisions: list[dict] = []

    def route(
        self,
        content_type: str = "",
        platform: str = "tiktok",
        topic: str = "",
        hook: str = "",
        scene_plan: Optional[dict] = None,
        audience: str = "",
        creative_notes: Optional[dict] = None,
        preferred_renderer: str = "",
        force_renderer: str = "",
    ) -> dict:
        """Determine the best renderer for this content.

        Args:
            content_type: Type hint (talking_head, cinematic_scene, b_roll, etc.).
            platform: Target platform.
            topic: Content topic.
            hook: The content hook.
            scene_plan: Scene plan from Creative Director (for cinematic scenes).
            audience: Target audience.
            creative_notes: Additional notes from the pipeline.
            preferred_renderer: If set, try this renderer first.
            force_renderer: If set, use this renderer unconditionally.

        Returns:
            dict with selected_renderer, reason, fallback_renderer, metadata.
        """
        # ── Force override (for manual/explicit routing) ────────────────
        if force_renderer:
            if force_renderer in RENDERER_REGISTRY:
                decision = self._build_decision(
                    selected=force_renderer,
                    fallback=self._find_fallback(force_renderer),
                    reason=f"Forced renderer override: {force_renderer}",
                    content_type=content_type,
                    confidence=1.0,
                )
                return self._finalize(decision, platform, topic)

        # ── LLM-based routing (best match) ──────────────────────────────
        llm_decision = self._llm_route(
            topic, platform, content_type, hook, scene_plan, audience, creative_notes
        )
        if llm_decision:
            decision = llm_decision
        else:
            # ── Rule-based routing (fallback) ───────────────────────────
            decision = self._rule_route(content_type, scene_plan)

        # ── Respect preferred_renderer ──────────────────────────────────
        if preferred_renderer and preferred_renderer in RENDERER_REGISTRY:
            renderer_info = RENDERER_REGISTRY[preferred_renderer]
            if renderer_info.get("fallback_only"):
                # Preferred is fallback-only — use as fallback, not primary
                decision["fallback_renderer"] = preferred_renderer
                decision["note"] = (
                    f"Preferred renderer '{preferred_renderer}' is fallback-only. "
                    f"Using {decision['selected_renderer']} as primary."
                )
            else:
                decision["selected_renderer"] = preferred_renderer
                decision["reason"] = f"Preferred renderer: {preferred_renderer}"

        # ── Enforce fallback-only rule for kie_ai ───────────────────────
        if decision["selected_renderer"] == "kie_ai":
            fallback = self._find_fallback("kie_ai")
            decision["selected_renderer"] = fallback
            decision["fallback_renderer"] = "kie_ai"
            decision["reason"] = (
                f"Kie.ai is fallback-only. Re-routed to {fallback} as primary."
            )
            decision["note"] = "Kie.ai selected as fallback renderer."

        # ── Platform compatibility check ────────────────────────────────
        decision = self._check_platform_compat(decision, platform)

        # ── Environment readiness check ─────────────────────────────────
        decision["environment"] = (
            self.validate_environment(decision["selected_renderer"]) or {}
        )
        decision["fallback_environment"] = (
            self.validate_environment(decision["fallback_renderer"]) or {}
        )

        # ── Enrich with renderer capabilities ───────────────────────────
        decision["renderer_info"] = RENDERER_REGISTRY.get(
            decision["selected_renderer"], {}
        )
        decision["fallback_info"] = RENDERER_REGISTRY.get(
            decision["fallback_renderer"], {}
        )

        return self._finalize(decision, platform, topic)

    def _llm_route(
        self,
        topic: str,
        platform: str,
        content_type: str,
        hook: str,
        scene_plan: Optional[dict],
        audience: str,
        creative_notes: Optional[dict],
    ) -> Optional[dict]:
        """Use LLM to analyse content and select the best renderer."""
        scene_hint = ""
        if scene_plan:
            n_scenes = len(scene_plan.get("scenes", []))
            scene_hint = f"Scene plan has {n_scenes} scenes with camera direction and character detail."

        notes_hint = ""
        if creative_notes:
            notes_hint = f"Creative notes: {json.dumps(creative_notes, indent=2)[:300]}"

        prompt = f"""Analyse this content and select the best video renderer.

TOPIC: {topic}
PLATFORM: {platform}
CONTENT TYPE HINT: {content_type or 'auto-detect'}
HOOK: {hook or 'N/A'}
AUDIENCE: {audience or 'N/A'}
{scene_hint}
{notes_hint}

RENDERER HIERARCHY (Phase 1.6):

**MagicHour (PRIMARY)** — Text-to-video, image-to-video, talking head,
   avatar, lip sync, presenter, AI cinematic scenes.
   Best for: conversational content, character-driven scenes, AI cinematics,
   direct-to-camera, avatar content, lip-sync.
   Note: 480p output, ~8s free tier limit per call (multi-segment via rotation).

**MoneyPrinter Turbo (SECONDARY)** — Stock footage, educational explainers,
   motion graphics, B-roll, animated typography, text overlay.
   Best for: educational content with stock footage, tutorials, kinetic
   typography, screen recordings, B-roll heavy content.
   Note: 1080p output, free, no credit limit.

**Kie.ai (FALLBACK ONLY — never primary)** — Avatar talking head, lip sync.
   Only use when MagicHour is unavailable or unsuitable.

**NOT renderers (excluded):**
  - ViMax: Creative Director — produces scene plans, not video.
  - Veo, Kling, Runway, Hailuo: not yet integrated.

Output JSON ONLY:
{{
  "selected_renderer": "magichour | money_printer_turbo",
  "reason": "One-sentence explanation of why this renderer was selected.",
  "fallback_renderer": "The next-best renderer if primary fails.",
  "detected_content_type": "talking_head | cinematic_scene | b_roll_educational | animation | motion_graphics | stock_footage | presenter | avatar | testimonial | product_demo",
  "confidence": 0.0-1.0
}}"""

        result = call_llm_json(
            prompt, task="strategy", temperature=0.3, max_tokens=1024
        )
        return result

    def _rule_route(self, content_type: str, scene_plan: Optional[dict]) -> dict:
        """Rule-based routing fallback when LLM unavailable."""
        content_type = content_type or self._detect_type(scene_plan)
        route = CONTENT_TYPE_ROUTES.get(
            content_type, CONTENT_TYPE_ROUTES["b_roll_educational"]
        )

        return self._build_decision(
            selected=route["primary"],
            fallback=route["fallback"],
            reason=route["reason"],
            content_type=content_type,
            confidence=0.8,
        )

    def _detect_type(self, scene_plan: Optional[dict]) -> str:
        """Heuristic content type detection from scene plan."""
        if not scene_plan:
            return "b_roll_educational"

        scenes = scene_plan.get("scenes", [])
        if not scenes:
            return "b_roll_educational"

        # Check for character-driven scenes (talking head or cinematic)
        has_character = any(
            s.get("character", {}).get("character_id", "") or
            s.get("character", {}).get("description", "")
            for s in scenes
        )
        has_camera_movement = any(
            isinstance(s.get("camera"), dict) and
            s["camera"].get("movement", "") not in ("static", "", None)
            for s in scenes
        )
        has_multiple_locations = (
            len({s.get("environment", {}).get("location", "")
                 for s in scenes if isinstance(s.get("environment"), dict)})
            > 1
        )

        # Check for motion graphics / b-roll indicators
        has_motion_graphics = any(
            s.get("render_priority") == "motion_graphics" or
            "animation" in str(s.get("cinematic_style", {})).lower()
            for s in scenes
        )

        if has_character and has_camera_movement and has_multiple_locations:
            return "cinematic_scene"
        if has_character and not has_camera_movement:
            return "talking_head"
        if has_motion_graphics:
            return "animation"
        return "b_roll_educational"

    def _check_platform_compat(self, decision: dict, platform: str) -> dict:
        """Verify selected renderer supports the target platform."""
        renderer = decision.get("selected_renderer", "magichour")
        fallback = decision.get("fallback_renderer", "money_printer_turbo")

        info = RENDERER_REGISTRY.get(renderer, {})
        supported = info.get("supported_platforms", [])

        if platform not in supported:
            # Try fallback
            fb_info = RENDERER_REGISTRY.get(fallback, {})
            fb_supported = fb_info.get("supported_platforms", [])
            if platform in fb_supported:
                decision["selected_renderer"] = fallback
                decision["fallback_renderer"] = renderer
                decision["reason"] = (
                    f"{renderer} does not support {platform}. "
                    f"Fell through to {fallback}."
                )
                decision["note"] = f"Platform {platform} not in {renderer} supported platforms."
            else:
                # Neither supports it — keep original but flag
                decision["note"] = (
                    f"WARNING: Neither {renderer} nor {fallback} "
                    f"explicitly support platform {platform}."
                )

        return decision

    def _build_decision(
        self,
        selected: str,
        fallback: str,
        reason: str,
        content_type: str,
        confidence: float,
    ) -> dict:
        return {
            "selected_renderer": selected,
            "fallback_renderer": fallback,
            "reason": reason,
            "detected_content_type": content_type,
            "confidence": confidence,
        }

    def _find_fallback(self, renderer: str) -> str:
        """Find the best fallback for a renderer."""
        if renderer == "magichour":
            return "money_printer_turbo"
        if renderer == "money_printer_turbo":
            return "magichour"
        if renderer == "kie_ai":
            return "magichour"
        return "money_printer_turbo"

    def _finalize(self, decision: dict, platform: str, topic: str) -> dict:
        """Add metadata and log the decision."""
        decision["selected_renderer_info"] = RENDERER_REGISTRY.get(
            decision.get("selected_renderer", ""), {}
        )
        decision["router_id"] = self.id
        decision["platform"] = platform
        decision["topic"] = topic
        decision["routed_at"] = now_iso()

        self.decisions.append(decision)
        return decision

    # ── Environment & Diagnostics ─────────────────────────────────────────

    def validate_environment(self, renderer: str) -> dict:
        """Check if a renderer's API is available in the current environment."""
        info = RENDERER_REGISTRY.get(renderer, {})

        if renderer == "magichour":
            # Check for magichour_keys.json
            from config import ROOT_DIR
            keys_file = ROOT_DIR / "magichour_keys.json"
            available = keys_file.exists()
            return {
                "renderer": renderer,
                "available": available,
                "reason": (
                    f"magichour_keys.json {'found' if available else 'not found'} "
                    f"at {keys_file}"
                ),
            }

        env_key = info.get("api_key_env", "")
        has_key = bool(os.environ.get(env_key, "")) if env_key else False
        return {
            "renderer": renderer,
            "available": has_key,
            "reason": (
                f"{'API key found' if has_key else f'Missing {env_key} env var'}"
            ),
        }

    def renderer_rank(self, content_type: str) -> list[dict]:
        """Rank all renderers by suitability for a content type (best first).

        Excludes ViMax (not a renderer) and future/unready renderers.
        """
        ranks = []
        content_lower = content_type.lower()
        for name, caps in RENDERER_REGISTRY.items():
            score = 0
            strengths = caps.get("strengths", [])

            # Direct content-type match is strongest
            if content_lower in strengths:
                score += 5

            # Partial strength matches
            for s in strengths:
                if s.replace("_", " ") in content_lower or content_lower in s:
                    score += 3

            # Penalise fallback-only renderers
            if caps.get("fallback_only"):
                score -= 2

            ranks.append({
                "renderer": name,
                "label": caps["label"],
                "role": caps["role"],
                "suitability_score": score,
                "strengths": strengths,
            })

        ranks.sort(key=lambda r: r["suitability_score"], reverse=True)
        return ranks

    def get_route_summary(self) -> str:
        """Return a human-readable summary of all routing decisions."""
        lines = ["=== Renderer Router V2 ==="]
        for d in self.decisions:
            sel = d.get("selected_renderer", "?")
            fb = d.get("fallback_renderer", "?")
            ct = d.get("detected_content_type", "?")
            conf = d.get("confidence", 0)
            lines.append(
                f"  [{d.get('platform', '?')}] {ct}: "
                f"{sel} (fallback: {fb}) "
                f"[confidence={conf:.2f}]"
            )
        return "\n".join(lines)

    def decision_log(self) -> list[dict]:
        """Return all routing decisions made this session."""
        return self.decisions


# ── Backward-Compatible Entry Point ────────────────────────────────────────────
# Old code importing RendererRouter still works, but routes through V2 logic.

class RendererRouter(RendererRouterV2):
    """Backward-compatible alias. Routes through V2 engine."""
    pass


# ── CLI ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Renderer Router V2 — CLI")
    parser.add_argument("--content-type", default="talking_head",
                        help="Content type (talking_head, cinematic_scene, etc.)")
    parser.add_argument("--platform", default="tiktok",
                        help="Target platform")
    parser.add_argument("--topic", default="",
                        help="Content topic")
    parser.add_argument("--hook", default="",
                        help="Content hook")
    parser.add_argument("--force", default="",
                        help="Force a specific renderer")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()

    router = RendererRouterV2()
    decision = router.route(
        content_type=args.content_type,
        platform=args.platform,
        topic=args.topic,
        hook=args.hook,
        force_renderer=args.force,
    )

    if args.json:
        print(json.dumps(decision, indent=2))
    else:
        sel = decision.get("selected_renderer", "?")
        fb = decision.get("fallback_renderer", "?")
        ct = decision.get("detected_content_type", "?")
        conf = decision.get("confidence", 0)
        reason = decision.get("reason", "")

        print(f"\n{'='*50}")
        print(f"  Selected Renderer:  {sel}")
        print(f"  Fallback:           {fb}")
        print(f"  Content Type:       {ct}")
        print(f"  Confidence:         {conf:.2f}")
        print(f"  Reason:             {reason}")
        print(f"{'='*50}\n")

        env = decision.get("environment", {})
        print(f"  Environment: [{env.get('available', False)}] {env.get('reason', 'N/A')}")

        fb_env = decision.get("fallback_environment", {})
        print(f"  Fallback Env: [{fb_env.get('available', False)}] {fb_env.get('reason', 'N/A')}")

        note = decision.get("note", "")
        if note:
            print(f"  Note: {note}")
        print()
