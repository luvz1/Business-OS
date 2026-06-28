"""
Pipeline Schema — Data models for the full 8-step content pipeline.

Bridges: Research → ResearchBrief → ContentBrief → MasterContent → PlatformPackages
Each stage produces a validated data object consumed by the next.

Usage:
    from content_pipeline.schema import ResearchBrief, ContentBrief, PipelineContext
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Optional


class PipelineStep(Enum):
    """Each step in the 8-stage content pipeline.

    Values are ordered — index_of() relies on declaration order.
    """

    RESEARCH = "research"
    RESEARCH_VALIDATION = "research_validation"
    CONTENT_BRIEF = "content_brief"
    CONTENT_BRIEF_VALIDATION = "content_brief_validation"
    WRITER = "writer"
    MASTER_VALIDATION = "master_validation"
    MEDIA = "media"
    PUBLISHER = "publisher"

    @classmethod
    def ordered(cls) -> list[PipelineStep]:
        return list(cls)

    @classmethod
    def from_index(cls, idx: int) -> PipelineStep:
        return cls.ordered()[idx]

    @classmethod
    def index_of(cls, step: PipelineStep) -> int:
        return cls.ordered().index(step)


# ── Stage 1–2: Research Brief ─────────────────────────────────────────


@dataclass
class ResearchSource:
    """A single piece of research evidence used in the brief."""

    raw_quote: str
    theme: str
    frequency: str
    source: str
    source_url: str
    confidence: str
    evidence_snippet: str


@dataclass
class CompetitorAngle:
    """Competitor positioning insight."""

    competitor: str
    angle: str
    what_they_do_well: str
    gap_to_exploit: str


@dataclass
class ResearchBrief:
    """Structured output of the research stage (Steps 1-2 of the pipeline).

    Produced by research_brief_builder.py from Research/ directory contents.
    Consumed by content_agent.py to generate the ContentBrief.
    """

    # Core identity
    topic: str
    generated_at: str = ""
    source_files_used: list[str] = field(default_factory=list)

    # Audience intelligence
    audience_profile: str = ""
    pain_points: list[str] = field(default_factory=list)
    audience_language: list[str] = field(default_factory=list)

    # Evidence & claims
    evidence_claims: list[dict[str, str]] = field(default_factory=list)
    high_confidence_claims: list[ResearchSource] = field(default_factory=list)

    # Competitive landscape
    competitor_angles: list[CompetitorAngle] = field(default_factory=list)
    content_gaps: list[str] = field(default_factory=list)

    # Strategic direction
    keyword_targets: list[str] = field(default_factory=list)
    suggested_angles: list[str] = field(default_factory=list)
    target_platforms: list[str] = field(default_factory=list)

    # Daily intelligence
    intel_headlines: list[str] = field(default_factory=list)
    trending_topics: list[str] = field(default_factory=list)

    # Metadata
    confidence_score: float = 0.5  # 0.0-1.0 how much research data exists

    def __post_init__(self):
        if not self.generated_at:
            self.generated_at = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["_schema"] = "ResearchBrief-v1"
        return result

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    def save(self, path: Path | str) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json(), encoding="utf-8")
        return path

    @classmethod
    def from_json(cls, path_or_str: Path | str) -> ResearchBrief:
        if isinstance(path_or_str, Path):
            data = json.loads(Path(path_or_str).read_text(encoding="utf-8"))
        elif isinstance(path_or_str, str) and (
                path_or_str.startswith("{") or path_or_str.startswith("[")
        ):
            data = json.loads(path_or_str)
        else:
            data = json.loads(Path(path_or_str).read_text(encoding="utf-8"))
        data.pop("_schema", None)
        # Rebuild nested objects
        sources = [
            ResearchSource(**s) for s in data.pop("high_confidence_claims", [])
        ]
        angles = [
            CompetitorAngle(**a) for a in data.pop("competitor_angles", [])
        ]
        return cls(
            high_confidence_claims=sources,
            competitor_angles=angles,
            **data,
        )


# ── Stage 3: Content Brief ────────────────────────────────────────────


@dataclass
class PlatformContentPlan:
    """Per-platform content direction within a ContentBrief."""

    platform: str
    content_type: str  # "post", "carousel", "video", "article", "answer", "pin"
    hook_direction: str
    tone: str
    cta_strategy: str
    angle: str
    key_points: list[str] = field(default_factory=list)
    character_limit: Optional[int] = None
    media_type: str = "text"  # "text", "image", "video", "carousel"


@dataclass
class ContentBrief:
    """Strategic content direction produced by the Content Agent (Step 3).

    Produced by content_agent.py from ResearchBrief + brand_style.json.
    Consumed by writer_agent.py to generate MasterContent.
    """

    # Core
    topic: str
    core_message: str = ""
    target_audience: str = ""
    target_emotion: str = "calm"

    # Strategic
    core_angle: str = ""
    hook_direction: str = "curiosity"
    cta_strategy: str = "top_of_funnel"

    # Per-platform plans
    platform_plans: list[PlatformContentPlan] = field(default_factory=list)

    # Brand reference
    brand_voice_refs: dict[str, Any] = field(default_factory=dict)
    brand_values: list[str] = field(default_factory=list)

    # Evidence & sources
    evidence_to_use: list[str] = field(default_factory=list)
    keyword_targets: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)

    # Source brief (for audit trail)
    source_research_brief: Optional[str] = None

    # Metadata
    generated_at: str = ""
    llm_used: bool = False

    def __post_init__(self):
        if not self.generated_at:
            self.generated_at = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["_schema"] = "ContentBrief-v1"
        return result

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    def save(self, path: Path | str) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json(), encoding="utf-8")
        return path

    @classmethod
    def from_json(cls, path_or_str: Path | str) -> ContentBrief:
        if isinstance(path_or_str, Path):
            data = json.loads(Path(path_or_str).read_text(encoding="utf-8"))
        elif isinstance(path_or_str, str) and (
                path_or_str.startswith("{") or path_or_str.startswith("[")
        ):
            data = json.loads(path_or_str)
        else:
            data = json.loads(Path(path_or_str).read_text(encoding="utf-8"))
        data.pop("_schema", None)
        plans = [PlatformContentPlan(**p) for p in data.pop("platform_plans", [])]
        return cls(platform_plans=plans, **data)


# ── Stage 6: Validation Result ────────────────────────────────────────


@dataclass
class ValidationIssue:
    """A single validation finding."""

    field: str
    severity: str  # "error", "warning", "info"
    message: str
    current_value: str = ""
    expected: str = ""


@dataclass
class ValidationResult:
    """Output of the validation gate (Step 6)."""

    passed: bool
    topic: str = ""
    platform: str = ""
    issues: list[ValidationIssue] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    validated_at: str = ""

    def __post_init__(self):
        if not self.validated_at:
            self.validated_at = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def pass_result(cls, topic: str = "", platform: str = "") -> ValidationResult:
        return cls(passed=True, topic=topic, platform=platform)

    @classmethod
    def fail_result(
        cls, errors: list[str], topic: str = "", platform: str = ""
    ) -> ValidationResult:
        return cls(passed=False, topic=topic, platform=platform, errors=errors)

    def merge(self, other: ValidationResult) -> ValidationResult:
        """Merge another validation result into this one."""
        self.issues.extend(other.issues)
        self.errors.extend(other.errors)
        self.warnings.extend(other.warnings)
        self.passed = self.passed and other.passed
        return self


# ── Media Generation Result ───────────────────────────────────────────


@dataclass
class MediaGenerationResult:
    """Output of the media agent for one asset."""

    asset_type: str
    platform: str
    purpose: str
    woopsocial_media_id: Optional[str] = None
    local_path: Optional[str] = None
    url: Optional[str] = None
    success: bool = False
    error: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# ── Pipeline Context (runtime state for the orchestrator) ─────────────


@dataclass
class PipelineContext:
    """Runtime context carried through the pipeline steps.

    Tracks which steps completed, output paths, and any failures.
    The orchestrator uses this for partial runs and resume-from-failure.
    """

    # Identity
    pipeline_id: str = ""
    topic: str = ""

    # Step outputs
    research_brief_path: Optional[str] = None
    content_brief_path: Optional[str] = None
    master_content_path: Optional[str] = None
    packages_dir: Optional[str] = None
    media_results_dir: Optional[str] = None
    output_dir: Optional[str] = None

    # In-memory step objects (not serialized — for runtime use)
    research_brief: Optional["ResearchBrief"] = None
    content_brief: Optional["ContentBrief"] = None
    master_content: Optional[dict] = None
    media_results: Optional[dict] = None
    publish_results: Optional[dict] = None

    # Step statuses (dict keyed by PipelineStep.value)
    steps: dict[str, dict] = field(default_factory=dict)
    output_paths: dict[str, str] = field(default_factory=dict)
    validation_results: dict[str, dict] = field(default_factory=dict)

    # Results
    packages_count: int = 0
    published_count: int = 0
    failed_count: int = 0
    all_completed: bool = False
    errors: dict[str, str] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    # Runtime
    started_at: str = ""
    completed_at: str = ""
    total_duration_seconds: float = 0.0
    publish_mode: str = "dry_run"  # "dry_run", "publish", "queue"

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dict, respecting fields that should be in reports."""
        result = {
            "topic": self.topic,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "all_completed": self.all_completed,
            "output_dir": self.output_dir,
            "steps": self.steps,
            "output_paths": self.output_paths,
            "errors": self.errors,
            "validation_results": self.validation_results,
            "packages_count": self.packages_count,
            "published_count": self.published_count,
            "failed_count": self.failed_count,
            "warnings": self.warnings,
            "publish_mode": self.publish_mode,
        }
        return result

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    def save(self, path: Path | str) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json(), encoding="utf-8")
        return path

    def add_error(self, step_key: str, detail: Any) -> None:
        """Record an error for a pipeline step."""
        self.errors[step_key] = str(detail)

    @classmethod
    def create(cls, topic: str) -> PipelineContext:
        return cls(
            pipeline_id=datetime.utcnow().strftime("pipe-%Y%m%d-%H%M%S"),
            topic=topic,
            started_at=datetime.utcnow().isoformat() + "Z",
        )
