"""Video Generation System — Unified Interface.

Combines Creative Director (ViMax), Renderer Router V2, MagicHour,
MoneyPrinter Turbo, KiE.ai, Video Merge Agent, Upscaler Agent, and
Quality Gate into a single orchestrator.

Usage (standalone):
    from video_generator import VideoGenerator

    gen = VideoGenerator()
    result = gen.generate_video(
        topic="Nervous System Regulation",
        platform="tiktok",
        content_type="educational",
    )
    print(result["video_path"])

Usage (pipeline step):
    result = gen.generate_video_pipeline_step(
        topic=topic, script=script_dict,
        scene_plan=scene_plan_dict, platform=platform,
        duration_s=30, content_type="educational",
    )
"""

from .video_generator import VideoGenerator, RenderManifest

__all__ = ["VideoGenerator", "RenderManifest"]
