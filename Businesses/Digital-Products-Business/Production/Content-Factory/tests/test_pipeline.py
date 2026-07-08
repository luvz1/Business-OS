"""Unit tests for ContentPipeline — core 12-step pipeline.

The pipeline.py module imports from config, scene_director, and other modules
at import time. The mock_all_dependencies fixture patches sys.modules so those
modules resolve to MagicMock objects *before* pipeline.py is imported, giving
full control over the dependency behavior.
"""

import json
import sys
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch, PropertyMock

import pytest


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def mock_all_dependencies():
    """Mock ALL external dependencies before any test imports pipeline.

    Replaces config, scene_director, viral_script_writer, etc. with MagicMock
    objects in sys.modules so that when pipeline.py does
        from config import call_llm_json, ...
    the imported names are attributes on the MagicMock we control.

    Also creates the temp directories that pipeline.py writes its output to
    (pipeline saves a result JSON to OUTPUT_DIR and reports to REPORTS_DIR).
    """
    workdir = Path(tempfile.mkdtemp(prefix="pipeline_test_"))
    (workdir / "mpt").mkdir(parents=True, exist_ok=True)
    (workdir / "output").mkdir(parents=True, exist_ok=True)
    (workdir / "scenes").mkdir(parents=True, exist_ok=True)
    (workdir / "scripts").mkdir(parents=True, exist_ok=True)
    (workdir / "videos").mkdir(parents=True, exist_ok=True)
    (workdir / "reports").mkdir(parents=True, exist_ok=True)

    config_mock = MagicMock()

    # Path-like constants — real Path objects so they behave correctly
    config_mock.MPT_DIR = workdir / "mpt"
    config_mock.MPT_PYTHON = "python"
    config_mock.OUTPUT_DIR = workdir / "output"
    config_mock.SCENES_DIR = workdir / "scenes"
    config_mock.SCRIPTS_DIR = workdir / "scripts"
    config_mock.VIDEOS_DIR = workdir / "videos"
    config_mock.REPORTS_DIR = workdir / "reports"
    config_mock.PLATFORM_CONFIGS = {
        "tiktok": {"voice_name": "en-US-JennyNeural", "aspect": "9:16",
                   "concat_mode": "sequential", "clip_duration": 5}
    }
    config_mock.OFFERS = {"default": {"cta": "Get it now"}}
    config_mock.MONETIZATION = {}
    config_mock.WOOP_PROJECT_ID = "test-project"
    config_mock.WOOP_ACCOUNTS = {}
    config_mock.MAGICHOUR_KEYS_FILE = workdir / "magichour_keys.json"
    config_mock.PERFORMANCE_CSV = workdir / "performance.csv"
    config_mock.LIVE_METRICS_JSON = workdir / "live-metrics.json"
    config_mock.WOOP_PLATFORMS = ["tiktok"]

    # Function mocks
    config_mock.call_llm = MagicMock(return_value="mock response")
    config_mock.call_llm_json = MagicMock(return_value={"mock": "json"})
    config_mock.now_iso = MagicMock(return_value="2026-07-06T00:00:00Z")
    config_mock.short_id = MagicMock(return_value="test123")
    config_mock.safe = lambda x, maxlen=200: str(x)[:maxlen] if x else ""

    # Scene director mock
    scene_mock = MagicMock()
    scene_mock.CinematicSceneDirector = MagicMock

    # Other module mocks
    other_mocks = {
        'viral_script_writer': MagicMock(),
        'offer_injection': MagicMock(),
        'quality_gate': MagicMock(),
        'cleanup_agent': MagicMock(),
        'renderer_router': MagicMock(),
        'analytics_consumer': MagicMock(),
    }

    with patch.dict('sys.modules', {
        'config': config_mock,
        'scene_director': scene_mock,
        **other_mocks,
    }):
        yield


