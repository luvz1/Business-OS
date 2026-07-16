#!/usr/bin/env python3
"""
Agent: Reality Checker

Verifies brand claims against actual evidence by scanning markdown, HTML, and
text files for empirical-sounding claims and flagging those that lack inline
citations or references to data sources.

Trigger phrases detected:
  - "studies show", "research proves/indicates/suggests/demonstrates"
  - "X% of" (statistical claims)
  - "scientifically proven"
  - "according to research/study/data"
  - "data/evidence shows/indicates/suggests"
  - "majority/most/numerous/countless studies"
  - "proven/confirmed/demonstrated by research"
  - "X times more likely" (magnitude claims)
  - "decades of research/studies/data"

Usage:
    python agent.py --claim "92% of users improve their workflow"
    python agent.py --file path/to/content.md
    python agent.py --dir path/to/content/
    python agent.py --dir . --json
    python agent.py --help
"""

import re
import sys
import json
import logging
import argparse
from pathlib import Path
from typing import Any, Dict, List, Optional, Pattern, Tuple

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("reality-checker")


# ---------------------------------------------------------------------------
# Constants — claim triggers and citation patterns
# ---------------------------------------------------------------------------

# Claim trigger patterns: (compiled regex, human-readable label)
CLAIM_TRIGGERS: List[Tuple[Pattern[str], str]] = [
    (re.compile(r'(?i)studies\s+show'), "studies show"),
    (re.compile(r'(?i)research\s+(proves?|shows?|indicates?|suggests?|demonstrates?)'),
     "research claim"),
    (re.compile(r'(?i)(?<!\w)(\d+\.?\d*)\s*%\s+of'), "statistical claim"),
    (re.compile(r'(?i)scientifically\s+proven'), "scientifically proven"),
    (re.compile(r'(?i)according\s+to\s+(research|stud?y|data)'),
     "according to research"),
    (re.compile(r'(?i)(data|evidence)\s+(shows?|indicates?|suggests?|proves?|demonstrates?)'),
     "data/evidence claim"),
    (re.compile(r'(?i)(majority|most|many|numerous|countless)\s+studies?'),
     "study count claim"),
    (re.compile(r'(?i)(proven|confirmed|demonstrated)\s+by\s+(research|stud?ies)'),
     "proven by research"),
    (re.compile(r'(?i)(\d+)\s*times?\s+more\s+likely'), "magnitude claim"),
    (re.compile(r'(?i)(decades?\s+of\s+(research|stud?ies|data))'),
     "decades of research"),
]

# Citation markers that substantiate a claim
CITATION_RE: Pattern[str] = re.compile(
    r'\[\^?\d+\]'                          # [1] or [^1]
    r'|\[@[\w.-]+\]'                       # [@author]
    r'|\((?:https?|ftp)://[^)]+\)'        # (https://...)
    r'|\[.*?\]\((?:https?|ftp)://[^)]+\)' # [text](url) markdown link
    r'|\([Ss]ource[s]?:\s*[^)]+\)'        # (Source: ...)
    r'|\([Ss]ee\s+[^)]+\)'                # (see Appendix / see Section)
    r'|\b(?:ibid\.|op\.\s*cit\.|loc\.\s*cit\.)'  # academic shorthand
)

# Reference / bibliography section headers
REFERENCE_HEADER_RE: Pattern[str] = re.compile(
    r'^#{1,6}\s+(references|sources|bibliography|further\s+reading|'
    r'citations|works\s+cited|notes)\s*$',
    re.IGNORECASE,
)

# Number of lines of surrounding context to capture
CONTEXT_LINES: int = 3

# How many characters before/after a claim to search for a citation
CITATION_WINDOW: int = 200


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

