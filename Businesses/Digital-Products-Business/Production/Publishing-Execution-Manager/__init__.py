"""Publishing Execution System.

Layered architecture for multi-platform content publishing:
  1. Publishing Executor — batch publishing, concurrent execution, webhooks
  2. Publishing Scheduler — time-based scheduling, 12-slot USA timezone, retry
  3. Publishing Log — persistent logging, error categorisation, analytics

Wraps the PublishingBridge (transport layer in Content-Factory/publishing_bridge.py)
with orchestration, scheduling, and observability.

Usage:
    # Quick publish
    from publishing_executor import PublishingExecutor
    executor = PublishingExecutor()
    result = executor.submit_and_publish([{
        "video_path": "renders/video.mp4",
        "content": {"caption": "..."},
        "platform": "tiktok",
    }])

    # Schedule a 12-slot batch
    from publishing_scheduler import PublishingScheduler
    scheduler = PublishingScheduler()
    scheduler.schedule_12slot(
        {"tiktok": {"video_path": "..."}, "instagram": {"video_path": "..."}},
        slot=2,  # 7 AM ET
    )

    # View stats
    from publishing_log import PublishingLog
    log = PublishingLog()
    stats = log.get_stats(days=7)
"""

from .publishing_executor import PublishingExecutor, PublishStatus, validate_platform_config
from .publishing_scheduler import PublishingScheduler, ScheduleStatus, DAILY_SCHEDULE
from .publishing_log import PublishingLog, categorize_publish_error

__all__ = [
    "PublishingExecutor",
    "PublishStatus",
    "PublishingScheduler",
    "ScheduleStatus",
    "DAILY_SCHEDULE",
    "PublishingLog",
    "categorize_publish_error",
    "validate_platform_config",
]
