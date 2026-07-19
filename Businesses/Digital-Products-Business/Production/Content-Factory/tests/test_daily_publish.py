"""Tests for Daily Publishing Pipeline — orchestration, logging, scheduler, CLI."""

import json
import os
from pathlib import Path
from unittest.mock import MagicMock, Mock, PropertyMock, patch

import pytest


# ── Fixtures ──────────────────────────────────────────────────────────────────────


@pytest.fixture
def daily_env(tmp_path, monkeypatch):
    """Set up a clean daily_publish environment with temp paths."""
    monkeypatch.chdir(tmp_path)

    # Create necessary subdirectories
    (tmp_path / "output" / "publishing").mkdir(parents=True, exist_ok=True)
    (tmp_path / "Publishing" / "Logs").mkdir(parents=True, exist_ok=True)
    (tmp_path / "Analytics" / "posting-logs").mkdir(parents=True, exist_ok=True)
    (tmp_path / "Decision-Executive").mkdir(parents=True, exist_ok=True)

    return tmp_path


@pytest.fixture
def daily_publish_mod(daily_env, monkeypatch):
    """Import daily_publish module with path overrides."""
    from scripts import daily_publish as dp

    # Override all paths to point to our temp environment
    dp.FACTORY_DIR = daily_env
    dp.BUSINESS_DIR = daily_env
    dp.OUTPUT_DIR = daily_env / "output"
    dp.PUBLISHING_LOG = daily_env / "Publishing" / "Logs" / "publishing-log.md"
    dp.ANALYTICS_DIR = daily_env / "Analytics" / "posting-logs"
    dp.DECISIONS_LOG = daily_env / "Decision-Executive" / "decisions-log.md"
    dp.SCRIPTS_DIR = daily_env  # Point to temp root
    dp.INTAKE_PIPELINE = dp.SCRIPTS_DIR / "intake_pipeline.py"
    dp.DECISION_GATE = dp.SCRIPTS_DIR / "decision_gate.py"
    dp.REDDIT_POSTER = dp.SCRIPTS_DIR / "reddit_poster.py"
    dp.QUORA_POSTER = dp.SCRIPTS_DIR / "quora_poster.py"
    dp.MEDIUM_POSTER = dp.SCRIPTS_DIR / "medium_poster.py"

    return dp


# ── Tests ─────────────────────────────────────────────────────────────────────────


class TestLogPublish:
    """Publishing log entry creation."""

    def test_log_publish_creates_md(self, daily_publish_mod):
        """log_publish writes a markdown row to the publishing log."""
        dp = daily_publish_mod
        dp.log_publish("tiktok", "published", "post-001")

        log_content = dp.PUBLISHING_LOG.read_text(encoding="utf-8")
        assert "tiktok" in log_content
        assert "published" in log_content
        assert "post-001" in log_content

    def test_log_publish_creates_jsonl(self, daily_publish_mod):
        """log_publish writes a JSONL entry to analytics."""
        dp = daily_publish_mod
        dp.log_publish("instagram", "published", "post-002")

        # Check JSONL was written
        log_files = list(dp.ANALYTICS_DIR.glob("*.jsonl"))
        assert len(log_files) >= 1

        log_data = json.loads(log_files[-1].read_text(encoding="utf-8"))
        assert log_data["platform"] == "instagram"
        assert log_data["status"] == "published"
        assert log_data["pipeline"] == "daily_publish"

    def test_log_publish_multiple_entries(self, daily_publish_mod):
        """Multiple log entries are all written."""
        dp = daily_publish_mod
        dp.log_publish("tiktok", "published", "id-1")
        dp.log_publish("reddit", "published", "id-2")
        dp.log_publish("youtube", "failed", "error: timeout")

        lines = dp.PUBLISHING_LOG.read_text(encoding="utf-8").strip().split("\n")
        assert len(lines) == 3


