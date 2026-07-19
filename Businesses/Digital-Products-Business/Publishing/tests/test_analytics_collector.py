"""Tests for Analytics Collector — ingestion, dedup, rollups, export."""

import json
import os
import tempfile
from pathlib import Path
from datetime import datetime, timezone

import pytest


# ── Fixtures ──────────────────────────────────────────────────────────────────────


@pytest.fixture
def analytics(monkeypatch, tmp_path):
    """Create AnalyticsCollector with temp data paths."""
    from analytics_collector import AnalyticsCollector

    collector = AnalyticsCollector()

    # Redirect to temp paths
    collector.store_file = tmp_path / "analytics_store.json"
    collector.publishing_log_dir = tmp_path / "publishing_logs"
    collector.publishing_log_dir.mkdir()
    collector.executor_log_dir = tmp_path / "executor_logs"
    collector.executor_log_dir.mkdir()
    collector.decision_gate_log_dir = tmp_path / "gate_logs"
    collector.decision_gate_log_dir.mkdir()
    collector.events_log = tmp_path / "events.jsonl"
    collector.events_log.write_text("", encoding="utf-8")

    collector.store = {"events": [], "sources": {}}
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
        result = analytics.ingest_event(
            post_id="post-001",
            platform="tiktok",
            action="publish_success",
            timestamp="2026-07-18T10:00:00Z",
        )
        assert result is True
        assert len(analytics.store["events"]) == 1

    def test_ingest_from_jsonl(self, analytics, tmp_path):
        """Ingest from a publishing JSONL file."""
        log_file = make_publishing_log(tmp_path)
        count = analytics._ingest_jsonl(str(log_file))
        assert count >= 3
        assert len(analytics.store["events"]) >= 3

    def test_ingest_dedup(self, analytics):
        """Duplicate events are not double-counted."""
        for _ in range(3):
            analytics.ingest_event(
                post_id="post-001",
                platform="tiktok",
                action="publish_success",
                timestamp="2026-07-18T10:00:00Z",
            )
        assert len(analytics.store["events"]) == 1

    def test_ingest_different_events_allowed(self, analytics):
        """Distinct events are not deduped."""
        analytics.ingest_event(
            post_id="post-001", platform="tiktok",
            action="publish_success", timestamp="2026-07-18T10:00:00Z",
        )
        analytics.ingest_event(
            post_id="post-002", platform="instagram",
            action="publish_success", timestamp="2026-07-18T11:00:00Z",
        )
        assert len(analytics.store["events"]) == 2

    def test_ingest_all_no_sources(self, analytics):
        """ingest_all runs without error when no log files exist."""
        try:
            analytics.ingest_all()
        except Exception as e:
            pytest.fail(f"ingest_all raised unexpected exception: {e}")

    def test_normalize_event_keys(self, analytics):
        """Events with alternative key names are normalized."""
        raw = {"postId": "p1", "time": "2026-07-18T10:00:00Z", "level": "published", "platform": "tiktok"}
        normalized = analytics._normalize_event(raw)
        assert normalized.get("post_id") == "p1"
        assert normalized.get("timestamp") == "2026-07-18T10:00:00Z"

    def test_normalize_removes_invalid(self, analytics):
        """Missing post_id or timestamp returns None."""
        raw = {"platform": "tiktok"}
        result = analytics._normalize_event(raw)
        assert result is None


class TestQueries:
    """Query methods for analytics data."""

    def test_summary_after_events(self, analytics):
        """Summary returns counts after events are ingested."""
        analytics.ingest_event(post_id="p1", platform="tiktok", action="publish_success", timestamp="2026-07-18T10:00:00Z")
        analytics.ingest_event(post_id="p2", platform="instagram", action="publish_fail", timestamp="2026-07-18T11:00:00Z")
        summary = analytics.summary()
        assert summary.get("total_events", 0) >= 2

    def test_by_platform(self, analytics):
        """by_platform returns per-platform breakdown."""
        analytics.ingest_event(post_id="p1", platform="tiktok", action="publish_success", timestamp="2026-07-18T10:00:00Z")
        analytics.ingest_event(post_id="p2", platform="tiktok", action="publish_success", timestamp="2026-07-18T11:00:00Z")
        analytics.ingest_event(post_id="p3", platform="instagram", action="publish_success", timestamp="2026-07-18T12:00:00Z")
        by_plat = analytics.by_platform()
        assert "tiktok" in by_plat
        assert by_plat["tiktok"]["total"] >= 2
        assert by_plat["instagram"]["total"] >= 1

    def test_by_date(self, analytics):
        """by_date returns events grouped by date."""
        analytics.ingest_event(post_id="p1", platform="tiktok", action="publish_success", timestamp="2026-07-18T10:00:00Z")
        by_date = analytics.by_date()
        assert len(by_date) > 0

    def test_posts_by_platform(self, analytics):
        """posts_by_platform returns post IDs per platform."""
        analytics.ingest_event(post_id="p1", platform="tiktok", action="publish_success", timestamp="2026-07-18T10:00:00Z")
        posts = analytics.posts_by_platform("tiktok")
        assert "p1" in posts


class TestExport:
    """CSV and JSON export."""

    def test_export_csv(self, analytics, tmp_path):
        """Export to CSV returns a non-empty string or file."""
        analytics.ingest_event(post_id="p1", platform="tiktok", action="publish_success", timestamp="2026-07-18T10:00:00Z")
        csv_path = tmp_path / "export.csv"
        result = analytics.export_csv(str(csv_path))
        assert result is True
        assert csv_path.exists()
        assert csv_path.stat().st_size > 0

    def test_export_json(self, analytics, tmp_path):
        """Export to JSON returns a valid file."""
        analytics.ingest_event(post_id="p1", platform="tiktok", action="publish_success", timestamp="2026-07-18T10:00:00Z")
        json_path = tmp_path / "export.json"
        result = analytics.export_json(str(json_path))
        assert result is True
        assert json_path.exists()
        data = json.loads(json_path.read_text(encoding="utf-8"))
        assert "events" in data


class TestSampleData:
    """Work directly with sample data."""

    def test_sample_event_structure(self, analytics):
        """Sample events have required fields."""
        analytics.ingest_event(
            post_id="sample-001",
            platform="youtube",
            action="publish_success",
            timestamp="2026-07-18T14:00:00Z",
            likes=42,
            shares=10,
            comments=5,
        )
        events = analytics.store["events"]
        assert len(events) == 1
        ev = events[0]
        assert ev["post_id"] == "sample-001"
        assert ev["platform"] == "youtube"
        assert ev["likes"] == 42


class TestCLI:
    """CLI smoke test."""

    def test_cli_summary(self):
        """CLI --summary runs without error."""
        import subprocess, sys

        result = subprocess.run(
            [sys.executable, "-m", "analytics_collector", "--summary"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        # Should complete (even if output is empty for fresh run)
        assert result.returncode == 0
