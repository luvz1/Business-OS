"""Structural validation of all Business Reporting modules.

Validates syntax, import relationships, and module structure
without running actual data aggregation.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent.parent.parent.parent  # back to Business-OS
PM_DIR = Path(__file__).resolve().parent.parent

MODULES = [
    "report_generator.py",
    "cli.py",
    "__init__.py",
]

# Module-external imports that are valid (stdlib, known packages)
EXTERNAL_ALLOWLIST: set[str] = {
    # stdlib
    "__future__", "os", "sys", "json", "logging", "time",
    "collections.defaultdict",
    "pathlib.Path",
    "datetime.datetime", "datetime.timezone", "datetime.timedelta",
    "datetime",
    "typing.Any", "typing.Optional", "typing.Literal", "typing",
    "argparse",
    "urllib.request", "urllib.error", "urllib.parse",
    # Known sibling exports
    "report_generator.ReportGenerator",
    "report_generator.validate_reporting_config",
    "report_generator.ANALYTICS_DIR",
    "report_generator.REVENUE_DIR",
    "report_generator.REPORTS_DIR",
}


def check_syntax(filepath: str) -> dict:
    """Check Python syntax via AST parse."""
    result = {
        "file": filepath,
        "status": "ok",
        "error": "",
        "classes": [],
        "functions": [],
        "imports": [],
        "external_imports": [],
    }
    try:
        with open(filepath, encoding="utf-8") as f:
            tree = ast.parse(f.read())
    except SyntaxError as e:
        result["status"] = "error"
        result["error"] = str(e)
        return result

    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            result["classes"].append(node.name)
        elif isinstance(node, ast.FunctionDef):
            result["functions"].append(node.name)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                full = f"{node.module or ''}.{alias.name}"
                result["imports"].append(full)
                if node.level == 0 and full not in EXTERNAL_ALLOWLIST:
                    result["external_imports"].append(full)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                result["imports"].append(alias.name)
                if alias.name not in EXTERNAL_ALLOWLIST:
                    result["external_imports"].append(alias.name)

    return result


def verify_imports(results: dict[str, dict]) -> list[str]:
    """Verify that cross-module imports reference real classes/functions."""
    errors = []
    all_exported: set[str] = set()

    # Collect all exports (classes + functions)
    for mod, r in results.items():
        for cls in r.get("classes", []):
            all_exported.add(cls)
        for func in r.get("functions", []):
            all_exported.add(func)

    # Known valid exports that may not be detected by AST
    KNOWN_EXPORTS: set[str] = {
        "ReportGenerator", "validate_reporting_config",
        "ANALYTICS_DIR", "REVENUE_DIR", "REPORTS_DIR",
    }
    all_exported.update(KNOWN_EXPORTS)

    for mod, r in results.items():
        for imp in r.get("imports", []):
            # Check if this imports from a sibling module
            basename = Path(mod).stem if mod else ""
            for other_mod_path in MODULES:
                other_mod_name = other_mod_path.replace(".py", "")
                if other_mod_name in imp and "." in imp:
                    target = imp.split(".")[-1]
                    if target not in all_exported:
                        errors.append(
                            f"  {mod.split('/')[-1]} -> {imp}: '{target}' not found in exports"
                        )

    return errors


def run_validation() -> int:
    """Run all validations and return exit code."""
    results: dict[str, dict] = {}
    errors: list[str] = []
    line_width = 60

    print("=" * line_width)
    print("Business Reporting System -- Structural Validation")
    print("=" * line_width)

    # 1. Syntax check
    print("\n1. SYNTAX CHECK")
    print("-" * 40)
    for mod in MODULES:
        path = PM_DIR / mod
        r = check_syntax(str(path))
        results[mod] = r
        icon = "OK" if r["status"] == "ok" else "ERR"
        print(f"  [{icon}] {mod}  ({len(r['classes'])} classes, {len(r['functions'])} functions)")
        if r["status"] == "error":
            errors.append(f"Syntax error in {mod}: {r['error']}")

    # 2. Import verification
    print("\n2. IMPORT VERIFICATION")
    print("-" * 40)
    import_errors = verify_imports(results)
    if import_errors:
        for e in import_errors:
            print(f"  [WARN] {e}")
            errors.append(e)
    else:
        print("  All cross-module imports verified OK")

    # 3. External imports check
    print("\n3. EXTERNAL IMPORTS")
    print("-" * 40)
    all_external: set[str] = set()
    for mod, r in results.items():
        for ext in r.get("external_imports", []):
            all_external.add(f"  {mod} -> {ext}")
    if all_external:
        for imp in sorted(all_external):
            print(f"  {imp}")
    else:
        print("  No external imports (stdlib only)")

    # 4. Module structure
    print("\n4. MODULE STRUCTURE")
    print("-" * 40)
    for mod in MODULES:
        r = results.get(mod, {})
        classes = ", ".join(r.get("classes", [])) or "(none)"
        print(f"  {mod}")
        print(f"    Classes:   {classes}")
        funcs = [f for f in r.get("functions", []) if not f.startswith("_")]
        if funcs:
            print(f"    Public:    {', '.join(funcs)}")
        print()

    # 5. Key metrics
    print("5. KEY METRICS")
    print("-" * 40)
    totals = {"lines": 0, "classes": 0, "functions": 0, "imports": 0}
    for mod in MODULES:
        path = PM_DIR / mod
        lines = len(path.read_text(encoding="utf-8").splitlines())
        totals["lines"] += lines
        totals["classes"] += len(results[mod]["classes"])
        totals["functions"] += len(results[mod]["functions"])
        totals["imports"] += len(results[mod]["imports"])

    for key, val in totals.items():
        label = key.capitalize()
        print(f"  Total {label}: {val}")

    print()
    if errors:
        print(f"[FAIL] {len(errors)} validation issue(s) found")
    else:
        print("[PASS] All validations passed")
    print("=" * line_width)

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(run_validation())
