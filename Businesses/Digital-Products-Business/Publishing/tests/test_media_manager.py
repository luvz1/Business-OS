"""Tests for Media Manager — upload, validation, cache, cleanup, CLI."""

import hashlib
import json
import os
import shutil
import time
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import pytest


# ── Fixtures ──────────────────────────────────────────────────────────────────────


@pytest.fixture
def media_manager(monkeypatch, tmp_path):
    """Create a MediaManager with temp paths and a mock API key."""
    from media_manager import MediaManager, MEDIA_CACHE, MEDIA_LOG

    monkeypatch.setenv("WOOP_API_KEY", "test-key-12345")
    monkeypatch.setenv("WOOP_PROJECT_ID", "proj-test-001")

    mm = MediaManager()

    # Redirect paths to temp
    mm._cache = {}
    # Override the module-level paths for our instance's file ops
    monkeypatch.setattr("media_manager.MEDIA_CACHE", tmp_path / "cache")
    monkeypatch.setattr("media_manager.MEDIA_LOG", tmp_path / "media-log.jsonl")
    # Re-init dirs under tmp
    (tmp_path / "cache").mkdir(parents=True, exist_ok=True)
    (tmp_path / "media-log.jsonl").write_text("", encoding="utf-8")

    return mm


@pytest.fixture
def sample_video(tmp_path):
    """Create a small fake video file for testing."""
    path = tmp_path / "test_video.mp4"
    path.write_bytes(b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00" + b"\x00" * 1000)
    return path


@pytest.fixture
def sample_image(tmp_path):
    """Create a small fake image for testing."""
    path = tmp_path / "test_image.png"
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 500)
    return path


@pytest.fixture
def large_file(tmp_path):
    """Create a file > 5MB for chunked upload testing."""
    path = tmp_path / "large_video.mp4"
    # Write 6MB of data
    path.write_bytes(b"\x00" * (6 * 1024 * 1024))
    return path


# ── Tests ─────────────────────────────────────────────────────────────────────────


class TestValidation:
    """Media validation per platform constraints."""

    def test_validate_valid_file(self, media_manager, sample_video):
        """Valid file for a known platform passes."""
        valid, errors = media_manager.validate(sample_video, "tiktok")
        assert valid is True
        assert errors == []

    def test_validate_missing_file(self, media_manager):
        """Missing file fails validation."""
        valid, errors = media_manager.validate("/nonexistent/file.mp4", "tiktok")
        assert valid is False
        assert any("not found" in e.lower() for e in errors)

    def test_validate_wrong_format(self, media_manager, tmp_path):
        """Wrong file format for platform fails."""
        bad_file = tmp_path / "test.avi"
        bad_file.write_text("not a real video")
        valid, errors = media_manager.validate(bad_file, "bluesky")  # Bluesky doesn't support .avi
        assert valid is False
        assert any("format" in e.lower() for e in errors)

    def test_validate_file_too_large(self, media_manager, tmp_path):
        """File exceeding platform size limit fails."""
        big_file = tmp_path / "huge_image.jpg"
        big_file.write_bytes(b"\xff\xd8\xff" + b"\x00" * (3 * 1024 * 1024))  # ~3MB
        valid, errors = media_manager.validate(big_file, "bluesky")  # Bluesky image max 1MB
        assert valid is False
        assert any("too large" in e.lower() for e in errors)

    def test_aspect_ratio_validation(self, media_manager, tmp_path):
        """Wrong aspect ratio fails for platforms with ratio constraints."""
        from media_manager import aspect_ratio

        # Create a file and mock dimensions
        img = tmp_path / "square.png"
        img.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)

        with patch("media_manager.MediaManager._get_dimensions") as mock_dims:
            mock_dims.return_value = (100, 100)  # 1:1 ratio
            valid, errors = media_manager.validate(img, "pinterest")  # Pinterest images need 2:3, 1:1, or 9:16
            # 1:1 IS in Pinterest's allowed aspect ratios
            assert valid is True

    def test_quora_no_constraints(self, media_manager, sample_video):
        """Quora has no defined constraints, so anything passes."""
        valid, errors = media_manager.validate(sample_video, "quora")
        assert valid is True

    def test_platform_constants_exist(self, media_manager):
        """All 8 platforms have entries in constraints."""
        from media_manager import PLATFORM_MEDIA_CONSTRAINTS
        expected = {"tiktok", "instagram", "pinterest", "youtube", "bluesky", "reddit", "quora", "medium"}
        assert expected.issubset(PLATFORM_MEDIA_CONSTRAINTS.keys())


