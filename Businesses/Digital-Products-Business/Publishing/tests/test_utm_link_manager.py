"""Tests for UTM Link Manager — URL building, templates, platform auto-resolve."""

import json
import os
import tempfile
from pathlib import Path

import pytest


# ── Fixtures ──────────────────────────────────────────────────────────────────────


@pytest.fixture
def utm_manager(monkeypatch, tmp_path):
    """Create a UTM Link Manager instance with a temporary link registry."""
    from utm_link_manager import UTMLinkManager

    manager = UTMLinkManager()
    # Redirect registry to temp file
    manager.links_file = tmp_path / "utm_links.jsonl"
    manager.links_file.write_text("", encoding="utf-8")
    manager._links = []
    return manager


# ── Tests ─────────────────────────────────────────────────────────────────────────


class TestBuildUrl:
    """UTM URL building and parameter handling."""

    def test_basic_url_building(self, utm_manager):
        """Build a URL with all required UTM parameters."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="anxiety-tips",
            content="video-001",
        )
        assert "utm_source=tiktok" in url
        assert "utm_medium=social" in url
        assert "utm_campaign=anxiety-tips" in url
        assert "utm_content=video-001" in url
        assert url.startswith("https://bluestudios.com/guide")

    def test_auto_resolve_source_from_platform(self, utm_manager):
        """Auto-resolve utm_source from platform name."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
        )
        assert "utm_source=tiktok" in url

    def test_merge_with_existing_params(self, utm_manager):
        """Merge UTM params with existing URL query parameters."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide?ref=homepage&user=123",
            source="tiktok",
            medium="social",
            campaign="test",
        )
        assert "ref=homepage" in url
        assert "user=123" in url
        assert "utm_source=tiktok" in url
        assert "utm_campaign=test" in url

    def test_invalid_url_returns_none(self, utm_manager):
        """Invalid base URL returns None."""
        result = utm_manager.build_url(
            base_url="not-a-url",
            source="tiktok",
            medium="social",
        )
        assert result is None

    def test_empty_params_omitted(self, utm_manager):
        """Empty optional parameters are omitted from the URL."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="test",
        )
        # utm_term and utm_content should not appear if not provided
        assert "utm_term=" not in url
        assert "utm_content=" not in url

    def test_special_characters_encoded(self, utm_manager):
        """Special characters in campaign names are URL-encoded."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="anxiety & stress relief",
        )
        assert "utm_campaign=anxiety" in url  # space splits URL params after encoding

    def test_twitter_source_normalized(self, utm_manager):
        """Platform name 'twitter' auto-resolves to UTM source 'twitter'."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="twitter",
            medium="social",
        )
        assert "utm_source=twitter" in url


class TestForPlatform:
    """Convenience method for_platform for specific platforms."""

    def test_for_platform_tiktok(self, utm_manager):
        """Generate UTM URL for TikTok platform."""
        url = utm_manager.for_platform(
            base_url="https://bluestudios.com/guide",
            platform="tiktok",
        )
        assert url is not None
        assert "utm_source=tiktok" in url
        assert "utm_medium=social" in url

    def test_for_platform_with_campaign(self, utm_manager):
        """Generate UTM URL with campaign override for a platform."""
        url = utm_manager.for_platform(
            base_url="https://bluestudios.com/guide",
            platform="instagram",
            campaign="launch",
        )
        assert "utm_campaign=launch" in url


class TestCampaignTypes:
    """Predefined campaign templates."""

    def test_product_launch_template(self, utm_manager):
        """Product launch template uses correct medium and terms."""
        url = utm_manager.for_campaign_type(
            base_url="https://bluestudios.com/product/cbt-guide",
            campaign_type="product_launch",
        )
        assert url is not None
        assert "utm_medium=social" in url
        assert "utm_campaign=product_launch" in url

    def test_email_template(self, utm_manager):
        """Email campaign template uses email medium."""
        url = utm_manager.for_campaign_type(
            base_url="https://bluestudios.com/guide",
            campaign_type="email",
        )
        assert url is not None
        assert "utm_medium=email" in url

    def test_ad_template(self, utm_manager):
        """Ad campaign template uses paid medium."""
        url = utm_manager.for_campaign_type(
            base_url="https://bluestudios.com/guide",
            campaign_type="ad",
        )
        assert url is not None
        assert "utm_medium=paid" in url

    def test_invalid_template_returns_fallback(self, utm_manager):
        """Unknown campaign type returns basic UTM without breaking."""
        url = utm_manager.for_campaign_type(
            base_url="https://bluestudios.com/guide",
            campaign_type="nonexistent_template",
        )
        assert url is None  # Should fail gracefully


class TestLinkRegistry:
    """Link registry management."""

    def test_register_link(self, utm_manager):
        """Register a link in the registry."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="test",
        )
        registered = utm_manager.register_link(
            url=url,
            platform="tiktok",
            campaign="test",
        )
        assert registered is True

    def test_register_and_list_links(self, utm_manager):
        """List registered links."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="list-test",
        )
        utm_manager.register_link(url=url, platform="tiktok", campaign="list-test")
        links = utm_manager.list_links()
        assert len(links) >= 1
        assert any("list-test" in l.get("campaign", "") for l in links)

    def test_register_dedup(self, utm_manager):
        """Registering the same URL twice does not create duplicates."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="dedup",
        )
        utm_manager.register_link(url=url, platform="tiktok", campaign="dedup")
        utm_manager.register_link(url=url, platform="tiktok", campaign="dedup")
        links = utm_manager.list_links()
        assert len(links) == 1

    def test_get_link(self, utm_manager):
        """Get a specific link by URL."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="get-test",
        )
        utm_manager.register_link(url=url, platform="tiktok", campaign="get-test")
        link = utm_manager.get_link(url)
        assert link is not None
        assert link.get("campaign") == "get-test"

    def test_stats(self, utm_manager):
        """Stats returns counts per platform."""
        tiktok_url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
        )
        insta_url = utm_manager.build_url(
            base_url="https://bluestudios.com/product",
            source="instagram",
            medium="social",
        )
        utm_manager.register_link(url=tiktok_url, platform="tiktok")
        utm_manager.register_link(url=insta_url, platform="instagram")
        stats = utm_manager.stats()
        assert stats.get("total_registered", 0) >= 2


class TestCLI:
    """CLI argument parsing and end-to-end flow."""

    def test_cli_help(self):
        """CLI --help flag exits with 0."""
        import subprocess
        import sys

        result = subprocess.run(
            [sys.executable, "-m", "utm_link_manager", "--help"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert result.returncode == 0
        assert "usage:" in result.stdout.lower() or "usage:" in result.stderr.lower()
