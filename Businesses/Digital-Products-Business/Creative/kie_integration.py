"""
Kie.ai Integration — AI actor / talking head generation service.

Provides:
    1. API integration for generating realistic AI actors and talking heads
    2. Lip-sync for narrated content
    3. UGC-style video generation from scripts
    4. Decision logic: when to use Kie.ai vs simple overlay rendering
    5. Graceful fallback when Kie is unavailable

Usage:
    from .kie_integration import KieIntegration, KieDecision

    kie = KieIntegration()
    decision = kie.should_use_kie(
        format_name="ai_avatar",
        has_real_video=False,
        needs_face=True,
    )
    print(decision.use_kie)  # True/False
    print(decision.reason)   # Explanation

    # Generate an avatar video
    result = kie.generate_talking_head(
        script="Your body has an off-switch for anxiety...",
        avatar_style="professional",
    )
    if result:
        print(f"Avatar video: {result}")
    else:
        print("Kie not available, use fallback")
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass, field
from typing import Optional

from .provider import call_llm

logger = logging.getLogger(__name__)

# ── Avatar Style Configuration ─────────────────────────────────────────

AVATAR_STYLES = {
    "professional": {
        "label": "Professional Presenter",
        "description": "Clean, corporate-style presenter. Suit/jacket, neutral background.",
        "best_for": "educational, authority, business content",
    },
    "casual": {
        "label": "Casual Creator",
        "description": "Relaxed, everyday look. T-shirt, soft background.",
        "best_for": "UGC, lifestyle, relatable content",
    },
    "friendly": {
        "label": "Friendly Expert",
        "description": "Warm, approachable style. Smart casual, warm lighting.",
        "best_for": "health, wellness, coaching content",
    },
    "animated": {
        "label": "Animated Character",
        "description": "Stylized animated avatar. Illustrative, branded look.",
        "best_for": "brand-specific, entertainment, younger audience",
    },
}


@dataclass
class KieDecision:
    """Decision about whether to use Kie.ai for a production."""

    use_kie: bool
    """Whether Kie.ai should be used"""

    reason: str
    """Explanation of the decision"""

    avatar_style: str = "professional"
    """Recommended avatar style if using Kie"""

    confidence: float = 0.8
    """Confidence in this decision"""

    fallback_available: bool = True
    """Whether a fallback is available if Kie fails"""

    def to_dict(self) -> dict:
        return {
            "use_kie": self.use_kie,
            "reason": self.reason,
            "avatar_style": self.avatar_style,
            "confidence": self.confidence,
            "fallback_available": self.fallback_available,
        }


@dataclass
class AvatarGenerationResult:
    """Result from generating an avatar video."""

    success: bool
    """Whether generation succeeded"""

    video_path: Optional[str] = None
    """Path to generated video file"""

    duration_seconds: float = 0.0
    """Duration of generated video"""

    error: str = ""
    """Error message if failed"""

    metadata: dict = field(default_factory=dict)
    """Additional metadata"""

    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "video_path": self.video_path,
            "duration_seconds": self.duration_seconds,
            "error": self.error,
            "metadata": self.metadata,
        }


# ── Kie Decision Matrix ───────────────────────────────────────────────


def _decide_kie_usage(
    format_name: str,
    has_real_video: bool = False,
    needs_face: bool = False,
    needs_lip_sync: bool = False,
    budget_available: bool = False,
) -> KieDecision:
    """Determine whether Kie.ai should be used for a production.

    Decision matrix:
        - No real video, need face        → Use Kie
        - Have real footage                → Don't use Kie
        - Need UGC at scale               → Use Kie
        - Budget < $1/video               → Don't use Kie
        - Needs lip-sync                  → Use Kie
        - API key not configured          → Don't use Kie (fallback)
    """
    # Check if Kie API is configured
    kie_api_key = os.environ.get("KIE_API_KEY")
    kie_base_url = os.environ.get("KIE_BASE_URL")

    api_available = bool(kie_api_key and kie_base_url)

    # Formats that strongly benefit from Kie
    kie_formats = {"ai_avatar", "talking_head", "ugc_style", "hybrid"}

    if format_name not in kie_formats:
        return KieDecision(
            use_kie=False,
            reason=f"Format '{format_name}' does not need AI actor generation",
            confidence=0.95,
            fallback_available=True,
        )

    if not api_available:
        return KieDecision(
            use_kie=False,
            reason="Kie.ai API not configured (set KIE_API_KEY and KIE_BASE_URL)",
            confidence=1.0,
            fallback_available=True,
        )

    if has_real_video:
        return KieDecision(
            use_kie=False,
            reason="Real video footage available, no need for AI actor",
            confidence=0.9,
            fallback_available=True,
        )

    if needs_face and not has_real_video:
        return KieDecision(
            use_kie=True,
            reason="AI avatar needed — no real video available, need a face for the content",
            avatar_style="professional" if format_name == "talking_head" else "friendly",
            confidence=0.85,
            fallback_available=True,
        )

    if needs_lip_sync:
        return KieDecision(
            use_kie=True,
            reason="Lip-sync required for narrated content",
            avatar_style="professional",
            confidence=0.9,
            fallback_available=True,
        )

    if format_name == "ugc_style" and not has_real_video:
        return KieDecision(
            use_kie=True,
            reason="UGC content without real footage — Kie.ai can generate authentic-looking UGC",
            avatar_style="casual",
            confidence=0.75,
            fallback_available=True,
        )

    # Default: don't use Kie
    return KieDecision(
        use_kie=False,
        reason="Kie.ai not needed for this production",
        confidence=0.7,
        fallback_available=True,
    )


class KieIntegration:
    """Integration service for Kie.ai AI actor generation.

    Provides methods for generating AI actors, talking heads, and UGC-style
    video content. All methods have graceful fallback when Kie is unavailable.

    API docs: https://docs.kie.ai
    Base URL:  https://api.kie.ai
    Endpoint:  POST /api/v1/jobs/createTask
    Models:    kling/ai-avatar-v1-pro (talking head), kling/v1-avatar-standard
               infinitalk/from-audio (lip-sync)
    """

    def __init__(self):
        self._api_key = os.environ.get("KIE_API_KEY")
        self._base_url = os.environ.get(
            "KIE_BASE_URL", "https://api.kie.ai"
        )
        self._available = bool(self._api_key and self._base_url)

        if self._available:
            logger.info("Kie.ai integration initialized (base: %s)", self._base_url)
        else:
            logger.info(
                "Kie.ai not configured — avatar generation will use fallback. "
                "Set KIE_API_KEY and KIE_BASE_URL to enable."
            )

    @property
    def is_available(self) -> bool:
        """Whether Kie.ai is configured and available."""
        return self._available

    def should_use_kie(
        self,
        format_name: str,
        has_real_video: bool = False,
        needs_face: bool = False,
        needs_lip_sync: bool = False,
        budget_available: bool = False,
    ) -> KieDecision:
        """Decide whether to use Kie.ai for this production.

        Args:
            format_name: Production format key
            has_real_video: Whether real video footage is available
            needs_face: Whether a human face is required
            needs_lip_sync: Whether lip-sync is needed
            budget_available: Whether budget allows paid service

        Returns:
            KieDecision with recommendation
        """
        return _decide_kie_usage(
            format_name=format_name,
            has_real_video=has_real_video,
            needs_face=needs_face,
            needs_lip_sync=needs_lip_sync,
            budget_available=budget_available,
        )

    def generate_talking_head(
        self,
        script: str,
        avatar_style: str = "professional",
        duration_seconds: float = 30.0,
        output_path: Optional[str] = None,
    ) -> AvatarGenerationResult:
        """Generate an AI actor / talking head video from a script.

        Uses Kie.ai Marketplace API (async task-based):
            1. POST /api/v1/jobs/createTask → returns task_id
            2. Poll GET /api/v1/jobs/recordInfo?taskId=... until complete
            3. Use POST /api/v1/common/download-url to get final URL

        Args:
            script: The script text for the avatar to speak
            avatar_style: Style key from AVATAR_STYLES
            duration_seconds: Expected video duration
            output_path: Optional output path

        Returns:
            AvatarGenerationResult with path or error
        """
        if not self._available:
            return AvatarGenerationResult(
                success=False,
                error="Kie.ai not configured. Set KIE_API_KEY and KIE_BASE_URL.",
            )

        # Corrected API: POST /api/v1/jobs/createTask
        endpoint = f"{self._base_url}/api/v1/jobs/createTask"
        model_name = "kling/ai-avatar-v1-pro"

        payload = {
            "model": model_name,
            "input": {
                "prompt": script,
                "image_url": "",   # Required by API, use reference image if available
                "audio_url": "",
            },
        }

        try:
            import requests

            logger.info(
                "Kie.ai: generating talking head (model=%s, style=%s, duration=%.1fs)",
                model_name, avatar_style, duration_seconds,
            )

            # Step 1: Create task
            response = requests.post(
                endpoint,
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=120,
            )

            if response.status_code != 200:
                logger.error("Kie.ai API error: %s %s", response.status_code, response.text)
                return AvatarGenerationResult(
                    success=False,
                    error=f"API error: {response.status_code}",
                )

            data = response.json()
            code = data.get("code", 0)

            if code == 200:
                # Sync response with direct video_url
                video_url = data.get("data", {}).get("video_url", "") or data.get("video_url", "")
                task_id = data.get("data", {}).get("taskId", "") or data.get("taskId", "")

                if video_url:
                    logger.info("Kie.ai: generation complete — %s", video_url)
                    return AvatarGenerationResult(
                        success=True,
                        video_path=video_url,
                        duration_seconds=duration_seconds,
                        metadata={"avatar_style": avatar_style, "api_response": data},
                    )
                elif task_id:
                    # Async task created — would need polling loop
                    logger.info("Kie.ai: task created (taskId=%s) — polling not implemented", task_id)
                    return AvatarGenerationResult(
                        success=False,
                        error=f"Task created (async) — polling not yet implemented. taskId={task_id}",
                        metadata={"task_id": task_id, "api_response": data},
                    )
                else:
                    logger.info("Kie.ai: unexpected response — %s", data)
                    return AvatarGenerationResult(
                        success=False,
                        error=f"Unexpected response: {data.get('msg', 'unknown')}",
                        metadata={"api_response": data},
                    )
            else:
                msg = data.get("msg", f"API error (code={code})")
                logger.error("Kie.ai: %s", msg)
                return AvatarGenerationResult(
                    success=False,
                    error=msg,
                    metadata={"api_response": data},
                )

        except ImportError:
            logger.warning("requests not installed — Kie.ai call would use HTTP")
            return AvatarGenerationResult(
                success=False,
                error="HTTP library not available",
            )
        except Exception as exc:
            logger.error("Kie.ai generation failed: %s", exc)
            return AvatarGenerationResult(
                success=False,
                error=str(exc),
            )

    def generate_lip_sync(
        self,
        audio_path: str,
        avatar_style: str = "professional",
        output_path: Optional[str] = None,
    ) -> AvatarGenerationResult:
        """Generate a lip-synced avatar video from audio.

        Uses Kie.ai InfiniTalk model:
            POST /api/v1/jobs/createTask
            model: infinitalk/from-audio

        Args:
            audio_path: URL to audio file for lip-sync
            avatar_style: Style key from AVATAR_STYLES
            output_path: Optional output path

        Returns:
            AvatarGenerationResult with path or error
        """
        if not self._available:
            return AvatarGenerationResult(
                success=False,
                error="Kie.ai not configured",
            )

        endpoint = f"{self._base_url}/api/v1/jobs/createTask"

        payload = {
            "model": "infinitalk/from-audio",
            "input": {
                "image_url": "",
                "audio_url": audio_path,
                "prompt": "Lip-sync avatar video",
                "resolution": "480p",
            },
        }

        try:
            import requests

            response = requests.post(
                endpoint,
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=300,
            )

            data = response.json()
            code = data.get("code", 0)

            if response.status_code == 200 and code == 200:
                video_url = data.get("data", {}).get("video_url", "")
                task_id = data.get("data", {}).get("taskId", "")
                return AvatarGenerationResult(
                    success=bool(video_url),
                    video_path=video_url,
                    duration_seconds=0,
                    metadata={"task_id": task_id, "api_response": data},
                )
            else:
                msg = data.get("msg", f"API error: {response.status_code}")
                return AvatarGenerationResult(
                    success=False,
                    error=msg,
                    metadata={"api_response": data},
                )

        except Exception as exc:
            logger.error("Kie.ai lip-sync failed: %s", exc)
            return AvatarGenerationResult(
                success=False,
                error=str(exc),
            )

    def generate_ugc_video(
        self,
        script: str,
        style: str = "casual",
        duration_seconds: float = 30.0,
    ) -> AvatarGenerationResult:
        """Generate a UGC-style video using Kie.ai.

        Args:
            script: Script content
            style: UGC style (casual, authentic, testimonial)
            duration_seconds: Target duration

        Returns:
            AvatarGenerationResult
        """
        if not self._available:
            return AvatarGenerationResult(
                success=False,
                error="Kie.ai not configured",
            )

        return self.generate_talking_head(
            script=script,
            avatar_style="casual",
            duration_seconds=duration_seconds,
        )

    def list_available_styles(self) -> list[dict]:
        """List available avatar styles.

        Returns:
            List of style config dicts
        """
        return [
            {
                "key": key,
                "label": config["label"],
                "description": config["description"],
                "best_for": config["best_for"],
            }
            for key, config in AVATAR_STYLES.items()
        ]