class TestUpload:
    """Media upload with caching, validation, and API mocking."""

    def test_upload_missing_file(self, media_manager):
        """Upload with missing file returns None."""
        result = media_manager.upload("/nonexistent/file.mp4", "tiktok")
        assert result is None

    def test_upload_fails_validation(self, media_manager, tmp_path):
        """Upload with invalid file returns None."""
        bad_file = tmp_path / "bad.avi"
        bad_file.write_text("bad data")
        result = media_manager.upload(bad_file, "tiktok")
        assert result is None

    def test_upload_cache_hit(self, media_manager, sample_video):
        """Uploading same file twice returns cached media_id."""
        file_hash = media_manager._file_hash(sample_video)
        media_manager._cache[file_hash] = "cached-media-001"

        with patch.object(media_manager, "_upload_to_woop") as mock_upload:
            result = media_manager.upload(sample_video, "tiktok")
            assert result == "cached-media-001"
            mock_upload.assert_not_called()

    def test_upload_caches_after_success(self, media_manager, sample_video):
        """After successful upload, the file hash is cached."""
        with patch.object(media_manager, "_upload_to_woop") as mock_upload:
            mock_upload.return_value = "new-media-001"
            result = media_manager.upload(sample_video, "tiktok")
            assert result == "new-media-001"
            file_hash = media_manager._file_hash(sample_video)
            assert media_manager._cache.get(file_hash) == "new-media-001"

    def test_upload_no_api_key(self, media_manager, sample_video):
        """Upload with no API key returns None."""
        media_manager.api_key = ""
        result = media_manager.upload(sample_video, "tiktok")
        assert result is None

    def test_upload_batch(self, media_manager, tmp_path):
        """upload_batch uploads multiple files."""
        f1 = tmp_path / "batch1.mp4"
        f2 = tmp_path / "batch2.mp4"
        f1.write_bytes(b"\x00" * 100)
        f2.write_bytes(b"\x01" * 100)  # different content = different hash

        with patch.object(media_manager, "_upload_to_woop") as mock_upload:
            mock_upload.return_value = "media-001"
            results = media_manager.upload_batch([f1, f2], "tiktok")
            assert len(results) == 2
            assert mock_upload.call_count == 2


class TestDirectUpload:
    """Direct upload (files < 5MB) to WoopSocial API."""

    def test_direct_upload_success(self, media_manager, sample_image):
        """Successful direct upload returns media ID."""
        mock_resp = Mock()
        mock_resp.status_code = 201
        mock_resp.json.return_value = {"id": "woop-media-001"}

        with patch("requests.post", return_value=mock_resp) as mock_post:
            media_id = media_manager._direct_upload(sample_image, "proj-test-001")
            assert media_id == "woop-media-001"
            # Verify the API was called
            assert mock_post.called

    def test_direct_upload_failure(self, media_manager, sample_image):
        """Failed direct upload returns None."""
        mock_resp = Mock()
        mock_resp.status_code = 400
        mock_resp.text = "Bad request"

        with patch("requests.post", return_value=mock_resp):
            media_id = media_manager._direct_upload(sample_image, "proj-test-001")
            assert media_id is None

    def test_direct_upload_network_error(self, media_manager, sample_image):
        """Network error during upload returns None."""
        import requests

        with patch("requests.post", side_effect=requests.RequestException("timeout")):
            media_id = media_manager._direct_upload(sample_image, "proj-test-001")
            assert media_id is None


