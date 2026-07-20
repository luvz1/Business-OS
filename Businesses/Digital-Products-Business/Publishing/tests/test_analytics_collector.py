"""Tests for Analytics Collector — ingestion, dedup, rollups, export."""

import json
import os
from pathlib import Path
from datetime import datetime, timezone

import pytest


# ── Fixtures ──────────────────────────────────────────────────────────────────────


@pytest.fixture
def analytics(monkeypatch, tmp_path):
    """Create AnalyticsCollector with temp data paths."""
    from analytics_collector import AnalyticsCollector

    # Redirect to temp paths
    store_path = tmp_path / "analytics_store.json"
    events_log = tmp_path / "events.jsonl"
    events_log.write_text("", encoding="utf-8")
    monkeypatch.setattr("analytics_collector.EVENTS_LOG", events_log)

    collector = AnalyticsCollector(store_path=store_path)
    return collector


def make_publishing_log(tmp_path):
    """Create a sample publishing JSONL log."""
    log_dir = tmp_path / "publishing_logs"
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / "publishing-bridge-2026-07-18.jsonl"
    events = [
        {"post_id": "post-001", "timestamp": "2026-07-18T10:00:00Z", "status": "published", "platform": "tiktok"},
        {"post_id": "post-002", "timestamp": "2026-07-18T10:05:00Z", "status": "published", "platform": "instagram"},
        {"post_id": "post-003", "timestamp": "2026-07-18T10:10:00Z", "status": "failed", "platform": "pinterest"},
    ]
    log_file.write_text(
        "\n".join(json.dumps(e) for e in events),
        encoding="utf-8",
    )
    return log_file


# ── Tests ─────────────────────────────────────────────────────────────────────────


class TestIngestion:
    """Single-source and multi-source ingestion."""

    def test_ingest_single_event(self, analytics):
        """Ingest a single event."""
        analytics.ingest_single_event(
            post_id="post-001",
            platform="tiktok",
            action="publish_success",
        )
        assert len(analytics._store["records"]) == 1
        assert analytics._store["records"][0]["post_id"] == "post-001"

    def test_ingest_from_jsonl(self, analytics, tmp_path):
        """Ingest from a publishing JSONL file."""
        log_file = make_publishing_log(tmp_path)
        count = analytics._ingest_jsonl(log_file, source="test")
        assert count >= 3
        assert len(analytics._store["records"]) >= 3

    def test_ingest_no_dedup(self, analytics):
        """Identical events create separate records (no dedup by default)."""
        for _ in range(3):
            analytics.ingest_single_event(
                post_id="post-001",
                platform="tiktok",
                action="publish_success",
            )
        assert len(analytics._store["records"]) == 3

    def test_ingest_different_events_allowed(self, analytics):
        """Distinct events are not deduped."""
        analytics.ingest_single_event(
            post_id="post-001", platform="tiktok",
            action="publish_success",
        )
        analytics.ingest_single_event(
            post_id="post-002", platform="instagram",
            action="publish_success",
        )
        assert len(analytics._store["records"]) == 2

    def test_ingest_all_no_sources(self, analytics):
        """ingest_all runs without error when no log files exist."""
        try:
            analytics.ingest_all()
        except Exception as e:
            pytest.fail(f"ingest_all raised unexpected exception: {e}")

    def test_normalize_event_keys(self, analytics):
        """Events with alternative key names are normalized."""
        raw = {"postId": "p1", "time": "2026-07-18T10:00:00Z", "level": "published", "platform": "tiktok"}
        normalized = analytics._normalize_event(raw, source="test")
        assert normalized.get("post_id") == "p1"
        assert normalized.get("timestamp") == "2026-07-18T10:00:00Z"

    def test_normalize_returns_dict(self, analytics):
        """Missing post_id or timestamp still returns a dict."""
        raw = {"platform": "tiktok"}
        result = analytics._normalize_event(raw, source="test")
        assert isinstance(result, dict)


class TestQueries:
    """Query methods for analytics data."""

    def test_summary_after_events(self, analytics):
        """Summary returns counts after events are ingested."""
        analytics.ingest_single_event(post_id="p1", platform="tiktok", action="publish_success")
        analytics.ingest_single_event(post_id="p2", platform="instagram", action="publish_fail")
        summary = analytics.summary()
        assert summary.get("total_posts", 0) >= 2

    def test_by_platform(self, analytics):
        """by_platform returns per-platform breakdown."""
        analytics.ingest_single_event(post_id="p1", platform="tiktok", action="publish_success")
        analytics.ingest_single_event(post_id="p2", platform="tiktok", action="publish_success")
        analytics.ingest_single_event(post_id="p3", platform="instagram", action="publish_success")
        by_plat = analytics.by_platform()
        assert "tiktok" in by_plat
        assert by_plat["tiktok"]["total"] >= 2
        assert by_plat["instagram"]["total"] >= 1

    def test_by_date(self, analytics):
        """by_date returns events grouped by date."""
        analytics.ingest_single_event(post_id="p1", platform="tiktok", action="publish_success")
        by_date = analytics.by_date(days=14)
        assert isinstance(by_date, list)

    def test_posts_by_platform(self, analytics):
        """posts_by_platform returns post records per platform."""
        analytics.ingest_single_event(post_id="p1", platform="tiktok", action="publish_success")
        posts = analytics.posts_by_platform("tiktok")
        assert len(posts) >= 1
        assert posts[0]["post_id"] == "p1"


class TestExport:
    """CSV and JSON export."""

    def test_export_csv(self, analytics, tmp_path):
        """Export to CSV creates a file."""
        analytics.ingest_single_event(post_id="p1", platform="tiktok", action="publish_success")
        csv_path = tmp_path / "export.csv"
        result = analytics.export_csv(csv_path)
        assert result is not None
        assert csv_path.exists()
        assert csv_path.stat().st_size > 0

    def test_export_json(self, analytics, tmp_path):
        """Export to JSON creates a valid file."""
        analytics.ingest_single_event(post_id="p1", platform="tiktok", action="publish_success")
        json_path = tmp_path / "export.json"
        result = analytics.export_json(json_path)
        assert result is not None
        assert json_path.exists()
        data = json.loads(json_path.read_text(encoding="utf-8"))
        assert "records" in data


class TestSampleData:
    """Work directly with sample data."""

    def test_sample_event_structure(self, analytics):
        """Sample events have required fields."""
        analytics.ingest_single_event(
            post_id="sample-001",
            platform="youtube",
            action="publish_success",
            details={"likes": 42, "shares": 10, "comments": 5},
        )
        records = analytics._store["records"]
        assert len(records) == 1
        ev = records[0]
        assert ev["post_id"] == "sample-001"
        assert ev["platform"] == "youtube"


class TestCLI:
    """CLI smoke test."""

    def test_cli_summary(self):
        """CLI --summary runs without error."""
        import subprocess
        import sys
        from pathlib import Path

        script = Path(__file__).resolve().parent.parent / "Analytics-Collector" / "analytics_collector.py"

        result = subprocess.run(
            [sys.executable, str(script), "--summary"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        # Should complete (even if output is empty for fresh run)
        assert result.returncode == 0