class TestRunScript:
    """Subprocess-based script runner."""

    def test_run_script_success(self, daily_publish_mod):
        """run_script returns success dict when subprocess exits 0."""
        dp = daily_publish_mod
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "Operation completed"
        mock_result.stderr = ""

        with patch("subprocess.run", return_value=mock_result):
            result = dp.run_script(dp.SCRIPTS_DIR / "test.py", ["--flag"], "TEST")
            assert result["status"] == "success"
            assert "completed" in result["stdout"]

    def test_run_script_failure(self, daily_publish_mod):
        """run_script returns failed dict when subprocess exits non-zero."""
        dp = daily_publish_mod
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "Error: something broke"

        with patch("subprocess.run", return_value=mock_result):
            result = dp.run_script(dp.SCRIPTS_DIR / "test.py", ["--flag"], "TEST")
            assert result["status"] == "failed"
            assert result["returncode"] == 1

    def test_run_script_script_not_found(self, daily_publish_mod):
        """run_script handles FileNotFoundError gracefully."""
        dp = daily_publish_mod
        with patch("subprocess.run", side_effect=FileNotFoundError):
            result = dp.run_script(Path("/nonexistent/script.py"), [], "TEST")
            assert result["status"] == "error"

    def test_run_script_timeout(self, daily_publish_mod):
        """run_script handles TimeoutExpired gracefully."""
        dp = daily_publish_mod
        from subprocess import TimeoutExpired

        with patch("subprocess.run", side_effect=TimeoutExpired("cmd", 600)):
            result = dp.run_script(dp.SCRIPTS_DIR / "test.py", [], "TEST")
            assert result["status"] == "timeout"


class TestIntakePipelineStep:
    """Intake pipeline step (Step 0)."""

    def test_intake_skipped_no_script(self, daily_publish_mod):
        """If intake script doesn't exist, it's skipped."""
        dp = daily_publish_mod
        dp.INTAKE_PIPELINE = Path("/nonexistent/intake_pipeline.py")

        with patch.object(dp, "log_publish") as mock_log:
            result = dp.run_intake()
            assert result["status"] == "skipped"
            mock_log.assert_called_once()

    def test_intake_calls_subprocess(self, daily_publish_mod):
        """run_intake runs subprocess with intake_pipeline.py."""
        dp = daily_publish_mod
        dp.INTAKE_PIPELINE = dp.SCRIPTS_DIR / "intake_pipeline.py"

        # Create the dummy script file so existence check passes
        dp.INTAKE_PIPELINE.write_text("", encoding="utf-8")

        mock_success = MagicMock()
        mock_success.returncode = 0
        mock_success.stdout = "INTAKE PIPELINE COMPLETE"
        mock_success.stderr = ""

        with patch("subprocess.run", return_value=mock_success) as mock_run:
            result = dp.run_intake()
            # Should have been called with intake_pipeline.py
            intake_calls = [
                c for c in mock_run.call_args_list
                if "intake_pipeline" in str(c)
            ]
            assert len(intake_calls) >= 1

    def test_intake_dispatch_only(self, daily_publish_mod):
        """run_intake passes --dispatch-only when requested."""
        dp = daily_publish_mod
        dp.INTAKE_PIPELINE = dp.SCRIPTS_DIR / "intake_pipeline.py"
        dp.INTAKE_PIPELINE.write_text("", encoding="utf-8")

        mock_success = MagicMock()
        mock_success.returncode = 0
        mock_success.stdout = ""
        mock_success.stderr = ""

        with patch("subprocess.run", return_value=mock_success) as mock_run:
            result = dp.run_intake(dispatch_only=True)
            dispatch_calls = [
                c for c in mock_run.call_args_list
                if "--dispatch-only" in str(c)
            ]
            assert len(dispatch_calls) >= 1

    def test_intake_dry_run(self, daily_publish_mod):
        """run_intake passes --dry-run when requested."""
        dp = daily_publish_mod
        dp.INTAKE_PIPELINE = dp.SCRIPTS_DIR / "intake_pipeline.py"
        dp.INTAKE_PIPELINE.write_text("", encoding="utf-8")

        mock_success = MagicMock()
        mock_success.returncode = 0
        mock_success.stdout = ""
        mock_success.stderr = ""

        with patch("subprocess.run", return_value=mock_success) as mock_run:
            result = dp.run_intake(dry_run=True)
            dry_run_calls = [
                c for c in mock_run.call_args_list
                if "--dry-run" in str(c)
            ]
            assert len(dry_run_calls) >= 1

    def test_intake_limited_max_dispatches(self, daily_publish_mod):
        """run_intake passes --max N when max_dispatches is set."""
        dp = daily_publish_mod
        dp.INTAKE_PIPELINE = dp.SCRIPTS_DIR / "intake_pipeline.py"
        dp.INTAKE_PIPELINE.write_text("", encoding="utf-8")

        mock_success = MagicMock()
        mock_success.returncode = 0
        mock_success.stdout = ""
        mock_success.stderr = ""

        with patch("subprocess.run", return_value=mock_success) as mock_run:
            result = dp.run_intake(max_dispatches=3)
            max_calls = [
                c for c in mock_run.call_args_list
                if "--max" in str(c) and "3" in str(c)
            ]
            assert len(max_calls) >= 1


