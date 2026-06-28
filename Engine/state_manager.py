"""
Pipeline state manager — tracks which steps have completed for a given day.
Enables resume: if the pipeline crashes mid-day, it picks up where it left off.
"""

import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

from Engine.config import QUEUE_DIR

STATE_FILE = QUEUE_DIR / "_pipeline_state.json"


@dataclass
class PipelineState:
    day: int
    date: str
    completed_steps: dict[str, dict] = field(default_factory=dict)
    failed_steps: dict[str, str] = field(default_factory=dict)

    def is_completed(self, step_name: str) -> bool:
        return step_name in self.completed_steps

    def mark_completed(self, step_name: str, output: Optional[dict] = None):
        self.completed_steps[step_name] = output or {}
        self.failed_steps.pop(step_name, None)

    def mark_failed(self, step_name: str, error: str):
        self.failed_steps[step_name] = error

    def is_day_complete(self) -> bool:
        """Check if all non-optional steps are done."""
        required = [
            "research", "content", "media",
            "publish_cycle_1", "publish_cycle_2",
            "publish_cycle_3", "publish_cycle_4",
        ]
        return all(s in self.completed_steps for s in required)


def load_state(day: int) -> PipelineState:
    """Load pipeline state from disk, or return fresh state."""
    if STATE_FILE.exists():
        try:
            data = json.loads(STATE_FILE.read_text())
            if data.get("day") == day:
                return PipelineState(**data)
        except (json.JSONDecodeError, KeyError):
            pass
    return PipelineState(day=day, date="")


def save_state(state: PipelineState):
    """Save pipeline state to disk."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps({
        "day": state.day,
        "date": state.date,
        "completed_steps": state.completed_steps,
        "failed_steps": state.failed_steps,
    }, indent=2))
