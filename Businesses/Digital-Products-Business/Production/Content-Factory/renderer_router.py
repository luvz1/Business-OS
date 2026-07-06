"""Multi-Renderer Router — Decision Matrix.

Routes content to the optimal renderer based on content type,
visual requirements, and platform constraints.

Decision Matrix:
  Talking Head / Avatar        → Kie.ai
  Cinematic AI Scene           → ViMax
  B-roll Educational           → MoneyPrinter Turbo
  Animation / Screen Recording → MoneyPrinter Turbo
  Realistic Video Reel         → ViMax (fallback: Kie.ai)
  Product Demo                 → Kie.ai (fallback: MoneyPrinter Turbo)
  Future: Veo, Kling, Runway   → Route stub with readiness flag
"""

import json
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import call_llm_json, now_iso, short_id


# ── Decision Matrix ───────────────────────────────────────────────────────────

CONTENT_TYPE_ROUTES = {
    "talking_head": {
        "primary": "kie_ai",
        "fallback": "money_printer_turbo",
        "reason": "Kie.ai specializes in avatar talking-head generation with lip sync.",
        "required_fields": ["character_description", "dialogue"],
    },
    "cinematic_scene": {
        "primary": "vimax",
        "fallback": "money_printer_turbo",
        "reason": "ViMax produces cinematic multi-shot videos with camera direction, character portraits, and consistent frames.",
        "required_fields": ["script", "visual_style", "shot_descriptions"],
    },
    "b_roll_educational": {
        "primary": "money_printer_turbo",
        "fallback": "vimax",
        "reason": "MoneyPrinter Turbo excels at B-roll educational content with stock footage, voiceover, and subtitles.",
        "required_fields": ["narration", "b_roll_terms"],
    },
    "animation": {
        "primary": "money_printer_turbo",
        "fallback": "vimax",
        "reason": "MPT supports text-overlay and image animation. ViMax can generate animated-style scenes.",
        "required_fields": ["narration", "visual_style"],
    },
    "product_demo": {
        "primary": "kie_ai",
        "fallback": "money_printer_turbo",
        "reason": "Kie.ai can generate product-focused avatar demos with screen overlays.",
        "required_fields": ["product_features", "demo_script"],
    },
    "realistic_video": {
        "primary": "vimax",
        "fallback": "kie_ai",
        "reason": "ViMax generates realistic multi-shot video with consistent characters and environments.",
        "required_fields": ["script", "scene_descriptions"],
    },
    "testimonial": {
        "primary": "kie_ai",
        "fallback": "money_printer_turbo",
        "reason": "Kie.ai avatar testimonials with authentic facial expressions.",
        "required_fields": ["testimonial_text", "character_traits"],
    },
}

RENDERER_CAPABILITIES = {
    "kie_ai": {
        "strengths": ["talking_head", "avatar", "lip_sync", "character_animation"],
        "cost_per_video": 0.15,
        "max_duration_s": 120,
        "supported_platforms": ["tiktok", "instagram_reel", "youtube_short"],
        "requires_internet": True,
        "api_key_env": "KIE_API_KEY",
    },
    "vimax": {
        "strengths": ["cinematic", "multi_shot", "character_consistent", "storyboard", "frame_gen"],
        "cost_per_video": 0.50,
        "max_duration_s": 120,
        "supported_platforms": ["tiktok", "youtube_short", "instagram_reel", "youtube", "pinterest"],
        "requires_internet": True,
        "api_key_env": "OPENROUTER_API_KEY",
    },
    "money_printer_turbo": {
        "strengths": ["b_roll", "stock_footage", "educational", "subtitles", "text_overlay"],
        "cost_per_video": 0.0,
        "max_duration_s": 180,
        "supported_platforms": ["tiktok", "youtube_short", "instagram_reel", "pinterest"],
        "requires_internet": True,
        "api_key_env": "NVIDIA_API_KEY",
    },
    "veo": {
        "strengths": ["high_quality_video", "google_deepmind", "realistic"],
        "cost_per_video": 0.10,
        "max_duration_s": 60,
        "supported_platforms": ["youtube", "tiktok"],
        "requires_internet": True,
        "api_key_env": "GEMINI_API_KEY",
        "ready": False,
    },
    "kling": {
        "strengths": ["chinese_market", "video_gen", "kuaishou"],
        "cost_per_video": 0.08,
        "max_duration_s": 120,
        "supported_platforms": ["tiktok"],
        "requires_internet": True,
        "api_key_env": "KLING_API_KEY",
        "ready": False,
    },
    "runway": {
        "strengths": ["gen3", "text_to_video", "image_to_video", "professional"],
        "cost_per_video": 0.15,
        "max_duration_s": 60,
        "supported_platforms": ["youtube", "tiktok", "instagram_reel"],
        "requires_internet": True,
        "api_key_env": "RUNWAY_API_KEY",
        "ready": False,
    },
    "hailuo": {
        "strengths": ["text_to_video", "chinese_ai_video"],
        "cost_per_video": 0.05,
        "max_duration_s": 60,
        "supported_platforms": ["tiktok"],
        "requires_internet": True,
        "api_key_env": "HAILUO_API_KEY",
        "ready": False,
    },
}


