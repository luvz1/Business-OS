"""Decision Approval Gate — hierarchical approval between Content Factory and Publishing.

This gate enforces the business hierarchy: content does NOT post autonomously.
Every post for Playwright-managed platforms (Reddit, Quora, Medium) must pass
through a decision gate that checks for active, approved decisions from the
Decision-Executive Department before being eligible for publishing.

Pipeline:
  1. Content Factory pipeline saves to  pending-publishes/{platform}/pending/
  2. Decision Gate reads active decisions from Decision-Executive
  3. LLM matches pending content against active decisions
  4. Matched content → approved/ (eligible for poster scripts)
  5. Unmatched content → stays in pending/ + logged as "awaiting decision"

Usage:
    python scripts/decision_gate.py --process          # Evaluate all pending
    python scripts/decision_gate.py --process --auto    # Auto-approve all
    python scripts/decision_gate.py --list-pending      # Show pending items
    python scripts/decision_gate.py --list-approved     # Show approved items
    python scripts/decision_gate.py --list-decisions    # Show active decisions
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# ── LLM Imports ─────────────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import call_llm_json, now_iso, short_id

logger = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = FACTORY_DIR / "output"
PENDING_BASE = OUTPUT_DIR / "pending-publishes"

BUSINESS_DIR = FACTORY_DIR.parent.parent  # Digital-Products-Business
DECISION_DIR = BUSINESS_DIR / "Decision-Executive"
DISPATCHES_DIR = DECISION_DIR / "dispatches"
DECISIONS_LOG = DECISION_DIR / "decisions-log.md"

DECISION_LOG_FILE = FACTORY_DIR / "output" / "publishing" / "decision_gate_log.jsonl"

# ── Platforms managed by decision gate (Playwright platforms) ──────────────────
PLAYWRIGHT_PLATFORMS = {"reddit", "quora", "medium"}


def _ensure_dirs() -> None:
    """Ensure all required directories exist."""
    for platform in PLAYWRIGHT_PLATFORMS:
        (PENDING_BASE / platform / "pending").mkdir(parents=True, exist_ok=True)
        (PENDING_BASE / platform / "approved").mkdir(parents=True, exist_ok=True)
        (PENDING_BASE / platform / "archived").mkdir(parents=True, exist_ok=True)
        (PENDING_BASE / platform / "errors").mkdir(parents=True, exist_ok=True)
    DECISION_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)


if load_dotenv:
    load_dotenv(FACTORY_DIR.parent.parent.parent / ".env", override=True)


# ── Decision Loading ─────────────────────────────────────────────────────────


def load_active_decisions() -> list[dict]:
    """Load active decisions from Decision-Executive dispatches.

    Returns a list of decision dicts with type, description, and chain info.
    """
    decisions = []

    # Load from structured dispatch files
    if DISPATCHES_DIR.exists():
        for f in sorted(DISPATCHES_DIR.glob("*.json")):
            if f.name == "latest-dispatch.json":
                continue
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                if data.get("status") in ("completed", "active"):
                    decisions.append({
                        "source": "dispatch",
                        "file": f.name,
                        "dispatch_id": data.get("dispatch_id", ""),
                        "decision_type": data.get("decision_type", ""),
                        "decision": data.get("decision", ""),
                        "chain": data.get("chain", []),
                        "status": data.get("status", ""),
                        "timestamp": data.get("completed_at", data.get("started_at", "")),
                    })
            except (json.JSONDecodeError, OSError):
                continue

    # Load from decisions-log.md (parse markdown table)
    if DECISIONS_LOG.exists():
        try:
            text = DECISIONS_LOG.read_text(encoding="utf-8")
            # Parse active decisions section
            in_active = False
            for line in text.split("\n"):
                if line.strip().startswith("## Active Decisions"):
                    in_active = True
                    continue
                if in_active and line.strip().startswith("## "):
                    break
                if in_active and "|" in line and line.count("|") >= 5:
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) >= 6 and parts[1] and parts[2] and parts[3]:
                        decisions.append({
                            "source": "decisions-log",
                            "decision_id": parts[1],
                            "decision_type": parts[2],
                            "decision": parts[3],
                            "active_since": parts[4],
                            "chain_length": parts[5],
                        })
        except OSError:
            pass

    return decisions


def load_decision_directives() -> list[dict]:
    """Load department-specific directives from Department-Communication inboxes.

    Returns directives that contain actionable instructions for Content Factory
    and Publishing.
    """
    directives = []
    comms_dir = BUSINESS_DIR / "Department-Communication" / "Inboxes"

    for dept in ["Content-Factory", "Publishing"]:
        inbox_dir = comms_dir / dept
        if not inbox_dir.exists():
            continue
        for f in sorted(inbox_dir.glob("*.json")):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                if data.get("type") in ("research_dispatch",):
                    directives.append({
                        "source": "inbox",
                        "department": dept,
                        "file": f.name,
                        "report_type": data.get("report_type", ""),
                        "title": data.get("title", ""),
                        "summary": data.get("summary", ""),
                        "priority": data.get("priority", ""),
                        "sent_at": data.get("sent_at", ""),
                    })
            except (json.JSONDecodeError, OSError):
                continue

    return directives


# ── Pending Content Scanning ────────────────────────────────────────────────


def list_pending(platform: Optional[str] = None) -> list[tuple[Path, str]]:
    """List all pending content across Playwright platforms.

    Returns list of (file_path, platform) tuples.
    """
    pending = []
    platforms = [platform] if platform else PLAYWRIGHT_PLATFORMS
    for plat in platforms:
        pending_dir = PENDING_BASE / plat / "pending"
        if pending_dir.exists():
            for f in sorted(pending_dir.glob("*.json")):
                if f.is_file():
                    pending.append((f, plat))
    return pending


def list_approved(platform: Optional[str] = None) -> list[Path]:
    """List all approved content items ready for posting."""
    approved = []
    platforms = [platform] if platform else PLAYWRIGHT_PLATFORMS
    for plat in platforms:
        approved_dir = PENDING_BASE / plat / "approved"
        if approved_dir.exists():
            for f in sorted(approved_dir.glob("*.json")):
                if f.is_file():
                    approved.append(f)
    return approved


# ── LLM-Powered Decision Matching ───────────────────────────────────────────


def match_content_to_decisions(
    content: dict,
    decisions: list[dict],
    directives: list[dict],
    platform: str,
) -> dict:
    """Use NVIDIA LLM to match pending content against active decisions.

    Returns:
        Dict with:
          - matched: bool
          - matched_decisions: list of matching decision descriptions
          - confidence: str (high/medium/low)
          - rationale: str
    """
    # Extract content summary for matching
    hook = content.get("hook", "")[:200]
    body = (content.get("formatted_caption", "") or
            content.get("body", "") or
            content.get("full_script", ""))[:300]
    topic = content.get("topic", hook)[:100]

    # Format decision summary for the prompt
    decision_summary = "\n".join([
        f"  - [{d.get('decision_type', '?')}] {d.get('decision', '')[:200]}"
        for d in decisions[:20]  # cap at 20 to avoid prompt overflow
    ]) or "  (no active decisions found)"

    directive_summary = "\n".join([
        f"  - [{d.get('department', '?')}] {d.get('title', '')[:200]}"
        for d in directives[:10]
    ]) or "  (no recent directives)"

    prompt = f"""You are the Decision Gate for Blueprint Studios — a business operating system.