class ClaimResult:
    """Represents a single claim found during scanning."""

    def __init__(
        self,
        claim_text: str,
        claim_type: str,
        file_path: str,
        line_number: int,
        context: str,
        substantiated: bool,
        recommendation: str,
    ) -> None:
        """
        Args:
            claim_text: The snippet of text containing the claim.
            claim_type: Human-readable category (e.g. "statistical claim").
            file_path: Path or identifier of the source file.
            line_number: 1-based line number where the trigger was found.
            context: Surrounding lines for human review.
            substantiated: Whether a citation or source reference was found.
            recommendation: Actionable guidance.
        """
        self.claim_text = claim_text
        self.claim_type = claim_type
        self.file_path = file_path
        self.line_number = line_number
        self.context = context
        self.substantiated = substantiated
        self.recommendation = recommendation

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        return {
            "claim": self.claim_text,
            "type": self.claim_type,
            "file": self.file_path,
            "line": self.line_number,
            "context": self.context,
            "substantiated": self.substantiated,
            "recommendation": self.recommendation,
        }


# ---------------------------------------------------------------------------
# Scanner helpers
# ---------------------------------------------------------------------------

def _extract_context(lines: List[str], line_idx: int, n: int = CONTEXT_LINES) -> str:
    """
    Extract surrounding lines as context for a given line index.

    Args:
        lines: The full file split into lines.
        line_idx: The 0-based index of the claim line.
        n: Number of lines to capture on each side.

    Returns:
        A multi-line string prefixed with > for the match line.
    """
    start = max(0, line_idx - n)
    end = min(len(lines), line_idx + n + 1)
    context_parts: List[str] = []
    for i in range(start, end):
        prefix = ">" if i == line_idx else " "
        context_parts.append(f"{prefix} L{i + 1}: {lines[i].rstrip()}")
    return "\n".join(context_parts)


def _has_citation_in_window(text: str, claim_start: int, claim_end: int) -> bool:
    """
    Return True if a citation marker exists within CITATION_WINDOW chars
    before or after the claim boundaries.
    """
    window_start = max(0, claim_start - CITATION_WINDOW)
    window_end = min(len(text), claim_end + CITATION_WINDOW)
    snippet = text[window_start:claim_end] + text[claim_end:window_end]
    return bool(CITATION_RE.search(snippet))


def _has_reference_section(text: str, claim_start: int) -> bool:
    """
    Return True if a reference/sources section header appears anywhere
    *after* the claim position.
    """
    tail = text[claim_start:]
    return bool(REFERENCE_HEADER_RE.search(tail))


# ---------------------------------------------------------------------------
# Core scan logic
# ---------------------------------------------------------------------------

def find_claims(text: str, file_path: str = "<string>") -> List[ClaimResult]:
    """
    Scan *text* for empirical-sounding claims and classify each as
    substantiated (has a nearby citation) or unsubstantiated.

    Args:
        text: Document content as a single string.
        file_path: Source identifier used in reports.

    Returns:
        A list of ClaimResult objects, one per trigger match.
    """
    lines = text.splitlines()
    results: List[ClaimResult] = []
    seen_spans: set = set()

    for line_idx, line in enumerate(lines):
        for pattern, claim_label in CLAIM_TRIGGERS:
            for match in pattern.finditer(line):
                # Deduplicate: same trigger on the same position
                span_key = (line_idx, match.start(), match.end())
                if span_key in seen_spans:
                    continue
                seen_spans.add(span_key)

                # Build a readable claim snippet
                snippet_start = max(0, match.start() - 10)
                snippet_end = min(len(line), match.end() + 50)
                claim_snippet = line[snippet_start:snippet_end].strip()

                # Absolute byte offset for citation-window search
                byte_offset = sum(len(l) + 1 for l in lines[:line_idx]) + match.start()
                match_len = match.end() - match.start()

                has_citation = _has_citation_in_window(
                    text, byte_offset, byte_offset + match_len,
                )
                has_references = _has_reference_section(text, byte_offset)
                substantiated = has_citation or has_references

                context = _extract_context(lines, line_idx)

                # Build recommendation
                if has_citation:
                    rec = "Substantiated — inline citation or source link found."
                elif has_references:
                    rec = (
                        "Borderline — claim uses trigger language but relies on a "
                        "general references section. Consider adding an inline "
                        "citation next to the claim for stronger substantiation."
                    )
                else:
                    rec = (
                        "Unsubstantiated — no citation or data source provided. "
                        "Add a reference to the underlying study or dataset."
                    )

                results.append(ClaimResult(
                    claim_text=claim_snippet,
                    claim_type=claim_label,
                    file_path=file_path,
                    line_number=line_idx + 1,
                    context=context,
                    substantiated=substantiated,
                    recommendation=rec,
                ))

    logger.info("Scanned %s — found %d claim(s)", file_path, len(results))
    return results