class RendererRouter:
    """Routes content to the optimal renderer based on content type analysis.

    Uses an LLM-driven analysis when available, falls back to rule-based matrix.
    """

    def __init__(self):
        self.id = short_id()
        self.decisions = []

    def route(self, topic: str, platform: str, content_type: str = "",
              scene_plan: Optional[dict] = None,
              hook: str = "", audience: str = "",
              renderer_summary: Optional[dict] = None) -> dict:
        """Determine the best renderer for this content.

        Args:
            topic: Content topic.
            platform: Target platform.
            content_type: Explicit type hint (talking_head, cinematic, b_roll, etc.).
            scene_plan: Optional scene plan from CinematicSceneDirector.
            hook: The content hook.
            audience: Target audience.
            renderer_summary: Optional summary from SceneDirector for routing hints.

        Returns:
            dict with selected_renderer, reason, fallback_renderer, and metadata.
        """
        # Try LLM-based routing first for best match
        llm_decision = self._llm_route(topic, platform, content_type, hook)
        if llm_decision:
            decision = llm_decision
        else:
            # Rule-based routing
            decision = self._rule_route(content_type, scene_plan)

        # Augment with renderer capabilities
        renderer = decision.get("selected_renderer", "money_printer_turbo")
        fallback = decision.get("fallback_renderer", "money_printer_turbo")
        capabilities = RENDERER_CAPABILITIES.get(renderer, {})

        decision["renderer_capabilities"] = capabilities
        decision["fallback_capabilities"] = RENDERER_CAPABILITIES.get(fallback, {})
        decision["platform"] = platform
        decision["topic"] = topic
        decision["router_id"] = self.id
        decision["routed_at"] = now_iso()

        # Check readiness for future renderers
        if capabilities.get("ready") is False:
            decision["note"] = f"{renderer} is not yet configured. Falling through to {fallback}."

        self.decisions.append(decision)
        return decision

    def _llm_route(self, topic: str, platform: str, content_type: str,
                    hook: str) -> Optional[dict]:
        """Use LLM to analyze content and select best renderer."""
        prompt = f"""Analyze this content and select the best video renderer.

TOPIC: {topic}
PLATFORM: {platform}
CONTENT TYPE HINT: {content_type or 'auto-detect'}
HOOK: {hook or 'N/A'}

Available renderers and their strengths:

1. kie_ai — Talking head, avatar, lip-sync, character animation. Best for: testimonials, direct-to-camera, product demos with avatar.
2. vimax — Cinematic multi-shot, character-consistent, storyboard-driven. Best for: narrative scenes, realistic video reels, emotional arcs.
3. money_printer_turbo — B-roll educational, stock footage, subtitles, animation. Best for: educational content, tutorials, text-overlay, screen recordings.

FUTURE (not ready):
4. veo — Google DeepMind video, high quality realistic
5. kling — Kuaishou video generation
6. runway — Gen-3 text/video-to-video
7. hailuo — Chinese AI video

Output JSON:
{{
  "selected_renderer": "kie_ai | vimax | money_printer_turbo",
  "reason": "One-sentence explanation of why this renderer was selected.",
  "fallback_renderer": "The next-best renderer if primary fails.",
  "detected_content_type": "talking_head | cinematic_scene | b_roll_educational | animation | product_demo | realistic_video",
  "confidence": 0.0-1.0
}}"""
        result = call_llm_json(prompt, task="strategy", temperature=0.3, max_tokens=1024)
        return result

    def _rule_route(self, content_type: str, scene_plan: Optional[dict]) -> dict:
        """Rule-based routing fallback."""
        content_type = content_type or self._detect_type(scene_plan)

        route = CONTENT_TYPE_ROUTES.get(content_type, CONTENT_TYPE_ROUTES["b_roll_educational"])

        decision = {
            "selected_renderer": route["primary"],
            "reason": route["reason"],
            "fallback_renderer": route["fallback"],
            "detected_content_type": content_type,
            "confidence": 0.8,
        }
        return decision

    def _detect_type(self, scene_plan: Optional[dict]) -> str:
        """Heuristic content type detection from scene plan."""
        if not scene_plan:
            return "b_roll_educational"

        scenes = scene_plan.get("scenes", [])
        if not scenes:
            return "b_roll_educational"

        # Check for character-driven scenes (talking head or cinematic)
        has_character = any(
            s.get("character", {}).get("description", "") for s in scenes
        )
        has_camera_movement = any(
            s.get("camera", {}).get("movement", "") != "static" for s in scenes
        )
        has_multiple_locations = len(set(
            s.get("location", "") for s in scenes
        )) > 1
        has_broll = any(
            s.get("b_roll_prompt", "") for s in scenes
        )

        if has_character and has_camera_movement and has_multiple_locations:
            return "cinematic_scene"
        if has_character and not has_camera_movement:
            return "talking_head"
        if has_broll:
            return "b_roll_educational"
        return "b_roll_educational"

    def validate_environment(self, renderer: str) -> dict:
        """Check if a renderer's API is available in the current environment."""
        import os
        capabilities = RENDERER_CAPABILITIES.get(renderer, {})
        env_key = capabilities.get("api_key_env", "")
        ready = capabilities.get("ready", True)

        if not ready:
            return {
                "renderer": renderer,
                "available": False,
                "reason": f"Renderer not yet configured. Requires {env_key} env var.",
            }

        has_key = bool(os.environ.get(env_key, "")) if env_key else False
        return {
            "renderer": renderer,
            "available": has_key,
            "reason": f"{'API key found' if has_key else f'Missing {env_key} env var'}",
        }

    def renderer_rank(self, content_type: str) -> list:
        """Rank all renderers by suitability for a content type (best first)."""
        ranks = []
        for renderer_name, caps in RENDERER_CAPABILITIES.items():
            score = 0
            strengths = caps.get("strengths", [])
            for s in strengths:
                if s in content_type:
                    score += 3
            if content_type in strengths:
                score += 5
            ranks.append({
                "renderer": renderer_name,
                "suitability_score": score,
                "ready": caps.get("ready", True),
            })
        ranks.sort(key=lambda r: r["suitability_score"], reverse=True)
        return ranks

    def decision_log(self) -> list:
        """Return all routing decisions made."""
        return self.decisions