@pytest.fixture
def pipeline_instance(mock_all_dependencies):
    """Create a ContentPipeline with ALL subcomponent methods mocked.

    The pipeline's __init__ imports SceneDirector, ViralScriptWriter, etc.
    from the mocked modules, so those attributes are real MagicMock instances.
    This fixture replaces every method that run() touches with a controlled
    MagicMock returning realistic dicts.
    """
    from pipeline import ContentPipeline
    pipe = ContentPipeline(dry_run_cleanup=True, dry_run_publish=True)

    # Mock every private method that run() calls directly
    pipe._research = MagicMock(return_value={
        "insights": [{"point": "Anxiety affects 40M adults", "evidence": "ADAA 2023"}],
        "timeliness": "Now", "emotional_hook": "Relief",
        "counterintuitive_angle": "Anxiety is useful",
    })
    pipe._strategy = MagicMock(return_value={
        "core_angle": "How breathwork changes your brain",
        "hook_direction": "Try this now",
        "target_emotion_arc": ["curiosity", "urgency", "relief"],
        "key_message": "Calm in 60 seconds",
        "platform_best_practices": "Text overlays",
    })
    pipe._generate_hook = MagicMock(return_value={
        "hook": "90% of people breathe wrong",
        "hook_type": "curiosity",
    })
    pipe._route_and_render = MagicMock(return_value={
        "selected_renderer": "money_printer_turbo",
        "videos": [str(Path(tempfile.gettempdir()) / "videos" / "test.mp4")],
        "routed": True,
        "route": {"selected_renderer": "money_printer_turbo"},
    })
    pipe._optimize_for_platform = MagicMock(return_value={
        "hashtags": ["#anxiety", "#mentalhealth"],
        "recommended_time": "8:00 AM",
        "formatted_caption": "Test caption here with 100 chars or so...",
    })
    pipe._publish_content = MagicMock(return_value={
        "status": "dry_run", "platform": "tiktok",
    })
    pipe._log_analytics = MagicMock(return_value={
        "logged": True, "post_id": "pipeline-test123",
    })

    # Mock every instance-method that run() calls through __init__-created objects
    # so they return predictable dicts (not raw MagicMock) and avoid formatting errors.
    pipe.scene_director.plan = MagicMock(return_value={"scenes": []})
    pipe.scene_director.write_plan = MagicMock(
        return_value=str(Path(tempfile.gettempdir()) / "scenes" / "plan.json")
    )
    pipe.script_writer.write = MagicMock(return_value={
        "full_script": "This is a test script body.",
        "sections": {"hook": "Test", "body": "Content"},
    })
    pipe.script_writer.write_script = MagicMock(
        return_value=str(Path(tempfile.gettempdir()) / "scripts" / "script.json")
    )
    pipe.offer_injector.inject = MagicMock(return_value={
        "full_script": "Test script with CTA",
        "cta": "Get it now",
        "injected_cta": "Get it now",
        "offer": {"name": "Test Offer"},
    })
    pipe.quality_gate.verify_and_rewrite = MagicMock(return_value={
        "composite_score": 8.5,
        "pass_threshold": True,
        "dimension_scores": {
            "hook_strength": {"score": 8, "detail": "good"},
            "curiosity": {"score": 7, "detail": "ok"},
            "retention": {"score": 9, "detail": "strong"},
            "emotional_impact": {"score": 8, "detail": "good"},
            "shareability": {"score": 7, "detail": "ok"},
            "purchase_intent": {"score": 6, "detail": "fair"},
            "authority": {"score": 8, "detail": "good"},
            "product_relevance": {"score": 7, "detail": "ok"},
            "conversion_potential": {"score": 6, "detail": "fair"},
        },
        "issues": [],
        "recommendations": [],
        "rewritten_hook": "",
    })
    pipe.cleanup_agent.run = MagicMock(return_value={
        "action_summary": ["cleaned 5 files"],
    })

    return pipe


# ── Helpers ───────────────────────────────────────────────────────────────────

def _import_pipeline():
    """Import and return pipeline module (safe to call after mock_all_dependencies)."""
    import pipeline as _p
    return _p


def _make_pipe(**kwargs):
    """Create a ContentPipeline instance after ensuring dependencies are mocked."""
    from pipeline import ContentPipeline
    return ContentPipeline(**kwargs)


# ── Pipeline Initialization ───────────────────────────────────────────────────

class TestPipelineInit:
    def test_init_defaults(self, mock_all_dependencies):
        """Default construction sets expected attributes."""
        pipe = _make_pipe()
        assert pipe.id
        assert pipe.dry_run_publish is False
        assert pipe.pipeline_log == []
        assert pipe.cleanup_agent is not None
        assert pipe.renderer_router is not None

    def test_init_dry_run(self, mock_all_dependencies):
        """dry_run flags are passed through."""
        pipe = _make_pipe(dry_run_cleanup=True, dry_run_publish=True)
        assert pipe.dry_run_publish is True
        # dry_run_cleanup is passed to CleanupAgent but NOT stored on self
        assert pipe.pipeline_log == []


# ── Research Step ─────────────────────────────────────────────────────────────