Your job is to determine whether a piece of pending publishing content is aligned
with the company's active strategic decisions and departmental directives.

CONTENT TO EVALUATE:
  Platform: {platform}
  Topic: {topic}
  Hook: {hook}
  Body preview: {body}

ACTIVE DECISIONS (from Decision-Executive Department):
{decision_summary}

DEPARTMENTAL DIRECTIVES (from Communication Hub):
{directive_summary}

Rules for matching:
1. Content must align with at least one active decision or directive
2. Consider brand fit for Blueprint Studios (mental wellness, nervous system, productivity)
3. Consider whether the content matches the intended platform
4. "daily_goal" decisions that mention publishing or content production count as blanket approval
5. "publishing_priority" decisions are strong approval signals
6. "content_priority" decisions that name topics matching the content are strong matches
7. If no active decisions exist but content is well-formed, mark as "low confidence — needs human review"
8. Reject content that has no hook, no body, or is clearly malformed

Output JSON:
{{"matched": true/false,
  "matched_decisions": ["decision type descriptions that match"],
  "confidence": "high"|"medium"|"low",
  "rationale": "Brief explanation of the match decision"}}

Return ONLY valid JSON, no markdown."""

    result = call_llm_json(prompt, task="strategy", temperature=0.2, max_tokens=512)

    if result and "matched" in result:
        return {
            "matched": bool(result["matched"]),
            "matched_decisions": result.get("matched_decisions", []),
            "confidence": result.get("confidence", "low"),
            "rationale": result.get("rationale", ""),
        }

    # Fallback: simple heuristic matching
    topic_lower = topic.lower()
    for d in decisions:
        decision_text = d.get("decision", "").lower()
        # Check if any decision text matches the topic
        for word in topic_lower.split():
            if len(word) > 3 and word in decision_text:
                return {
                    "matched": True,
                    "matched_decisions": [f"Topic word match: '{word}' in decision"],
                    "confidence": "low",
                    "rationale": f"Fallback: topic word '{word}' matched in decision text",
                }

    return {
        "matched": False,
        "matched_decisions": [],
        "confidence": "low",
        "rationale": "No decision match found — content requires human review",
    }


# ── Decision Gate Processing ────────────────────────────────────────────────


def _log_gate_event(entry: dict) -> None:
    """Log a gate decision event to the gate log."""
    DECISION_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DECISION_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "source": "decision_gate",
            "timestamp": now_iso(),
            **entry,
        }) + "\n")


def process_entry(
    entry_path: Path,
    platform: str,
    decisions: list[dict],
    directives: list[dict],
    auto_approve: bool = False,
) -> dict:
    """Process a single pending entry through the decision gate.

    Args:
        entry_path: Path to the pending JSON file.
        platform: Platform identifier (reddit, quora, medium).
        decisions: Active decisions from Decision-Executive.
        directives: Recent department directives.
        auto_approve: If True, approve all pending content without LLM eval.

    Returns:
        Dict with gate result.
    """
    try:
        data = json.loads(entry_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        return {"file": str(entry_path), "platform": platform,
                "status": "error", "error": f"Failed to parse: {e}"}

    content = data.get("content", {})
    entry_id = data.get("id", entry_path.stem)

    print(f"\n  [GATE] Evaluating: {entry_path.name}")

    # Step 1: Run decision matching
    if auto_approve:
        match_result = {
            "matched": True,
            "matched_decisions": ["auto-approve mode"],
            "confidence": "high",
            "rationale": "Auto-approve flag enabled — all pending content approved",
        }
    else:
        match_result = match_content_to_decisions(content, decisions, directives, platform)

    # Step 2: Apply gate decision
    approved_dir = PENDING_BASE / platform / "approved"
    pending_dir = PENDING_BASE / platform / "pending"

    if match_result["matched"]:
        # Move to approved
        dest = approved_dir / entry_path.name
        shutil.move(str(entry_path), str(dest))

        # Update the JSON with gate metadata
        try:
            data["decision_gate"] = {
                "status": "approved",
                "checked_at": now_iso(),
                "confidence": match_result["confidence"],
                "rationale": match_result["rationale"],
                "matched_decisions": match_result["matched_decisions"],
            }
            dest.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except OSError:
            pass

        print(f"  [GATE] ✅ APPROVED — {match_result['confidence']} confidence")
        if match_result.get("rationale"):
            print(f"         Rationale: {match_result['rationale'][:200]}")

        result = {
            "status": "approved",
            "file": str(entry_path),
            "platform": platform,
            "confidence": match_result["confidence"],
            "rationale": match_result["rationale"],
            "matched_decisions": match_result["matched_decisions"],
        }
    else:
        # Leave in pending, just log
        print(f"  [GATE] ⏳ PENDING — awaiting decision")
        if match_result.get("rationale"):
            print(f"         Reason: {match_result['rationale'][:200]}")

        result = {
            "status": "pending",
            "file": str(entry_path),
            "platform": platform,
            "confidence": match_result["confidence"],
            "rationale": match_result["rationale"],
            "matched_decisions": match_result["matched_decisions"],
        }

    # Log gate event
    _log_gate_event({
        "entry_id": entry_id,
        "platform": platform,
        "gate_status": result["status"],
        "confidence": match_result["confidence"],
        "matched_decisions": match_result["matched_decisions"],
        "rationale": match_result["rationale"],
    })

    return result


def process_all(
    auto_approve: bool = False,
    platform: Optional[str] = None,
) -> list[dict]:
    """Process all pending content through the decision gate.

    Args:
        auto_approve: If True, approve all without LLM evaluation.
        platform: Optional platform filter.

    Returns:
        List of gate result dicts.
    """
    _ensure_dirs()

    # Load decisions
    decisions = load_active_decisions()
    directives = load_decision_directives()

    print(f"\n  [GATE] Active decisions loaded: {len(decisions)}")
    print(f"  [GATE] Department directives loaded: {len(directives)}")
    if decisions:
        for d in decisions[:5]:
            print(f"         - [{d.get('decision_type', '?')}] {d.get('decision', '')[:100]}")

    # Scan pending
    pending = list_pending(platform)
    if not pending:
        print(f"  [GATE] No pending content across Playwright platforms.")
        return []

    print(f"\n  [GATE] Evaluating {len(pending)} pending items...")
    results = []

    for entry_path, plat in pending:
        result = process_entry(entry_path, plat, decisions, directives, auto_approve=auto_approve)
        results.append(result)

    # Summary
    approved = sum(1 for r in results if r.get("status") == "approved")
    pending_count = sum(1 for r in results if r.get("status") == "pending")
    errors = sum(1 for r in results if r.get("status") == "error")
    print(f"\n  [GATE] Summary: {approved} approved, {pending_count} pending, {errors} errors")
    return results


# ── CLI Helpers ─────────────────────────────────────────────────────────────


def show_pending() -> None:
    """Display all pending content."""
    pending = list_pending()
    if not pending:
        print("No pending content.")
        return

    print(f"\nPending ({len(pending)}):")
    for entry_path, platform in pending:
        try:
            data = json.loads(entry_path.read_text(encoding="utf-8"))
            hook = data.get("content", {}).get("hook", "")[:80]
            print(f"  [{platform.upper()}] {entry_path.name} — {hook}")
        except (json.JSONDecodeError, OSError):
            print(f"  [{platform.upper()}] {entry_path.name} [PARSE ERROR]")


def show_approved() -> None:
    """Display all approved content."""
    approved = list_approved()
    if not approved:
        print("No approved content.")
        return

    print(f"\nApproved ({len(approved)}):")
    for f in approved:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            hook = data.get("content", {}).get("hook", "")[:80]
            gate_status = data.get("decision_gate", {}).get("confidence", "?")
            print(f"  [{gate_status}] {f.parent.parent.name.upper()} — {hook}")
        except (json.JSONDecodeError, OSError):
            print(f"  {f.name} [PARSE ERROR]")


def show_decisions() -> None:
    """Display active decisions."""
    decisions = load_active_decisions()
    directives = load_decision_directives()

    print(f"\nActive Decisions ({len(decisions)}):")
    for d in decisions:
        print(f"  [{d.get('decision_type', '?')}] {d.get('decision', '')[:120]}")
        print(f"    Source: {d.get('source', '?')}")

    print(f"\nDepartment Directives ({len(directives)}):")
    for d in directives:
        print(f"  [{d.get('department', '?')}] {d.get('title', '')[:120]}")
        print(f"    Priority: {d.get('priority', '?')}")


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Decision Approval Gate — hierarchical approval for publishing"
    )
    parser.add_argument("--process", action="store_true",
                        help="Evaluate all pending content through the decision gate")
    parser.add_argument("--auto", action="store_true",
                        help="Auto-approve all pending (skip LLM evaluation)")
    parser.add_argument("--platform", type=str, choices=list(PLAYWRIGHT_PLATFORMS),
                        help="Filter to a specific platform")
    parser.add_argument("--list-pending", action="store_true",
                        help="List pending content")
    parser.add_argument("--list-approved", action="store_true",
                        help="List approved content")
    parser.add_argument("--list-decisions", action="store_true",
                        help="Show active decisions and directives")

    args = parser.parse_args()

    if args.list_pending:
        show_pending()
        return

    if args.list_approved:
        show_approved()
        return

    if args.list_decisions:
        show_decisions()
        return

    if args.process:
        process_all(auto_approve=args.auto, platform=args.platform)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
