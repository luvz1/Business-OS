"""Unit tests for RendererRouter — multi-renderer decision engine."""

import sys
import os
from pathlib import Path
from unittest.mock import MagicMock, patch, PropertyMock

import pytest

# Ensure Content-Factory is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def mock_config():
    """Mock config before importing RendererRouter."""
    import config
    config.call_llm = lambda prompt, task, **kw: "mock"
    config.call_llm_json = lambda prompt, task, **kw: None  # Force rule-based fallback
    config.now_iso = lambda: "2026-07-06T00:00:00Z"
    config.short_id = lambda: "router_test"

    # If renderer_router was already imported (e.g., a prior test polluted
    # its module-level call_llm_json with a MagicMock), re-sync from config.
    import sys
    if 'renderer_router' in sys.modules:
        import renderer_router as rr
        rr.call_llm_json = config.call_llm_json


@pytest.fixture
def router(mock_config):
    """Create a RendererRouter instance."""
    from renderer_router import RendererRouter
    return RendererRouter()


# ── Initialization ────────────────────────────────────────────────────────────

class TestInit:
    def test_router_initializes(self, router):
        assert router.id == "router_test"
        assert router.decisions == []


# ── Route Method ──────────────────────────────────────────────────────────────

class TestRoute:
    def test_route_llm_decision(self, mock_config):
        """When LLM returns a decision, it should be used."""
        import renderer_router as rr
        rr.call_llm_json = MagicMock(return_value={
            "selected_renderer": "vimax",
            "reason": "Cinematic scene with multiple locations",
            "fallback_renderer": "money_printer_turbo",
            "detected_content_type": "cinematic_scene",
            "confidence": 0.85,
        })
        r = rr.RendererRouter()
        decision = r.route(topic="Breathe", platform="tiktok")
        assert decision["selected_renderer"] == "vimax"
        assert decision["fallback_renderer"] == "money_printer_turbo"
        assert "platform" in decision
        assert "routed_at" in decision
        assert len(r.decisions) == 1

    def test_route_rule_fallback_when_llm_fails(self, router):
        """When LLM returns None, use rule-based routing."""
        decision = router.route(topic="Test", platform="tiktok")
        assert decision["selected_renderer"] in ("money_printer_turbo", "kie_ai", "vimax")
        assert decision["confidence"] == 0.8

    def test_route_with_content_type_hint(self, router):
        decision = router.route(topic="Test", platform="youtube_short", content_type="cinematic_scene")
        assert decision["selected_renderer"] == "vimax"
        assert decision["detected_content_type"] == "cinematic_scene"

    def test_route_talking_head(self, router):
        decision = router.route(topic="Test", platform="instagram_reel", content_type="talking_head")
        assert decision["selected_renderer"] == "kie_ai"

    def test_route_product_demo(self, router):
        decision = router.route(topic="Test", platform="tiktok", content_type="product_demo")
        assert decision["selected_renderer"] == "kie_ai"

    def test_route_realistic_video(self, router):
        decision = router.route(topic="Test", platform="youtube_short", content_type="realistic_video")
        assert decision["selected_renderer"] == "vimax"

    def test_route_educational(self, router):
        decision = router.route(topic="Test", platform="tiktok", content_type="b_roll_educational")
        assert decision["selected_renderer"] == "money_printer_turbo"

    def test_route_animation(self, router):
        decision = router.route(topic="Test", platform="pinterest", content_type="animation")
        assert decision["selected_renderer"] == "money_printer_turbo"

    def test_route_testimonial(self, router):
        decision = router.route(topic="Test", platform="tiktok", content_type="testimonial")
        assert decision["selected_renderer"] == "kie_ai"

    def test_route_unknown_type_defaults_to_broll(self, router):
        decision = router.route(topic="Test", platform="tiktok", content_type="unknown_type_xyz")
        assert decision["selected_renderer"] == "money_printer_turbo"

    def test_route_stores_renderer_capabilities(self, router):
        decision = router.route(topic="Test", platform="tiktok", content_type="cinematic_scene")
        assert "renderer_capabilities" in decision
        assert "strengths" in decision["renderer_capabilities"]
        assert "fallback_capabilities" in decision

    def test_route_with_hook_and_audience(self, router):
        decision = router.route(
            topic="Test", platform="tiktok",
            hook="This changes everything",
            audience="young adults",
        )
        assert decision["topic"] == "Test"

    def test_route_empty_scene_plan_detects_broll(self, router):
        decision = router._rule_route("", {"scenes": []})
        assert decision["detected_content_type"] == "b_roll_educational"

    def test_route_none_scene_plan_detects_broll(self, router):
        decision = router._rule_route("", None)
        assert decision["detected_content_type"] == "b_roll_educational"


# ── Content Type Detection ────────────────────────────────────────────────────

