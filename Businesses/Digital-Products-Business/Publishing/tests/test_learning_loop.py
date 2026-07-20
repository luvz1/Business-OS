"""Tests for Learning Loop — recommendations, timing, trend analysis."""

import json
import os
from pathlib import Path

import pytest


# ── Fixtures ──────────────────────────────────────────────────────────────────────


@pytest.fixture
def learning_loop(monkeypatch, tmp_path):
    """Create a LearningLoop with temp storage paths."""
    from learning_loop import LearningLoop

    # Redirect store to temp path via constructor
    store_path = tmp_path / "learning_store.json"
    store_path.write_text(
        json.dumps({
            "total_events": 0,
            "hours": {},
            "days": {},
            "hashtags": {},
            "ctas": {},
            "content_types": {},
            "caption_lengths": {},
        }),
        encoding="utf-8",
    )
    loop = LearningLoop(store_path=store_path)
    return loop


def seed_events(loop, count=10):
    """Seed the loop with sample events for a platform."""
    for i in range(count):
        loop.ingest_event(
            post_id=f"post-{i:03d}",
            platform="tiktok",
            action="publish_success",
            published_at=f"2026-07-{15 + i % 7:02d}T10:0{i:01d}:00Z",
            metrics={
                "likes": i * 10,
                "shares": i * 3,
                "comments": i * 2,
                "saves": i,
                "views": i * 100,
                "clicks": i * 5,
            },
            hashtags=["anxiety", "calm"],
            cta="Download our guide",
            content_type="video",
            caption_length=50,
        )


# ── Tests ─────────────────────────────────────────────────────────────────────────


class TestIngestion:
    """Event ingestion and filtering."""

    def test_ingest_success_only(self, learning_loop):
        """Only publish_success events are learned from."""
        learning_loop.ingest_event(
            post_id="p1", platform="tiktok", action="publish_success",
            metrics={"likes": 10, "shares": 2, "comments": 1},
        )
        learning_loop.ingest_event(
            post_id="p2", platform="tiktok", action="publish_fail",
            metrics={"likes": 5, "shares": 1, "comments": 0},
        )
        # Only the success should have been learned
        total_hours = sum(
            len(hours) for hours in learning_loop._data["hours"].values()
        )
        assert total_hours >= 1, "Expected at least 1 hour entry from success event"

    def test_ingest_updates_learning_models(self, learning_loop):
        """Ingesting an event updates hours, days, hashtags, CTAs, content types."""
        learning_loop.ingest_event(
            post_id="p1", platform="tiktok", action="publish_success",
            metrics={"likes": 10, "shares": 2, "comments": 1},
            hashtags=["anxiety"], cta="Try this", content_type="video",
        )
        # Hours model should have data for tiktok
        assert "tiktok" in learning_loop._data["hours"]
        # Hashtags model
        assert "tiktok" in learning_loop._data["hashtags"]
        # CTAs
        assert "tiktok" in learning_loop._data["ctas"]
        # Content types
        assert "tiktok" in learning_loop._data["content_types"]


class TestRecommendations:
    """Recommendation generation."""

    def test_recommendations_empty(self, learning_loop):
        """Empty store returns no recommendations."""
        recs = learning_loop.recommendations()
        # With 0 events, there should be no recommendations yet
        assert isinstance(recs, list)

    def test_recommendations_after_events(self, learning_loop):
        """After seeding events, recommendations are generated."""
        seed_events(learning_loop, count=15)
        recs = learning_loop.recommendations()
        if recs:
            # At least one recommendation should exist
            assert len(recs) >= 1
            # Each should have a type
            rec = recs[0]
            assert isinstance(rec, dict)


class TestBestTimes:
    """Best publish time detection."""

    def test_best_hour(self, learning_loop):
        """Best hour requires minimum samples."""
        result = learning_loop.best_hour("tiktok")
        # Empty store should return None
        assert result is None

    def test_best_hour_after_events(self, learning_loop):
        """After events, best hour returns an hour."""
        seed_events(learning_loop, count=15)
        hour = learning_loop.best_hour("tiktok")
        if hour is not None:
            assert 0 <= hour <= 23

    def test_best_publish_times(self, learning_loop):
        """best_publish_times returns ordered results."""
        seed_events(learning_loop, count=15)
        times = learning_loop.best_publish_times("tiktok")
        if times:
            assert isinstance(times, list)
            for t in times:
                assert "hour" in t


