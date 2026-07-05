"""Cleanup Agent — Storage Management & Reporting.

Automatically:
  - Deletes temporary renders (combined-*.mp4, temp audio/video files)
  - Deletes temporary media assets (cache_videos/*)
  - Deletes old logs (loguru *.log files > 24h)
  - Deletes duplicate outputs (same hash, newer file)
  - Archives files older than 14 days
  - Cleans Content-Factory output dirs (scenes, scripts, videos)
  - Cleans ViMax generated output dirs

Generates a structured cleanup_report.json with space recovered after each run.
"""

import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import MPT_DIR, REPORTS_DIR, OUTPUT_DIR, SCENES_DIR, SCRIPTS_DIR, VIDEOS_DIR, now_iso, short_id


class CleanupAgent:
    """Manages storage: temp cleanup, dedup, archiving, reporting."""

    def __init__(self, dry_run: bool = False):
        self.id = short_id()
        self.dry_run = dry_run
        self.stats = {
            "deleted_temp_renders": 0,
            "deleted_cache_videos": 0,
            "deleted_old_logs": 0,
            "deleted_duplicates": 0,
            "archived_old_files": 0,
            "deleted_factory_outputs": 0,
            "deleted_vimax_outputs": 0,
            "bytes_freed": 0,
            "bytes_archived": 0,
        }

    def run(self) -> dict:
        """Execute all cleanup operations. Returns storage report dict."""
        print(f"\n{'='*60}")
        print(f"CLEANUP AGENT {'(DRY RUN)' if self.dry_run else '(ACTIVE)'}")
        print(f"{'='*60}")

        self._cleanup_temp_renders()
        self._cleanup_cache_videos()
        self._cleanup_old_logs()
        self._deduplicate_outputs()
        self._archive_old_files()
        self._cleanup_factory_outputs()
        self._cleanup_vimax_outputs()

        report = self._generate_report()
        self._write_report(report)
        return report

    def _cleanup_temp_renders(self):
        """Delete combined-*.mp4 files (temporary render intermediates)."""
        storage_dir = MPT_DIR / "storage" / "tasks"
        if not storage_dir.exists():
            return

        count = 0
        freed = 0
        for task_dir in storage_dir.iterdir():
            if not task_dir.is_dir():
                continue
            for f in task_dir.iterdir():
                if f.name.startswith("combined-") and f.suffix in (".mp4", ".wav", ".mp3"):
                    size = f.stat().st_size
                    if not self.dry_run:
                        f.unlink()
                    count += 1
                    freed += size
                    print(f"  {'[DRY RUN] Would delete' if self.dry_run else 'Deleted'} "
                          f"temp: {f.name} ({size/1024/1024:.1f} MB)")

        self.stats["deleted_temp_renders"] = count
        self.stats["bytes_freed"] += freed

    def _cleanup_cache_videos(self):
        """Delete cached video downloads from Pixabay/Pexels."""
        cache_dir = MPT_DIR / "storage" / "cache_videos"
        if not cache_dir.exists():
            return

        count = 0
        freed = 0
        for f in cache_dir.iterdir():
            if f.suffix in (".mp4", ".webm", ".mov"):
                size = f.stat().st_size
                if not self.dry_run:
                    f.unlink()
                count += 1
                freed += size
                print(f"  {'[DRY RUN] Would delete' if self.dry_run else 'Deleted'} "
                      f"cache: {f.name} ({size/1024/1024:.1f} MB)")

        self.stats["deleted_cache_videos"] = count
        self.stats["bytes_freed"] += freed

    def _cleanup_old_logs(self):
        """Delete loguru log files older than 24 hours."""
        log_dir = MPT_DIR / "logs"
        if not log_dir.exists():
            # Check common log locations
            log_dir = MPT_DIR / "storage"
        if not log_dir.exists():
            return

        count = 0
        freed = 0
        now = datetime.now(timezone.utc).timestamp()
        cutoff = now - 86400  # 24 hours

        for f in log_dir.rglob("*.log*"):
            if f.stat().st_mtime < cutoff:
                size = f.stat().st_size
                if not self.dry_run:
                    f.unlink()
                count += 1
                freed += size

        self.stats["deleted_old_logs"] = count
        self.stats["bytes_freed"] += freed
        if count:
            print(f"  Deleted {count} old log files ({freed/1024:.1f} KB)")

    def _deduplicate_outputs(self):
        """Remove duplicate MP4 files in output directories (same MD5, keep oldest)."""
        dirs_to_check = [
            MPT_DIR / "storage" / "tasks",
            MPT_DIR / "storage" / "cache_videos",
        ]

        for directory in dirs_to_check:
            if not directory.exists():
                continue
            seen_hashes = {}
            for f in sorted(directory.rglob("*.mp4"), key=lambda p: p.stat().st_mtime):
                if not f.is_file():
                    continue
                try:
                    md5 = self._md5(f)
                except Exception:
                    continue
                if md5 in seen_hashes:
                    size = f.stat().st_size
                    if not self.dry_run:
                        f.unlink()
                    self.stats["deleted_duplicates"] += 1
                    self.stats["bytes_freed"] += size
                    print(f"  {'[DRY RUN] Would delete duplicate' if self.dry_run else 'Deleted duplicate'} "
                          f"{f.name} (same as {seen_hashes[md5].name})")
                else:
                    seen_hashes[md5] = f

    def _archive_old_files(self, days: int = 14):
        """Archive files older than `days` into a dated archive directory."""
        archive_root = MPT_DIR / "storage" / "archive"
        cutoff = datetime.now(timezone.utc).timestamp() - days * 86400

        tasks_dir = MPT_DIR / "storage" / "tasks"
        if not tasks_dir.exists():
            return

        for task_dir in tasks_dir.iterdir():
            if not task_dir.is_dir():
                continue
            # Check final-*.mp4 files for age
            for f in task_dir.glob("final-*.mp4"):
                if f.stat().st_mtime < cutoff:
                    # Archive this task
                    archive_dir = archive_root / task_dir.name
                    if not self.dry_run:
                        archive_dir.mkdir(parents=True, exist_ok=True)
                        for src in task_dir.iterdir():
                            dst = archive_dir / src.name
                            if src.is_file():
                                shutil.copy2(str(src), str(dst))
                                src.unlink()
                        # Count archived bytes
                        archived_size = sum(
                            p.stat().st_size for p in archive_dir.rglob("*") if p.is_file()
                        )
                        self.stats["bytes_archived"] += archived_size
                        self.stats["archived_old_files"] += 1
                        print(f"  Archived task {task_dir.name} "
                              f"({archived_size/1024/1024:.1f} MB)")

    def _cleanup_factory_outputs(self):
        """Clean generated scene plans, scripts, and old videos in Content-Factory output dirs."""
        targets = {"scenes": (SCENES_DIR, ".json"), "scripts": (SCRIPTS_DIR, ".json"), "videos": (VIDEOS_DIR, ".mp4")}
        count = 0
        freed = 0
        for label, (directory, ext) in targets.items():
            if not directory.exists():
                continue
            for f in directory.iterdir():
                if f.is_file() and f.suffix == ext:
                    size = f.stat().st_size
                    if not self.dry_run:
                        f.unlink()
                    count += 1
                    freed += size
        self.stats["deleted_factory_outputs"] = count
        self.stats["bytes_freed"] += freed
        if count:
            print(f"  Cleaned {count} factory {ext} files from Content-Factory output ({freed/1024/1024:.1f} MB)")

    def _cleanup_vimax_outputs(self):
        """Clean ViMax generated output directories."""
        for candidate in [
            OUTPUT_DIR.parent / "ViMax" / "output",
            SCENES_DIR.parent.parent.parent.parent / "ViMax" / "output",
        ]:
            vimax_dir = candidate
            if vimax_dir.exists():
                break
        else:
            return
        count = 0
        freed = 0
        for f in vimax_dir.rglob("*"):
            if f.is_file() and f.suffix in (".mp4", ".png", ".jpg", ".json", ".wav"):
                size = f.stat().st_size
                if not self.dry_run:
                    f.unlink()
                count += 1
                freed += size
        self.stats["deleted_vimax_outputs"] = count
        self.stats["bytes_freed"] += freed
        if count:
            print(f"  Cleaned {count} ViMax output files ({freed/1024/1024:.1f} MB)")

    def _md5(self, path: Path, chunk: int = 65536) -> str:
        """Compute MD5 hash of a file."""
        h = hashlib.md5()
        with open(path, "rb") as f:
            while True:
                data = f.read(chunk)
                if not data:
                    break
                h.update(data)
        return h.hexdigest()

    def _generate_report(self) -> dict:
        """Generate storage usage report."""
        # Calculate current storage
        storage_dir = MPT_DIR / "storage"
        current_bytes = 0
        file_count = 0
        if storage_dir.exists():
            for f in storage_dir.rglob("*"):
                if f.is_file():
                    current_bytes += f.stat().st_size
                    file_count += 1

        report = {
            "report_id": self.id,
            "generated_at": now_iso(),
            "dry_run": self.dry_run,
            "action_summary": {
                "temp_renders_deleted": self.stats["deleted_temp_renders"],
                "cache_videos_deleted": self.stats["deleted_cache_videos"],
                "old_logs_deleted": self.stats["deleted_old_logs"],
                "duplicates_deleted": self.stats["deleted_duplicates"],
                "tasks_archived": self.stats["archived_old_files"],
                "factory_outputs_cleaned": self.stats["deleted_factory_outputs"],
                "vimax_outputs_cleaned": self.stats["deleted_vimax_outputs"],
                "total_freed_bytes": self.stats["bytes_freed"],
                "total_freed_mb": round(self.stats["bytes_freed"] / 1024 / 1024, 1),
                "total_archived_mb": round(self.stats["bytes_archived"] / 1024 / 1024, 1),
            },
            "current_storage": {
                "total_bytes": current_bytes,
                "total_mb": round(current_bytes / 1024 / 1024, 1),
                "total_files": file_count,
            },
        }

        return report

    def _write_report(self, report: dict):
        """Write cleanup report to disk."""
        path = REPORTS_DIR / f"cleanup-report-{self.id}.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"\n[CLEANUP AGENT] Report written to {path}")

        # Also print summary
        s = report["action_summary"]
        print(f"\n{'='*60}")
        print(f"CLEANUP SUMMARY:")
        print(f"  Temp renders deleted:      {s['temp_renders_deleted']}")
        print(f"  Cache videos deleted:      {s['cache_videos_deleted']}")
        print(f"  Old logs deleted:          {s['old_logs_deleted']}")
        print(f"  Duplicates deleted:        {s['duplicates_deleted']}")
        print(f"  Tasks archived (>14d):     {s['tasks_archived']}")
        print(f"  Factory outputs cleaned:   {s['factory_outputs_cleaned']}")
        print(f"  ViMax outputs cleaned:     {s['vimax_outputs_cleaned']}")
        print(f"  Total freed:               {s['total_freed_mb']} MB")
        print(f"  Current storage:           {report['current_storage']['total_mb']} MB ({report['current_storage']['total_files']} files)")
