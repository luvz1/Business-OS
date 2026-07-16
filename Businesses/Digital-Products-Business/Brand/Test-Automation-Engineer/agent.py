#!/usr/bin/env python3
"""Test Automation Engineer — Brand Quality Gate Test Runner.

Orchestrates automated tests on brand output by driving the existing quality
gate scripts (color_validator.py and brand_compliance.py) as subprocesses,
supplemented with file-existence checks and output validation.

Test types:
    unit         -- Run each quality gate in isolation (single-file or full scan).
    integration  -- Run quality gates in sequence and verify combined output.
    regression   -- Comprehensive suite: both gates, file existence, output validation.

Usage:
    python agent.py                              # Run all tests (default)
    python agent.py --test unit                  # Unit tests only
    python agent.py --test regression --json     # Regression with JSON report
    python agent.py --file index.html            # Run all tests against one file
    python agent.py --test unit --file logo.svg  # Single-file unit test
    python agent.py --help                       # Show help
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("test-automation-engineer")

# ── Paths ──────────────────────────────────────────────────────────────────────

AGENT_DIR = Path(__file__).resolve().parent
BRAND_DIR = AGENT_DIR.parent
PROJECT_DIR = BRAND_DIR.parent  # Digital-Products-Business
QUALITY_DIR = BRAND_DIR / "Quality-Gates"
LOGO_DIR = BRAND_DIR / "assets" / "Logo"
GUIDELINES_DIR = BRAND_DIR / "guidelines"
REFERENCES_DIR = BRAND_DIR / "references"
SKILLS_DIR = BRAND_DIR / "skills"

# Paths to quality gate scripts
COLOR_VALIDATOR = QUALITY_DIR / "color_validator.py"
BRAND_COMPLIANCE = QUALITY_DIR / "brand_compliance.py"

# ── Test Type Constants ────────────────────────────────────────────────────────

TEST_TYPES = ("unit", "integration", "regression")

# ── Test Result Helpers ────────────────────────────────────────────────────────


def make_result(
    test_name: str,
    test_type: str,
    passed: bool,
    message: str = "",
    details: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Return a standardised test result dict."""
    return {
        "test_name": test_name,
        "test_type": test_type,
        "passed": passed,
        "message": message,
        "details": details or [],
    }


def flatten(results: list[dict[str, Any]]) -> dict[str, int]:
    """Aggregate a list of test results into summary counts."""
    passed = sum(1 for r in results if r.get("passed"))
    failed = sum(1 for r in results if not r.get("passed") and r.get("error") is None)
    skipped = sum(1 for r in results if r.get("skipped"))
    errors = sum(1 for r in results if r.get("error") is not None)
    return {
        "tests_passed": passed,
        "tests_failed": failed,
        "skipped": skipped,
        "errors": errors,
        "total": len(results),
    }


# ── Subprocess Execution ────────────────────────────────────────────────────────


def run_subprocess(
    script_path: Path, args: list[str], timeout: int = 120
) -> dict[str, Any]:
    """Run a Python subprocess and capture its output.

    Gracefully handles missing scripts, timeouts, and non-zero exits.

    Returns:
        dict with keys: success (bool), stdout (str), stderr (str),
                        returncode (int), error (str | None)
    """
    if not script_path.exists():
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "returncode": -1,
            "error": f"Script not found: {script_path}",
        }

    try:
        proc = subprocess.run(
            [sys.executable, str(script_path)] + args,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "success": proc.returncode == 0,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "returncode": proc.returncode,
            "error": None,
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "returncode": -1,
            "error": f"Subprocess timed out after {timeout}s: {script_path.name}",
        }
    except FileNotFoundError:
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "returncode": -1,
            "error": f"Python interpreter not found",
        }
    except OSError as exc:
        return {
            "success": False,
            "stdout": "",
            "stderr": "",
            "returncode": -1,
            "error": f"OS error launching subprocess: {exc}",
        }


