"""Accessibility Auditor Agent — Audits HTML files for WCAG accessibility issues.

Part of the Brand Department (Accessibility Auditor). Scans single files or
entire directories for common WCAG 2.2 AA violations: missing alt text,
broken heading hierarchy, low-color-contrast inline styles, missing aria-label
on interactive elements, and absent skip-to-content links.

Usage:
    python agent.py                              # Scan default directories
    python agent.py --file path/to/page.html     # Scan single file
    python agent.py --dir path/to/dir            # Scan custom directory
    python agent.py --file page.html --json      # JSON output
    python agent.py --help                       # Show help
"""

import argparse
import html.parser
import json
import logging
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import List, Optional, Tuple

from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)-8s %(message)s",
)
log = logging.getLogger("accessibility-auditor")


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


@dataclass
class Finding:
    """A single accessibility issue found during audit."""

    file: str
    line: int
    severity: str          # critical | high | medium | low
    wcag_criterion: str    # e.g. "1.1.1 Non-text Content"
    message: str
    element: str = ""      # The offending HTML snippet or tag name
    suggestion: str = ""


# ---------------------------------------------------------------------------
# HTML parser
# ---------------------------------------------------------------------------

class AccessibilityParser(html.parser.HTMLParser):
    """Extract elements relevant to WCAG auditing from an HTML document."""

    def __init__(self, file_path: str) -> None:
        super().__init__()
        self.file_path = file_path
        self.findings: List[Finding] = []

        # Heading tracking
        self._headings: List[Tuple[int, int]] = []  # (level, line)

        # Skip-to-content detection
        self._has_skip_link = False
        self._inside_main = False

        # aria / role tracking
        self._landmark_count = 0

        # For line-number tracking
        self._current_line = 1

    # -- helpers -----------------------------------------------------------

    def _add(
        self,
        severity: str,
        wcag: str,
        message: str,
        element: str = "",
        suggestion: str = "",
    ) -> None:
        self.findings.append(
            Finding(
                file=self.file_path,
                line=self._current_line,
                severity=severity,
                wcag_criterion=wcag,
                message=message,
                element=element,
                suggestion=suggestion,
            )
        )

    def _severity_for_alt_missing(self, role: str, tag: str) -> str:
        """Return severity based on element role/type."""
        if role in ("button", "link") or tag in ("input",):
            return "critical"
        if tag == "area":
            return "high"
        return "high"

    # -- feed line tracking ------------------------------------------------

    def feed(self, data: str) -> List[Finding]:
        """Feed HTML data and return findings."""
        # Reset for each feed
        self.findings.clear()
        self._headings.clear()
        self._has_skip_link = False
        self._inside_main = False
        self._landmark_count = 0
        self._current_line = 1
        super().feed(data)

        # Post-feed checks
        self._check_heading_hierarchy()
        self._check_skip_to_content()
        self._check_landmarks()

        return self.findings

    def _check_heading_hierarchy(self) -> None:
        """Verify no heading level is skipped (e.g. h1 -> h3)."""
        if not self._headings:
            return
        prev_level = self._headings[0][1]
        for line, level in self._headings:
            if level - prev_level > 1:
                self._current_line = line
                self._add(
                    severity="medium",
                    wcag="1.3.1 Info and Relationships",
                    message=(
                        f"Heading level skipped: h{prev_level} -> h{level}. "
                        "Headings should not skip levels."
                    ),
                    element=f"<h{level}>",
                    suggestion=f"Use <h{prev_level + 1}> instead of <h{level}>.",
                )
            prev_level = level

    def _check_skip_to_content(self) -> None:
        """Warn if no skip-to-content link is found."""
        if not self._has_skip_link:
            self._add(
                severity="high",
                wcag="2.4.1 Bypass Blocks",
                message=(
                    "No skip-to-content link found. "
                    "Provide a 'Skip to main content' link as the first focusable element."
                ),
                element="<body>",
                suggestion=(
                    'Add: <a href="#main-content" class="skip-link">Skip to main content</a>'
                ),
            )

    def _check_landmarks(self) -> None:
        """Warn if no ARIA landmarks or HTML5 sectional elements are used."""
        if self._landmark_count == 0:
            self._add(
                severity="low",
                wcag="1.3.1 Info and Relationships",
                message="No landmark elements or ARIA roles detected. Landmarks aid navigation.",
                element="<body>",
                suggestion=(
                    "Wrap page regions with <nav>, <main>, <aside>, or role=\"navigation\"/"
                    "\"main\"/\"complementary\"."
                ),
            )

    # -- tag-level checks --------------------------------------------------

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        self._current_line = self.getpos()[0]
        attr_dict = dict(attrs)

        if tag == "img":
            self._check_img(tag, attr_dict)
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._check_heading(tag)
        elif tag in ("a",):
            self._check_skip_link(tag, attr_dict)
        elif tag in ("button", "input", "select", "textarea"):
            self._check_interactive(tag, attr_dict)
        elif tag in ("nav", "main", "aside", "header", "footer", "section", "article"):
            self._landmark_count += 1
        elif tag == "body":
            self._check_inline_style_colors(tag, attr_dict)

    def handle_startendtag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        self.handle_starttag(tag, attrs)

    def handle_data(self, data: str) -> None:
        """Not used directly, but placeholder for future text-contrast heuristics."""
        pass

    # -- specific checkers -------------------------------------------------

    def _check_img(self, tag: str, attrs: dict) -> None:
        alt = attrs.get("alt", None)
        role = attrs.get("role", "")
        src = attrs.get("src", "")

        if alt is None:
            sev = self._severity_for_alt_missing(role, tag)
            self._add(
                severity=sev,
                wcag="1.1.1 Non-text Content",
                message=f"Image missing alt attribute: {src or '(no src)'}",
                element=f'<img src="{src}" ...>',
                suggestion=(
                    'Add alt="descriptive text" or alt="" for decorative images.'
                ),
            )
        elif alt.strip() == "" and role not in ("presentation", "none"):
            self._add(
                severity="low",
                wcag="1.1.1 Non-text Content",
                message=(
                    f"Image has empty alt text — ensure it is decorative: {src}"
                ),
                element=f'<img src="{src}" alt="" ...>',
                suggestion=(
                    'Add role="presentation" or confirm the image is purely decorative.'
                ),
            )

    def _check_heading(self, tag: str) -> None:
        level = int(tag[1])
        self._headings.append((self._current_line, level))

    def _check_skip_link(self, tag: str, attrs: dict) -> None:
        href = attrs.get("href", "")
        text_lower = ""
        # Note: handle_data is called per text node; for simplicity we do a
        # best-effort match on href pattern at start-tag time.
        if href.startswith("#") and len(href) > 1:
            skip_classes = attrs.get("class", "").lower()
            skip_id = attrs.get("id", "").lower()
            if "skip" in skip_classes or "skip" in skip_id:
                self._has_skip_link = True
            # Also match common patterns: href="#main", href="#content"
            if href in ("#main", "#content", "#main-content", "#maincontent"):
                self._has_skip_link = True

    def _check_interactive(self, tag: str, attrs: dict) -> None:
        """Check interactive elements for accessible labels."""
        aria_label = attrs.get("aria-label", None)
        aria_labelledby = attrs.get("aria-labelledby", None)
        _type = attrs.get("type", "")
        value = attrs.get("value", "")
        title = attrs.get("title", None)

        has_label = any([
            aria_label is not None and aria_label.strip() != "",
            aria_labelledby is not None,
            title is not None and title.strip() != "",
            value.strip() != "" if tag == "input" and _type in ("submit", "button", "reset") else False,
        ])

        if not has_label:
            self._add(
                severity="critical" if tag in ("button",) else "high",
                wcag="4.1.2 Name, Role, Value",
                message=(
                    f"<{tag}> element has no accessible name "
                    f"(missing aria-label, aria-labelledby, or title)."
                ),
                element=f"<{tag} ...>",
                suggestion=(
                    f'Add aria-label="..." to the <{tag}> element.'
                ),
            )

    def _check_inline_style_colors(self, tag: str, attrs: dict) -> None:
        """Scan the entire document for low-contrast colour indications.

        This runs from the <body> tag and scans `self.rawdata` for inline
        `color:` and `background-color:` declarations whose ratio is likely
        too low.  This is a best-effort heuristic, not a pixel-level check.
        """
        body_content = self.rawdata
        # Match color / background-color declarations
        colour_pairs = self._extract_foreground_background_pairs(body_content)
        for fg, bg, line_no in colour_pairs:
            self._current_line = line_no
            fg_lum = self._relative_luminance(fg)
            bg_lum = self._relative_luminance(bg)
            ratio = self._contrast_ratio(fg_lum, bg_lum)
            if ratio < 4.5:
                self._add(
                    severity="high",
                    wcag="1.4.3 Contrast (Minimum)",
                    message=(
                        f"Low colour contrast: foreground {fg.upper()} on "
                        f"background {bg.upper()} (ratio {ratio:.1f}:1, need >= 4.5:1)."
                    ),
                    element=f"color: {fg}; background: {bg};",
                    suggestion=(
                        "Increase contrast ratio to at least 4.5:1 for normal text "
                        "(3:1 for large text)."
                    ),
                )

    # -- colour helpers ----------------------------------------------------

    _HEX_COLOR_RE = re.compile(
        r"(?:color|background(?:-color)?)\s*:\s*(#[0-9a-fA-F]{3,8})\b"
    )

    @staticmethod
    def _relative_luminance(hex_color: str) -> float:
        """Compute relative luminance per WCAG 2.1 definition."""
        hex_color = hex_color.lstrip("#")
        if len(hex_color) == 3:
            hex_color = "".join(c * 2 for c in hex_color)
        if len(hex_color) < 6:
            return 0.0
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)

        def linearize(ch: int) -> float:
            s = ch / 255.0
            return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

        return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)

    @staticmethod
    def _contrast_ratio(l1: float, l2: float) -> float:
        lighter = max(l1, l2)
        darker = min(l1, l2)
        return (lighter + 0.05) / (darker + 0.05)

    @staticmethod
    def _extract_foreground_background_pairs(html: str) -> List[Tuple[str, str, int]]:
        """Heuristic: find style blocks containing both color and background-color."""
        pairs: List[Tuple[str, str, int]] = []
        # Match inline style="..." or style attributes
        style_re = re.compile(r'style\s*=\s*"([^"]*)"', re.IGNORECASE)
        for match in style_re.finditer(html):
            style_content = match.group(1)
            line_no = html[: match.start()].count("\n") + 1
            fg_match = re.search(r"(?<!background-)color\s*:\s*(#[0-9a-fA-F]{3,8})\b", style_content)
            bg_match = re.search(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,8})\b", style_content)
            if fg_match and bg_match:
                pairs.append((fg_match.group(1), bg_match.group(1), line_no))
        return pairs


