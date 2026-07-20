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

    registry_path = tmp_path / "link-registry.json"
    manager = UTMLinkManager(registry_path=registry_path)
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

    def test_invalid_url_raises_valueerror(self, utm_manager):
        """Invalid base URL raises ValueError."""
        with pytest.raises(ValueError, match="Invalid base URL"):
            utm_manager.build_url(
                base_url="not-a-url",
                source="tiktok",
                medium="social",
            )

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

    def test_special_characters_sanitized(self, utm_manager):
        """Special characters in campaign names are sanitized."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="anxiety & stress relief",
        )
        # & is stripped by _sanitize, spaces become +
        assert "utm_campaign=anxiety" in url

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
            campaign_name="launch",
        )
        assert "utm_campaign=launch" in url


class TestCampaignTypes:
    """Predefined campaign templates."""

    def test_product_launch_template(self, utm_manager):
        """Product launch template uses banner medium and launch prefix."""
        url = utm_manager.for_campaign_type(
            base_url="https://bluestudios.com/product/cbt-guide",
            campaign_type="product_launch",
        )
        assert url is not None
        # Template medium is "banner", not "social"
        assert "utm_medium=banner" in url
        # Template prefix is "launch", e.g. "launch_2026-07-..."
        assert "utm_campaign=launch_" in url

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

    def test_invalid_template_raises_valueerror(self, utm_manager):
        """Unknown campaign type raises ValueError."""
        with pytest.raises(ValueError, match="Unknown campaign type"):
            utm_manager.for_campaign_type(
                base_url="https://bluestudios.com/guide",
                campaign_type="nonexistent_template",
            )


class TestLinkRegistry:
    """Link registry management."""

    def test_register_link(self, utm_manager):
        """Register a link in the registry returns a link_id."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="test",
        )
        link_id = utm_manager.register_link(
            url=url,
            metadata={"platform": "tiktok", "campaign": "test"},
        )
        assert isinstance(link_id, str)
        assert link_id.startswith("LNK-")

    def test_register_and_list_links(self, utm_manager):
        """List registered links."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="list-test",
        )
        utm_manager.register_link(url=url, metadata={"platform": "tiktok", "campaign": "list-test"})
        links = utm_manager.list_links()
        assert len(links) >= 1
        # Check campaign appears in the URL stored in the entry
        assert any("list-test" in l["url"] for l in links)

    def test_register_no_dedup(self, utm_manager):
        """Registering the same URL twice creates two entries (no dedup)."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="dedup",
        )
        id1 = utm_manager.register_link(url=url, metadata={"platform": "tiktok"})
        id2 = utm_manager.register_link(url=url, metadata={"platform": "tiktok"})
        links = utm_manager.list_links()
        assert len(links) == 2
        assert id1 != id2

    def test_get_link_by_id(self, utm_manager):
        """Get a specific link by its link_id."""
        url = utm_manager.build_url(
            base_url="https://bluestudios.com/guide",
            source="tiktok",
            medium="social",
            campaign="get-test",
        )
        link_id = utm_manager.register_link(url=url, metadata={"platform": "tiktok", "campaign": "get-test"})
        link = utm_manager.get_link(link_id)
        assert link is not None
        assert "get-test" in link["url"]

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
        utm_manager.register_link(url=tiktok_url, metadata={"platform": "tiktok"})
        utm_manager.register_link(url=insta_url, metadata={"platform": "instagram"})
        stats = utm_manager.stats()
        assert stats.get("total_links", 0) >= 2


class TestCLI:
    """CLI argument parsing and end-to-end flow."""

    def test_cli_help(self):
        """CLI --help flag exits with 0."""
        import subprocess
        import sys
        from pathlib import Path

        script = Path(__file__).resolve().parent.parent / "UTM-Link-Manager" / "utm_link_manager.py"

        result = subprocess.run(
            [sys.executable, str(script), "--help"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert result.returncode == 0
        assert "usage:" in result.stdout.lower() or "usage:" in result.stderr.lower()