class TestDetectType:
    def test_detect_cinematic(self, router):
        scene_plan = {
            "scenes": [
                {"character": {"description": "A woman"}, "camera": {"movement": "tracking"}, "location": "forest", "b_roll_prompt": ""},
                {"character": {"description": "A man"}, "camera": {"movement": "dolly"}, "location": "city", "b_roll_prompt": ""},
            ]
        }
        result = router._detect_type(scene_plan)
        assert result == "cinematic_scene"

    def test_detect_talking_head(self, router):
        scene_plan = {
            "scenes": [
                {"character": {"description": "A speaker"}, "camera": {"movement": "static"}, "location": "studio", "b_roll_prompt": ""},
            ]
        }
        result = router._detect_type(scene_plan)
        assert result == "talking_head"

    def test_detect_broll(self, router):
        scene_plan = {
            "scenes": [
                {"character": {}, "camera": {"movement": "static"}, "location": "office", "b_roll_prompt": "stock footage of breathing"},
            ]
        }
        result = router._detect_type(scene_plan)
        assert result == "b_roll_educational"

    def test_detect_empty_scenes(self, router):
        result = router._detect_type({"scenes": []})
        assert result == "b_roll_educational"

    def test_detect_no_scene_plan(self, router):
        result = router._detect_type(None)
        assert result == "b_roll_educational"


# ── Environment Validation ────────────────────────────────────────────────────

class TestValidateEnvironment:
    def test_validate_known_renderer_no_key(self, router):
        os.environ.pop("KIE_API_KEY", None)
        result = router.validate_environment("kie_ai")
        assert result["available"] is False
        assert "Missing" in result["reason"]

    def test_validate_known_renderer_with_key(self, router):
        os.environ["OPENROUTER_API_KEY"] = "test-key"
        result = router.validate_environment("vimax")
        assert result["available"] is True
        del os.environ["OPENROUTER_API_KEY"]

    def test_validate_not_ready_renderer(self, router):
        result = router.validate_environment("veo")
        assert result["available"] is False
        assert "not yet configured" in result["reason"].lower()

    def test_validate_unknown_renderer(self, router):
        result = router.validate_environment("unknown_renderer")
        assert result["renderer"] == "unknown_renderer"
        # unknown renderers don't have capabilities, so they might be available or not
        assert "available" in result


# ── Renderer Ranking ──────────────────────────────────────────────────────────

class TestRendererRank:
    def test_rank_returns_sorted_list(self, router):
        ranks = router.renderer_rank("cinematic_scene")
        assert len(ranks) > 0
        # vimax should be top for cinematic content
        assert ranks[0]["renderer"] == "vimax"
        # All entries have required fields
        for r in ranks:
            assert "renderer" in r
            assert "suitability_score" in r
            assert "ready" in r

    def test_rank_b_roll(self, router):
        ranks = router.renderer_rank("b_roll_educational")
        assert ranks[0]["renderer"] in ("money_printer_turbo",)

    def test_rank_empty_content_type(self, router):
        ranks = router.renderer_rank("")
        assert len(ranks) > 0

    def test_rank_talking_head(self, router):
        ranks = router.renderer_rank("talking_head")
        top = [r for r in ranks if r["renderer"] == "kie_ai"]
        assert top[0]["suitability_score"] > 0


# ── Decision Log ──────────────────────────────────────────────────────────────

class TestDecisionLog:
    def test_decision_log_tracks_decisions(self, router):
        assert router.decision_log() == []
        router.route(topic="Test", platform="tiktok")
        assert len(router.decision_log()) == 1

        router.route(topic="Test2", platform="youtube_short")
        assert len(router.decision_log()) == 2

    def test_decision_content(self, router):
        router.route(topic="Test", platform="tiktok", content_type="cinematic_scene")
        log = router.decision_log()
        entry = log[0]
        assert "selected_renderer" in entry
        assert "reason" in entry
        assert "routed_at" in entry
        assert "router_id" in entry


# ── CONTENT_TYPE_ROUTES completeness ──────────────────────────────────────────

class TestRouteMatrix:
    def test_all_routes_have_required_fields(self, router):
        from renderer_router import CONTENT_TYPE_ROUTES
        for key, route in CONTENT_TYPE_ROUTES.items():
            assert "primary" in route, f"{key} missing primary"
            assert "fallback" in route, f"{key} missing fallback"
            assert "reason" in route, f"{key} missing reason"
            assert "required_fields" in route, f"{key} missing required_fields"

    def test_all_renderers_have_required_fields(self, router):
        from renderer_router import RENDERER_CAPABILITIES
        for key, caps in RENDERER_CAPABILITIES.items():
            assert "strengths" in caps, f"{key} missing strengths"
            assert "cost_per_video" in caps, f"{key} missing cost_per_video"
            assert "max_duration_s" in caps, f"{key} missing max_duration_s"