class TestResearch:
    def test_research_returns_insights(self, mock_all_dependencies):
        p = _import_pipeline()
        p.call_llm_json = MagicMock(return_value={
            "insights": [
                {"point": "Anxiety affects 40M adults", "evidence": "ADAA 2023"},
            ],
            "timeliness": "Rising mental health awareness",
            "emotional_hook": "Relief",
            "counterintuitive_angle": "Anxiety can be useful",
        })
        pipe = _make_pipe()
        result = pipe._research("Anxiety relief", "tiktok", "young adults")
        assert "insights" in result
        assert len(result["insights"]) == 1

    def test_research_fallback_on_failure(self, mock_all_dependencies):
        """When LLM returns None, return empty fallback."""
        p = _import_pipeline()
        p.call_llm_json = MagicMock(return_value=None)
        pipe = _make_pipe()
        result = pipe._research("Anxiety", "tiktok", "")
        assert result == {
            "insights": [], "timeliness": "", "emotional_hook": "",
            "counterintuitive_angle": "",
        }


# ── Strategy Step ─────────────────────────────────────────────────────────────

class TestStrategy:
    def test_strategy_returns_angle(self, mock_all_dependencies):
        p = _import_pipeline()
        p.call_llm_json = MagicMock(return_value={
            "core_angle": "How breathwork changes your brain",
            "hook_direction": "Try this now",
            "target_emotion_arc": ["curiosity", "urgency", "relief"],
            "key_message": "You can calm your nervous system in 60 seconds",
            "platform_best_practices": "Use text overlays",
        })
        pipe = _make_pipe()
        result = pipe._strategy("Breathwork", "tiktok", "", "educational", {})
        assert result["core_angle"]
        assert len(result["target_emotion_arc"]) == 3

    def test_strategy_fallback(self, mock_all_dependencies):
        """When LLM returns None, use default fallback."""
        p = _import_pipeline()
        p.call_llm_json = MagicMock(return_value=None)
        pipe = _make_pipe()
        result = pipe._strategy("Test", "tiktok", "", "educational", {})
        assert "core_angle" in result


# ── Hook Generation ───────────────────────────────────────────────────────────

class TestHookGeneration:
    def test_generate_hook_with_director(self, mock_all_dependencies, mocker):
        """When hook director works, use its result."""
        mock_hd = mocker.patch("pipeline._get_hook_director")
        mock_hd.return_value.generate_hook_report.return_value = {
            "top_hook": {
                "hook": "90% of people breathe wrong",
                "hook_type": "curiosity",
                "composite_score": 9,
            }
        }
        pipe = _make_pipe()
        result = pipe._generate_hook(
            "Breathing", "tiktok", "", {"core_angle": "test"}, "educational"
        )
        assert result["hook"] == "90% of people breathe wrong"
        assert result["source"] == "hook_director"

    def test_llm_fallback_when_director_fails(self, mock_all_dependencies, mocker):
        """When hook director fails, fall back to LLM."""
        p = _import_pipeline()
        p.call_llm_json = MagicMock(return_value={
            "hook": "Anxiety is a superpower",
            "hook_type": "counterintuitive",
            "hook_strength_estimate": "8",
        })
        mock_hd = mocker.patch("pipeline._get_hook_director")
        mock_hd.return_value.generate_hook_report.side_effect = Exception("fail")
        mock_hd.return_value.generate_hooks.return_value = []
        mock_hd.return_value.score_hooks.return_value = []

        pipe = _make_pipe()
        result = pipe._generate_hook(
            "Anxiety", "tiktok", "", {"core_angle": "test"}, "educational"
        )
        assert result["hook"] == "Anxiety is a superpower"

    def test_inline_fallback(self, mock_all_dependencies, mocker):
        """When both director and LLM fail, use inline fallback."""
        p = _import_pipeline()
        p.call_llm_json = MagicMock(return_value=None)
        mock_hd = mocker.patch("pipeline._get_hook_director")
        mock_hd.return_value.generate_hook_report.side_effect = Exception("all fail")

        pipe = _make_pipe()
        result = pipe._generate_hook("Anxiety", "tiktok", "", {}, "educational")
        assert result["hook"]  # Should return inline fallback hook
        assert result["hook_strength_estimate"]


# ── Renderer Routing ──────────────────────────────────────────────────────────