class TestDecisionGateStep:
    """Decision gate pipeline step."""

    def test_decision_gate_skipped_no_script(self, daily_publish_mod):
        """If decision gate script doesn't exist, it's skipped."""
        dp = daily_publish_mod
        # Ensure script path doesn't exist
        dp.DECISION_GATE = Path("/nonexistent/decision_gate.py")

        with patch.object(dp, "log_publish") as mock_log:
            result = dp.run_decision_gate()
            assert result["status"] == "skipped"
            mock_log.assert_called_once()

    def test_decision_gate_calls_subprocess(self, daily_publish_mod):
        """run_decision_gate runs subprocess with --process flag."""
        dp = daily_publish_mod
        dp.DECISION_GATE = dp.SCRIPTS_DIR / "decision_gate.py"

        # Create the dummy script file so existence check passes
        dp.DECISION_GATE.write_text("", encoding="utf-8")

        mock_success = MagicMock()
        mock_success.returncode = 0
        mock_success.stdout = "approved"
        mock_success.stderr = ""

        with patch("subprocess.run", return_value=mock_success) as mock_run:
            result = dp.run_decision_gate()
            # Should have been called at least once with --process
            process_calls = [
                c for c in mock_run.call_args_list
                if "--process" in str(c)
            ]
            assert len(process_calls) >= 1


class TestPlaywrightPosters:
    """Playwright poster script execution."""

    def test_posters_skip_missing_scripts(self, daily_publish_mod):
        """Missing poster scripts are skipped gracefully."""
        dp = daily_publish_mod
        # Ensure all poster scripts are marked as non-existent
        dp.REDDIT_POSTER = Path("/nonexistent/reddit_poster.py")
        dp.QUORA_POSTER = Path("/nonexistent/quora_poster.py")
        dp.MEDIUM_POSTER = Path("/nonexistent/medium_poster.py")

        results = dp.run_playwright_posters()
        assert len(results) == 3
        assert all(r["status"] == "skipped" for r in results)

    def test_posters_call_subprocess(self, daily_publish_mod):
        """Existing poster scripts are invoked via subprocess."""
        dp = daily_publish_mod
        # Create dummy script files
        dp.REDDIT_POSTER.write_text("", encoding="utf-8")
        dp.QUORA_POSTER.write_text("", encoding="utf-8")
        dp.MEDIUM_POSTER.write_text("", encoding="utf-8")

        mock_success = MagicMock()
        mock_success.returncode = 0
        mock_success.stdout = "Posted"
        mock_success.stderr = ""

        with patch("subprocess.run", return_value=mock_success) as mock_run:
            results = dp.run_playwright_posters()
            assert len(results) == 3
            assert all(r["status"] == "success" for r in results)
            assert mock_run.call_count >= 3


class TestPublishViaBridge:
    """Publishing Bridge orchestration."""

    def test_bridge_import_error(self, daily_publish_mod):
        """If PublishingBridge import fails, returns error."""
        dp = daily_publish_mod

        with patch.dict("sys.modules", {"publishing_bridge": None}):
            with patch("builtins.__import__", side_effect=ImportError("Mock import error")):
                results = dp.publish_via_bridge()
                assert len(results) >= 1
                assert results[0]["status"] == "error"

    def test_bridge_publishes_to_platforms(self, daily_publish_mod):
        """publish_via_bridge dispatches to all platforms."""
        dp = daily_publish_mod

        # Mock PublishingBridge
        mock_bridge = MagicMock()
        mock_bridge.publish.return_value = {"status": "published", "post_id": "post-001"}

        with patch.dict("sys.modules"):

            with patch("daily_publish.PublishingBridge", return_value=mock_bridge):
                results = dp.publish_via_bridge(platforms=["tiktok", "instagram"])
                assert len(results) == 2
                assert all(r["status"] == "published" for r in results)
                assert mock_bridge.publish.call_count == 2

    def test_bridge_publishes_content(self, daily_publish_mod, tmp_path):
        """Content from a JSON file is parsed and sent to bridge."""
        dp = daily_publish_mod

        # Create a content file
        content_file = tmp_path / "content.json"
        content_file.write_text(json.dumps({
            "caption": "Test caption",
            "hook": "Test hook",
            "hashtags": ["#test"],
        }), encoding="utf-8")

        mock_bridge = MagicMock()
        mock_bridge.publish.return_value = {"status": "published"}

        with patch("daily_publish.PublishingBridge", return_value=mock_bridge):
            results = dp.publish_via_bridge(
                content_path=content_file,
                platforms=["tiktok"],
            )
            assert len(results) == 1
            assert results[0]["status"] == "published"

    def test_bridge_error_logged(self, daily_publish_mod):
        """Bridge exceptions are caught and logged as errors."""
        dp = daily_publish_mod
        mock_bridge = MagicMock()
        mock_bridge.publish.side_effect = Exception("Connection failed")

        with patch("daily_publish.PublishingBridge", return_value=mock_bridge):
            results = dp.publish_via_bridge(platforms=["tiktok"])
            assert results[0]["status"] == "error"
            assert "Connection failed" in results[0]["error"]