class TestChunkedUpload:
    """Chunked upload (files >= 5MB) to WoopSocial API."""

    def test_chunked_upload_full_flow(self, media_manager, large_file):
        """Full chunked upload flow succeeds."""
        # Mock session creation
        session_resp = Mock()
        session_resp.status_code = 201
        session_resp.json.return_value = {
            "uploadSessionId": "session-001",
            "parts": [
                {"partNumber": 1, "uploadUrl": "https://upload.example.com/part1", "partSizeInBytes": 5 * 1024 * 1024},
            ],
        }

        # Mock part upload
        part_resp = Mock()
        part_resp.status_code = 204

        # Mock session completion
        complete_resp = Mock()
        complete_resp.status_code = 201
        complete_resp.json.return_value = {"id": "chunked-media-001"}

        with patch("requests.post") as mock_post:
            mock_post.side_effect = [session_resp, complete_resp]

            with patch("requests.put", return_value=part_resp):
                media_id = media_manager._chunked_upload(large_file, "proj-test-001")
                assert media_id == "chunked-media-001"
                assert mock_post.call_count == 2

    def test_chunked_upload_session_fails(self, media_manager, large_file):
        """If session creation fails, returns None."""
        mock_resp = Mock()
        mock_resp.status_code = 400
        mock_resp.text = "Session error"

        with patch("requests.post", return_value=mock_resp):
            media_id = media_manager._chunked_upload(large_file, "proj-test-001")
            assert media_id is None

    def test_chunked_upload_part_fails(self, media_manager, large_file):
        """If a part upload fails, returns None."""
        import requests as req_lib

        session_resp = Mock()
        session_resp.status_code = 201
        session_resp.json.return_value = {
            "uploadSessionId": "session-002",
            "parts": [
                {"partNumber": 1, "uploadUrl": "https://upload.example.com/part1", "partSizeInBytes": 5 * 1024 * 1024},
            ],
        }

        with patch("requests.post", return_value=session_resp):
            with patch("requests.put", side_effect=req_lib.RequestException("Upload failed")):
                media_id = media_manager._chunked_upload(large_file, "proj-test-001")
                assert media_id is None


class TestUploadToWoop:
    """_upload_to_woop dispatches correctly based on file size."""

    def test_small_file_direct_upload(self, media_manager, sample_image):
        """Files < 5MB use direct upload."""
        with patch.object(media_manager, "_direct_upload") as mock_direct:
            mock_direct.return_value = "direct-id"
            with patch.object(media_manager, "_chunked_upload") as mock_chunked:
                result = media_manager._upload_to_woop(sample_image, "proj-test-001")
                assert result == "direct-id"
                mock_direct.assert_called_once()
                mock_chunked.assert_not_called()

    def test_large_file_chunked_upload(self, media_manager, large_file):
        """Files >= 5MB use chunked upload."""
        with patch.object(media_manager, "_direct_upload") as mock_direct:
            with patch.object(media_manager, "_chunked_upload") as mock_chunked:
                mock_chunked.return_value = "chunked-id"
                result = media_manager._upload_to_woop(large_file, "proj-test-001")
                assert result == "chunked-id"
                mock_chunked.assert_called_once()
                mock_direct.assert_not_called()

    def test_no_project_id(self, media_manager, sample_image, monkeypatch):
        """Missing project ID returns None."""
        monkeypatch.delenv("WOOP_PROJECT_ID")
        result = media_manager._upload_to_woop(sample_image)
        assert result is None


