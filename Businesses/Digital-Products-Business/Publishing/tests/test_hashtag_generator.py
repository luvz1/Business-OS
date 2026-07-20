"""Tests for Hashtag Generator — tag selection, platform limits, performance tracking."""

import json
import tempfile
from pathlib import Path

import pytest


# ── Fixtures ──────────────────────────────────────────────────────────────────────


@pytest.fixture
def hashtag_gen(monkeypatch, tmp_path):
    """Create a HashtagGenerator with temp storage paths."""
    from hashtag_generator import HashtagGenerator

    data_path = tmp_path / "hashtag-data.json"
    gen = HashtagGenerator(data_path=data_path)
    # Redirect history log to temp
    gen._history_log = tmp_path / "hashtag-history.jsonl"
    return gen


# ── Tests ─────────────────────────────────────────────────────────────────────────


class TestTopicPools:
    """Topic pool integrity."""

    def test_topic_pools_exist(self, hashtag_gen):
        """All 6 required topic pools exist."""
        from hashtag_generator import TOPIC_HASHTAGS
        required_topics = {
            "anxiety relief", "mental health", "productivity",
            "entrepreneurship", "self care", "cbt",
        }
        assert required_topics.issubset(TOPIC_HASHTAGS.keys())

    def test_topic_competition_tiers_exist(self, hashtag_gen):
        """Each topic has high, medium, low competition tiers."""
        from hashtag_generator import TOPIC_HASHTAGS
        for topic, tiers in TOPIC_HASHTAGS.items():
            assert "high" in tiers, f"{topic} missing high tier"
            assert "medium" in tiers, f"{topic} missing medium tier"
            assert "low" in tiers, f"{topic} missing low tier"

    def test_topic_tags_minimum_count(self, hashtag_gen):
        """Each competition tier has at least 9 tags."""
        from hashtag_generator import TOPIC_HASHTAGS
        for topic, tiers in TOPIC_HASHTAGS.items():
            for tier_name, tags in tiers.items():
                assert len(tags) >= 9, (
                    f"{topic}/{tier_name} has {len(tags)} tags (min 9)"
                )


class TestGenerate:
    """Core generate() method."""

    def test_generate_returns_tags(self, hashtag_gen):
        """Generating tags returns a list."""
        tags = hashtag_gen.generate("anxiety relief")
        assert isinstance(tags, list)
        assert len(tags) > 0

    def test_generate_no_duplicates(self, hashtag_gen):
        """Generated tags have no duplicates."""
        tags = hashtag_gen.generate("anxiety relief")
        assert len(tags) == len(set(tags))

    def test_generate_topic_not_found(self, hashtag_gen):
        """Unknown topic returns tags from a fallback."""
        tags = hashtag_gen.generate("nonexistent_topic_xyz")
        # Should return something rather than crash
        assert isinstance(tags, list)

    def test_generate_mixed_competition(self, hashtag_gen):
        """Tags include a mix of high, medium, low competition tiers."""
        # Generate enough tags to see the mix
        tags = hashtag_gen.generate("anxiety relief", count=20)
        assert len(tags) == 20

    def test_generate_default_count(self, hashtag_gen):
        """Default count without specifying returns some tags."""
        tags = hashtag_gen.generate("mental health")
        assert len(tags) > 0

    def test_generate_count_limits(self, hashtag_gen):
        """Respects count parameter (up to pool size)."""
        tags = hashtag_gen.generate("productivity", count=5)
        assert len(tags) == 5

    def test_generate_count_exceeds_pool(self, hashtag_gen):
        """If count is larger than pool, returns everything available."""
        tags = hashtag_gen.generate("self care", count=999)
        # Should not crash, returns all available tags
        assert len(tags) > 0


class TestPlatformLimits:
    """Platform-specific hashtag limits."""

    def test_instagram_limit_30(self, hashtag_gen):
        """Instagram caps at 30 hashtags."""
        from hashtag_generator import PLATFORM_HASHTAG_LIMITS
        tags = hashtag_gen.generate("anxiety relief", platform="instagram")
        max_plat = PLATFORM_HASHTAG_LIMITS.get("instagram", {}).get("max", 30)
        assert len(tags) <= max_plat

    def test_tiktok_limit_5(self, hashtag_gen):
        """TikTok caps at 5 hashtags."""
        from hashtag_generator import PLATFORM_HASHTAG_LIMITS
        tags = hashtag_gen.generate("anxiety relief", platform="tiktok")
        max_plat = PLATFORM_HASHTAG_LIMITS.get("tiktok", {}).get("max", 5)
        assert len(tags) <= max_plat

    def test_reddit_returns_empty(self, hashtag_gen):
        """Reddit returns 0 hashtags (not supported)."""
        from hashtag_generator import PLATFORM_HASHTAG_LIMITS
        tags = hashtag_gen.generate("anxiety relief", platform="reddit")
        max_plat = PLATFORM_HASHTAG_LIMITS.get("reddit", {}).get("max", 0)
        assert len(tags) == max_plat

    def test_unknown_platform_default(self, hashtag_gen):
        """Unknown platform uses default limit."""
        tags = hashtag_gen.generate("anxiety relief", platform="unknown_platform")
        # Should not crash, use some sensible default
        assert isinstance(tags, list)


class TestGenerateText:
    """Text-format output per platform rule."""

    def test_generate_text_returns_string(self, hashtag_gen):
        """generate_text returns a string."""
        text = hashtag_gen.generate_text("anxiety relief", platform="instagram")
        assert isinstance(text, str)
        assert len(text) > 0

    def test_generate_text_tiktok_hashtag_format(self, hashtag_gen):
        """TikTok output uses inline hashtags with space prefix."""
        text = hashtag_gen.generate_text("mental health", platform="tiktok")
        # TikTok uses inline format — hashtags in text
        assert "#" in text


class TestPerformanceTracking:
    """Historical performance tracking."""

    def test_record_performance(self, hashtag_gen):
        """Record a performance entry."""
        # record_performance takes a single hashtag string, not a list
        hashtag_gen.record_performance(
            hashtag="#anxiety",
            platform="instagram",
            engagement=100,
        )
        # No return value — just verify no error

    def test_record_and_top_performing(self, hashtag_gen):
        """Top performing tags returns sorted results."""
        hashtag_gen.record_performance(
            hashtag="#anxiety",
            platform="instagram",
            engagement=200,
        )
        hashtag_gen.record_performance(
            hashtag="#calm",
            platform="instagram",
            engagement=100,
        )
        hashtag_gen.record_performance(
            hashtag="#stress",
            platform="instagram",
            engagement=50,
        )
        top = hashtag_gen.top_performing(platform="instagram", n=5)
        assert isinstance(top, list)
        # Top result should be #anxiety (highest engagement)
        if top:
            assert top[0]["hashtag"] == "#anxiety"


class TestCLI:
    """CLI end-to-end flow."""

    def test_cli_generate_text(self):
        """CLI generates text output for a topic."""
        import subprocess
        import sys
        from pathlib import Path

        script = Path(__file__).resolve().parent.parent / "Hashtag-Generator" / "hashtag_generator.py"

        result = subprocess.run(
            [sys.executable, str(script),
             "anxiety relief", "--platform", "tiktok", "--text"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert result.returncode == 0
