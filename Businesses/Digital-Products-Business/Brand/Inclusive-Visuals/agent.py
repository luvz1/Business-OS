#!/usr/bin/env python3
"""
Inclusive-Visuals Agent — accessibility & inclusive representation auditor.

Scans HTML and Markdown files for:
  - Alt-text quality (not just presence — checks for meaningful description)
  - Diverse representation mentions (race, ability, age, body type, culture)
  - Inclusive language (gendered terms, ableist phrasing, default assumptions)
  - Accessibility references (ARIA labels, contrast notices, WCAG mentions)

Each finding is rated: info, warning, or error.

Usage:
    python agent.py --audit                              # default — scan Deploy dir
    python agent.py --file index.html                    # single file
    python agent.py --dir ../ui-ux-pro-max-skill/        # whole directory
    python agent.py --check-alt-text                     # alt-text scan only
    python agent.py --json                               # JSON output
    python agent.py --help                               # this message

Output:
    Structured findings printed to stdout (text or JSON).
    Logging to stderr at INFO level (override with LOG_LEVEL env var).
"""

import argparse
import json
import logging
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Optional

logger = logging.getLogger("inclusive-visuals")


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

class Severity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class FindingCategory(Enum):
    ALT_TEXT = "alt-text"
    DIVERSE_REPRESENTATION = "diverse-representation"
    INCLUSIVE_LANGUAGE = "inclusive-language"
    ACCESSIBILITY = "accessibility"


@dataclass
class Finding:
    category: FindingCategory
    severity: Severity
    message: str
    file_path: str
    line: Optional[int] = None
    snippet: Optional[str] = None
    suggestion: Optional[str] = None

    def to_dict(self) -> dict:
        d = asdict(self)
        d["category"] = self.category.value
        d["severity"] = self.severity.value
        return d


@dataclass
class Report:
    target: str
    scanned_files: int = 0
    findings: list[Finding] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"))

    def summary(self) -> dict:
        counts = {s.value: 0 for s in Severity}
        cats = {c.value: 0 for c in FindingCategory}
        for f in self.findings:
            counts[f.severity.value] += 1
            cats[f.category.value] += 1
        return {
            "target": self.target,
            "scanned_files": self.scanned_files,
            "total_findings": len(self.findings),
            "by_severity": counts,
            "by_category": cats,
            "timestamp": self.timestamp,
        }

    def to_text(self) -> str:
        lines = [
            f"Inclusive-Visuals Audit Report",
            f"{'=' * 50}",
            f"Target:           {self.target}",
            f"Scanned files:    {self.scanned_files}",
            f"Total findings:   {len(self.findings)}",
            f"Errors:           {sum(1 for f in self.findings if f.severity == Severity.ERROR)}",
            f"Warnings:         {sum(1 for f in self.findings if f.severity == Severity.WARNING)}",
            f"Info:             {sum(1 for f in self.findings if f.severity == Severity.INFO)}",
            f"Timestamp:        {self.timestamp}",
            "",
        ]
        for i, f in enumerate(self.findings, 1):
            loc = f"({f.file_path}:{f.line})" if f.line else f"({f.file_path})"
            lines.append(f"[{i:3d}] [{f.severity.value.upper():7s}] [{f.category.value}] {f.message} {loc}")
            if f.snippet:
                lines.append(f"       Snippet: {f.snippet[:120]}")
            if f.suggestion:
                lines.append(f"       Suggestion: {f.suggestion}")
        if not self.findings:
            lines.append("No issues found.")
        lines.append("")
        return "\n".join(lines)

    def to_json(self) -> str:
        return json.dumps({
            "report": self.summary(),
            "findings": [f.to_dict() for f in self.findings],
        }, indent=2)


# ---------------------------------------------------------------------------
# Check libraries
# ---------------------------------------------------------------------------