class TestRouteAndRender:
    def test_route_and_render_calls_router(self, mock_all_dependencies):
        pipe = _make_pipe(dry_run_cleanup=True)
        pipe._invoke_renderer = MagicMock(return_value=["/tmp/videos/out.mp4"])
        pipe.renderer_router = MagicMock()
        pipe.renderer_router.route.return_value = {
            "selected_renderer": "money_printer_turbo",
            "fallback_renderer": "",
            "reason": "Educational B-roll",
            "confidence": 0.9,
        }
        result = pipe._route_and_render(
            topic="Anxiety relief", script={}, scene_plan={"scenes": []},
            platform="tiktok", duration_s=30, content_type="educational",
        )
        assert result["selected_renderer"] == "money_printer_turbo"
        assert len(result["videos"]) == 1
        assert result["routed"] is True

    def test_route_and_render_fallback_on_failure(self, mock_all_dependencies):
        pipe = _make_pipe(dry_run_cleanup=True)
        pipe._invoke_renderer = MagicMock(side_effect=[
            [], ["/tmp/videos/fallback.mp4"],
        ])
        pipe.renderer_router = MagicMock()
        pipe.renderer_router.route.return_value = {
            "selected_renderer": "kie_ai",
            "fallback_renderer": "money_printer_turbo",
            "reason": "Talking head",
            "confidence": 0.7,
        }
        result = pipe._route_and_render(
            topic="Test", script={}, scene_plan={},
            platform="tiktok", duration_s=30, content_type="talking_head",
        )
        assert len(result["videos"]) == 1

    def test_route_and_render_ultimate_fallback(self, mock_all_dependencies):
        """When both primary and secondary fallback fail, try MPT."""
        pipe = _make_pipe(dry_run_cleanup=True)
        pipe._invoke_renderer = MagicMock(return_value=[])
        pipe._run_money_printer = MagicMock(return_value=["/tmp/videos/mpt.mp4"])
        pipe.renderer_router = MagicMock()
        pipe.renderer_router.route.return_value = {
            "selected_renderer": "nonexistent",
            "fallback_renderer": "nonexistent2",
            "reason": "Test",
            "confidence": 0.5,
        }
        result = pipe._route_and_render(
            topic="Test", script={}, scene_plan={},
            platform="tiktok", duration_s=30, content_type="educational",
        )
        pipe._run_money_printer.assert_called_once()
        assert len(result["videos"]) == 1

    def test_invoke_unknown_renderer(self, mock_all_dependencies):
        """Unknown renderer name should return empty list."""
        pipe = _make_pipe()
        result = pipe._invoke_renderer(
            "unknown_renderer", "topic", "script", {},
            "tiktok", 30, "educational",
        )
        assert result == []

    def test_skip_render_when_generate_false(self, pipeline_instance):
        """When generate_video=False, rendering should have zero videos."""
        result = pipeline_instance.run(
            topic="Anxiety relief", platform="tiktok",
            generate_video=False,
        )
        assert len(result["rendering"]["videos"]) == 0
        assert result["rendering"]["selected_renderer"] == "none"


# ── Full Pipeline Run ─────────────────────────────────────────────────────────

class TestFullRun:
    def test_run_returns_complete_result(self, pipeline_instance):
        result = pipeline_instance.run(
            topic="Anxiety relief techniques",
            platform="tiktok",
            audience="young adults",
            duration_s=30,
            content_type="educational",
            generate_video=False,
        )
        assert result["pipeline_complete"] is True
        assert result["topic"] == "Anxiety relief techniques"
        assert result["platform"] == "tiktok"
        assert result["run_id"]
        assert result["pipeline_id"]
        assert "quality" in result
        assert "rendering" in result
        assert "optimized" in result
        assert "analysis" in result

    def test_run_with_custom_hook(self, pipeline_instance):
        result = pipeline_instance.run(
            topic="Anxiety relief",
            platform="tiktok",
            hook="This changes everything",
        )
        assert result["hook"] == "This changes everything"
        assert result["hook_type"] == "user_provided"

    def test_run_generates_video(self, pipeline_instance):
        result = pipeline_instance.run(
            topic="Anxiety relief",
            platform="tiktok",
            generate_video=True,
        )
        assert len(result["rendering"]["videos"]) == 1
        assert result["rendering"]["selected_renderer"] == "money_printer_turbo"

    def test_run_publishes_content(self, pipeline_instance):
        result = pipeline_instance.run(
            topic="Anxiety relief",
            platform="tiktok",
            generate_video=False,
            publish=True,
        )
        assert result["published"]["status"] == "dry_run"

    def test_run_multi_platform(self, pipeline_instance):
        results = pipeline_instance.run_multi_platform(
            topic="Anxiety relief",
            platforms=["tiktok", "youtube_short"],
            audience="adults",
        )
        assert len(results) == 2
        for plat, res in results.items():
            assert res["pipeline_complete"] is True

    def test_run_logs_to_pipeline_log(self, pipeline_instance):
        pipeline_instance.run(topic="Test", platform="tiktok")
        assert len(pipeline_instance.pipeline_log) == 1
        pipeline_instance.run(topic="Test2", platform="youtube_short")
        assert len(pipeline_instance.pipeline_log) == 2