# ---------------------------------------------------------------------------
# Audit runner
# ---------------------------------------------------------------------------

def audit_file(file_path: Path) -> List[Finding]:
    """Run WCAG audit on a single HTML file.

    Args:
        file_path: Absolute or relative path to an HTML file.

    Returns:
        List of Finding dataclass instances.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file does not appear to be HTML.
    """
    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    # Quick content-type check
    suffix = file_path.suffix.lower()
    if suffix not in (".html", ".htm", ".xhtml"):
        # Read first 512 bytes to check for DOCTYPE / <html
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as fh:
                head = fh.read(512)
            if not re.search(r"<(!DOCTYPE\s+html|<html|head|body)", head, re.IGNORECASE):
                log.warning("%s does not look like an HTML file — scanning anyway.", file_path)
        except Exception:
            log.warning("Cannot read %s to confirm HTML type — scanning anyway.", file_path)

    log.info("Auditing: %s", file_path)
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as fh:
            html_content = fh.read()
    except Exception as exc:
        log.error("Failed to read %s: %s", file_path, exc)
        return []

    parser = AccessibilityParser(str(file_path))
    try:
        findings = parser.feed(html_content)
    except Exception as exc:
        log.error("Error parsing %s: %s", file_path, exc)
        return []

    if not findings:
        log.info("  No accessibility issues found.")
    else:
        log.info("  Found %d issue(s).", len(findings))
    return findings