# Alt-text quality checks — look for generic or missing descriptions
_EMPTY_OR_GENERIC_ALT = re.compile(
    r'alt=["\']\s*["\']'  # alt=""
    r'|alt=[\'"]image[\'"]\s*'
    r'|alt=[\'"]photo[\'"]\s*'
    r'|alt=[\'"]picture[\'"]\s*'
    r'|alt=[\'"]graphic[\'"]\s*'
    r'|alt=[\'"]icon[\'"]\s*'
    r'|alt=[\'"]logo[\'"]\s*'
    r'|alt=[\'"]banner[\'"]\s*'
    r'|alt=[\'"]thumbnail[\'"]\s*',
    re.IGNORECASE,
)

_IMG_TAG = re.compile(r'<img[^>]*?>', re.IGNORECASE)
_ALT_ATTR = re.compile(r'alt\s*=\s*["\']([^"\']*)["\']', re.IGNORECASE)

_MD_IMAGE = re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')

# Diverse representation keywords — mentions of inclusion across dimensions
_DIVERSITY_KEYWORDS = re.compile(
    r'(diverse|inclusi|representation|underrepresented|'
    r'disabilit|accessibility|a11y|wcag|aria-label|'
    r'neurodivergen|neurodivers|'
    r'bipoc|people\s+of\s+color|racial|ethnicit|'
    r'lgbtq|queer|trans|non-binary|genderqueer|'
    r'body\s+positive|size-inclusive|plus\s+size|'
    r'senior|elder|age-inclusive|multi-?cultural|'
    r'global\s+audience|cross-?cultural)',
    re.IGNORECASE,
)

# Inclusive language — gendered, ableist, or default-assumption phrasing
_EXCLUSIONARY_PATTERNS: list[tuple[re.Pattern, str]] = [
    (re.compile(r'\bguppy\b', re.IGNORECASE), "Use 'newcomer', 'junior', or 'beginner'"),
    (re.compile(r'\bcrazy\b', re.IGNORECASE), "Use 'intense', 'wild', or 'unexpected'"),
    (re.compile(r'\blame\b', re.IGNORECASE), "Use 'cause' or 'reason' (attribution, not blame)"),
    (re.compile(r'\bsanity\b|\bsane\b', re.IGNORECASE), "Use 'reasonable', 'sensible', or 'practical'"),
    (re.compile(r'\bchairman\b|\bchairwoman\b', re.IGNORECASE), "Use 'chair', 'chairperson', or 'moderator'"),
    (re.compile(r'\bman[- ]?power\b', re.IGNORECASE), "Use 'workforce', 'staff', or 'personnel'"),
    (re.compile(r'\bman[- ]?hours\b', re.IGNORECASE), "Use 'person-hours' or 'work-hours'"),
    (re.compile(r'\bmankind\b', re.IGNORECASE), "Use 'humankind', 'humanity', or 'people'"),
    (re.compile(r'\bguys\b', re.IGNORECASE), "Use 'folks', 'everyone', 'team', or 'people'"),
    (re.compile(r'\bshowerthought\b', re.IGNORECASE), "Consider less gendered phrasing"),
    (re.compile(r'\bmaster\b(?:\s+(?:class|plan|key)\b)?', re.IGNORECASE), "Use 'primary', 'main', 'expert', or 'advanced'"),
    (re.compile(r'\bslave\b', re.IGNORECASE), "Use 'secondary', 'replica', or 'worker'"),
    (re.compile(r'\bwhitelist\b', re.IGNORECASE), "Use 'allowlist'"),
    (re.compile(r'\bblacklist\b', re.IGNORECASE), "Use 'blocklist' or 'denylist'"),
    (re.compile(r'\bgrandfathered?\b', re.IGNORECASE), "Use 'legacy' or 'existing'"),
    (re.compile(r'\bsegregate\b', re.IGNORECASE), "Use 'separate' or 'partition'"),
    (re.compile(r'\btribe?\b', re.IGNORECASE), "Use 'community', 'group', or 'team'"),
]

# Accessibility patterns — positive signals a page is accessibility-aware
_ACCESSIBILITY_POSITIVE = re.compile(
    r'(aria-label|aria-labelledby|aria-describedby|aria-hidden|'
    r'role\s*=\s*["\']|'
    r'focus-?visible|focus-?within|skip-?link|skip\s+to\s+content|'
    r'wcag|section\s+508|contrast\s+ratio|'
    r'font-size\s*:\s*(?:rem|em)|\brems?\b.*\b(rems?|font)|'
    r'prefers-reduced-motion|prefers-color-scheme|'
    r'color[-_]?blind|daltonize|'
    r'screen\s+reader|assistive\s+technolog)',
    re.IGNORECASE,
)

