#!/usr/bin/env python3
"""
Performance Benchmarker Agent

Benchmarks page performance metrics for HTML files in a project.
Checks file size, external resource counts, DOM complexity, inline vs
external scripts, render-blocking resources, and image sizes, then
produces a weighted performance score (0-100) with recommendations.

Usage:
    python agent.py                          # benchmark Operations/Deploy/
    python agent.py --page index.html        # benchmark a single file
    python agent.py --dir build/             # benchmark a custom directory
    python agent.py --json                   # machine-readable JSON output
    python agent.py --help                   # show full help
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_FILE_SIZE_PENALTIES: list[tuple[int, int]] = [
    (1_000_000, 30),   # >= 1 MB -> -30
    (500_000, 15),     # >= 500 KB -> -15
    (100_000, 5),      # >= 100 KB -> -5
]

_RESOURCE_PENALTIES: dict[str, int] = {
    "css": 3,
    "js": 5,
    "font": 2,
    "image": 1,
}

_RENDER_BLOCKING_CSS_PENALTY = 5
_RENDER_BLOCKING_JS_PENALTY = 5

# Regex patterns for finding external resource references in HTML source.
# These are intentionally permissive -- false positives are cheap, false
# negatives (missing a real resource) are much worse.
_RE_CSS = re.compile(
    r'<link[^>]*?\bhref\s*=\s*["\'](?P<url>[^"\']+\.css[^"\']*)["\']',
    re.IGNORECASE,
)
_RE_JS = re.compile(
    r'<script[^>]*?\bsrc\s*=\s*["\'](?P<url>[^"\']+\.js[^"\']*)["\']',
    re.IGNORECASE,
)
_RE_FONT = re.compile(
    r'<link[^>]*?\bhref\s*=\s*["\'](?P<url>[^"\']+\.(?:woff2?|ttf|otf|eot)[^"\']*)["\']',
    re.IGNORECASE,
)
_RE_IMAGE = re.compile(
    r'<img[^>]*?\bsrc\s*=\s*["\'](?P<url>[^"\']+)["\']',
    re.IGNORECASE,
)
# Matches external stylesheets in <head> (render-blocking).
_RE_HEAD_CSS = re.compile(
    r'<head>(?P<body>.*?)</head>',
    re.IGNORECASE | re.DOTALL,
)
# Matches <script> tags that are render-blocking: no defer, no async,
# no type="module", in <head>.
_RE_BLOCKING_JS = re.compile(
    r'<script[^>]*(?!(?:defer|async))[^>]*?\bsrc\s*=\s*["\'](?P<url>[^"\']+)["\']',
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logger = logging.getLogger("performance-benchmarker")


def _configure_logging(verbose: bool = False) -> None:
    """Set up logging with a console handler."""
    level = logging.DEBUG if verbose else logging.INFO
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(
        "[%(levelname)s] %(message)s",
    ))
    logger.setLevel(level)
    logger.addHandler(handler)
    logger.propagate = False


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class PageMetrics:
    """Collected metrics for a single HTML page."""

    path: str
    file_size_bytes: int = 0
    file_size_kb: float = 0.0
    total_tags: int = 0
    external_css: int = 0
    external_js: int = 0
    external_fonts: int = 0
    external_images: int = 0
    inline_scripts: int = 0
    external_scripts: int = 0
    render_blocking_css: int = 0
    render_blocking_js: int = 0
    image_sizes: list[tuple[str, int]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def total_external_resources(self) -> int:
        """Sum of all external resources found on the page."""
        return (
            self.external_css
            + self.external_js
            + self.external_fonts
            + self.external_images
        )

    @property
    def total_blocking_resources(self) -> int:
        """Sum of render-blocking CSS and JS resources."""
        return self.render_blocking_css + self.render_blocking_js


@dataclass
class BenchmarkResult:
    """Aggregated result of benchmarking one page."""

    metrics: PageMetrics
    score: int
    recommendations: list[str] = field(default_factory=list)


@dataclass
class BenchmarkReport:
    """Complete report covering one or more pages."""

    pages: list[BenchmarkResult] = field(default_factory=list)


# ---------------------------------------------------------------------------
# HTML parser -- tag counter
# ---------------------------------------------------------------------------

class _TagCounterParser(HTMLParser):
    """Simple HTML parser that counts all open/close tags (not comments)."""

    def __init__(self) -> None:
        super().__init__()
        self.tag_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        self.tag_count += 1

    def handle_endtag(self, tag: str) -> None:
        self.tag_count += 1


# ---------------------------------------------------------------------------
# Analysis helpers
# ---------------------------------------------------------------------------

def _file_size_score(size_bytes: int) -> tuple[int, str]:
    """Determine the score deduction and a human-readable summary for a file size."""
    for threshold, penalty in _FILE_SIZE_PENALTIES:
        if size_bytes >= threshold:
            return -penalty, f"File is {_human_size(size_bytes)} (penalty: -{penalty})"
    return 0, ""


def _human_size(bytes_: int) -> str:
    """Format byte count as a human-readable string."""
    if bytes_ >= 1_000_000:
        return f"{bytes_ / 1_000_000:.1f} MB"
    if bytes_ >= 1_000:
        return f"{bytes_ / 1_000:.1f} KB"
    return f"{bytes_} B"


def _resource_penalty(count: int, kind: str) -> int:
    """Calculate penalty for a resource type."""
    penalty_per = _RESOURCE_PENALTIES.get(kind, 0)
    return count * penalty_per


def _collect_image_sizes(file_path: str, source: str) -> list[tuple[str, int]]:
    """Collect images referenced in the source and check local file sizes.

    Returns a list of (filename, size_bytes) tuples. Remote URLs are
    skipped (size reported as 0).
    """
    sizes: list[tuple[str, int]] = []
    base = os.path.dirname(file_path)

    for match in _RE_IMAGE.finditer(source):
        url = match.group("url")
        # Build an absolute local path for relative URLs
        resolved = url if os.path.isabs(url) else os.path.join(base, url)
        if os.path.isfile(resolved):
            try:
                sz = os.path.getsize(resolved)
            except OSError:
                sz = 0
            sizes.append((url, sz))
    return sizes


# ---------------------------------------------------------------------------
# Core analysis
# ---------------------------------------------------------------------------

def _analyse_file(file_path: str) -> PageMetrics:
    """Analyse a single HTML file and return its PageMetrics.

    Args:
        file_path: Absolute or relative path to an HTML file.

    Returns:
        A fully populated PageMetrics dataclass.

    Raises:
        FileNotFoundError: If the file does not exist.
        PermissionError: If the file cannot be read.
    """
    metrics = PageMetrics(path=file_path)

    try:
        file_stat = os.stat(file_path)
    except FileNotFoundError:
        logger.error("File not found: %s", file_path)
        metrics.errors.append(f"File not found: {file_path}")
        return metrics
    except PermissionError:
        logger.error("Permission denied: %s", file_path)
        metrics.errors.append(f"Permission denied: {file_path}")
        return metrics

    metrics.file_size_bytes = file_stat.st_size
    metrics.file_size_kb = round(file_stat.st_size / 1000, 1)

    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as fh:
            source = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        logger.error("Failed to read %s: %s", file_path, exc)
        metrics.errors.append(f"Failed to read file: {exc}")
        return metrics

    # --- DOM element count ---
    parser = _TagCounterParser()
    try:
        parser.feed(source)
    except Exception as exc:
        logger.warning("HTML parsing error in %s: %s", file_path, exc)
        metrics.errors.append(f"HTML parse warning: {exc}")
    metrics.total_tags = parser.tag_count

    # --- External resources ---
    metrics.external_css = len(_RE_CSS.findall(source))
    metrics.external_js = len(_RE_JS.findall(source))
    metrics.external_fonts = len(_RE_FONT.findall(source))

    # --- Image sizes ---
    metrics.image_sizes = _collect_image_sizes(file_path, source)
    metrics.external_images = len(metrics.image_sizes)

    # --- Inline vs external scripts ---
    all_scripts = list(re.finditer(
        r'<script\b[^>]*>(?P<content>.*?)</script>',
        source,
        re.IGNORECASE | re.DOTALL,
    ))
    metrics.inline_scripts = sum(
        1 for m in all_scripts if 'src=' not in m.group(0).split(">")[0]
    )
    metrics.external_scripts = sum(
        1 for m in all_scripts if 'src=' in m.group(0).split(">")[0]
    )

    # --- Render-blocking resources ---
    head_match = _RE_HEAD_CSS.search(source)
    head_content = head_match.group("body") if head_match else ""

    # External CSS inside <head> is render-blocking
    blocking_css = _RE_CSS.findall(head_content)
    metrics.render_blocking_css = len(blocking_css)

    # External JS inside <head> without defer/async is render-blocking
    blocking_js = _RE_BLOCKING_JS.findall(head_content)
    metrics.render_blocking_js = len(blocking_js)

    logger.debug(
        "Analyzed %s: size=%d, tags=%d, ext_css=%d, ext_js=%d, "
        "blocking_css=%d, blocking_js=%d",
        file_path,
        metrics.file_size_bytes,
        metrics.total_tags,
        metrics.external_css,
        metrics.external_js,
        metrics.render_blocking_css,
        metrics.render_blocking_js,
    )

    return metrics


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------

def _calculate_score(metrics: PageMetrics) -> int:
    """Calculate a performance score from 0-100 based on collected metrics.

    Scoring logic:
        - Start at 100.
        - Deduct for file-size thresholds.
        - Deduct per external resource (CSS/JS/font/image).
        - Deduct per render-blocking CSS and JS.
        - Floor at 0.
    """
    score = 100

    # File-size penalties
    for threshold, penalty in _FILE_SIZE_PENALTIES:
        if metrics.file_size_bytes >= threshold:
            score -= penalty
            break  # Apply the largest matching penalty only

    # Resource penalties
    score -= _resource_penalty(metrics.external_css, "css")
    score -= _resource_penalty(metrics.external_js, "js")
    score -= _resource_penalty(metrics.external_fonts, "font")
    score -= _resource_penalty(metrics.external_images, "image")

    # Render-blocking penalties
    score -= metrics.render_blocking_css * _RENDER_BLOCKING_CSS_PENALTY
    score -= metrics.render_blocking_js * _RENDER_BLOCKING_JS_PENALTY

    return max(score, 0)


# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------

def _generate_recommendations(metrics: PageMetrics) -> list[str]:
    """Generate actionable recommendations based on metrics."""
    recs: list[str] = []

    if metrics.file_size_bytes > 500_000:
        recs.append(
            f"Large file ({_human_size(metrics.file_size_bytes)}). "
            "Consider minification, compression (gzip/Brotli), or splitting."
        )

    if metrics.external_css > 2:
        recs.append(
            f"{metrics.external_css} external stylesheets found. "
            "Consider bundling and/or using critical CSS inlining."
        )

    if metrics.external_js > 3:
        recs.append(
            f"{metrics.external_js} external scripts found. "
            "Consider bundling, code-splitting, or lazy loading."
        )

    if metrics.render_blocking_css > 0:
        recs.append(
            f"{metrics.render_blocking_css} render-blocking CSS "
            "resource(s). Use media attributes or inline critical CSS."
        )

    if metrics.render_blocking_js > 0:
        recs.append(
            f"{metrics.render_blocking_js} render-blocking JS "
            "resource(s) in <head>. Add defer or async attributes."
        )

    if metrics.external_images > 10:
        recs.append(
            f"{metrics.external_images} images referenced. "
            "Consider lazy loading (loading=\"lazy\") and next-gen "
            "formats (WebP/AVIF)."
        )

    if metrics.total_tags > 800:
        recs.append(
            f"{metrics.total_tags} DOM elements detected. "
            "Consider simplifying the DOM structure and removing "
            "unnecessary wrappers."
        )

    if metrics.inline_scripts > 5:
        recs.append(
            f"{metrics.inline_scripts} inline scripts found. "
            "Consider moving large inline scripts to external files "
            "for cacheability."
        )

    # Large images
    large_images = [name for name, sz in metrics.image_sizes if sz > 100_000]
    if large_images:
        recs.append(
            f"{len(large_images)} image(s) exceed 100 KB "
            f"({', '.join(large_images[:5])}). Optimise or use "
            "responsive images (<picture> / srcset)."
        )

    if not recs:
        recs.append("No significant issues detected. Page performance looks good.")

    return recs


# ---------------------------------------------------------------------------
# HTML report
# ---------------------------------------------------------------------------

def _format_report(result: BenchmarkResult) -> str:
    """Format a single benchmark result as a human-readable string."""
    m = result.metrics
    lines: list[str] = [
        f"\n{'='*60}",
        f"  File:        {m.path}",
        f"  Score:       {result.score}/100",
        f"{'='*60}",
        f"  File Size:   {_human_size(m.file_size_bytes)} ({m.file_size_kb} KB)",
    ]

    # Grade badge
    if result.score >= 90:
        lines.append(f"  Grade:       [A] Excellent")
    elif result.score >= 70:
        lines.append(f"  Grade:       [B] Good")
    elif result.score >= 50:
        lines.append(f"  Grade:       [C] Average")
    else:
        lines.append(f"  Grade:       [D/F] Poor")

    lines.extend([
        "",
        "  - DOM & Tags -",
        f"    DOM Elements (approx): {m.total_tags}",
        "",
        "  - External Resources -",
        f"    CSS:        {m.external_css}",
        f"    JS:         {m.external_js}",
        f"    Fonts:      {m.external_fonts}",
        f"    Images:     {m.external_images}",
        f"    Total:      {m.total_external_resources}",
        "",
        "  - Scripts -",
        f"    Inline:     {m.inline_scripts}",
        f"    External:   {m.external_scripts}",
        "",
        "  - Render-Blocking -",
        f"    CSS:        {m.render_blocking_css}",
        f"    JS:         {m.render_blocking_js}",
        "",
        "  - Recommendations -",
    ])

    for r in result.recommendations:
        lines.append(f"    * {r}")

    if m.errors:
        lines.extend(["", "  [!] Errors / Warnings:"])
        for e in m.errors:
            lines.append(f"    * {e}")

    lines.append("")
    return "\n".join(lines)


def _score_to_grade(score: int) -> str:
    """Return a letter grade for a numeric score."""
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    if score >= 40:
        return "D"
    return "F"


# ---------------------------------------------------------------------------
# JSON output helpers
# ---------------------------------------------------------------------------

def _result_to_dict(result: BenchmarkResult) -> dict:
    """Convert a BenchmarkResult to a JSON-serialisable dict."""
    d = asdict(result.metrics)
    d["score"] = result.score
    d["grade"] = _score_to_grade(result.score)
    d["recommendations"] = result.recommendations
    d["total_external_resources"] = result.metrics.total_external_resources
    d["total_blocking_resources"] = result.metrics.total_blocking_resources
    # Ensure image_sizes tuples become lists for JSON
    d["image_sizes"] = [{"name": n, "size_bytes": s} for n, s in d.get("image_sizes", [])]
    return d


def _render_json(report: BenchmarkReport) -> str:
    """Render the full report as a JSON string."""
    summary = {"pages": [_result_to_dict(r) for r in report.pages]}
    if report.pages:
        avg_score = sum(r.score for r in report.pages) // len(report.pages)
        summary["summary"] = {
            "pages_analysed": len(report.pages),
            "average_score": avg_score,
            "average_grade": _score_to_grade(avg_score),
        }
    return json.dumps(summary, indent=2)


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def benchmark_file(file_path: str) -> BenchmarkResult:
    """Analyse one HTML file and produce a full benchmark result.

    Args:
        file_path: Path to the HTML file.

    Returns:
        A BenchmarkResult with metrics, score, and recommendations.
    """
    logger.info("Benchmarking: %s", file_path)
    metrics = _analyse_file(file_path)
    score = _calculate_score(metrics)
    recs = _generate_recommendations(metrics)
    return BenchmarkResult(metrics=metrics, score=score, recommendations=recs)


def benchmark_directory(directory: str) -> BenchmarkReport:
    """Benchmark every HTML file found recursively under *directory*.

    Args:
        directory: Path to the directory to scan.

    Returns:
        A BenchmarkReport containing one result per HTML file found.
    """
    base = Path(directory)
    if not base.is_dir():
        logger.warning("Directory not found: %s -- no files benchmarked.", directory)
        return BenchmarkReport()

    html_files = sorted(base.rglob("*.html"))
    if not html_files:
        logger.info("No HTML files found under %s", directory)
        return BenchmarkReport()

    results: list[BenchmarkResult] = []
    for html_file in html_files:
        try:
            result = benchmark_file(str(html_file))
            results.append(result)
        except Exception as exc:
            logger.error("Unexpected error benchmarking %s: %s", html_file, exc)
            results.append(
                BenchmarkResult(
                    metrics=PageMetrics(path=str(html_file), errors=[str(exc)]),
                    score=0,
                    recommendations=["Benchmarking failed due to an unexpected error."],
                )
            )

    return BenchmarkReport(pages=results)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Build and parse command-line arguments.

    Args:
        argv: Argument list (defaults to sys.argv[1:]).

    Returns:
        Parsed namespace.
    """
    parser = argparse.ArgumentParser(
        prog="performance-benchmarker",
        description="Benchmark page performance metrics for HTML files.",
        epilog="Example: python agent.py --page deploy/index.html --json",
    )

    parser.add_argument(
        "--benchmark",
        action="store_true",
        default=True,
        help="Run benchmark (default action).",
    )
    parser.add_argument(
        "--page",
        type=str,
        default=None,
        metavar="PATH",
        help="Benchmark a single HTML file.",
    )
    parser.add_argument(
        "--dir",
        type=str,
        default="Operations/Deploy/",
        metavar="PATH",
        help="Benchmark all HTML files in a directory (default: %(default)s).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output results as JSON.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Enable debug logging.",
    )

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Entry point for the Performance Benchmarker.

    Args:
        argv: Optional argument list (for testing). Defaults to sys.argv[1:].

    Returns:
        Exit code (0 = success, 1 = error).
    """
    args = _parse_args(argv)
    _configure_logging(verbose=args.verbose)

    report: BenchmarkReport

    if args.page:
        # Benchmark a single file
        page_path = args.page
        if not os.path.isfile(page_path):
            logger.error("Specified page does not exist: %s", page_path)
            return 1
        result = benchmark_file(page_path)
        report = BenchmarkReport(pages=[result])
    else:
        # Benchmark a directory
        target_dir = args.dir
        logger.info("Benchmarking directory: %s", target_dir)
        report = benchmark_directory(target_dir)

    # --- Output ---
    if args.json:
        print(_render_json(report))
    else:
        for result in report.pages:
            print(_format_report(result))

        if report.pages:
            avg_score = sum(r.score for r in report.pages) // len(report.pages)
            logger.info(
                "Benchmark complete -- %d page(s) analysed, average score: %d/100",
                len(report.pages),
                avg_score,
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