def parse_json_output(stdout: str) -> dict[str, Any] | None:
    """Try to parse JSON from a subprocess stdout.

    Some validators print a banner before the JSON block. This function
    searches for the first '{' and tries to parse from there.
    """
    start = stdout.find("{")
    if start == -1:
        return None
    try:
        return json.loads(stdout[start:])
    except json.JSONDecodeError:
        return None


# ── Unit Tests ──────────────────────────────────────────────────────────────────


def test_color_validator(file_path: str | None = None) -> dict[str, Any]:
    """Run the brand color validator quality gate.

    Test type: unit
    """
    logger.info("Running color validator test%s",
                 f" on file: {file_path}" if file_path else " (full scan)")

    args = ["--json"]
    if file_path:
        args.extend(["--file", file_path])

    result = run_subprocess(COLOR_VALIDATOR, args)

    if result["error"]:
        return make_result(
            "color-validator",
            "unit",
            passed=False,
            message=f"Subprocess error: {result['error']}",
            details=[{"error": result["error"]}],
        )

    parsed = parse_json_output(result["stdout"])

    if parsed is None:
        return make_result(
            "color-validator",
            "unit",
            passed=False,
            message="Could not parse color validator JSON output",
            details=[{"stdout_snippet": result["stdout"][:500]}],
        )

    passed = parsed.get("passed", False)
    score = parsed.get("score", 0)
    violations = parsed.get("violations", 0)
    files_scanned = parsed.get("files_scanned", 0)

    return make_result(
        "color-validator",
        "unit",
        passed=passed,
        message=f"Score: {score}/100, violations: {violations}, files: {files_scanned}",
        details=[parsed],
    )


def test_brand_compliance() -> dict[str, Any]:
    """Run the brand compliance checker quality gate.

    Test type: unit
    """
    logger.info("Running brand compliance test")

    result = run_subprocess(BRAND_COMPLIANCE, ["--json"])

    if result["error"]:
        return make_result(
            "brand-compliance",
            "unit",
            passed=False,
            message=f"Subprocess error: {result['error']}",
            details=[{"error": result["error"]}],
        )

    parsed = parse_json_output(result["stdout"])

    if parsed is None:
        return make_result(
            "brand-compliance",
            "unit",
            passed=False,
            message="Could not parse brand compliance JSON output",
            details=[{"stdout_snippet": result["stdout"][:500]}],
        )

    passed = parsed.get("passed", False)
    score = parsed.get("overall_score", 0)
    errors = parsed.get("errors", 0)
    warnings = parsed.get("warnings", 0)
    checks = parsed.get("checks", {})

    return make_result(
        "brand-compliance",
        "unit",
        passed=passed,
        message=f"Score: {score}/100, errors: {errors}, warnings: {warnings}",
        details=[{"checks": checks, "errors": errors, "warnings": warnings, "score": score}],
    )


def test_file_existence() -> dict[str, Any]:
    """Verify brand-critical files and directories exist.

    Test type: unit

    Checks:
      - Quality gate scripts (color_validator.py, brand_compliance.py)
      - Logo directory and expected formats
      - Guidelines directory
      - Brand guidelines consolidated doc
    """
    logger.info("Running file existence checks")

    required_paths: list[tuple[str, Path, str]] = [
        ("color_validator.py exists", COLOR_VALIDATOR, "Quality gate"),
        ("brand_compliance.py exists", BRAND_COMPLIANCE, "Quality gate"),
        ("Logo directory exists", LOGO_DIR, "Brand assets"),
        ("guidelines directory exists", GUIDELINES_DIR, "Brand guidelines"),
        ("references directory exists", REFERENCES_DIR, "References"),
    ]

    failures: list[dict[str, Any]] = []

    for name, path, category in required_paths:
        if not path.exists():
            failures.append({
                "check": name,
                "category": category,
                "path": str(path),
            })

    # Check for at least one SVG and one PNG in the logo directory
    if LOGO_DIR.exists():
        svg_files = list(LOGO_DIR.glob("*.svg"))
        png_files = list(LOGO_DIR.glob("*.png"))
        if not svg_files:
            failures.append({
                "check": "At least one SVG logo exists",
                "category": "Brand assets",
                "path": str(LOGO_DIR),
            })
        if not png_files:
            failures.append({
                "check": "At least one PNG logo exists",
                "category": "Brand assets",
                "path": str(LOGO_DIR),
            })

    passed = len(failures) == 0
    return make_result(
        "file-existence",
        "unit",
        passed=passed,
        message="All required files present" if passed else f"{len(failures)} missing file(s)",
        details=failures,
    )