def audit_directory(dir_path: Path, recursive: bool = True) -> List[Finding]:
    """Audit all HTML files in a directory tree.

    Args:
        dir_path: Root directory to scan.
        recursive: Whether to recurse into subdirectories (default True).

    Returns:
        Combined list of Findings from all HTML files found.
    """
    if not dir_path.is_dir():
        raise NotADirectoryError(f"Directory not found: {dir_path}")

    html_files = list(dir_path.rglob("*.html")) + list(dir_path.rglob("*.htm"))
    if not html_files:
        log.warning("No HTML files found under %s", dir_path)
        return []

    log.info("Scanning %d HTML file(s) under %s", len(html_files), dir_path)
    all_findings: List[Finding] = []
    for fpath in sorted(html_files):
        try:
            all_findings.extend(audit_file(fpath))
        except Exception as exc:
            log.error("Skipping %s: %s", fpath, exc)
    return all_findings


def default_scan_dirs(business_root: Path) -> List[Finding]:
    """Scan the default directories: Brand/ and Operations/Deploy/.

    These are relative to the Digital-Products-Business root.

    Args:
        business_root: Path to the Digital-Products-Business directory.

    Returns:
        Combined findings from all scanned directories.
    """
    targets = [
        business_root / "Brand",
        business_root / "Operations" / "Deploy",
    ]
    all_findings: List[Finding] = []
    for target in targets:
        if target.is_dir():
            log.info("Default scan: %s", target)
            all_findings.extend(audit_directory(target))
        else:
            log.info("Default scan target does not exist (skipped): %s", target)
    return all_findings


# ---------------------------------------------------------------------------
# Formatters
# ---------------------------------------------------------------------------

