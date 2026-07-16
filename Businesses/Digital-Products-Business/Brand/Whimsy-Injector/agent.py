#!/usr/bin/env python3
"""Whimsy Injector Agent — brand-content engagement auditor and improvement suggester.

Audits HTML and Markdown content for playful, delightful, and engaging brand
elements such as microcopy, animations, illustrations, personality markers,
surprise elements (Easter eggs), and interactive moments. Scores engagement
potential from 0–100 and suggests targeted whimsy improvements for content
that is too dry or clinical.

Usage:
    python agent.py --audit                           # Audit a default page
    python agent.py --audit --page ./content.md       # Audit a specific file
    python agent.py --suggest                         # Generate improvement suggestions
    python agent.py --suggest --page ./content.md     # Suggestions for one file
    python agent.py --audit --json                    # Machine-readable JSON output
    python agent.py --help                            # This message
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import traceback
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logger = logging.getLogger("whimsy-injector")


def _setup_logging(verbose: bool = False) -> None:
    """Configure stderr logging with a console handler."""
    level = logging.DEBUG if verbose else logging.INFO
    handler = logging.StreamHandler(sys.stderr)
    handler.setLevel(level)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%H:%M:%S",
        )
    )
    logger.setLevel(level)
    logger.handlers.clear()
    logger.addHandler(handler)


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


@dataclass
class WhimsySignal:
    """A single detected (or suggested) whimsy element in content."""

    category: str  # microcopy | animation | illustration | personality | surprise | interactive
    label: str  # short human-readable name
    present: bool  # True = found during audit, False = missing/weak
    detail: str = ""  # supporting evidence or suggestion text
    weight: float = 1.0  # contribution to the overall score


@dataclass
class AuditResult:
    """Complete audit outcome for a single page."""

    path: str
    signals: List[WhimsySignal] = field(default_factory=list)
    score: int = 0
    dry_flags: List[str] = field(default_factory=list)
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "path": self.path,
            "score": self.score,
            "signals": [
                {
                    "category": s.category,
                    "label": s.label,
                    "present": s.present,
                    "detail": s.detail,
                    "weight": s.weight,
                }
                for s in self.signals
            ],
            "dry_flags": self.dry_flags,
            "error": self.error,
        }


@dataclass
class Suggestion:
    """One concrete improvement suggestion."""

    category: str
    title: str
    description: str
    effort: str  # low | medium | high
    example: str = ""


# ---------------------------------------------------------------------------
# Detection patterns
# ---------------------------------------------------------------------------

# Patterns that signal engaging / playful content in HTML or Markdown.
_WHIMSY_PATTERNS: Dict[str, List[Tuple[str, str, str]]] = {
    "microcopy": [
        ("playful-button", r'<(?:button|a|span)\b[^>]*>[^<]{0,60}(?:\bwow\b|\byay\b|\bwhoops\b|\boops\b|\bta-da\b|\btada\b|\bnice\b|\blovely\b|\bsuper\b)[^<]*<', "Delightful button/link text found"),
        ("friendly-error", r'(?:error|404|empty|not\s+found|oops|whoops|something\s+went\s+wrong)[^.]{0,120}\.(?:but|don\'t|here|try|let|we|it)', "Friendly / helpful error messaging"),
        ("clever-label", r'<(?:label|button|a)\b[^>]*>[^<]{0,80}(?:let\'s\s+go|get\s+started|nice\s+try|almost\s+there|one\s+more\s+step|you\'ve\s+got\s+this|ready\?)[^<]*<', "Clever / encouraging label"),
        ("fun-alt-text", r'alt=["\'][^"\']{0,150}(?:illustration|character|mascot|smiling|waving|fun|playful|delight)[^"\']*["\']', "Playful alt text on images"),
        ("emotive-copy", r'(?::\)|:-\)|;-\)|:D|;;\)|<3)', "Emotive / emoticon copy"),
    ],
    "animation": [
        ("keyframes", r'@(?:-webkit-)?keyframes\s+\S+', "CSS @keyframes animation block"),
        ("css-transition", r'transition(?:\s*-\w+)?\s*:\s*\S+\s+\S+(?:s|ms)', "CSS transition property"),
        ("animate-class", r'class=["\'][^"\']*animate(?:d?|-[a-z]+)[^"\']*["\']', "Animation CSS class used"),
        ("hover-effect", r':hover\s*\{[^}]{0,300}(?:transform|transition|animation|scale|rotate)', "Hover-state animation"),
        ("gsap-ref", r'(?:gsap|GreenSock|TimelineLite|TimelineMax)', "GSAP animation library reference"),
        ("scroll-trigger", r'(?:IntersectionObserver|scroll\s*-\s*animate|aos|wow\.js|scrollreveal)', "Scroll-triggered animation"),
    ],
    "illustration": [
        ("inline-svg", r'<svg\b[^>]*>', "Inline SVG illustration present"),
        ("svg-icon", r'<svg\b[^>]*\s(?:class|id)=["\'][^"\']*(?:icon|illustration|art|graphic)[^"\']*["\']', "Themed SVG icon / illustration"),
        ("image-present", r'<img\b[^>]*src=["\'](?!.*(?:logo|banner|hero|background))[^"\']+\.(?:svg|png|webp|gif)', "Decorative / content image"),
        ("illustration-ref", r'(?:illustration|character\s+art|mascot|brand\s+art|vector)', "Illustration terminology in content"),
        ("lottie-gif", r'(?:lottie|\.json|animation-data)', "Lottie / JSON animation reference"),
    ],
    "personality": [
        ("brand-voice", r'(?:our\s+(?:friendly|playful|quirky|bold|witty)|we\s+(?:think|believe|love)\s+(?:in|that)|at\s+\w+,\s+we)', "Distinct brand voice detectable"),
        ("conversational", r'\b(?:hey\s+there|btw|by\s+the\s+way|speaking\s+of|honestly|frankly|just\s+saying|real\s+quick)\b', "Conversational / casual tone"),
        ("humor", r'(?:sneaky|ninja|magic|superpower|sidekick|adventure|quest|journey|secret\s+(?:handshake|sauce|ingredient))', "Humorous / playful vocabulary"),
        ("personality-adjective", r'(?:delightful|charming|lovely|splendid|fantastic|awesome|nifty|snazzy|zesty|wonderful)', "Personality-rich adjectives"),
        ("metaphor", r'(?:like\s+(?:a|an)\s+(?:magic|dance|conversation|friend|sidekick)|as\s+(?:easy|simple|smooth)\s+as)', "Metaphor / analogy in copy"),
    ],
    "surprise": [
        ("easter-egg", r'(?:easter\s*egg|secret\s+(?:feature|page|command|code)|hidden\s+(?:treat|gem|surprise)|konami|dev\s*console)', "Easter egg references"),
        ("seasonal-theme", r'(?:seasonal|holiday|celebration|themed|limited\s+(?:time|edition)|festive)', "Seasonal / themed content"),
        ("404-creative", r'<(?:title|h[1-6])\b[^>]*>[^<]{0,40}(?:404|not\s+found|page\s+not)[^<]{0,100}</', "Custom 404 page (likely creative)"),
        ("empty-state", r'(?:no\s+(?:items|results|posts|data|content)|empty\s+(?:state|list|here)|nothing\s+(?:yet|here))', "Empty state messaging (opportunity for whimsy)"),
        ("loading-creative", r'(?:loading|spinner|skeleton|progress)\s*(?:\.\.\.|—|[|/\\-])?\s*[^.\n]{0,80}(?:magic|preparing|almost|fetching|finding|summoning)', "Creative loading message"),
    ],
    "interactive": [
        ("js-click", r'(?:addEventListener|onclick|click\s*[=(]|\.click\s*[=(]|\$\()', "JavaScript click / interaction handler"),
        ("hover-js", r'(?:onmouseover|onmouseenter|mouseenter|hover\s*[=(]|\.hover\s*\()', "Hover interaction handler"),
        ("form-delight", r'(?:validation|success|celebrate|confetti|party|fireworks|trigger)', "Delightful form feedback"),
        ("gamification", r'(?:badge|achievement|level|points?|score|streak|challenge|reward)', "Gamification elements"),
        ("confetti-ref", r'(?:confetti|js-confetti|canvas-confetti|party\.js)', "Confetti / celebration library"),
        ("keyboard-shortcut", r'(?:keydown|keypress|keyup|accesskey|data-accesskey|shortcut)', "Keyboard shortcut handler"),
    ],
}

# Signal patterns that indicate dry / clinical / corporate content (anti-patterns).
_DRY_PATTERNS: List[Tuple[str, str, str]] = [
    ("corporate-jargon", r'\b(?:leverage|synergize|utilize|optimize|streamline|robust|scalable|best-in-class|cutting-edge|world-class)\b', "Corporate jargon detected — likely dry"),
    ("passive-voice", r'\b(?:is\s+(?:being|designed|built|created|implemented|managed)|are\s+(?:provided|offered|delivered|expected))\b', "Passive voice reduces personality"),
    ("clinical-intro", r'^(?:Welcome\s+to|This\s+(?:page|document|section)\s+(?:covers|provides|contains|describes|outlines))', "Clinical / generic introduction"),
    ("no-contraction", r"(?<!\w)(?:cannot|could not|will not|do not|does not|is not|are not|it is|that is)(?!\w)", "No contractions — formal / stiff tone"),
    ("robustiveness", r'\b(?:furthermore|moreover|notwithstanding|heretofore|aforementioned|henceforth)\b', "Overly formal / legal tone"),
    ("feature-listing", r'(?:features?\s*(?:include|are|such as)|key\s+(?:features?|benefits?|capabilities?):)', "Dry feature listing style"),
]


# ---------------------------------------------------------------------------
# Suggestion library
# ---------------------------------------------------------------------------

_SUGGESTIONS: List[Suggestion] = [
    Suggestion("microcopy", "Add a playful button label",
               "Replace generic 'Submit' or 'Click Here' with something that matches brand personality — e.g. 'Let's go!' or 'Make it so'.",
               "low", "Before: `<button>Submit</button>`  After: `<button>Let's do this!</button>`"),
    Suggestion("microcopy", "Friendly error message rewrite",
               "Turn error messages into helpful, human moments. Instead of 'Invalid input', try 'That didn't work -- but no worries, let's try again.'",
               "low", "Error: `Something went wrong.` -> `Whoops! That one got away. Try again?`"),
    Suggestion("microcopy", "Empty state encouragement",
               "Empty states are prime real estate for whimsy. Add a friendly message, an illustration, or a call to action that feels encouraging.",
               "low", "Empty: `No items found.` -> `Nothing here yet -- be the first!`"),
    Suggestion("microcopy", "Loading state with personality",
               "Replace sterile spinners with a branded loading message that entertains or informs.",
               "low", "Loading: `Loading...` -> `Summoning the good stuff...` or `Sharpening pencils...`"),
    Suggestion("microcopy", "Success celebration copy",
               "When a user completes an action, celebrate it. Even a small 'Nice!' or 'You did it!' goes a long way.",
               "low", "Success: `Form submitted.` -> `You're in! Check your inbox.`"),
    Suggestion("animation", "Add micro-interaction hover effects",
               "Buttons and links should react on hover — a subtle scale, colour shift, or underline animation adds polish.",
               "medium", "`.btn:hover { transform: scale(1.03); }` with a smooth transition."),
    Suggestion("animation", "Scroll-triggered entrance animations",
               "Content appearing on scroll creates a dynamic, polished feel. Use AOS, IntersectionObserver, or CSS animations.",
               "medium", "Add `data-aos=\"fade-up\"` to sections for a modern scroll experience."),
    Suggestion("animation", "Page-load reveal animation",
               "A gentle fade-in or slide-up on page load welcomes the user and feels intentional rather than abrupt.",
               "low", "`@keyframes fadeIn { from { opacity:0; transform:translateY(8px); } to { opacity:1; } }`"),
    Suggestion("illustration", "Add brand illustrations",
               "Custom illustrations (or well-chosen abstract art) add warmth and visual interest that photos lack.",
               "high", "Commission or create SVG illustrations that reflect brand personality — they scale infinitely and feel bespoke."),
    Suggestion("illustration", "Inline SVG icons with character",
               "Replace generic icon fonts or emoji with custom SVG icons that have subtle brand colour accents.",
               "medium", "SVG icons with `fill=\"currentColor\"` and brand-hued gradients feel intentional."),
    Suggestion("illustration", "Mascot or character art",
               "A recurring brand character (even a simple shape or blob) adds continuity and charm across the experience.",
               "high", "A tiny brand blob that waves, peeks, or reacts creates instant recognisability."),
    Suggestion("personality", "Define a distinctive brand voice",
               "Write in a tone that no other brand would use. Choose 3 adjectives (e.g. 'warm, clever, direct') and apply them everywhere.",
               "medium", "Instead of 'We provide solutions', try 'We build tools you'll actually enjoy using.'"),
    Suggestion("personality", "Use metaphors and analogies",
               "Abstract concepts land better when wrapped in a relatable analogy. It also makes copy more memorable.",
               "medium", "'Our onboarding is like a friendly tour guide — not a firehose of information.'"),
    Suggestion("personality", "Write conversationally",
               "Use contractions, ask rhetorical questions, and write like a human. It builds trust faster than formal prose.",
               "low", "Replace 'The user is able to' with 'You can'. Replace 'We do not' with 'We don't'."),
    Suggestion("surprise", "Add an Easter egg",
               "A hidden joke, a secret page theme, or a fun keyboard shortcut rewards curious users and creates word-of-mouth.",
               "medium", "Try the Konami code (up,up,down,down,left,right,left,right,B,A) to trigger a confetti burst or flip the theme."),
    Suggestion("surprise", "Seasonal theming",
               "Light theming for holidays or seasons (a small banner, icon change, or colour accent) keeps the experience feeling alive.",
               "medium", "Toggle a CSS class during holidays: a small snowflake or pumpkin icon near the logo."),
    Suggestion("surprise", "Creative 404 page",
               "A generic 404 is a missed opportunity. Add a joke, an illustration, a mini-game, or a helpful redirect.",
               "medium", "A page that says 'You've wandered off the map! Here's a compass back home.'"),
    Suggestion("interactive", "Form success celebration",
               "When a user submits a form, trigger a small confetti burst or success animation. It validates their effort.",
               "medium", "Use `canvas-confetti` or a CSS keyframe burst on form submit success."),
    Suggestion("interactive", "Progress / gamification elements",
               "Show progress with visual delight — animated progress rings, step celebrations, milestone badges.",
               "high", "When a user completes 3 steps, show a 'streak' flame icon and a '3 in a row!' message."),
    Suggestion("interactive", "Keyboard shortcuts for power users",
               "Documented keyboard shortcuts feel like a secret handshake and delight advanced users.",
               "low", "Press `?` to show available shortcuts. `j` / `k` for navigation, etc."),
    Suggestion("interactive", "Delightful hover card effects",
               "Cards and tiles that lift, glow, or reveal extra content on hover add tactile feedback to browsing.",
               "medium", "`.card:hover { transform: translateY(-4px); box-shadow: ...; }`"),
]

# Map suggestion categories to the signal categories they address.
_SUGGESTION_CATEGORY_MAP: Dict[str, str] = {
    "microcopy": "microcopy",
    "animation": "animation",
    "illustration": "illustration",
    "personality": "personality",
    "surprise": "surprise",
    "interactive": "interactive",
}

# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------


def _read_content(path: str) -> str:
    """Read file content from *path*, resolving common relative roots.

    Returns the file content as a string.

    Raises
    ------
    FileNotFoundError
        If the path does not exist.
    PermissionError
        If the file cannot be read.
    """
    p = Path(path)

    # Try the path as-is, then resolve relative to CWD.
    if not p.exists():
        candidates = [
            p,
            Path.cwd() / p,
        ]
        for c in candidates:
            if c.exists():
                p = c
                break
        else:
            raise FileNotFoundError(f"File not found: {path}")

    logger.debug("Reading content from %s", p.resolve())
    try:
        return p.read_text(encoding="utf-8")
    except Exception as exc:
        raise IOError(f"Could not read {p.resolve()}: {exc}") from exc


def _find_content_root() -> Path:
    """Walk up from CWD to find the repository root (contains CLAUDE.md)."""
    cwd = Path.cwd()
    for parent in [cwd] + list(cwd.parents):
        if (parent / "CLAUDE.md").exists():
            return parent
    return cwd  # fallback


_DEFAULT_PAGES: List[str] = []


def _load_default_pages() -> List[str]:
    """Build a list of known brand-content paths under the repository."""
    global _DEFAULT_PAGES
    if _DEFAULT_PAGES:
        return _DEFAULT_PAGES

    root = _find_content_root()
    globs_to_try = [
        "Businesses/Digital-Products-Business/Brand/**/*.md",
        "Content/**/*.md",
        "Offer/**/*.md",
    ]
    seen: Set[Path] = set()
    for pattern in globs_to_try:
        for f in sorted(root.glob(pattern)):
            resolved = f.resolve()
            if resolved not in seen:
                seen.add(resolved)
                _DEFAULT_PAGES.append(str(resolved))
    logger.debug("Found %d default pages under %s", len(_DEFAULT_PAGES), root)
    return _DEFAULT_PAGES


def _check_signals(content: str) -> List[WhimsySignal]:
    """Run all whimsy signal checks against *content*.

    Returns
    -------
    list[WhimsySignal]
        One entry per sub-pattern, with ``present`` indicating a match.
    """
    signals: List[WhimsySignal] = []

    for category, sub_patterns in _WHIMSY_PATTERNS.items():
        for label, pattern, desc in sub_patterns:
            found = bool(re.search(pattern, content, re.IGNORECASE))
            signals.append(
                WhimsySignal(
                    category=category,
                    label=label,
                    present=found,
                    detail=desc if found else f"Missing: {desc}",
                    weight=1.0,
                )
            )

    return signals


def _check_dryness(content: str) -> List[str]:
    """Identify dry/clinical/corporate language patterns in *content*.

    Returns
    -------
    list[str]
        Human-readable flag messages describing issues found.
    """
    flags: List[str] = []
    for label, pattern, desc in _DRY_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            flags.append(f"{label}: {desc}")
    return flags


def _compute_score(signals: List[WhimsySignal], dry_flags: List[str]) -> int:
    """Calculate an engagement score (0–100).

    Base = percentage of present whimsy signals weighted equally.
    Penalty: -2 per dry-flag present (capped at -30).
    Bonus:  +5 if at least one signal is found in every category.
    """
    if not signals:
        return 0

    present = sum(s.weight for s in signals if s.present)
    total = sum(s.weight for s in signals)

    base = int((present / total) * 100) if total > 0 else 0

    penalty = min(len(dry_flags) * 2, 30)

    categories_present: Set[str] = {s.category for s in signals if s.present}
    all_categories = set(_WHIMSY_PATTERNS.keys())
    bonus = 5 if categories_present == all_categories else 0

    raw = base - penalty + bonus
    return max(0, min(100, raw))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def audit_content(path: str, content: Optional[str] = None) -> AuditResult:
    """Audit a single piece of content for whimsy/engagement elements.

    Parameters
    ----------
    path : str
        File path (used for identification and reading when *content* is None).
    content : str or None
        Pre-loaded content string.  If None, the file at *path* is read.

    Returns
    -------
    AuditResult
        A dataclass with signals, score, dryness flags, and any error info.
    """
    result = AuditResult(path=path)

    try:
        raw = content if content is not None else _read_content(path)
    except (FileNotFoundError, IOError, PermissionError) as exc:
        logger.error("Audit failed for %s: %s", path, exc)
        result.error = str(exc)
        return result

    logger.info("Auditing %s (%d characters)", path, len(raw))

    result.signals = _check_signals(raw)
    result.dry_flags = _check_dryness(raw)
    result.score = _compute_score(result.signals, result.dry_flags)

    return result


def suggest_improvements(
    audit: Optional[AuditResult] = None,
    top_n: int = 5,
) -> List[Suggestion]:
    """Generate engagement-improvement suggestions.

    Parameters
    ----------
    audit : AuditResult or None
        If provided, suggestions are prioritised toward categories where
        signals are weakest.  If None, the full suggestion library is returned
        (sorted by effort).
    top_n : int
        Maximum number of suggestions to return (default 5).

    Returns
    -------
    list[Suggestion]
        A prioritised list of improvement suggestions.
    """
    if audit is None:
        candidates = sorted(_SUGGESTIONS, key=lambda s: ("high", "medium", "low").index(s.effort))
        return candidates[:top_n]

    # Score each category as a percentage of present signals.
    category_scores: Dict[str, float] = {}
    cat_signals: Dict[str, List[WhimsySignal]] = {}
    for sig in audit.signals:
        cat_signals.setdefault(sig.category, []).append(sig)

    for cat, sigs in cat_signals.items():
        present_count = sum(1 for s in sigs if s.present)
        category_scores[cat] = present_count / len(sigs) if sigs else 0.0

    # Sort suggestions: lowest-scoring category first, then by lowest effort.
    def _sort_key(s: Suggestion) -> Tuple[float, int]:
        cat_score = category_scores.get(_SUGGESTION_CATEGORY_MAP.get(s.category, ""), 1.0)
        effort_rank = ("low", "medium", "high").index(s.effort)
        return (cat_score, effort_rank)

    matched = []
    for suggestion in _SUGGESTIONS:
        mapped_cat = _SUGGESTION_CATEGORY_MAP.get(suggestion.category, "")
        cat_score = category_scores.get(mapped_cat, 1.0)
        # Only suggest for categories with room to improve (< 80% signals present).
        if cat_score < 0.8:
            matched.append(suggestion)

    matched.sort(key=_sort_key)
    return matched[:top_n]


def run_audit_pipeline(
    pages: Optional[List[str]] = None,
    suggest: bool = False,
    json_output: bool = False,
) -> List[AuditResult]:
    """Run a full audit over one or more pages.

    Parameters
    ----------
    pages : list[str] or None
        Paths to audit.  If None, default brand-content pages are used.
    suggest : bool
        If True, also run suggestion logic and embed a summary in log output.
    json_output : bool
        If True, only the JSON payload is emitted to stdout (no logs).

    Returns
    -------
    list[AuditResult]
        Audit results for each page.
    """
    if pages is None or not pages:
        pages = _load_default_pages()
        if not pages:
            logger.warning("No default pages found; no content to audit.")
            return []

    results: List[AuditResult] = []
    for page in pages:
        try:
            result = audit_content(page)
            results.append(result)
            logger.info(
                "  %-60s  score=%3d  signals=%d  dry=%d",
                Path(page).name if len(pages) > 1 else page,
                result.score,
                sum(1 for s in result.signals if s.present),
                len(result.dry_flags),
            )

            if result.dry_flags:
                logger.debug("  Dry flags for %s:", page)
                for flag in result.dry_flags:
                    logger.debug("    - %s", flag)

        except Exception as exc:
            logger.error("Unexpected error auditing %s: %s", page, exc)
            results.append(AuditResult(path=page, error=str(exc)))

    # Compute aggregate
    scores = [r.score for r in results if r.error is None]
    if scores:
        avg = sum(scores) / len(scores)
        logger.info("")
        logger.info("Audit complete: %d pages, avg score %.1f/100", len(scores), avg)

    if suggest and results:
        _emit_suggestions(results)

    if json_output and results:
        data = {
            "summary": {
                "pages_audited": len(results),
                "avg_score": round(sum(r.score for r in results if r.error is None) / max(len([r for r in results if r.error is None]), 1), 1),
            },
            "results": [r.to_dict() for r in results],
        }
        if suggest:
            all_suggestions = [s for r in results for s in suggest_improvements(r)]
            # Deduplicate by title
            seen: Set[str] = set()
            deduped = []
            for s in all_suggestions:
                if s.title not in seen:
                    seen.add(s.title)
                    deduped.append(asdict(s))
            data["suggestions"] = deduped[:10]

        print(json.dumps(data, indent=2, ensure_ascii=False))

    return results


def _emit_suggestions(results: List[AuditResult]) -> None:
    """Log improvement suggestions based on audit results."""
    all_suggestions: List[Suggestion] = []
    for r in results:
        all_suggestions.extend(suggest_improvements(r, top_n=5))

    # Deduplicate
    seen: Set[str] = set()
    unique: List[Suggestion] = []
    for s in all_suggestions:
        if s.title not in seen:
            seen.add(s.title)
            unique.append(s)

    if not unique:
        return

    logger.info("")
    logger.info("=" * 60)
    logger.info("  IMPROVEMENT SUGGESTIONS")
    logger.info("=" * 60)
    for s in unique[:10]:
        effort_mark = {"low": "[L]", "medium": "[M]", "high": "[H]"}.get(s.effort, "[?]")
        logger.info("")
        logger.info("  %s [%s] %s", effort_mark, s.effort.upper(), s.title)
        logger.info("     %s", s.description)
        if s.example:
            logger.info("     Example: %s", s.example)
    logger.info("")
    logger.info("=" * 60)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Build and parse CLI arguments."""
    parser = argparse.ArgumentParser(
        prog="whimsy-injector",
        description="Audit brand content for playful/engaging elements and suggest improvements.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--audit",
        action="store_true",
        dest="audit",
        help="Check content for engagement elements (default mode unless --suggest given).",
    )
    mode.add_argument(
        "--suggest",
        action="store_true",
        dest="suggest",
        help="Generate whimsy improvement suggestions based on audit.",
    )

    parser.add_argument(
        "--page",
        type=str,
        dest="page",
        default=None,
        help="Path to a specific HTML or Markdown file to check.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json",
        default=False,
        help="Output machine-readable JSON to stdout.",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        dest="verbose",
        default=False,
        help="Enable debug-level logging.",
    )

    parsed = parser.parse_args(argv)

    # Default mode: --audit if neither flag is set.
    if not parsed.audit and not parsed.suggest:
        parsed.audit = True

    return parsed


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry point.

    Parameters
    ----------
    argv : list[str] or None
        Command-line arguments (defaults to sys.argv[1:]).

    Returns
    -------
    int
        Exit code: 0 on success, 1 on errors.
    """
    args = _parse_args(argv)
    _setup_logging(args.verbose)

    logger.debug("Whimsy Injector agent started")
    logger.debug("Flags: audit=%s suggest=%s page=%s json=%s",
                  args.audit, args.suggest, args.page, args.json)

    pages: List[str] = []
    if args.page:
        pages = [args.page]
    elif args.audit:
        pages = _load_default_pages()
        if pages:
            logger.info("Scanning %d default brand-content pages...", len(pages))
        else:
            logger.info("No default pages found. Use --page PATH to specify a file.")
            return 0

    try:
        results = run_audit_pipeline(
            pages=pages if args.audit else None,
            suggest=args.suggest or args.suggest,
            json_output=args.json,
        )
    except Exception:
        logger.error("Unhandled exception in audit pipeline:\n%s", traceback.format_exc())
        return 1

    # If JSON mode, no further stdout text.
    if args.json:
        return 0

    # Final summary for terminal output.
    scores = [r.score for r in results if r.error is None]
    if scores:
        worst = min(scores)
        best = max(scores)
        avg = sum(scores) / len(scores)

        print(f"\n  Scores: avg={avg:.0f}/100  best={best}/100  worst={worst}/100")

        low_count = sum(1 for s in scores if s < 40)
        if low_count > 0:
            print(f"  [!] {low_count} page(s) score below 40 -- consider improvement suggestions.")
        elif avg >= 70:
            print("  Great engagement potential! Content shows strong personality cues.")
        else:
            print("  Some room for improvement -- run with --suggest for ideas.")

        if args.suggest or any(r.score < 40 for r in results if r.error is None):
            print("  Tip: re-run with --suggest --page <file> for targeted whimsy ideas.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