def test_output_validation(file_path: str | None = None) -> dict[str, Any]:
    """Run both quality gates and validate their combined output.

    Test type: unit

    This validates that the quality gates produce structured JSON output
    containing the expected fields (score, passed, findings, etc.).
    """
    logger.info("Running output validation")

    validation_issues: list[dict[str, Any]] = []

    # Run color validator
    cv_result = run_subprocess(COLOR_VALIDATOR, ["--json"] + (
        ["--file", file_path] if file_path else []
    ))
    if cv_result["error"]:
        validation_issues.append({
            "gate": "color_validator",
            "issue": f"Subprocess error: {cv_result['error']}",
        })
    else:
        cv_parsed = parse_json_output(cv_result["stdout"])
        if cv_parsed is None:
            validation_issues.append({
                "gate": "color_validator",
                "issue": "Output is not valid JSON",
            })
        else:
            # Validate expected fields
            for field in ("files_scanned", "violations", "score", "passed"):
                if field not in cv_parsed:
                    validation_issues.append({
                        "gate": "color_validator",
                        "issue": f"Missing expected field: '{field}'",
                    })
            if not isinstance(cv_parsed.get("score"), (int, float)):
                validation_issues.append({
                    "gate": "color_validator",
                    "issue": "score is not numeric",
                })

    # Run brand compliance
    bc_result = run_subprocess(BRAND_COMPLIANCE, ["--json"])
    if bc_result["error"]:
        validation_issues.append({
            "gate": "brand_compliance",
            "issue": f"Subprocess error: {bc_result['error']}",
        })
    else:
        bc_parsed = parse_json_output(bc_result["stdout"])
        if bc_parsed is None:
            validation_issues.append({
                "gate": "brand_compliance",
                "issue": "Output is not valid JSON",
            })
        else:
            for field in ("overall_score", "errors", "warnings", "passed", "checks"):
                if field not in bc_parsed:
                    validation_issues.append({
                        "gate": "brand_compliance",
                        "issue": f"Missing expected field: '{field}'",
                    })
            if not isinstance(bc_parsed.get("overall_score"), (int, float)):
                validation_issues.append({
                    "gate": "brand_compliance",
                    "issue": "overall_score is not numeric",
                })

    passed = len(validation_issues) == 0
    return make_result(
        "output-validation",
        "unit",
        passed=passed,
        message="All output validations passed" if passed else f"{len(validation_issues)} validation issue(s)",
        details=validation_issues,
    )


# ── Integration Tests ───────────────────────────────────────────────────────────


def test_combined_gates(file_path: str | None = None) -> dict[str, Any]:
    """Run both quality gates sequentially and verify combined results.

    Test type: integration

    Simulates the pre-publish pipeline: runs color_validator first,
    then brand_compliance, and reports their combined status.
    """
    logger.info("Running combined quality gates (integration test)")

    logger.info("Step 1/2: Color validator")
    cv = test_color_validator(file_path)

    logger.info("Step 2/2: Brand compliance")
    bc = test_brand_compliance()

    combined_passed = cv["passed"] and bc["passed"]
    total_failures = (0 if cv["passed"] else 1) + (0 if bc["passed"] else 1)

    return make_result(
        "combined-gates",
        "integration",
        passed=combined_passed,
        message=f"Both gates: {'PASSED' if combined_passed else f'{total_failures} gate(s) failed'}",
        details=[
            {"gate": "color_validator", "result": cv},
            {"gate": "brand_compliance", "result": bc},
        ],
    )