def format_text(findings: List[Finding]) -> str:
    """Render findings as a human-readable plain-text report.

    Args:
        findings: List of Findings to format.

    Returns:
        Formatted report string.
    """
    if not findings:
        return "No accessibility issues found.\n"

    # Sort by severity then file+line
    sorted_findings = sorted(
        findings,
        key=lambda f: (SEVERITY_ORDER.get(f.severity, 99), f.file, f.line),
    )

    lines: List[str] = []
    lines.append("=" * 72)
    lines.append("  WCAG ACCESSIBILITY AUDIT REPORT")
    lines.append("=" * 72)
    lines.append("")

    severity_counts: dict = {}
    for f in sorted_findings:
        severity_counts[f.severity] = severity_counts.get(f.severity, 0) + 1

    lines.append("  Summary by severity:")
    for sev in ("critical", "high", "medium", "low"):
        cnt = severity_counts.get(sev, 0)
        lines.append(f"    {sev.capitalize():>8}: {cnt}")
    lines.append(f"    {'Total':>8}: {len(findings)}")
    lines.append("")

    for i, f in enumerate(sorted_findings, 1):
        lines.append(f"  [{i}] {f.severity.upper()}  |  WCAG {f.wcag_criterion}")
        lines.append(f"       File:  {f.file}:{f.line}")
        lines.append(f"       Issue: {f.message}")
        if f.element:
            lines.append(f"       Element: {f.element}")
        if f.suggestion:
            lines.append(f"       Suggestion: {f.suggestion}")
        lines.append("")

    return "\n".join(lines)


def format_json(findings: List[Finding]) -> str:
    """Render findings as a JSON string.

    Args:
        findings: List of Findings to serialise.

    Returns:
        Pretty-printed JSON string.
    """
    data = {
        "audit_tool": "Accessibility Auditor Agent",
        "wcag_version": "2.2 AA",
        "total_issues": len(findings),
        "summary": {
            "critical": sum(1 for f in findings if f.severity == "critical"),
            "high": sum(1 for f in findings if f.severity == "high"),
            "medium": sum(1 for f in findings if f.severity == "medium"),
            "low": sum(1 for f in findings if f.severity == "low"),
        },
        "findings": [asdict(f) for f in findings],
    }
    return json.dumps(data, indent=2, default=str)


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="accessibility-auditor",
        description="Audit HTML files for WCAG 2.2 AA accessibility issues.",
        epilog=(
            "Examples:\n"
            "  python agent.py\n"
            "  python agent.py --file index.html\n"
            "  python agent.py --dir ./site --json\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--check",
        action="store_true",
        default=True,
        help="Run audit (default action).",
    )
    parser.add_argument(
        "--file",
        type=str,
        default=None,
        metavar="PATH",
        help="Audit a single HTML file.",
    )
    parser.add_argument(
        "--dir",
        type=str,
        default=None,
        metavar="DIR",
        help="Scan a directory for HTML files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output findings as JSON.",
    )

    return parser


def resolve_business_root() -> Path:
    """Resolve the Digital-Products-Business root directory.

    Walks up from this script's location to find the parent that matches.

    Returns:
        Path to the Digital-Products-Business directory.
    """
    script_dir = Path(__file__).resolve()
    # Walk up until we find Businesses/Digital-Products-Business
    for parent in script_dir.parents:
        if parent.name == "Digital-Products-Business" and parent.parent.name == "Businesses":
            return parent
    # Fallback: go up 2 levels from agent directory
    return script_dir.parent.parent.parent.parent


def main() -> None:
    """Main CLI entrypoint.

    Loads environment variables, parses arguments, runs the audit,
    and prints the report.
    """
    load_dotenv()

    parser = build_parser()
    args = parser.parse_args()

    # --help is handled by argparse, but guard the check flag
    if not args.check:
        log.info("No action requested. Use --check (default) or --help.")
        return

    business_root = resolve_business_root()
    log.debug("Business root resolved to: %s", business_root)

    if args.file:
        file_path = Path(args.file).resolve()
        try:
            findings = audit_file(file_path)
        except (FileNotFoundError, ValueError) as exc:
            log.error(exc)
            sys.exit(1)
    elif args.dir:
        dir_path = Path(args.dir).resolve()
        try:
            findings = audit_directory(dir_path)
        except NotADirectoryError as exc:
            log.error(exc)
            sys.exit(1)
    else:
        findings = default_scan_dirs(business_root)

    if args.json:
        print(format_json(findings))
    else:
        print(format_text(findings))

    # Exit with non-zero if any critical or high-severity issues found
    critical_or_high = [
        f for f in findings
        if f.severity in ("critical", "high")
    ]
    if critical_or_high:
        sys.exit(1)


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    main()
