#!/usr/bin/env python3
"""
UX Architect Agent — analyze user flows and information architecture.

Analyzes HTML pages for navigation structure, link hierarchy,
call-to-action placement, form flows, content sections, and user
journey paths. Produces structured reports with pain points and
actionable recommendations.

Modes:
  --page PATH   Analyze a single HTML page.
  --dir  PATH   Analyze all HTML files in a directory (recursive).
  --flow        Identify user flows (entry point -> CTA -> conversion).
  --sitemap     Extract link hierarchy and build a sitemap.

Owner: UX Architect / Brand
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlparse

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger("ux-architect")

# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

CTA_PATTERNS: list[re.Pattern] = [
    re.compile(r"button", re.I),
    re.compile(r"cta", re.I),
    re.compile(r"call.?to.?action", re.I),
    re.compile(r"sign.?up|signup|register|get started|subscribe|join now", re.I),
    re.compile(r"buy|purchase|add to cart|checkout|order now", re.I),
    re.compile(r"download|try free|start free|claim|get access", re.I),
    re.compile(r"learn more|see more|read more|view all", re.I),
    re.compile(r"contact|book a|schedule|request|get in touch", re.I),
]

FORM_KEYWORDS: list[re.Pattern] = [
    re.compile(r"input", re.I),
    re.compile(r"select", re.I),
    re.compile(r"textarea", re.I),
    re.compile(r"form", re.I),
    re.compile(r"name|email|password|message|submit", re.I),
]


@dataclass
class NavigationNode:
    """A single entry in the navigation hierarchy."""

    label: str
    url: str = ""
    depth: int = 0
    children: list[NavigationNode] = field(default_factory=list)


@dataclass
class CTA:
    """A detected call-to-action element."""

    text: str = ""
    url: str = ""
    tag: str = ""
    class_hint: str = ""
    location: str = ""  # e.g. hero, sidebar, footer, modal


@dataclass
class FormField:
    """A field detected inside a form."""

    field_type: str = ""
    name: str = ""
    placeholder: str = ""
    required: bool = False


@dataclass
class Form:
    """A detected HTML form."""

    action: str = ""
    method: str = "GET"
    fields: list[FormField] = field(default_factory=list)
    submit_text: str = ""


@dataclass
class ContentSection:
    """A logical content section on the page."""

    heading: str = ""
    tag: str = ""
    level: int = 1
    class_hint: str = ""
    text_snippet: str = ""


@dataclass
class UserFlow:
    """A user journey through the site."""

    entry_point: str = ""
    ctas: list[CTA] = field(default_factory=list)
    forms: list[Form] = field(default_factory=list)
    conversion_path: list[str] = field(default_factory=list)
    estimated_steps: int = 0


@dataclass
class PageAnalysis:
    """Full analysis result for a single HTML page."""

    path: str
    title: str = ""
    description: str = ""
    nav_depth: int = 0
    nav_items: list[NavigationNode] = field(default_factory=list)
    internal_links: list[str] = field(default_factory=list)
    external_links: list[str] = field(default_factory=list)
    ctas: list[CTA] = field(default_factory=list)
    forms: list[Form] = field(default_factory=list)
    content_sections: list[ContentSection] = field(default_factory=list)
    word_count: int = 0
    is_orphan: bool = False
    dead_end: bool = False
    pain_points: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)


@dataclass
class Report:
    """Aggregated analysis report."""

    pages_analyzed: int = 0
    pages: dict[str, PageAnalysis] = field(default_factory=dict)
    sitemap: dict[str, list[str]] = field(default_factory=dict)
    flows: list[UserFlow] = field(default_factory=list)
    orphan_pages: list[str] = field(default_factory=list)
    dead_ends: list[str] = field(default_factory=list)
    global_pain_points: list[str] = field(default_factory=list)
    global_recommendations: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# HTML parsing helpers
# ---------------------------------------------------------------------------


def _tag_content(html: str, tag: str) -> list[str]:
    """Return inner content of every *tag* element found in *html*."""
    pattern = re.compile(
        rf"<{tag}[^>]*>(.*?)</{tag}>", re.DOTALL | re.IGNORECASE
    )
    return [m.group(1).strip() for m in pattern.finditer(html)]


def _tag_attr(html: str, tag: str, attr: str) -> list[str]:
    """Return values of attribute *attr* on all *tag* elements."""
    pattern = re.compile(
        rf"<{tag}[^>]*?\s{attr}=[\"']([^\"']*)[\"'][^>]*?>",
        re.DOTALL | re.IGNORECASE,
    )
    return [m.group(1).strip() for m in pattern.finditer(html)]


def _strip_html(text: str) -> str:
    """Remove HTML tags, returning plain text."""
    return re.sub(r"<[^>]+>", "", text).strip()


def _clean_url(base: str, href: str) -> str | None:
    """Resolve a potentially relative *href* against *base*; return None
    if the result is a fragment, javascript:, mailto:, or empty."""
    if not href or href.startswith(("javascript:", "mailto:", "tel:", "#")):
        return None
    parsed = urlparse(href)
    if not parsed.netloc:
        href = urljoin(base, href)
    parsed = urlparse(href)
    frag = parsed.fragment
    cleaned = href.replace(f"#{frag}", "") if frag else href
    return cleaned if cleaned else None


def _is_external(base_url: str, target_url: str) -> bool:
    """Return True if *target_url* points to a different origin than
    *base_url*."""
    return urlparse(target_url).netloc not in (
        "",
        urlparse(base_url).netloc,
    )


def _extract_nav(html: str, base_url: str) -> list[NavigationNode]:
    """Extract navigation items from <nav>, header, and sidebar elements."""
    nodes: list[NavigationNode] = []

    # Capture everything inside <nav>...</nav>
    nav_blocks = _tag_content(html, "nav")
    if not nav_blocks:
        # fallback: elements with class/id containing "nav" or "menu"
        for pattern in (r'(<(?:div|ul|ol)[^>]*?class=["\'][^"\']*nav[^"\']*["\'][^>]*>.*?</\1>)',):
            m = re.search(pattern, html, re.DOTALL | re.IGNORECASE)
            if m:
                nav_blocks.append(m.group(1))

    seen_labels: set[str] = set()
    for block in nav_blocks:
        links = re.findall(
            r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>([^<]+)</a>',
            block,
            re.IGNORECASE,
        )
        for href, text in links:
            label = _strip_html(text).strip()
            if label and label not in seen_labels:
                seen_labels.add(label)
                nodes.append(NavigationNode(label=label, url=_clean_url(base_url, href) or href))

    # Assign depth: assume top-level = 0, nested = 1
    for block in nav_blocks:
        ul_levels = re.findall(r"<ul[^>]*>", block, re.IGNORECASE)
        max_depth = max(0, len(ul_levels) - 1) if ul_levels else 0
        if max_depth:
            for node in nodes:
                node.depth = max_depth
    return nodes


def _detect_ctas(html: str, base_url: str) -> list[CTA]:
    """Scan HTML for call-to-action elements."""
    ctas: list[CTA] = []
    seen: set[str] = set()

    # Buttons
    for btn_html in _tag_content(html, "button") + _tag_content(html, "a"):
        text = _strip_html(btn_html).strip()
        if text and len(text) < 120 and text not in seen:
            for pat in CTA_PATTERNS:
                if pat.search(text):
                    seen.add(text)
                    href = ""
                    m = re.search(r'href=["\']([^"\']+)["\']', btn_html)
                    if m:
                        href = _clean_url(base_url, m.group(1)) or m.group(1)
                    ctas.append(CTA(text=text, url=href, tag="button/a"))
                    break

    # <a> elements with CTA-like text or role="button"
    for a_html in _tag_content(html, "a"):
        text = _strip_html(a_html).strip()
        if text and len(text) < 120 and text not in seen:
            for pat in CTA_PATTERNS:
                if pat.search(text):
                    seen.add(text)
                    href = _tag_attr(f"<a {a_html}>", "a", "href")
                    ctas.append(
                        CTA(
                            text=text,
                            url=_clean_url(base_url, href[0]) if href else "",
                            tag="a",
                        )
                    )
                    break

    # Class-based detection
    for m in re.finditer(
        r'<(a|button|span|div)\s+[^>]*class=["\'][^"\']*'
        r'(btn|button|cta|action|primary|secondary)[^"\']*["\'][^>]*>'
        r"([^<]+)</\1>",
        html,
        re.IGNORECASE,
    ):
        text = _strip_html(m.group(3)).strip()
        if text and text not in seen and len(text) < 120:
            seen.add(text)
            ctas.append(
                CTA(
                    text=text,
                    tag=m.group(1),
                    class_hint=m.group(2),
                )
            )

    return ctas


def _detect_forms(html: str) -> list[Form]:
    """Extract form elements and their fields."""
    forms: list[Form] = []
    for form_html in _tag_content(html, "form"):
        action = _tag_attr(f"<form {form_html}>", "form", "action")
        method = _tag_attr(f"<form {form_html}>", "form", "method")
        f = Form(
            action=action[0] if action else "",
            method=method[0].upper() if method else "GET",
        )
        # Detect fields via input/textarea/select
        for inp in _tag_content(form_html, "input"):
            inp_type = _tag_attr(f"<input {inp}>", "input", "type")
            inp_name = _tag_attr(f"<input {inp}>", "input", "name")
            inp_ph = _tag_attr(f"<input {inp}>", "input", "placeholder")
            inp_req = _tag_attr(f"<input {inp}>", "input", "required")
            f.fields.append(
                FormField(
                    field_type=inp_type[0] if inp_type else "text",
                    name=inp_name[0] if inp_name else "",
                    placeholder=inp_ph[0] if inp_ph else "",
                    required=bool(inp_req),
                )
            )
        for ta in _tag_content(form_html, "textarea"):
            ta_name = _tag_attr(f"<textarea {ta}>", "textarea", "name")
            f.fields.append(
                FormField(field_type="textarea", name=ta_name[0] if ta_name else "")
            )
        for sel in _tag_content(form_html, "select"):
            sel_name = _tag_attr(f"<select {sel}>", "select", "name")
            f.fields.append(
                FormField(field_type="select", name=sel_name[0] if sel_name else "")
            )
        # Submit button text
        btn = _tag_content(form_html, "button")
        if btn:
            f.submit_text = _strip_html(btn[0])
        else:
            # input[type=submit]
            for inp in _tag_content(form_html, "input"):
                inp_type = _tag_attr(f"<input {inp}>", "input", "type")
                inp_val = _tag_attr(f"<input {inp}>", "input", "value")
                if inp_type and inp_type[0] == "submit":
                    f.submit_text = inp_val[0] if inp_val else "Submit"
                    break
        forms.append(f)
    return forms


def _content_sections(html: str) -> list[ContentSection]:
    """Extract logical content sections by heading elements."""
    sections: list[ContentSection] = []
    headings = re.findall(
        r"<h([1-6])[^>]*>(.*?)</h\1>", html, re.DOTALL | re.IGNORECASE
    )
    seen_headings: set[str] = set()
    for level, inner in headings:
        text = _strip_html(inner).strip()
        if text and text not in seen_headings and len(text) < 300:
            seen_headings.add(text)
            # Grab ~first sentence of content after heading as snippet
            snippet = _snippet_after_heading(html, inner)
            sections.append(
                ContentSection(
                    heading=text,
                    tag=f"h{level}",
                    level=int(level),
                    text_snippet=snippet,
                )
            )
    return sections


def _snippet_after_heading(html: str, heading_inner: str) -> str:
    """Return the first ~100 characters of text after *heading_inner*."""
    idx = html.find(heading_inner)
    if idx == -1:
        return ""
    following = html[idx + len(heading_inner):]
    # Find next paragraph / div / p content
    m = re.search(
        r"</h[1-6]>\s*<(?:p|div|section)[^>]*>(.*?)</(?:p|div|section)>",
        following,
        re.DOTALL | re.IGNORECASE,
    )
    if m:
        text = _strip_html(m.group(1)).strip()
        return text[:100] + "..." if len(text) > 100 else text
    return ""


def _count_words(html: str) -> int:
    """Return an approximate word count of visible text."""
    text = _strip_html(html)
    # remove script/style content
    text = re.sub(
        r"(?:<script[^>]*>.*?</script>|<style[^>]*>.*?</style>)",
        "",
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    return len(text.split())


# ---------------------------------------------------------------------------
# Analysis engine
# ---------------------------------------------------------------------------


def analyze_page(path: Path, known_pages: set[str] | None = None) -> PageAnalysis:
    """Analyze a single HTML file and return a structured result."""
    result = PageAnalysis(path=str(path.resolve()))
    try:
        raw = path.read_text(encoding="utf-8")
    except Exception as exc:
        logger.error("Failed to read %s: %s", path, exc)
        result.pain_points.append(f"Could not read file: {exc}")
        return result

    base_url = path.resolve().as_uri()

    # --- Title & description ---
    titles = _tag_content(raw, "title")
    result.title = _strip_html(titles[0]) if titles else path.stem
    metas = re.findall(
        r'<meta\s+[^>]*name=["\']description["\'][^>]*content=["\']([^"\']*)["\'][^>]*/?>',
        raw,
        re.IGNORECASE,
    )
    if not metas:
        metas = re.findall(
            r'<meta\s+[^>]*content=["\']([^"\']*)["\'][^>]*name=["\']description["\'][^>]*/?>',
            raw,
            re.IGNORECASE,
        )
    result.description = _strip_html(metas[0]) if metas else ""

    # --- Word count ---
    result.word_count = _count_words(raw)

    # --- Navigation ---
    result.nav_items = _extract_nav(raw, base_url)
    result.nav_depth = max((n.depth for n in result.nav_items), default=0)

    # --- Links ---
    all_links = _tag_attr(raw, "a", "href")
    internal: set[str] = set()
    external: set[str] = set()
    for href in all_links:
        cleaned = _clean_url(base_url, href)
        if cleaned is None:
            continue
        if _is_external(base_url, cleaned):
            external.add(cleaned)
        else:
            internal.add(cleaned)
    result.internal_links = sorted(internal)
    result.external_links = sorted(external)

    # --- CTAs ---
    result.ctas = _detect_ctas(raw, base_url)

    # --- Forms ---
    result.forms = _detect_forms(raw)

    # --- Content sections ---
    result.content_sections = _content_sections(raw)

    # --- Pain points (heuristic) ---
    if not result.ctas:
        result.pain_points.append("No call-to-action elements detected on the page.")
    if not result.nav_items:
        result.pain_points.append(
            "No navigation elements detected — users may struggle to orient."
        )
    if result.word_count < 50:
        result.pain_points.append(
            f"Very low word count ({result.word_count} words) — may lack substance."
        )
    if not result.description:
        result.pain_points.append("Missing meta description (hurts SEO and previews).")
    if not result.title or len(result.title) < 10:
        result.pain_points.append(
            "Page title is missing or very short — affects discoverability."
        )
    if not result.internal_links:
        result.pain_points.append(
            "No internal links — this page may be a dead end."
        )
        result.dead_end = True
    if result.nav_depth > 3:
        result.pain_points.append(
            f"Navigation depth of {result.nav_depth} levels may bury content."
        )
    if len(result.forms) == 0 and len(result.ctas) == 0 and "link" not in result.path:
        result.pain_points.append(
            "No conversion mechanism (CTA or form) found."
        )

    # --- Recommendations ---
    if result.dead_end:
        result.recommendations.append(
            "Add internal links pointing to related content or next steps."
        )
    if not result.description:
        result.recommendations.append(
            "Add a meta description summarising the page content."
        )
    if result.nav_depth > 3:
        result.recommendations.append(
            "Flatten navigation to 3 levels or fewer for usability."
        )
    if not result.ctas:
        result.recommendations.append("Add at least one clear call to action.")
    if not result.title or len(result.title) < 10:
        result.recommendations.append("Write a descriptive page title (50-60 chars).")

    # --- Orphan detection (requires known pages) ---
    if known_pages is not None and str(path.resolve()) in known_pages:
        # Check if any other page links here
        pass  # resolved externally

    return result


def analyze_directory(
    path: Path, known_pages: set[str] | None = None
) -> Report:
    """Recursively analyze all HTML files under *path*."""
    report = Report()
    html_files = sorted(path.rglob("*.html"))
    if not html_files:
        logger.warning("No .html files found in %s", path)
        return report

    # First pass: collect all page paths for orphan/cross-link detection
    if known_pages is None:
        known_pages = {str(p.resolve()) for p in html_files}

    for html_file in html_files:
        logger.info("Analyzing %s", html_file)
        result = analyze_page(html_file, known_pages)
        report.pages[str(html_file.resolve())] = result

        if result.dead_end:
            report.dead_ends.append(str(html_file.resolve()))

    report.pages_analyzed = len(report.pages)

    # Orphan detection: pages that no other page links to
    all_internal_targets: set[str] = set()
    for page in report.pages.values():
        all_internal_targets.update(page.internal_links)

    for page_path_str, page in report.pages.items():
        uri = Path(page_path_str).resolve().as_uri()
        if uri not in all_internal_targets and len(report.pages) > 1:
            # Double-check by looking at path-relative links too
            linked = False
            for target in all_internal_targets:
                if page_path_str in target or uri in target:
                    linked = True
                    break
            if not linked:
                page.is_orphan = True
                report.orphan_pages.append(page_path_str)

    # Aggregate global findings
    pain_point_counts: dict[str, int] = defaultdict(int)
    rec_counts: dict[str, int] = defaultdict(int)
    for page in report.pages.values():
        for pp in page.pain_points:
            pain_point_counts[pp] += 1
        for rec in page.recommendations:
            rec_counts[rec] += 1

    report.global_pain_points = sorted(
        (f"[x{count}] {pp}" for pp, count in pain_point_counts.items()),
        reverse=True,
    )
    report.global_recommendations = sorted(
        (f"[x{count}] {rec}" for rec, count in rec_counts.items()),
        reverse=True,
    )

    return report


# ---------------------------------------------------------------------------
# Sitemap extraction
# ---------------------------------------------------------------------------


def extract_sitemap(path: Path) -> dict[str, list[str]]:
    """Build a link map: each page -> list of internal target pages."""
    html_files = sorted(path.rglob("*.html"))
    sitemap: dict[str, list[str]] = {}

    for html_file in html_files:
        try:
            raw = html_file.read_text(encoding="utf-8")
        except Exception as exc:
            logger.error("Error reading %s: %s", html_file, exc)
            continue

        base = html_file.resolve().as_uri()
        all_hrefs = _tag_attr(raw, "a", "href")
        internal: set[str] = set()
        for href in all_hrefs:
            cleaned = _clean_url(base, href)
            if cleaned is None or _is_external(base, cleaned):
                continue
            internal.add(cleaned)

        rel_path = str(html_file.resolve())
        sitemap[rel_path] = sorted(internal)

    return sitemap


# ---------------------------------------------------------------------------
# User-flow identification
# ---------------------------------------------------------------------------


def identify_flows(report: Report) -> list[UserFlow]:
    """Analyze pages to identify common user-flow patterns."""
    flows: list[UserFlow] = []

    # Candidate entry pages: homepage, index, landing
    entry_candidates = [
        p
        for p, a in report.pages.items()
        if any(
            marker in Path(p).stem.lower()
            for marker in ("index", "home", "landing", "land")
        )
    ]

    # Candidate conversion pages: checkout, cart, confirm, thank-you
    conversion_candidates = [
        p
        for p, a in report.pages.items()
        if any(
            marker in Path(p).stem.lower()
            for marker in ("checkout", "cart", "confirm", "thank", "success", "order")
        )
    ]

    if not entry_candidates and report.pages:
        # fallback: first page alphabetically
        sorted_pages = sorted(report.pages.keys())
        entry_candidates = [sorted_pages[0]]
        if len(sorted_pages) > 1:
            conversion_candidates = [sorted_pages[-1]]

    # Build flows from entry -> CTA path -> conversion
    already_used: set[str] = set()
    for entry in entry_candidates:
        if entry in already_used:
            continue
        already_used.add(entry)
        page = report.pages[entry]
        flow = UserFlow(entry_point=_short_path(entry), ctas=page.ctas, forms=page.forms)

        # Trace internal links from entry through to conversion
        path_trace: list[str] = [_short_path(entry)]
        visited: set[str] = set()
        stack: list[str] = list(page.internal_links)
        while stack and len(path_trace) < 10:
            link = stack.pop(0)
            if link in visited:
                continue
            visited.add(link)
            link_path = Path(urlparse(link).path).name or link
            path_trace.append(link_path)
            # Check if this link resolves to a page we analyzed
            for candidate in conversion_candidates:
                if candidate in link or link in candidate:
                    path_trace.append(_short_path(candidate))
                    flow.conversion_path = path_trace
                    flow.estimated_steps = len(path_trace) - 1
                    break
            if flow.conversion_path:
                break

        if flow.conversion_path:
            flows.append(flow)

    # Also create generic flows for pages with strong CTAs
    for page_path, analysis in report.pages.items():
        if not analysis.ctas:
            continue
        already_used_page = any(flow.entry_point == _short_path(page_path) for flow in flows)
        if already_used_page:
            continue
        flows.append(
            UserFlow(
                entry_point=_short_path(page_path),
                ctas=analysis.ctas,
                forms=analysis.forms,
                conversion_path=[Path(page_path).name] + [c.url or c.text for c in analysis.ctas[:3]],
                estimated_steps=2,
            )
        )

    return flows


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------


def _ctas_to_dict(ctas: list[CTA]) -> list[dict[str, Any]]:
    return [{"text": c.text, "url": c.url, "tag": c.tag, "location": c.location} for c in ctas]


def _forms_to_dict(forms: list[Form]) -> list[dict[str, Any]]:
    return [
        {
            "action": f.action,
            "method": f.method,
            "field_count": len(f.fields),
            "submit_text": f.submit_text,
            "fields": [
                {"type": fd.field_type, "name": fd.name, "required": fd.required}
                for fd in f.fields
            ],
        }
        for f in forms
    ]


def report_to_dict(report: Report) -> dict[str, Any]:
    """Convert the full report to a JSON-serialisable dict."""
    return {
        "pages_analyzed": report.pages_analyzed,
        "orphan_pages": report.orphan_pages,
        "dead_ends": report.dead_ends,
        "global_pain_points": report.global_pain_points,
        "global_recommendations": report.global_recommendations,
        "errors": report.errors,
        "pages": {
            path: {
                "title": p.title,
                "description": p.description,
                "nav_depth": p.nav_depth,
                "nav_count": len(p.nav_items),
                "internal_links": len(p.internal_links),
                "external_links": len(p.external_links),
                "ctas": _ctas_to_dict(p.ctas),
                "forms": _forms_to_dict(p.forms),
                "content_sections": [
                    {"heading": s.heading, "level": s.level} for s in p.content_sections
                ],
                "word_count": p.word_count,
                "is_orphan": p.is_orphan,
                "dead_end": p.dead_end,
                "pain_points": p.pain_points,
                "recommendations": p.recommendations,
            }
            for path, p in report.pages.items()
        },
        "sitemap": report.sitemap,
        "flows": [
            {
                "entry_point": f.entry_point,
                "ctas": _ctas_to_dict(f.ctas),
                "conversion_path": f.conversion_path,
                "estimated_steps": f.estimated_steps,
            }
            for f in report.flows
        ],
    }


def _short_path(path_str: str) -> str:
    """Return a short human-readable path distinguishing pages with
    the same filename in different subdirectories."""
    p = Path(path_str)
    parts = p.parts
    # Show up to the last 2 components for clarity
    if len(parts) >= 2:
        return str(Path(*parts[-2:]))
    return p.name


def print_text_report(report: Report) -> None:
    """Print a human-readable summary to stdout."""
    bar = "=" * 72

    print(f"\n{bar}")
    print("  UX ARCHITECT -- INFORMATION ARCHITECTURE REPORT")
    print(f"{bar}")
    print(f"  Pages analyzed: {report.pages_analyzed}")
    print(f"  Orphan pages:   {len(report.orphan_pages)}")
    print(f"  Dead ends:      {len(report.dead_ends)}")
    print(f"{bar}\n")

    # --- Orphans ---
    if report.orphan_pages:
        print("  [ORPHAN PAGES]  No other page links to these:\n")
        for p in sorted(report.orphan_pages):
            print(f"    - {_short_path(p)}")
        print()

    # --- Dead ends ---
    if report.dead_ends:
        print("  [DEAD ENDS]  These pages have no internal outgoing links:\n")
        for p in sorted(report.dead_ends):
            print(f"    - {_short_path(p)}")
        print()

    # --- Flows ---
    if report.flows:
        print("  [USER FLOWS]\n")
        for i, flow in enumerate(report.flows, 1):
            print(f"  Flow #{i}: {flow.entry_point}")
            if flow.conversion_path:
                print(f"    Path: {' -> '.join(flow.conversion_path)}")
            else:
                print(f"    Path: {flow.entry_point} (no conversion path detected)")
            if flow.ctas:
                print(f"    CTAs ({len(flow.ctas)}):")
                for cta in flow.ctas[:5]:
                    print(f"      - \"{cta.text}\" -> {cta.url or '(no link)'}")
            if flow.forms:
                print(f"    Forms: {len(flow.forms)}")
            print(f"    Estimated steps to conversion: {flow.estimated_steps}")
            print()

    # --- Per-page summary ---
    print("  [PAGE SUMMARIES]\n")
    for path in sorted(report.pages.keys()):
        p = report.pages[path]
        flags = ""
        if p.is_orphan:
            flags += " [ORPHAN]"
        if p.dead_end:
            flags += " [DEAD-END]"
        print(f"  {_short_path(path)}{flags}")
        print(f"    Title:       {p.title[:60] if p.title else '(none)'}")
        print(f"    Words:       {p.word_count}")
        print(f"    Nav depth:   {p.nav_depth}")
        print(f"    Int links:   {len(p.internal_links)}")
        print(f"    Ext links:   {len(p.external_links)}")
        print(f"    CTAs:        {len(p.ctas)}")
        print(f"    Forms:       {len(p.forms)}")
        print(f"    Sections:    {len(p.content_sections)}")
        if p.pain_points:
            print("    Pain points:")
            for pp in p.pain_points[:3]:
                print(f"      - {pp}")
        if p.recommendations:
            print("    Recommendations:")
            for rec in p.recommendations[:3]:
                print(f"      - {rec}")
        print()

    # --- Global findings ---
    if report.global_pain_points:
        print("  [GLOBAL PAIN POINTS]\n")
        for pp in report.global_pain_points[:10]:
            print(f"    - {pp}")
        print()

    if report.global_recommendations:
        print("  [GLOBAL RECOMMENDATIONS]\n")
        for rec in report.global_recommendations[:10]:
            print(f"    - {rec}")
        print()

    print(f"{bar}\n")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="ux-architect",
        description="Analyze user flows and information architecture for HTML sites.",
        epilog="Example: %(prog)s --dir ./site --flow --json",
    )

    parser.add_argument(
        "--analyze",
        action="store_true",
        default=True,
        help="Run full analysis (default mode).",
    )
    parser.add_argument(
        "--page",
        metavar="PATH",
        type=str,
        default=None,
        help="Analyze a single HTML page.",
    )
    parser.add_argument(
        "--dir",
        metavar="PATH",
        type=str,
        default=None,
        help="Analyze all HTML files in a directory (recursive).",
    )
    parser.add_argument(
        "--flow",
        action="store_true",
        default=False,
        help="Identify user flows (entry -> CTA -> conversion path).",
    )
    parser.add_argument(
        "--sitemap",
        action="store_true",
        default=False,
        help="Extract link hierarchy and build a sitemap.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output results as JSON (instead of formatted text).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for the UX Architect agent.

    Returns exit code 0 on success, 1 on error.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    report = Report()

    try:
        # -- Single page mode
        if args.page:
            page_path = Path(args.page)
            if not page_path.exists():
                logger.error("Page not found: %s", page_path)
                report.errors.append(f"Page not found: {page_path}")
                if args.json:
                    print(json.dumps({"error": f"Page not found: {page_path}"}, indent=2))
                return 1

            result = analyze_page(page_path)
            report.pages[str(page_path.resolve())] = result
            report.pages_analyzed = 1

            if result.dead_end:
                report.dead_ends.append(str(page_path.resolve()))

        # -- Directory mode
        elif args.dir:
            dir_path = Path(args.dir)
            if not dir_path.is_dir():
                logger.error("Directory not found: %s", dir_path)
                report.errors.append(f"Directory not found: {dir_path}")
                if args.json:
                    print(json.dumps({"error": f"Directory not found: {dir_path}"}, indent=2))
                return 1

            report = analyze_directory(dir_path)

        else:
            parser.print_help()
            return 0

    except Exception as exc:
        logger.exception("Unexpected error during analysis")
        report.errors.append(str(exc))
        if args.json:
            print(json.dumps({"error": str(exc)}, indent=2))
        return 1

    # -- Sitemap extraction
    if args.sitemap and args.dir:
        try:
            report.sitemap = extract_sitemap(Path(args.dir))
        except Exception as exc:
            logger.error("Sitemap extraction failed: %s", exc)
            report.errors.append(f"Sitemap extraction failed: {exc}")

    # -- User flow identification
    if args.flow or args.sitemap:
        try:
            report.flows = identify_flows(report)
        except Exception as exc:
            logger.error("Flow identification failed: %s", exc)
            report.errors.append(f"Flow identification failed: {exc}")

    # -- Output
    if args.json:
        print(json.dumps(report_to_dict(report), indent=2, default=str))
    else:
        print_text_report(report)

    if report.errors:
        logger.warning("Completed with %d error(s): %s", len(report.errors), report.errors)

    return 0 if not report.errors else 1


if __name__ == "__main__":
    sys.exit(main())