def scan_file(path: Path) -> List[ClaimResult]:
    """
    Scan a single file for brand claims.

    Supports Markdown (``.md``), HTML (``.htm`` / ``.html``),
    reStructuredText (``.rst``), and plain text (``.txt``) files.

    Args:
        path: Absolute or relative path to the file.

    Returns:
        List of ClaimResult objects.

    Raises:
        FileNotFoundError: If *path* does not exist.
        IsADirectoryError: If *path* is a directory.
    """
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise IsADirectoryError(f"Not a file (is it a directory?): {path}")

    suffix = path.suffix.lower()
    if suffix not in (".md", ".html", ".htm", ".txt", ".rst", ""):
        logger.warning(
            "Unsupported extension '%s' on %s — attempting plain-text scan anyway",
            suffix, path,
        )

    try:
        text = path.read_text(encoding="utf-8")
    except Exception as exc:
        logger.error("Failed to read %s: %s", path, exc)
        return []

    return find_claims(text, file_path=str(path.resolve()))


def scan_directory(path: Path, glob_pattern: str = "**/*.{md,html,htm,txt,rst}") -> List[ClaimResult]:
    """
    Recursively scan a directory for brand claims in supported files.

    Hidden files and files whose name starts with ``.`` are skipped.

    Args:
        path: Root directory to walk.
        glob_pattern: Glob passed to ``Path.glob()``.

    Returns:
        Aggregated list of ClaimResult objects from every file scanned.
    """
    path = Path(path)

    if not path.is_dir():
        raise NotADirectoryError(f"Not a directory: {path}")

    all_results: List[ClaimResult] = []
    files_scanned = 0

    for file_path in sorted(path.glob(glob_pattern)):
        if not file_path.is_file() or file_path.name.startswith("."):
            continue
        try:
            results = scan_file(file_path)
            all_results.extend(results)
            files_scanned += 1
        except (FileNotFoundError, IsADirectoryError, Exception) as exc:
            logger.error("Skipping %s: %s", file_path, exc)

    logger.info(
        "Scanned %d files in %s — %d total claim(s)",
        files_scanned, path, len(all_results),
    )
    return all_results


# ---------------------------------------------------------------------------
# Single inline claim check
# ---------------------------------------------------------------------------

def check_claim(claim_text: str) -> ClaimResult:
    """
    Classify a single claim string.

    Because a bare string carries no file context, substantiation depends
    entirely on whether the claim itself contains an inline citation
    (e.g. a URL or ``[1]`` marker).

    Args:
        claim_text: The claim string to evaluate.

    Returns:
        A single ClaimResult.
    """
    has_citation = bool(CITATION_RE.search(claim_text))

    # Identify which trigger pattern fires
    claim_type = "unknown"
    for pattern, label in CLAIM_TRIGGERS:
        if pattern.search(claim_text):
            claim_type = label
            break

    recommendation = (
        "Substantiated — citation found inline in the claim text."
        if has_citation else
        "Unsubstantiated — no citation present. Add a source reference."
    )

    return ClaimResult(
        claim_text=claim_text[:120],
        claim_type=claim_type,
        file_path="<inline>",
        line_number=0,
        context="(Inline claim — no file context available)",
        substantiated=has_citation,
        recommendation=recommendation,
    )


# ---------------------------------------------------------------------------
# Report formatting
# ---------------------------------------------------------------------------