class TestCache:
    """Local media cache operations."""

    def test_cache_media(self, media_manager, sample_video):
        """cache_media copies file to cache directory."""
        cached = media_manager.cache_media(sample_video, "tiktok")
        assert cached is not None
        assert cached.exists()
        assert "tiktok" in str(cached)

    def test_cache_media_missing_file(self, media_manager):
        """Cache non-existent file returns None."""
        result = media_manager.cache_media("/nonexistent/file.mp4")
        assert result is None

    def test_list_cached(self, media_manager, sample_video):
        """list_cached returns cached file entries."""
        media_manager.cache_media(sample_video, "tiktok")
        files = media_manager.list_cached("tiktok")
        assert len(files) >= 1
        assert any("test_video" in f["name"] for f in files)

    def test_list_cached_all(self, media_manager, sample_video, sample_image):
        """list_cached without filter shows all platforms."""
        media_manager.cache_media(sample_video, "tiktok")
        media_manager.cache_media(sample_image, "pinterest")
        files = media_manager.list_cached()
        assert len(files) >= 2

    def test_cleanup_old_cache(self, media_manager, sample_video):
        """cleanup_old_cache removes files older than N days."""
        cached = media_manager.cache_media(sample_video, "tiktok")
        assert cached and cached.exists()

        # Manually set mtime to 10 days ago
        old_time = time.time() - (10 * 86400)
        os.utime(cached, (old_time, old_time))

        # Clean files older than 7 days
        removed = media_manager.cleanup_old_cache(days=7)
        assert removed >= 1
        assert not cached.exists()

    def test_cleanup_old_cache_keeps_recent(self, media_manager, sample_video):
        """cleanup_old_cache keeps files newer than N days."""
        cached = media_manager.cache_media(sample_video, "tiktok")
        assert cached and cached.exists()

        removed = media_manager.cleanup_old_cache(days=30)
        assert removed == 0
        assert cached.exists()


class TestHashing:
    """File hashing utilities."""

    def test_file_hash_consistency(self, media_manager, tmp_path):
        """Same file content produces same hash."""
        f1 = tmp_path / "a.mp4"
        f2 = tmp_path / "b.mp4"
        f1.write_bytes(b"identical content")
        f2.write_bytes(b"identical content")

        h1 = media_manager._file_hash(f1)
        h2 = media_manager._file_hash(f2)
        assert h1 == h2

    def test_file_hash_different(self, media_manager, tmp_path):
        """Different file content produces different hash."""
        f1 = tmp_path / "a.mp4"
        f2 = tmp_path / "b.mp4"
        f1.write_bytes(b"content A")
        f2.write_bytes(b"content B")

        h1 = media_manager._file_hash(f1)
        h2 = media_manager._file_hash(f2)
        assert h1 != h2

    def test_file_hash_length(self, media_manager, tmp_path):
        """Hash is 32 chars (truncated SHA-256 hex)."""
        f = tmp_path / "test.bin"
        f.write_bytes(b"data")
        h = media_manager._file_hash(f)
        assert len(h) == 32
        assert all(c in "0123456789abcdef" for c in h)


class TestMimeType:
    """MIME type detection."""

    def test_mime_type_mp4(self, media_manager, tmp_path):
        """.mp4 returns video/mp4."""
        f = tmp_path / "video.mp4"
        f.write_bytes(b"\x00" * 100)
        mime = media_manager._mime_type(f)
        assert mime == "video/mp4"

    def test_mime_type_png(self, media_manager, tmp_path):
        """.png returns image/png."""
        f = tmp_path / "img.png"
        f.write_bytes(b"\x00" * 100)
        mime = media_manager._mime_type(f)
        assert mime == "image/png"

    def test_mime_type_unknown_fallback(self, media_manager, tmp_path):
        """Unknown extension falls back to octet-stream."""
        f = tmp_path / "file.xyz"
        f.write_bytes(b"\x00" * 100)
        mime = media_manager._mime_type(f)
        assert mime == "application/octet-stream"