# Exclusionary visual language — only-image, no-alt assumptions
_EXCLUSIONARY_VISUAL = re.compile(
    r'\bonly\s+(?:image|photo|picture|graphic)\b|'
    r'\bimage[- ]?(?:only|heavy)\b|'
    r'\bvisually\s+(?:complex|dense)\b',
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Scanner
# ---------------------------------------------------------------------------

def _flatten_html_for_scanning(text: str) -> str:
    """Strip script/style blocks so we don't flag code as content."""
    cleaned = re.sub(r'<(script|style)[^>]*?>.*?</\1>', '', text, flags=re.DOTALL | re.IGNORECASE)
    return cleaned


def scan_file(file_path: Path) -> list[Finding]:
    """Run all checks on a single file. Returns list of Findings."""
    findings: list[Finding] = []
    rel_path = str(file_path)

    try:
        raw = file_path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError) as e:
        logger.warning("Skipping %s: %s", file_path, e)
        return []

    ext = file_path.suffix.lower()
    is_html = ext in (".html", ".htm", ".xhtml")
    is_md = ext == ".md"

    if not (is_html or is_md):
        return []

    text = _flatten_html_for_scanning(raw) if is_html else raw
    lines = text.splitlines()

    # ------------------------------------------------------------------
    # 1. Alt-text quality
    # ------------------------------------------------------------------
    if is_html:
        for match in _IMG_TAG.finditer(text):
            tag = match.group()
            alt_match = _ALT_ATTR.search(tag)
            line_no = _find_line_number(lines, tag)

            if not alt_match:
                findings.append(Finding(
                    category=FindingCategory.ALT_TEXT,
                    severity=Severity.ERROR,
                    message="Image element missing alt attribute",
                    file_path=rel_path,
                    line=line_no,
                    snippet=_truncate(tag, 100),
                    suggestion="Add an alt attribute describing the image content or purpose",
                ))
                continue

            alt_text = alt_match.group(1).strip()
            if not alt_text:
                findings.append(Finding(
                    category=FindingCategory.ALT_TEXT,
                    severity=Severity.ERROR,
                    message="Empty alt attribute on image — decorative images should explain why they're decorative",
                    file_path=rel_path,
                    line=line_no,
                    snippet=_truncate(tag, 100),
                    suggestion="Use a descriptive alt text, or if decorative add a note: 'Decorative illustration'",
                ))
            elif _EMPTY_OR_GENERIC_ALT.search(tag):
                findings.append(Finding(
                    category=FindingCategory.ALT_TEXT,
                    severity=Severity.WARNING,
                    message=f"Generic alt text: \"{alt_text}\"",
                    file_path=rel_path,
                    line=line_no,
                    snippet=_truncate(tag, 100),
                    suggestion="Describe what the image conveys (e.g. 'Team collaborating at a whiteboard' instead of 'Image')",
                ))
            elif len(alt_text) > 200:
                findings.append(Finding(
                    category=FindingCategory.ALT_TEXT,
                    severity=Severity.INFO,
                    message=f"Alt text is very long ({len(alt_text)} chars): \"{alt_text[:80]}...\"",
                    file_path=rel_path,
                    line=line_no,
                    suggestion="Consider whether a long description or aria-describedby would be more appropriate",
                ))

    if is_md:
        for match in _MD_IMAGE.finditer(text):
            alt_text = match.group(1).strip()
            line_no = _find_line_number(lines, match.group())
            src = match.group(2)

            if not alt_text:
                findings.append(Finding(
                    category=FindingCategory.ALT_TEXT,
                    severity=Severity.ERROR,
                    message=f"Markdown image missing alt text: ![]({src})",
                    file_path=rel_path,
                    line=line_no,
                    snippet=match.group()[:120],
                    suggestion="Add descriptive alt text inside the square brackets",
                ))
            elif len(alt_text) < 5:
                findings.append(Finding(
                    category=FindingCategory.ALT_TEXT,
                    severity=Severity.WARNING,
                    message=f"Markdown image alt text too short ({len(alt_text)} chars): \"{alt_text}\"",
                    file_path=rel_path,
                    line=line_no,
                    snippet=match.group()[:120] if len(match.group()) > 120 else match.group(),
                    suggestion="Expand alt text to meaningfully describe the image content",
                ))

    # ------------------------------------------------------------------
    # 2. Diverse representation mentions
    # ------------------------------------------------------------------
    diversity_hits = list(_DIVERSITY_KEYWORDS.finditer(text))
    if not diversity_hits:
        findings.append(Finding(
            category=FindingCategory.DIVERSE_REPRESENTATION,
            severity=Severity.WARNING,
            message="No diversity, inclusion, or accessibility language detected in this file",
            file_path=rel_path,
            suggestion="Consider adding mentions of inclusive design, diverse representation, or accessibility support",
        ))
    else:
        for hit in diversity_hits[:5]:  # cap per file to avoid noise
            line_no = _find_line_number(lines, hit.group())
            findings.append(Finding(
                category=FindingCategory.DIVERSE_REPRESENTATION,
                severity=Severity.INFO,
                message=f"Diversity/inclusion keyword found: \"{hit.group()}\"",
                file_path=rel_path,
                line=line_no,
                snippet=_surrounding_text(lines, line_no, 60),
            ))

    # ------------------------------------------------------------------
    # 3. Inclusive language
    # ------------------------------------------------------------------
    for pattern, suggestion in _EXCLUSIONARY_PATTERNS:
        for match in pattern.finditer(text):
            line_no = _find_line_number(lines, match.group())
            findings.append(Finding(
                category=FindingCategory.INCLUSIVE_LANGUAGE,
                severity=Severity.WARNING,
                message=f"Potentially exclusionary language: \"{match.group()}\"",
                file_path=rel_path,
                line=line_no,
                snippet=_surrounding_text(lines, line_no, 60),
                suggestion=suggestion,
            ))

    # ------------------------------------------------------------------
    # 4. Accessibility references (positive check)
    # ------------------------------------------------------------------
    if is_html:
        a11y_hits = list(_ACCESSIBILITY_POSITIVE.finditer(text))
        if not a11y_hits:
            findings.append(Finding(
                category=FindingCategory.ACCESSIBILITY,
                severity=Severity.INFO,
                message="No ARIA attributes, accessibility references, or WCAG mentions found",
                file_path=rel_path,
                suggestion="Add ARIA labels, focus styles, keyboard navigation support, or contrast ratio notes",
            ))
        else:
            for hit in a11y_hits[:3]:
                line_no = _find_line_number(lines, hit.group())
                findings.append(Finding(
                    category=FindingCategory.ACCESSIBILITY,
                    severity=Severity.INFO,
                    message=f"Accessibility signal found: \"{hit.group()[:60]}\"",
                    file_path=rel_path,
                    line=line_no,
                ))

        # Exclusionary visual patterns
        for match in _EXCLUSIONARY_VISUAL.finditer(text):
            line_no = _find_line_number(lines, match.group())
            findings.append(Finding(
                category=FindingCategory.ACCESSIBILITY,
                severity=Severity.WARNING,
                message=f"Phrasing may exclude non-visual users: \"{match.group()}\"",
                file_path=rel_path,
                line=line_no,
                suggestion="Prefer phrasing that works without visuals (e.g. 'content-heavy' vs 'visually dense')",
            ))

    return findings


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _find_line_number(lines: list[str], needle: str) -> Optional[int]:
    """Return 1-based line number where needle first appears."""
    for i, line in enumerate(lines):
        if needle[:40] in line:
            return i + 1
    return None