# ── Regression Tests ────────────────────────────────────────────────────────────


def test_full_regression(file_path: str | None = None) -> dict[str, Any]:
    """Comprehensive regression suite: all quality gates, file checks, output validation.

    Test type: regression

    This is the full pre-publish or scheduled audit suite.
    """
    logger.info("Running full regression suite")

    sub_results: list[dict[str, Any]] = []

    # 1. File existence
    logger.info("[1/5] File existence checks")
    sub_results.append(test_file_existence())

    # 2. Color validator
    logger.info("[2/5] Color validator")
    sub_results.append(test_color_validator(file_path))

    # 3. Brand compliance
    logger.info("[3/5] Brand compliance")
    sub_results.append(test_brand_compliance())

    # 4. Output validation
    logger.info("[4/5] Output validation")
    sub_results.append(test_output_validation(file_path))

    # 5. Combined gates (integration)
    logger.info("[5/5] Combined gates integration check")
    sub_results.append(test_combined_gates(file_path))

    all_passed = all(r["passed"] for r in sub_results)
    total_failed = sum(1 for r in sub_results if not r["passed"])

    return make_result(
        "full-regression",
        "regression",
        passed=all_passed,
        message=(
            "All regression checks passed"
            if all_passed
            else f"{total_failed}/{len(sub_results)} check(s) failed"
        ),
        details=sub_results,
    )


# ── Test Dispatchers ────────────────────────────────────────────────────────────


def run_unit_tests(file_path: str | None = None) -> list[dict[str, Any]]:
    """Run all unit-level tests."""
    logger.info("=== Unit Tests ===")
    results: list[dict[str, Any]] = [
        test_color_validator(file_path),
        test_brand_compliance(),
        test_file_existence(),
        test_output_validation(file_path),
    ]
    return results


def run_integration_tests(file_path: str | None = None) -> list[dict[str, Any]]:
    """Run all integration-level tests."""
    logger.info("=== Integration Tests ===")
    return [test_combined_gates(file_path)]


def run_regression_tests(file_path: str | None = None) -> list[dict[str, Any]]:
    """Run the full regression suite."""
    logger.info("=== Regression Tests ===")
    return [test_full_regression(file_path)]


def run_all_tests(file_path: str | None = None) -> list[dict[str, Any]]:
    """Run all test types: unit, integration, and regression."""
    logger.info("=== Full Test Suite ===")
    results: list[dict[str, Any]] = []
    results.extend(run_unit_tests(file_path))
    results.extend(run_integration_tests(file_path))
    results.extend(run_regression_tests(file_path))
    return results


# ── Reporting ────────────────────────────────────────────────────────────────────


def print_report(results: list[dict[str, Any]]) -> None:
    """Print a human-readable test report to stdout."""
    counts = flatten(results)

    print()
    print("=" * 64)
    print("  Test Automation Engineer — Test Report")
    print("=" * 64)
    print()
    print(f"  Total:    {counts['total']}")
    print(f"  Passed:   {counts['tests_passed']}")
    print(f"  Failed:   {counts['tests_failed']}")
    print(f"  Skipped:  {counts['skipped']}")
    print(f"  Errors:   {counts['errors']}")
    print()
    print("-" * 64)

    for result in results:
        status = "PASS" if result.get("passed") else "FAIL"
        test_name = result.get("test_name", "unknown")
        test_type = result.get("test_type", "?")
        message = result.get("message", "")

        print(f"  [{status}] [{test_type}] {test_name}")
        if message:
            print(f"         {message}")

        details = result.get("details", [])
        if details and not result.get("passed"):
            for det in details[:5]:  # Show first 5 failure details
                if isinstance(det, dict):
                    name = det.get("check") or det.get("gate") or det.get("issue") or ""
                    path_val = det.get("path", "")
                    snippet = f" @ {path_val}" if path_val else ""
                    if name:
                        print(f"         - {name}{snippet}")
                elif isinstance(det, str):
                    print(f"         - {det}")
            if len(details) > 5:
                print(f"         ... and {len(details) - 5} more detail(s)")

    print()
    print("-" * 64)
    overall = all(r.get("passed") for r in results)
    print(f"  Overall: {'ALL PASSED' if overall else 'SOME TESTS FAILED'}")
    print()


