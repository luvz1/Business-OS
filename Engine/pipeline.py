"""
Pipeline execution and data flow management.
Defines step ordering, inter-step contract validation, and path resolution
for the 5-agent shared architecture (Research → Content → Media → Publishing → Analytics).
"""

from pathlib import Path
from typing import Optional

from Engine.config import QUEUE_DIR


# ── Step Definitions ──────────────────────────────────────────────
# Each step specifies:
#   depends_on  — step(s) that must complete before this one
#   outputs     — contract files or directories this step produces
#   required    — if True, downstream steps block on these outputs

STEP_DEFINITIONS: dict[str, dict] = {
    "research": {
        "depends_on": [],
        "outputs": ["research-report.json"],
        "description": "Gather intelligence for today's topics",
    },
    "content": {
        "depends_on": ["research"],
        "outputs": ["master-content.json", "bundles/"],
        "description": "Generate master content + platform bundles",
    },
    "media": {
        "depends_on": ["content"],
        "outputs": ["media-ids.json"],
        "description": "Plan, generate, and upload media assets",
    },
    "publish_cycle_1": {
        "depends_on": ["media"],
        "outputs": [],
        "description": "Cycle 1 — Midday Visuals (tiktok, pinterest)",
    },
    "publish_cycle_2": {
        "depends_on": ["media"],
        "outputs": [],
        "description": "Cycle 2 — Afternoon Engagement (instagram, reddit)",
    },
    "publish_cycle_3": {
        "depends_on": ["media"],
        "outputs": [],
        "description": "Cycle 3 — Evening Discussion (bluesky, quora)",
    },
    "publish_cycle_4": {
        "depends_on": ["media"],
        "outputs": [],
        "description": "Cycle 4 — Night Long-Form (reddit)",
    },
    "analytics": {
        "depends_on": [
            "publish_cycle_1", "publish_cycle_2",
            "publish_cycle_3", "publish_cycle_4",
        ],
        "outputs": ["feedback-report.json"],
        "description": "Collect results and prepare feedback",
    },
}


# ── Execution Order (topological) ─────────────────────────────────

EXECUTION_ORDER = [
    "research",
    "content",
    "media",
    "publish_cycle_1",
    "publish_cycle_2",
    "publish_cycle_3",
    "publish_cycle_4",
    "analytics",
]


# ── Contract File Resolution ──────────────────────────────────────

CONTRACT_FILES: dict[str, str] = {
    "research-report.json":   "research/research-report.json",
    "master-content.json":    "master-content.json",
    "content-metadata.json":  "content-metadata.json",
    "media-plan.json":        "media/media-plan.json",
    "media-ids.json":         "media/media-ids.json",
    "publish-log.jsonl":      "../../Analytics/posting-logs/publish-log.jsonl",
    "feedback-report.json":   "../../Analytics/feedback/feedback-report.json",
}


def get_day_dir(day: int, date_str: str) -> Path:
    """Get the day's queue directory."""
    return QUEUE_DIR / f"DAY-{day:03d}-{date_str}"


def get_contract_path(day: int, date_str: str, contract_name: str) -> Path:
    """Resolve the full path to a contract file for a given day."""
    day_dir = get_day_dir(day, date_str)
    relative = CONTRACT_FILES.get(contract_name, contract_name)
    return (day_dir / relative).resolve()


def get_research_dir(day: int, date_str: str) -> Path:
    """Get the research output directory for a given day."""
    return get_day_dir(day, date_str) / "research"


def get_bundles_dir(day: int, date_str: str) -> Path:
    """Get the platform bundles directory for a given day."""
    return get_day_dir(day, date_str) / "bundles"


def get_media_dir(day: int, date_str: str) -> Path:
    """Get the media output directory for a given day."""
    return get_day_dir(day, date_str) / "media"


def get_queue_dir(day: int, date_str: str) -> Path:
    """Get the queue directory for a given day (alias for get_day_dir)."""
    return get_day_dir(day, date_str)


def get_master_content_path(day: int, date_str: str) -> Path:
    """Get the path to the master content JSON file for a given day."""
    return get_day_dir(day, date_str) / "master-content.json"


def get_content_metadata_path(day: int, date_str: str) -> Path:
    """Get the path to the content metadata JSON file for a given day."""
    return get_day_dir(day, date_str) / "content-metadata.json"


# ── Validation ────────────────────────────────────────────────────

def validate_contracts(day: int, date_str: str) -> dict[str, bool]:
    """
    Check which contract files exist for a given day.

    Returns a dict mapping contract name to existence status.
    """
    day_dir = get_day_dir(day, date_str)
    results: dict[str, bool] = {}
    for name, relative in CONTRACT_FILES.items():
        path = (day_dir / relative).resolve()
        results[name] = path.exists()
    return results


def get_step_inputs(step_name: str, day: int, date_str: str) -> list[Path]:
    """
    Return the input contract file paths needed by a step.
    Returns paths that should exist before the step can run.
    """
    step = STEP_DEFINITIONS.get(step_name)
    if step is None:
        return []

    inputs: list[Path] = []
    for dep in step["depends_on"]:
        dep_step = STEP_DEFINITIONS.get(dep)
        if dep_step:
            for output_name in dep_step["outputs"]:
                path = get_contract_path(day, date_str, output_name)
                inputs.append(path)
    return inputs


def validate_step_inputs(step_name: str, day: int, date_str: str) -> dict:
    """
    Validate that all input contracts for a step exist.

    Returns dict with:
      - valid: bool
      - missing: list of missing file paths
      - present: list of present file paths
    """
    inputs = get_step_inputs(step_name, day, date_str)
    missing = [str(p) for p in inputs if not p.exists()]
    present = [str(p) for p in inputs if p.exists()]

    return {
        "valid": len(missing) == 0,
        "missing": missing,
        "present": present,
        "step": step_name,
        "day": day,
    }