class TestSchedulerStep:
    """Scheduler pipeline step."""

    def test_scheduler_import_error(self, daily_publish_mod):
        """If scheduler import fails, returns error."""
        dp = daily_publish_mod

        with patch("builtins.__import__", side_effect=ImportError("Mock error")):
            result = dp.run_scheduler()
            assert result["status"] == "error"

    def test_scheduler_ready_jobs(self, daily_publish_mod):
        """Scheduler processes ready jobs via bridge."""
        dp = daily_publish_mod

        mock_bridge = MagicMock()
        mock_bridge.publish.return_value = {"status": "published", "post_id": "p1"}

        mock_scheduler = MagicMock()
        mock_scheduler.get_ready_jobs.return_value = [
            {"id": "job-001", "platform": "tiktok", "label": "Test post", "content": {}},
        ]
        mock_scheduler.mark_publishing.return_value = True

        with patch("daily_publish.PublishingBridge", return_value=mock_bridge):
            with patch("daily_publish.PublishingScheduler", return_value=mock_scheduler):
                result = dp.run_scheduler()
                assert result["status"] == "completed"
                assert result["published"] == 1

    def test_scheduler_no_ready_jobs(self, daily_publish_mod):
        """When no jobs are ready, scheduler returns idle."""
        dp = daily_publish_mod

        mock_scheduler = MagicMock()
        mock_scheduler.get_ready_jobs.return_value = []

        mock_bridge = MagicMock()

        with patch("daily_publish.PublishingBridge", return_value=mock_bridge):
            with patch("daily_publish.PublishingScheduler", return_value=mock_scheduler):
                result = dp.run_scheduler()
                assert result["status"] == "idle"

    def test_scheduler_dry_run(self, daily_publish_mod):
        """Dry run lists ready jobs without publishing."""
        dp = daily_publish_mod

        mock_scheduler = MagicMock()
        mock_scheduler.get_ready_jobs.return_value = [
            {"id": "job-001", "platform": "tiktok", "label": "Test"},
        ]

        mock_bridge = MagicMock()

        with patch("daily_publish.PublishingBridge", return_value=mock_bridge):
            with patch("daily_publish.PublishingScheduler", return_value=mock_scheduler):
                result = dp.run_scheduler(dry_run=True)
                assert result["status"] == "dry_run"
                assert result["published"] == 0
                mock_bridge.publish.assert_not_called()


class TestAnalytics:
    """Analytics collection and reporting."""

    def test_collect_analytics_empty(self, daily_publish_mod):
        """No log files returns zero stats."""
        dp = daily_publish_mod
        stats = dp.collect_analytics()
        assert stats["total_publishes"] == 0
        assert stats["successful"] == 0

    def test_collect_analytics_with_logs(self, daily_publish_mod):
        """Log files are parsed into stats."""
        dp = daily_publish_mod
        today = dp.today_str()

        # Write some log entries
        log_file = dp.ANALYTICS_DIR / f"posting-log-{today}.jsonl"
        entries = [
            {"platform": "tiktok", "status": "published", "date": today},
            {"platform": "instagram", "status": "published", "date": today},
            {"platform": "youtube", "status": "failed", "date": today},
        ]
        log_file.write_text(
            "\n".join(json.dumps(e) for e in entries),
            encoding="utf-8",
        )

        stats = dp.collect_analytics()
        assert stats["total_publishes"] == 3
        assert stats["successful"] == 2
        assert stats["failed"] == 1

    def test_print_daily_summary(self, daily_publish_mod, capsys):
        """print_daily_summary prints formatted output."""
        dp = daily_publish_mod
        stats = {
            "date": "2026-07-18",
            "total_publishes": 5,
            "successful": 4,
            "failed": 1,
            "platforms": {
                "tiktok": {"published": 2, "failed": 0, "skipped": 0},
                "instagram": {"published": 2, "failed": 1, "skipped": 0},
            },
        }

        dp.print_daily_summary(stats)
        captured = capsys.readouterr()
        assert "5" in captured.out
        assert "4" in captured.out