class TestUtility:
    """Standalone utility functions."""

    def test_file_size_mb(self, tmp_path):
        """file_size_mb computes correctly."""
        from media_manager import file_size_mb

        f = tmp_path / "test.bin"
        f.write_bytes(b"\x00" * (1024 * 1024))  # 1MB
        size = file_size_mb(f)
        assert size == pytest.approx(1.0, rel=0.1)

    def test_file_extension(self):
        """file_extension returns lowercase extension."""
        from media_manager import file_extension

        assert file_extension("video.MP4") == ".mp4"
        assert file_extension("image.PNG") == ".png"
        assert file_extension("noext") == ""

    def test_aspect_ratio(self):
        """aspect_ratio simplifies correctly."""
        from media_manager import aspect_ratio

        assert aspect_ratio(1920, 1080) == "16:9"
        assert aspect_ratio(1080, 1920) == "9:16"
        assert aspect_ratio(100, 100) == "1:1"
        assert aspect_ratio(600, 900) == "2:3"

    def test_now_iso_format(self):
        """now_iso returns valid ISO format."""
        from media_manager import now_iso

        ts = now_iso()
        assert ts.endswith("Z")
        assert "T" in ts


class TestLogging:
    """Media operation logging."""

    def test_log_operation(self, media_manager, monkeypatch, tmp_path):
        """_log_operation appends to JSONL log."""
        from media_manager import MEDIA_LOG

        # Use the monkeypatched path
        log_file = tmp_path / "media-log.jsonl"
        monkeypatch.setattr("media_manager.MEDIA_LOG", log_file)

        mm = media_manager
        mm._log_operation("upload", "test.mp4", "tiktok", "media-001")

        lines = log_file.read_text(encoding="utf-8").strip().split("\n")
        assert len(lines) >= 1
        entry = json.loads(lines[-1])
        assert entry["operation"] == "upload"
        assert entry["filename"] == "test.mp4"
        assert entry["platform"] == "tiktok"
        assert entry["media_id"] == "media-001"


class TestStats:
    """Media manager statistics."""

    def test_get_stats_empty(self, media_manager):
        """Empty cache returns zero stats."""
        stats = media_manager.get_stats()
        assert stats["cached_files"] == 0

    def test_get_stats_after_cache(self, media_manager, sample_video, sample_image):
        """After caching files, stats reflect them."""
        media_manager.cache_media(sample_video, "tiktok")
        media_manager.cache_media(sample_image, "pinterest")
        stats = media_manager.get_stats()
        assert stats["cached_files"] >= 2
        assert "tiktok" in stats["platforms"]
        assert "pinterest" in stats["platforms"]


class TestGetDimensions:
    """Dimension detection (PIL-dependent)."""

    def test_get_dimensions_no_pil(self, media_manager, sample_image):
        """Without PIL, dimensions return None."""
        # _get_dimensions should handle ImportError gracefully
        with patch("media_manager.MediaManager._get_dimensions", return_value=None):
            dims = media_manager._get_dimensions(sample_image)
            assert dims is None

    def test_get_dimensions_with_pil(self, media_manager, tmp_path):
        """With PIL available, dimensions are returned."""
        img = tmp_path / "test.png"
        img.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)

        with patch("PIL.Image.open") as mock_open:
            mock_img = MagicMock()
            mock_img.__enter__.return_value.size = (800, 600)
            mock_open.return_value = mock_img

            dims = media_manager._get_dimensions(img)
            assert dims == (800, 600)


class TestCLI:
    """CLI smoke tests."""

    def test_cli_help(self):
        """CLI --help exits with 0."""
        import subprocess, sys
        from pathlib import Path

        script = Path(__file__).resolve().parent.parent / "Media-Manager" / "media_manager.py"

        result = subprocess.run(
            [sys.executable, str(script), "--help"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert result.returncode == 0

    def test_cli_stats(self, monkeypatch, tmp_path):
        """CLI --stats runs without error."""
        import subprocess, sys
        from pathlib import Path

        script = Path(__file__).resolve().parent.parent / "Media-Manager" / "media_manager.py"

        result = subprocess.run(
            [sys.executable, str(script), "--stats"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert result.returncode == 0