def format_report(results: List[ClaimResult], use_json: bool = False) -> str:
    """
    Format a human-readable or JSON report of all claims.

    Args:
        results: Claim results from scanning.
        use_json: If True, output JSON-only (no summary decorations).

    Returns:
        Formatted report string ready for stdout.
    """
    total = len(results)
    substantiated_count = sum(1 for r in results if r.substantiated)
    unsubstantiated_count = total - substantiated_count

    if use_json:
        return json.dumps({
            "claims": [r.to_dict() for r in results],
            "summary": {
                "total": total,
                "substantiated": substantiated_count,
                "unsubstantiated": unsubstantiated_count,
            },
        }, indent=2)

    # ---- Human-readable ----
    if not results:
        return (
            "No empirical-sounding claims found. "
            "The content appears clean.\n"
        )

    lines: List[str] = [
        f"Reality Checker Report  —  {total} claim(s) found\n",
        "=" * 72,
    ]

    for i, r in enumerate(results, 1):
        status = (
            "\033[32mSUBSTANTIATED\033[0m"
            if r.substantiated
            else "\033[31mUNSUBSTANTIATED\033[0m"
        )
        lines.append(f"\n--- Claim #{i}  [{status}] ---")
        lines.append(f"  Type:      {r.claim_type}")
        lines.append(f"  File:      {r.file_path}")
        lines.append(f"  Line:      {r.line_number}")
        lines.append(f"  Claim:     {r.claim_text}")
        lines.append(f"  Context:")
        for ctx_line in r.context.split("\n"):
            lines.append(f"    {ctx_line}")
        lines.append(f"  Rec:       {r.recommendation}")

    # Summary bar
    lines.append("")
    lines.append("=" * 72)
    if unsubstantiated_count:
        lines.append(
            f"  SUMMARY: {total} claim(s) — {substantiated_count} \033[32msubstantiated\033[0m, "
            f"{unsubstantiated_count} \033[31munsubstantiated\033[0m"
        )
    else:
        lines.append(
            f"  SUMMARY: All {total} claim(s) are \033[32msubstantiated\033[0m. "
            "No issues found."
        )
    lines.append("=" * 72)

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="reality-checker",
        description="Reality Checker Agent — verify brand claims against actual "
                    "evidence by scanning for empirical-sounding trigger phrases "
                    "and flagging those without citations.",
        epilog="Example: python agent.py --dir content/ --json",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        default=True,
        help="Run the reality check (default action).",
    )
    parser.add_argument(
        "--claim",
        type=str,
        default=None,
        metavar="TEXT",
        help="Check a single claim string inline.",
    )
    parser.add_argument(
        "--file",
        type=str,
        default=None,
        metavar="PATH",
        help="Scan a single file for unsubstantiated claims.",
    )
    parser.add_argument(
        "--dir",
        type=str,
        default=None,
        metavar="PATH",
        help="Scan a directory recursively for claims in .md/.html/.txt/.rst files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output results as JSON.",
    )
    return parser


def main() -> int:
    """
    CLI entry point.

    Parses command-line arguments, dispatches to the appropriate scanner,
    formats the report, and prints it.

    Returns:
        Exit code 0 on success (or when all claims are substantiated).
        Exit code 1 when unsubstantiated claims are found or an error occurs.
    """
    parser = build_parser()
    args = parser.parse_args()

    try:
        # --claim takes highest priority
        if args.claim:
            logger.info("Checking inline claim: %s", args.claim[:80])
            results = [check_claim(args.claim)]
        elif args.file:
            logger.info("Scanning file: %s", args.file)
            results = scan_file(Path(args.file))
        elif args.dir:
            logger.info("Scanning directory: %s", args.dir)
            results = scan_directory(Path(args.dir))
        else:
            # Default: scan current working directory
            logger.info("No path specified — scanning current directory")
            results = scan_directory(Path.cwd())

    except FileNotFoundError as exc:
        logger.error(str(exc))
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except (IsADirectoryError, NotADirectoryError) as exc:
        logger.error(str(exc))
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        logger.exception("Unexpected error during scanning")
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1

    report = format_report(results, use_json=args.json)
    print(report)

    unsubstantiated = [r for r in results if not r.substantiated]
    if unsubstantiated:
        logger.warning("%d unsubstantiated claim(s) detected", len(unsubstantiated))
        return 1

    logger.info("All claims substantiated — no issues detected")
    return 0


if __name__ == "__main__":
    sys.exit(main())