def _truncate(text: str, max_len: int) -> str:
    return text if len(text) <= max_len else text[:max_len] + "..."


def _surrounding_text(lines: list[str], line_no: Optional[int], context_chars: int) -> Optional[str]:
    """Return a snippet of ~context_chars around the given line."""
    if line_no is None or line_no < 1 or line_no > len(lines):
        return None
    line = lines[line_no - 1]
    if len(line) <= context_chars:
        return line.strip()
    # centre snippet around middle of line
    mid = len(line) // 2
    start = max(0, mid - context_chars // 2)
    end = min(len(line), mid + context_chars // 2)
    snippet = line[start:end].strip()
    if start > 0:
        snippet = "..." + snippet
    if end < len(line):
        snippet = snippet + "..."
    return snippet


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------

_DEFAULT_DIRS = [
    "Businesses/Digital-Products-Business/Brand/Inclusive-Visuals",
    "Businesses/Digital-Products-Business/ui-ux-pro-max-skill",
    "Businesses/Digital-Products-Business/Production",
]


def _resolve_deploy_dir() -> Path:
    """Resolve a plausible Deploy directory under DPB."""
    root = Path(__file__).resolve().parent.parent.parent.parent.parent  # Business-OS root
    # Check common locations — prefer the most specific
    candidates = [
        root / "Businesses" / "Digital-Products-Business" / "Production" / "Deploy",
        root / "Businesses" / "Digital-Products-Business" / "Deploy",
        root / "Deploy",
    ]
    for c in candidates:
        if c.is_dir():
            return c
    # Fall back to the agent's own directory
    return Path(__file__).resolve().parent


def discover_files(target_dir: Path, extensions: tuple[str, ...] = (".html", ".htm", ".xhtml", ".md")) -> list[Path]:
    """Recursively find all scannable files under target_dir."""
    files = []
    if not target_dir.is_dir():
        logger.error("Directory does not exist: %s", target_dir)
        return files
    for ext in extensions:
        files.extend(target_dir.rglob(f"*{ext}"))
    # Exclude hidden dirs, node_modules, venv
    files = [f for f in files if not any(
        part.startswith(".") or part == "node_modules" or part == ".venv" or part == "__pycache__"
        for part in f.relative_to(target_dir).parts
    )]
    return sorted(files)


def run_audit(target: Path) -> Report:
    """Scan all discoverable files under target and return a Report."""
    logger.info("Scanning: %s", target)
    files = discover_files(target)
    report = Report(target=str(target), scanned_files=len(files))

    if not files:
        logger.warning("No HTML or Markdown files found under %s", target)
        return report

    for fp in files:
        findings = scan_file(fp)
        report.findings.extend(findings)

    logger.info("Found %d findings across %d files", len(report.findings), report.scanned_files)
    return report


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="inclusive-visuals-agent",
        description="Audit brand content for inclusive visual representation — alt-text quality, "
                    "diverse representation, inclusive language, and accessibility references.",
    )
    parser.add_argument(
        "--audit", dest="mode", action="store_const", const="audit",
        default="audit",
        help="Run a full audit (default)",
    )
    parser.add_argument(
        "--file", type=str, metavar="PATH",
        help="Scan a single file instead of a directory",
    )
    parser.add_argument(
        "--dir", type=str, metavar="PATH",
        help="Scan a specific directory (default: Deploy dir, then known DPB dirs)",
    )
    parser.add_argument(
        "--check-alt-text", action="store_true",
        help="Only run alt-text checks (skip language and accessibility scans)",
    )
    parser.add_argument(
        "--json", dest="output_json", action="store_true",
        help="Output results as JSON",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Logging
    log_level = os.environ.get("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format="%(levelname)-7s | %(name)s | %(message)s",
        stream=sys.stderr,
    )

    # Resolve target
    if args.file:
        target = Path(args.file)
        if not target.is_file():
            logger.error("File not found: %s", target)
            sys.exit(1)
        report = Report(target=str(target))
        report.scanned_files = 1
        report.findings = scan_file(target)
    else:
        target_path = Path(args.dir) if args.dir else _resolve_deploy_dir()
        report = run_audit(target_path)

    # Optionally filter to alt-text only
    if args.check_alt_text:
        report.findings = [f for f in report.findings if f.category == FindingCategory.ALT_TEXT]

    # Output
    if args.output_json:
        print(report.to_json())
    else:
        print(report.to_text())

    # Exit code: 0 if no errors, 1 otherwise
    if any(f.severity == Severity.ERROR for f in report.findings):
        sys.exit(1)


if __name__ == "__main__":
    main()