# ── Cleanup ───────────────────────────────────────────────────────────────────

class TestCleanup:
    def test_cleanup_returns_summary(self, mock_all_dependencies):
        pipe = _make_pipe(dry_run_cleanup=True)
        pipe.cleanup_agent = MagicMock()
        pipe.cleanup_agent.run.return_value = {"action_summary": ["cleaned 5 files"]}
        result = pipe.cleanup()
        assert "action_summary" in result


# ── Report Generation ─────────────────────────────────────────────────────────

class TestReport:
    def test_generate_report_from_log(self, pipeline_instance):
        pipeline_instance.run(topic="Test Run", platform="tiktok", generate_video=False)
        report = pipeline_instance.generate_report()
        assert "CONTENT FACTORY" in report
        assert "Test Run" in report

    def test_generate_report_from_external(self, mock_all_dependencies):
        """Generate a report from externally-provided results (not from pipeline log)."""
        pipe = _make_pipe()
        mock_results = [{
            "topic": "External Run",
            "platform": "tiktok",
            "hook": "Test hook",
            "hook_type": "curiosity",
            "cta": "Buy now",
            "quality": {"composite_score": 9.0, "pass_threshold": True},
            "rendering": {"selected_renderer": "vimax", "videos": []},
            "published": {"status": "dry_run"},
            "scene_plan": {"scenes": []},
            "optimized": {"hashtags": ["#test"], "formatted_caption": "caption"},
        }]
        report = pipe.generate_report(results=mock_results)
        assert "External Run" in report
        assert "9.00" in report


# ── Platform Optimizer Error Handling ─────────────────────────────────────────

class TestPlatformOptimizer:
    def test_optimizer_import_error(self, mock_all_dependencies, mocker):
        """When the platform optimizer module cannot be imported, handle gracefully."""
        pipe = _make_pipe()
        # Mock the import inside _optimize_for_platform to raise ImportError
        original_exec = __import__
        def patch_import(name, *args, **kw):
            if name == 'platform_optimizer':
                raise ImportError("not found")
            return original_exec(name, *args, **kw)
        with patch('builtins.__import__', side_effect=patch_import):
            result = pipe._optimize_for_platform(
                hook="test", script={}, platform="tiktok",
                content_type="educational", topic="test"
            )
            # Should return a fallback dict, not crash
            assert isinstance(result, dict)


# ── Publishing ────────────────────────────────────────────────────────────────

class TestPublishing:
    def test_publish_dry_run(self, mock_all_dependencies):
        pipe = _make_pipe(dry_run_publish=True)
        result = pipe._publish_content(
            video_path="/tmp/video.mp4",
            optimized={"hashtags": [], "formatted_caption": "test"},
            platform="tiktok", schedule=None,
        )
        assert result["status"] == "dry_run"

    def test_publish_unsupported_platform(self, mock_all_dependencies):
        pipe = _make_pipe()
        result = pipe._publish_content(
            video_path="/tmp/video.mp4",
            optimized={}, platform="unknown_platform", schedule=None,
        )
        assert result["status"] == "unsupported_platform"


# ── Analytics Error Handling ──────────────────────────────────────────────────

class TestAnalytics:
    def test_analytics_handles_log_publish_exception(self, mock_all_dependencies):
        """When log_publish raises, _log_analytics returns error dict.

        We patch sys.modules['analytics_consumer'] so that the runtime import
        inside _log_analytics gets an AnalyticsConsumer whose instances raise.
        """
        mock_consumer_instance = MagicMock()
        mock_consumer_instance.log_publish.side_effect = Exception("db connection failed")

        analytics_mod = MagicMock()
        analytics_mod.AnalyticsConsumer = MagicMock(return_value=mock_consumer_instance)

        with patch.dict('sys.modules', {'analytics_consumer': analytics_mod}):
            pipe = _make_pipe()
            result = pipe._log_analytics({
                "platform": "tiktok", "content_type": "educational",
                "hook": "test", "hook_type": "curiosity",
                "strategy": {}, "published": {}, "run_id": "123", "topic": "test",
            })
            assert result["logged"] is False
            assert "error" in result
