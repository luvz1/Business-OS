"""Decision Quality Tracker — Part 9: Decision Quality Tracking.

Scores every executive decision on evidence quality, tracks outcomes
over time, calculates KPIs (correct decision rate, reversal rate,
avg evidence per decision), and generates quality reports.

Integrates with:
  - dispatch_engine.py (post-dispatch quality scoring)
  - Continuous Learning Department (event logging)
  - Knowledge Graph (metric registration)
  - CEO Dashboard (quality report feed)

Usage:
    from decision_quality_tracker import DecisionQualityTracker

    tracker = DecisionQualityTracker()
    quality = tracker.score_dispatch("DSP-2026-07-07-2A3E11AA")
    report = tracker.generate_report()
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────────

EXEC_DIR = Path(__file__).resolve().parent
DISPATCHES_DIR = EXEC_DIR / "dispatches"
QUALITY_DIR = EXEC_DIR / "quality"
EVIDENCE_DIR = DISPATCHES_DIR / "evidence"

for d in [QUALITY_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Scoring Dimensions ─────────────────────────────────────────────────────────

SCORE_DIMENSIONS = [
    {"key": "evidence_sufficiency",  "label": "Evidence Sufficiency",  "weight": 30},
    {"key": "chain_completeness",    "label": "Chain Completeness",    "weight": 20},
    {"key": "decision_clarity",      "label": "Decision Clarity",      "weight": 20},
    {"key": "traceability",          "label": "Traceability",          "weight": 15},
    {"key": "timeliness",            "label": "Timeliness",            "weight": 15},
]

GRADE_THRESHOLDS = [
    (90, "A", "Excellent"),
    (80, "B", "Good"),
    (65, "C", "Adequate"),
    (50, "D", "Poor"),
    (0,  "F", "Failing"),
]

BUSINESS_DIR = EXEC_DIR.parent


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:12]


def _grade_from_percentage(pct: float) -> dict:
    """Convert a percentage score (0-100) to a letter grade."""
    for threshold, grade, description in GRADE_THRESHOLDS:
        if pct >= threshold:
            return {"grade": grade, "description": description}
    return {"grade": "F", "description": "Failing"}


# ═══════════════════════════════════════════════════════════════════════════════
# DECISION QUALITY TRACKER
# ═══════════════════════════════════════════════════════════════════════════════


class DecisionQualityTracker:
    """Scores and tracks the quality of executive decisions over time.

    Each dispatch is scored on 5 dimensions:
      1. Evidence Sufficiency (30%)  — Does the decision cite adequate evidence?
      2. Chain Completeness (20%)    — Were all required departments dispatched?
      3. Decision Clarity (20%)      — Is the decision text clear and actionable?
      4. Traceability (15%)          — Are evidence sources trackable?
      5. Timeliness (15%)            — Was the decision made in reasonable time?

    Outcomes can be recorded later (correct/incorrect) and KPIs calculated
    from the full history.
    """

    def __init__(self):
        self.quality_dir = QUALITY_DIR
        self.scores: list[dict] = []

    # ═══════════════════════════════════════════════════════════════════════
    # SCORING
    # ═══════════════════════════════════════════════════════════════════════

    def score_dispatch(self, dispatch_id: str) -> dict:
        """Score a single dispatch on all quality dimensions.

        Args:
            dispatch_id: The dispatch ID (e.g., "DSP-2026-07-07-2A3E11AA").

        Returns:
            Quality score dict with dimension scores, overall score, and grade.
        """
        log_path = DISPATCHES_DIR / f"{dispatch_id}.json"
        if not log_path.exists():
            return {
                "quality_id": f"Q-{dispatch_id}",
                "dispatch_id": dispatch_id,
                "error": f"Dispatch log not found: {log_path}",
                "status": "error",
            }

        try:
            with open(log_path, "r", encoding="utf-8") as f:
                dispatch = json.load(f)
        except (json.JSONDecodeError, OSError) as exc:
            return {
                "quality_id": f"Q-{dispatch_id}",
                "dispatch_id": dispatch_id,
                "error": f"Cannot parse dispatch log: {exc}",
                "status": "error",
            }

        # ── Dimension scores ─────────────────────────────────────────────
        dim_scores = {}

        # 1. Evidence Sufficiency (30%)
        n_evidence = dispatch.get("n_evidence", 0)
        chain_length = dispatch.get("chain_length", 1)
        # Expect at least 1 evidence item per department in the chain
        expected_evidence = max(chain_length, 1)
        evidence_ratio = min(n_evidence / expected_evidence, 1.0)
        dim_scores["evidence_sufficiency"] = round(evidence_ratio * 100, 1)

        # 2. Chain Completeness (20%)
        failed_at = dispatch.get("failed_at")
        if failed_at:
            # Partial completion — score based on how far it got
            failed_idx = dispatch["chain"].index(failed_at) if failed_at in dispatch.get("chain", []) else 0
            chain_ratio = failed_idx / max(chain_length, 1)
            dim_scores["chain_completeness"] = round(chain_ratio * 100, 1)
        else:
            dim_scores["chain_completeness"] = 100.0

        # 3. Decision Clarity (20%)
        decision_text = dispatch.get("decision", "")
        if len(decision_text) >= 50:
            dim_scores["decision_clarity"] = 100.0
        elif len(decision_text) >= 20:
            dim_scores["decision_clarity"] = 75.0
        elif len(decision_text) >= 10:
            dim_scores["decision_clarity"] = 50.0
        else:
            dim_scores["decision_clarity"] = 25.0

        # 4. Traceability (15%)
        directives = dispatch.get("directives", [])
        has_inbox_paths = any(d.get("inbox_path") for d in directives)
        has_evidence_files = n_evidence > 0
        trace_score = 0
        if has_inbox_paths:
            trace_score += 50
        if has_evidence_files:
            trace_score += 50
        dim_scores["traceability"] = float(trace_score)

        # 5. Timeliness (15%)
        started = dispatch.get("started_at", "")
        completed = dispatch.get("completed_at", "")
        if started and completed:
            fmt = "%Y-%m-%dT%H:%M:%SZ"
            try:
                s = datetime.strptime(started, fmt)
                e = datetime.strptime(completed, fmt)
                duration_s = (e - s).total_seconds()
                # Under 60s → excellent, under 300s → good, under 3600s → adequate
                if duration_s < 60:
                    dim_scores["timeliness"] = 100.0
                elif duration_s < 300:
                    dim_scores["timeliness"] = 80.0
                elif duration_s < 3600:
                    dim_scores["timeliness"] = 60.0
                else:
                    dim_scores["timeliness"] = 40.0
            except (ValueError, TypeError):
                dim_scores["timeliness"] = 50.0
        else:
            dim_scores["timeliness"] = 50.0

        # ── Overall score ────────────────────────────────────────────────
        overall = 0.0
        breakdown = []
        for dim in SCORE_DIMENSIONS:
            key = dim["key"]
            weight = dim["weight"]
            score = dim_scores.get(key, 0)
            weighted = score * (weight / 100)
            overall += weighted
            breakdown.append({
                "dimension": dim["label"],
                "score": score,
                "weight": weight,
                "weighted": round(weighted, 1),
            })

        overall = round(overall, 1)
        grade = _grade_from_percentage(overall)

        # ── Build quality record ─────────────────────────────────────────
        quality_id = f"Q-{dispatch_id}"
        quality_record = {
            "quality_id": quality_id,
            "dispatch_id": dispatch_id,
            "decision_type": dispatch.get("decision_type", ""),
            "overall_score": overall,
            "grade": grade["grade"],
            "grade_description": grade["description"],
            "dimensions": breakdown,
            "n_evidence": n_evidence,
            "chain_length": chain_length,
            "failed_at": failed_at,
            "scored_at": _now_iso(),
            "status": "scored",
        }

        # ── Persist ──────────────────────────────────────────────────────
        self._save_quality_record(quality_record)
        self.scores.append(quality_record)

        return quality_record

    def score_all_dispatches(self, force: bool = False) -> list[dict]:
        """Score every dispatch log not yet scored.

        Args:
            force: If True, re-score already scored dispatches.

        Returns:
            List of quality records.
        """
        records = []
        if not DISPATCHES_DIR.exists():
            return records

        # Determine which are already scored
        scored_ids = set()
        if not force:
            for qf in QUALITY_DIR.glob("Q-*.json"):
                try:
                    qr = json.loads(qf.read_text(encoding="utf-8"))
                    scored_ids.add(qr.get("dispatch_id", ""))
                except (json.JSONDecodeError, OSError):
                    pass

        for fpath in sorted(DISPATCHES_DIR.glob("DSP-*.json")):
            try:
                data = json.loads(fpath.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            did = data.get("dispatch_id", fpath.stem)
            if did in scored_ids and not force:
                continue
            record = self.score_dispatch(did)
            if record.get("status") != "error":
                records.append(record)

        return records

    # ═══════════════════════════════════════════════════════════════════════
    # OUTCOME TRACKING
    # ═══════════════════════════════════════════════════════════════════════

    def record_outcome(
        self,
        quality_id: str,
        correct: bool,
        outcome_evidence: str = "",
        verdict: str = "",
    ) -> dict:
        """Record whether a scored decision turned out to be correct or incorrect.

        Args:
            quality_id: Quality record ID (Q-DSP-...).
            correct: True if the decision was correct, False if incorrect.
            outcome_evidence: Evidence supporting the outcome assessment.
            verdict: Optional verdict string (e.g., "product_launched").

        Returns:
            Updated quality record with outcome data.
        """
        quality_path = QUALITY_DIR / f"{quality_id}.json"
        if not quality_path.exists():
            return {
                "quality_id": quality_id,
                "error": f"Quality record not found: {quality_id}",
                "status": "error",
            }

        try:
            record = json.loads(quality_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            return {"quality_id": quality_id, "error": str(exc), "status": "error"}

        record["outcome"] = {
            "correct": correct,
            "outcome_label": "correct" if correct else "incorrect",
            "outcome_evidence": outcome_evidence,
            "verdict": verdict,
            "recorded_at": _now_iso(),
        }
        record["status"] = "outcome_recorded"

        self._save_quality_record(record)
        return record

    # ═══════════════════════════════════════════════════════════════════════
    # KPI CALCULATION
    # ═══════════════════════════════════════════════════════════════════════

    def calculate_kpis(self) -> dict:
        """Calculate quality KPIs from all scored + outcome-tracked decisions.

        Returns:
            Dict with:
              - total_scored
              - avg_score
              - avg_grade
              - correct_count / incorrect_count / pending_outcome
              - correct_rate
              - avg_evidence_per_decision
              - dimension_averages
        """
        records = []
        for qf in QUALITY_DIR.glob("Q-*.json"):
            try:
                records.append(json.loads(qf.read_text(encoding="utf-8")))
            except (json.JSONDecodeError, OSError):
                continue

        if not records:
            return {
                "total_scored": 0,
                "avg_score": 0,
                "avg_grade": "N/A",
                "correct_count": 0,
                "incorrect_count": 0,
                "pending_outcome": 0,
                "correct_rate": 0,
                "avg_evidence_per_decision": 0,
                "dimension_averages": {},
            }

        total = len(records)
        avg_score = sum(r.get("overall_score", 0) for r in records) / total

        correct_count = sum(1 for r in records if r.get("outcome", {}).get("correct") is True)
        incorrect_count = sum(1 for r in records if r.get("outcome", {}).get("correct") is False)
        pending_outcome = total - correct_count - incorrect_count
        correct_rate = (correct_count / max(correct_count + incorrect_count, 1)) * 100 if (correct_count + incorrect_count) > 0 else 0

        avg_evidence = sum(r.get("n_evidence", 0) for r in records) / total

        # Dimension averages
        dim_keys = [d["key"] for d in SCORE_DIMENSIONS]
        dim_averages = {}
        for key in dim_keys:
            scores = []
            for r in records:
                for dim in r.get("dimensions", []):
                    if dim.get("dimension", "").lower().replace(" ", "_") == key:
                        scores.append(dim.get("score", 0))
            dim_averages[key] = round(sum(scores) / max(len(scores), 1), 1) if scores else 0

        grade = _grade_from_percentage(avg_score)

        return {
            "total_scored": total,
            "avg_score": round(avg_score, 1),
            "avg_grade": grade["grade"],
            "correct_count": correct_count,
            "incorrect_count": incorrect_count,
            "pending_outcome": pending_outcome,
            "correct_rate": round(correct_rate, 1),
            "avg_evidence_per_decision": round(avg_evidence, 1),
            "dimension_averages": dim_averages,
        }

    # ═══════════════════════════════════════════════════════════════════════
    # REPORTING
    # ═══════════════════════════════════════════════════════════════════════

    def generate_report(self) -> dict:
        """Generate a comprehensive quality report.

        Returns:
            Dict with report metadata, KPIs, and per-dispatch quality scores.
        """
        kpis = self.calculate_kpis()
        records = []
        for qf in sorted(QUALITY_DIR.glob("Q-*.json")):
            try:
                records.append(json.loads(qf.read_text(encoding="utf-8")))
            except (json.JSONDecodeError, OSError):
                continue

        report = {
            "report_id": f"QR-{_today_str()}-{_short_id()[:4].upper()}",
            "generated_at": _now_iso(),
            "date": _today_str(),
            "kpis": kpis,
            "scored_decisions": [
                {
                    "quality_id": r["quality_id"],
                    "dispatch_id": r["dispatch_id"],
                    "decision_type": r.get("decision_type", ""),
                    "overall_score": r.get("overall_score", 0),
                    "grade": r.get("grade", "?"),
                    "n_evidence": r.get("n_evidence", 0),
                    "outcome": r.get("outcome", {}).get("outcome_label", "pending"),
                }
                for r in records
            ],
        }

        # Save report
        report_dir = QUALITY_DIR / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)
        report_path = report_dir / f"quality-report-{_today_str()}.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        # Also write latest
        latest_path = QUALITY_DIR / "latest-quality-report.json"
        with open(latest_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        return report

    def audit(self) -> dict:
        """Run a full quality audit and return actionable findings.

        Returns:
            Dict with audit findings, recommendations, and severity levels.
        """
        kpis = self.calculate_kpis()
        findings = []

        # Check if any dispatches are unscored
        scored_ids = set()
        for qf in QUALITY_DIR.glob("Q-*.json"):
            try:
                qr = json.loads(qf.read_text(encoding="utf-8"))
                scored_ids.add(qr.get("dispatch_id", ""))
            except (json.JSONDecodeError, OSError):
                continue

        unscored = 0
        if DISPATCHES_DIR.exists():
            for fpath in DISPATCHES_DIR.glob("DSP-*.json"):
                did = fpath.stem
                if did not in scored_ids:
                    unscored += 1

        if unscored:
            findings.append({
                "severity": "medium",
                "finding": f"{unscored} dispatches have not been quality-scored yet",
                "recommendation": "Run score_all_dispatches() to close the gap",
            })

        # Check score trends
        if kpis["total_scored"] > 0:
            if kpis["avg_score"] < 70:
                findings.append({
                    "severity": "high",
                    "finding": f"Average quality score is {kpis['avg_score']} (below 70 threshold)",
                    "recommendation": "Review low-scoring dimensions and tighten evidence requirements",
                })

            if kpis["pending_outcome"] > 0:
                findings.append({
                    "severity": "low",
                    "finding": f"{kpis['pending_outcome']} scored decisions have no outcome recorded yet",
                    "recommendation": "Record outcomes as they become observable",
                })

            # Dimension-specific findings
            for dim_key, avg in kpis.get("dimension_averages", {}).items():
                if avg < 60:
                    dim_label = next(
                        (d["label"] for d in SCORE_DIMENSIONS if d["key"] == dim_key),
                        dim_key,
                    )
                    findings.append({
                        "severity": "medium",
                        "finding": f"Low score in '{dim_label}': {avg}/100",
                        "recommendation": f"Review {dim_key.replace('_', ' ')} criteria and add checks",
                    })

        if not findings:
            findings.append({
                "severity": "info",
                "finding": "No audit findings — all quality checks pass",
                "recommendation": "Continue monitoring",
            })

        return {
            "audit_id": f"AUDIT-{_today_str()}-{_short_id()[:4].upper()}",
            "generated_at": _now_iso(),
            "kpis": kpis,
            "findings": findings,
            "findings_count": len(findings),
        }

    # ═══════════════════════════════════════════════════════════════════════
    # HEALTH CHECK
    # ═══════════════════════════════════════════════════════════════════════

    def health_check(self) -> dict:
        """Check that the quality tracker infrastructure is functioning."""
        health = {
            "status": "healthy",
            "quality_dir_exists": QUALITY_DIR.exists(),
            "dispatches_dir_exists": DISPATCHES_DIR.exists(),
            "evidence_dir_exists": EVIDENCE_DIR.exists(),
            "quality_records": len(list(QUALITY_DIR.glob("Q-*.json"))),
            "dispatch_logs": len(list(DISPATCHES_DIR.glob("DSP-*.json"))),
            "evidence_files": len(list(EVIDENCE_DIR.glob("*.json"))),
        }
        # Degrade if key dirs missing
        if not DISPATCHES_DIR.exists():
            health["status"] = "degraded"
        if not QUALITY_DIR.exists():
            health["status"] = "degraded"
        return health

    # ═══════════════════════════════════════════════════════════════════════
    # PERSISTENCE
    # ═══════════════════════════════════════════════════════════════════════

    def _save_quality_record(self, record: dict):
        """Persist a quality record to the quality directory."""
        quality_path = QUALITY_DIR / f"{record['quality_id']}.json"
        with open(quality_path, "w", encoding="utf-8") as f:
            json.dump(record, f, indent=2, ensure_ascii=False, default=str)


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def _print_table(rows: list[list[str]], headers: list[str]) -> None:
    """Print a simple aligned table."""
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(cell))
    sep = "  ".join("-" * w for w in col_widths)
    header_line = "  ".join(h.ljust(w) for h, w in zip(headers, col_widths))
    print(f"  {header_line}")
    print(f"  {sep}")
    for row in rows:
        line = "  ".join(c.ljust(w) for c, w in zip(row, col_widths))
        print(f"  {line}")


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Decision Quality Tracker — Part 9: Decision Quality Tracking"
    )
    parser.add_argument("--health", action="store_true",
                        help="Check tracker health")
    parser.add_argument("--track", type=str, default="",
                        help="Score a specific dispatch by ID")
    parser.add_argument("--track-all", action="store_true",
                        help="Score all dispatches not yet scored")
    parser.add_argument("--force", action="store_true",
                        help="Re-score already scored dispatches (use with --track-all)")
    parser.add_argument("--report", action="store_true",
                        help="Generate quality report")
    parser.add_argument("--audit", action="store_true",
                        help="Full quality audit")
    parser.add_argument("--kpis", action="store_true",
                        help="Show KPI summary")
    parser.add_argument("--update-outcome", type=str, default="",
                        help="Quality ID to update (use with --correct / --incorrect)")
    parser.add_argument("--correct", action="store_true",
                        help="Mark outcome as correct (use with --update-outcome)")
    parser.add_argument("--incorrect", action="store_true",
                        help="Mark outcome as incorrect (use with --update-outcome)")

    args = parser.parse_args()
    tracker = DecisionQualityTracker()

    if args.health:
        health = tracker.health_check()
        print(json.dumps(health, indent=2))
        icon = "✅" if health["status"] == "healthy" else "⚠️"
        print(f"\n  {icon} Health: {health['status'].upper()}")
        print(f"  Quality records: {health['quality_records']}")
        print(f"  Dispatch logs: {health['dispatch_logs']}")
        print(f"  Evidence files: {health['evidence_files']}")
        return 0

    if args.track:
        result = tracker.score_dispatch(args.track)
        print(json.dumps(result, indent=2, default=str))
        icon = "✅" if result.get("status") != "error" else "❌"
        print(f"\n  {icon} {result.get('dispatch_id', '?')}: "
              f"{result.get('overall_score', 0)} ({result.get('grade', '?')})")
        for dim in result.get("dimensions", []):
            bar = "█" * int(dim["score"] / 10) + "░" * (10 - int(dim["score"] / 10))
            print(f"    {dim['dimension']:30s} {bar} {dim['score']:5.1f}")
        return 0

    if args.track_all:
        records = tracker.score_all_dispatches(force=args.force)
        if not records:
            print("  No dispatches to score (or all already scored). Use --force to re-score.")
        else:
            print(f"\n  Scored {len(records)} dispatches:")
            for r in records:
                icon = "✅" if r.get("grade") in ("A", "B") else "⚠️"
                print(f"  {icon} {r['dispatch_id']}: {r['overall_score']} ({r['grade']})")
        return 0

    if args.report:
        report = tracker.generate_report()
        print(json.dumps(report, indent=2))
        kpi = report.get("kpis", {})
        print(f"\n  Quality Report — {report['date']}")
        print(f"  Score: {kpi.get('avg_score', '?')} ({kpi.get('avg_grade', '?')})")
        print(f"  Decisions scored: {kpi.get('total_scored', 0)}")
        print(f"  Correct rate: {kpi.get('correct_rate', 0)}%")
        return 0

    if args.audit:
        audit_result = tracker.audit()
        print(json.dumps(audit_result, indent=2))
        kpi = audit_result.get("kpis", {})
        print(f"\n  Quality Audit — {audit_result['audit_id']}")
        print(f"  Avg score: {kpi.get('avg_score', '?')} ({kpi.get('avg_grade', '?')})")
        print(f"  Findings: {audit_result['findings_count']}")
        for f in audit_result.get("findings", []):
            sev_icon = {"high": "🔴", "medium": "🟡", "low": "🟢", "info": "ℹ️"}
            print(f"  {sev_icon.get(f['severity'], '•')} [{f['severity'].upper()}] {f['finding']}")
        return 0

    if args.kpis:
        kpis = tracker.calculate_kpis()
        _print_table(
            [["Total Scored", str(kpis["total_scored"])],
             ["Avg Score", str(kpis["avg_score"])],
             ["Avg Grade", kpis["avg_grade"]],
             ["Correct", str(kpis["correct_count"])],
             ["Incorrect", str(kpis["incorrect_count"])],
             ["Pending", str(kpis["pending_outcome"])],
             ["Correct Rate", f"{kpis['correct_rate']}%"],
             ["Avg Evidence/Decision", str(kpis["avg_evidence_per_decision"])]],
            ["Metric", "Value"],
        )
        if kpis.get("dimension_averages"):
            print("\n  Dimension Averages:")
            for key, avg in kpis["dimension_averages"].items():
                bar = "█" * int(avg / 10) + "░" * (10 - int(avg / 10))
                print(f"    {key.replace('_', ' ').title():30s} {bar} {avg:5.1f}")
        return 0

    if args.update_outcome:
        if not args.correct and not args.incorrect:
            print("  Error: Use --correct or --incorrect with --update-outcome")
            return 1
        result = tracker.record_outcome(
            quality_id=args.update_outcome,
            correct=args.correct,
            outcome_evidence="Recorded via CLI",
        )
        print(json.dumps(result, indent=2))
        icon = "✅" if result.get("status") != "error" else "❌"
        outcome = "CORRECT" if args.correct else "INCORRECT"
        print(f"\n  {icon} {result.get('quality_id', '?')}: {outcome}")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