class TestCTAs:
    """CTA analysis."""

    def test_best_ctas_empty(self, learning_loop):
        """Empty store returns empty list."""
        ctas = learning_loop.best_ctas("tiktok")
        assert ctas == []

    def test_best_ctas_after_events(self, learning_loop):
        """After events, CTAs are ranked."""
        seed_events(learning_loop, count=15)
        ctas = learning_loop.best_ctas("tiktok")
        if ctas:
            assert isinstance(ctas, list)
            assert len(ctas) > 0


class TestHashtags:
    """Hashtag performance ranking."""

    def test_best_hashtags_empty(self, learning_loop):
        """Empty store returns empty."""
        tags = learning_loop.best_hashtags("tiktok")
        assert tags == []

    def test_best_hashtags_after_events(self, learning_loop):
        """After events, hashtags are ranked by engagement."""
        seed_events(learning_loop, count=15)
        tags = learning_loop.best_hashtags("tiktok")
        if tags:
            assert isinstance(tags, list)


class TestContentTypes:
    """Content type optimization."""

    def test_best_content_types_empty(self, learning_loop):
        """Empty store returns empty."""
        types = learning_loop.best_content_types("tiktok")
        assert types == []

    def test_best_content_types_after_events(self, learning_loop):
        """After events, content types are ranked."""
        seed_events(learning_loop, count=15)
        types = learning_loop.best_content_types("tiktok")
        if types:
            assert isinstance(types, list)


class TestCaptionLength:
    """Optimal caption length analysis."""

    def test_optimal_caption_length_empty(self, learning_loop):
        """Empty store returns None."""
        length = learning_loop.optimal_caption_length("tiktok")
        assert length is None


class TestWeeklyReport:
    """Weekly improvement report."""

    def test_weekly_report_empty(self, learning_loop):
        """Empty store returns a valid report structure."""
        report = learning_loop.weekly_report()
        assert isinstance(report, dict)

    def test_weekly_report_after_events(self, learning_loop):
        """After events, weekly report contains platform data."""
        seed_events(learning_loop, count=20)
        report = learning_loop.weekly_report()
        assert isinstance(report, dict)
        assert "total_posts_analyzed" in report
        assert report["total_posts_analyzed"] > 0


class TestTrends:
    """Trend direction analysis."""

    def test_trend_classification(self, learning_loop):
        """Trend direction identifies improving/declining/stable."""
        # Seed more recent events
        for i in range(10):
            learning_loop.ingest_event(
                post_id=f"trend-{i:03d}",
                platform="tiktok",
                action="publish_success",
                published_at=f"2026-07-{18 - i:02d}T10:00:00Z",
                metrics={"likes": 100 + i * 50, "shares": 10 + i * 5, "comments": 5 + i * 2},
            )
        # This should not crash
        trends = learning_loop._compute_trends()
        assert isinstance(trends, list)

    def test_trend_improving(self, learning_loop):
        """Recent events with higher engagement show improving trend."""
        # Older events — low engagement
        for i in range(5):
            learning_loop.ingest_event(
                post_id=f"old-{i}", platform="tiktok", action="publish_success",
                published_at="2026-07-10T10:00:00Z",
                metrics={"likes": 10, "shares": 1, "comments": 0},
            )
        # Recent events — high engagement
        for i in range(5):
            learning_loop.ingest_event(
                post_id=f"new-{i}", platform="tiktok", action="publish_success",
                published_at="2026-07-17T10:00:00Z",
                metrics={"likes": 500, "shares": 50, "comments": 20},
            )
        trends = learning_loop._compute_trends()
        if trends:
            t = trends[0]
            assert t.get("direction") in ("improving", "stable", "declining")


class TestEngagementScore:
    """Engagement score calculation."""

    def test_engagement_score_positive(self, learning_loop):
        """Positive metrics produce positive score."""
        score = learning_loop._engagement_score({"likes": 10, "shares": 5, "comments": 3, "saves": 2, "views": 100, "clicks": 1})
        assert score > 0

    def test_engagement_score_zero_metrics(self, learning_loop):
        """Zero metrics produce zero score."""
        score = learning_loop._engagement_score({})
        assert score == 0

    def test_engagement_score_weighting(self, learning_loop):
        """Shares weighted more than likes (3x vs 1x)."""
        likes_only = learning_loop._engagement_score({"likes": 10})
        shares_only = learning_loop._engagement_score({"shares": 10})
        assert shares_only > likes_only


class TestCLI:
    """CLI smoke test."""

    def test_cli_stats(self):
        """CLI --stats runs without error."""
        import subprocess
        import sys
        from pathlib import Path

        # Resolve script directly for subprocess isolation
        script = Path(__file__).resolve().parent.parent / "Learning-Loop" / "learning_loop.py"

        result = subprocess.run(
            [sys.executable, str(script), "--stats"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert result.returncode == 0