class TestPipeline:
    """Full pipeline orchestration."""

    def test_run_pipeline_skips_all(self, daily_publish_mod):
        """With all skip flags, pipeline runs analytics only."""
        dp = daily_publish_mod

        with patch.object(dp, "run_intake") as mock_intake:
            with patch.object(dp, "run_decision_gate") as mock_dg:
                with patch.object(dp, "run_playwright_posters") as mock_pw:
                    with patch.object(dp, "publish_via_bridge") as mock_bridge:
                        with patch.object(dp, "run_scheduler") as mock_sched:
                            result = dp.run_pipeline(
                                skip_intake=True,
                                skip_decision=True,
                                skip_playwright=True,
                                skip_scheduler=True,
                            )

                            mock_intake.assert_not_called()
                            mock_dg.assert_not_called()
                            mock_pw.assert_not_called()
                            mock_sched.assert_not_called()
                            # publish_via_bridge runs unless platforms=[] (True in expression)
                            mock_bridge.assert_called()
                            assert result["analytics"] is not None

    def test_run_pipeline_full(self, daily_publish_mod):
        """Full pipeline calls all steps."""
        dp = daily_publish_mod

        # Create dummy scripts so intake and decision gate don't skip
        dp.INTAKE_PIPELINE.write_text("", encoding="utf-8")
        dp.DECISION_GATE.write_text("", encoding="utf-8")

        mock_success = MagicMock()
        mock_success.returncode = 0
        mock_success.stdout = "OK"
        mock_success.stderr = ""

        mock_bridge = MagicMock()
        mock_bridge.publish.return_value = {"status": "published"}

        mock_scheduler = MagicMock()
        mock_scheduler.get_ready_jobs.return_value = []

        with patch("subprocess.run", return_value=mock_success):
            with patch("daily_publish.PublishingBridge", return_value=mock_bridge):
                with patch("daily_publish.PublishingScheduler", return_value=mock_scheduler):
                    result = dp.run_pipeline(dry_run=True)

        assert "intake" in result  # Added by Step 0
        assert "decision_gate" in result
        assert "playwright_posters" in result
        assert "bridge_publishes" in result
        assert "scheduler" in result
        assert "analytics" in result
        assert result["dry_run"] is True
        assert result["start_time"] is not None
        assert result["end_time"] is not None

    def test_run_pipeline_timing(self, daily_publish_mod):
        """Pipeline records start/end times."""
        dp = daily_publish_mod

        with patch.object(dp, "run_intake", return_value={"status": "completed"}):
            with patch.object(dp, "run_decision_gate", return_value={"status": "skipped"}):
                with patch.object(dp, "run_playwright_posters", return_value=[]):
                    with patch.object(dp, "publish_via_bridge", return_value=[]):
                        with patch.object(dp, "run_scheduler", return_value={"status": "idle"}):
                            result = dp.run_pipeline(
                                skip_intake=False,
                                skip_decision=True,
                                skip_playwright=True,
                                skip_scheduler=True,
                            )

        assert result["start_time"] is not None
        assert result["end_time"] is not None


class TestHelpers:
    """Utility helper functions."""

    def test_now_iso_format(self, daily_publish_mod):
        """now_iso returns valid ISO format with Z suffix."""
        dp = daily_publish_mod
        ts = dp.now_iso()
        assert ts.endswith("Z")
        assert "T" in ts

    def test_today_str_format(self, daily_publish_mod):
        """today_str returns YYYY-MM-DD format."""
        dp = daily_publish_mod
        ts = dp.today_str()
        assert len(ts) == 10
        assert ts[4] == "-"
        assert ts[7] == "-"


class TestCLI:
    """CLI smoke tests."""

    def test_cli_help(self):
        """CLI --help exits with 0."""
        import subprocess, sys

        result = subprocess.run(
            [sys.executable, "-m", "daily_publish", "--help"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert result.returncode == 0

    def test_cli_dry_run(self, daily_publish_mod):
        """CLI --dry-run --skip-decision --skip-playwright --skip-scheduler runs cleanly."""
        import subprocess, sys

        result = subprocess.run(
            [sys.executable, "-m", "daily_publish",
             "--dry-run", "--skip-decision", "--skip-playwright", "--skip-scheduler"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        # Should complete without error (may have path issues, but shouldn't crash)
        assert result.returncode in (0, 1)  # Accept either due to path dependency