def build_json_report(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a structured JSON report from test results."""
    counts = flatten(results)
    return {
        "runner": "test-automation-engineer",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "summary": counts,
        "results": results,
        "overall_passed": all(r.get("passed") for r in results),
    }


# ── Main ────────────────────────────────────────────────────────────────────────


def main() -> None:
    """Parse CLI arguments and dispatch the requested test run."""
    parser = argparse.ArgumentParser(
        description="Test Automation Engineer — Brand Quality Gate Test Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python agent.py                              # Run all tests\n"
            "  python agent.py --test unit                  # Unit tests only\n"
            "  python agent.py --test regression --json     # Regression with JSON report\n"
            "  python agent.py --file index.html            # All tests on single file\n"
            "  python agent.py --test unit --file logo.svg  # Single-file unit test\n"
        ),
    )
    parser.add_argument(
        "--run",
        action="store_true",
        default=True,
        help="Run tests (default action)",
    )
    parser.add_argument(
        "--test",
        type=str,
        default="",
        choices=TEST_TYPES,
        help="Test type: unit, integration, or regression (default: all)",
    )
    parser.add_argument(
        "--file",
        type=str,
        default="",
        help="Run tests against a single file path",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON",
    )
    # argparse adds --help automatically.

    args = parser.parse_args()

    # Resolve file path relative to the project root or absolute
    file_path: str | None = None
    if args.file:
        candidate = Path(args.file)
        if candidate.is_absolute():
            file_path = str(candidate)
        else:
            # Try relative to project root, then to agent dir
            resolved = (PROJECT_DIR / candidate).resolve()
            if resolved.exists():
                file_path = str(resolved)
            else:
                resolved = (AGENT_DIR / candidate).resolve()
                if resolved.exists():
                    file_path = str(resolved)
                else:
                    logger.warning("File not found: %s (will run without file filter)", candidate)
                    file_path = None

    # Dispatch
    test_type = args.test.lower() if args.test else "all"

    test_runners = {
        "unit": run_unit_tests,
        "integration": run_integration_tests,
        "regression": run_regression_tests,
    }

    start_time = time.time()

    try:
        if test_type == "all":
            results = run_all_tests(file_path)
        else:
            runner = test_runners.get(test_type)
            if runner is None:
                logger.error("Unknown test type: %s", test_type)
                sys.exit(1)
            results = runner(file_path)
    except KeyboardInterrupt:
        logger.warning("Test run interrupted by user")
        sys.exit(130)
    except Exception as exc:
        logger.exception("Unhandled error during test run: %s", exc)
        print(json.dumps({
            "runner": "test-automation-engineer",
            "error": str(exc),
            "fatal": True,
        }))
        sys.exit(1)

    elapsed = time.time() - start_time

    # Report
    if args.json:
        report = build_json_report(results)
        report["elapsed_seconds"] = round(elapsed, 2)
        print(json.dumps(report, indent=2))
    else:
        print_report(results)
        print(f"  Elapsed: {elapsed:.2f}s")
        print()

    # Exit code reflects overall pass/fail
    if not all(r.get("passed") for r in results):
        sys.exit(1)


if __name__ == "__main__":
    main()
