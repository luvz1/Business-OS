"""MagicHour Execution System.

Layered architecture:
  1. Production Manager — segment-based rendering, account rotation, retry
  2. Account Pool / API Rotation — key management, health tracking
  3. Executor — batch rendering, concurrent jobs, webhooks
  4. Credit Manager — budget enforcement, consumption tracking
  5. Scheduler — time-based execution, retry windows, priority queues
  6. Execution Log — persistent history, error categorisation, analytics

Usage:
    # Quick single render
    from production_manager import MagicHourProductionManager
    pm = MagicHourProductionManager()
    result = pm.render(scene_plan=plan, topic="...", platform="tiktok")

    # Batch with credit checks
    from executor import MagicHourExecutor
    executor = MagicHourExecutor()
    batch = executor.submit_and_execute(jobs=[...])
"""

from .production_manager import MagicHourProductionManager
from .account_pool import AccountPool
from .api_rotation import APIRotation
from .executor import MagicHourExecutor, JobStatus, Priority
from .credit_manager import CreditManager
from .scheduler import MagicHourScheduler, ScheduleStatus
from .execution_log import ExecutionLog, categorize_error

__all__ = [
    "MagicHourProductionManager",
    "AccountPool",
    "APIRotation",
    "MagicHourExecutor",
    "CreditManager",
    "MagicHourScheduler",
    "ExecutionLog",
    "JobStatus",
    "Priority",
    "ScheduleStatus",
    "categorize_error",
]
