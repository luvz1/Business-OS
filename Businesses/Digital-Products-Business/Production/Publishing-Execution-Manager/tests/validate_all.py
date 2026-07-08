"""Structural validation of all Publishing Execution System modules.

Validates syntax, import relationships, and module structure
without running actual API calls.
"""

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent.parent.parent  # back to Business-OS
PM_DIR = Path(__file__).resolve().parent.parent

MODULES = [
    "publishing_executor.py",
    "publishing_scheduler.py",
    "publishing_log.py",
    "cli.py",
    "__init__.py",
]


def check_syntax(filepath: str) -> dict:
    """Check Python syntax via AST parse."""
    result = {"file": filepath, "status": "ok", "error": "", "classes": [], "functions": [], "imports": []}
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
                result["imports"].append(f"{node.module or ''}.{alias.name}")
        elif isinstance(node, ast.Import):
            for alias in node.names:
                result["imports"].append(alias.name)

    return result


def verify_imports(results: dict[str, dict]) -> list[str]:
    """Verify that cross-module imports reference real classes."""
    errors = []
    all_classes = set()
    for name, r in results.items():
        for cls in r.get("classes", []):
            all_classes.add(cls)

    for mod, r in results.items():
        for imp in r.get("imports", []):
            for other_mod in MODULES:
                base = other_mod.replace(".py", "")
                if base in imp:
                    target_cls = imp.split(".")[-1]
                    other_results = results.get(other_mod, {})
                    if target_cls not in other_results.get("classes", []):
                        if target_cls not in all_classes and target_cls not in {
                            "PublishingExecutor", "PublishingScheduler", "PublishingLog",
                            "PublishStatus", "ScheduleStatus", "PUBLISHING_CYCLES",
                            "categorize_publish_error", "validate_platform_config",
                            "datetime", "Path", "Optional", "Any", "Enum",
                            "defaultdict", "timedelta", "ThreadPoolExecutor",
                            "as_completed", "uuid", "json",
                        }:
                            errors.append(f"  {mod} -> {imp}: '{target_cls}' not found")

    return errors


def run_validation() -> int:
    """Run all validations and return exit code."""
    results = {}
    errors = []

    print("=" * 60)
    print("Publishing Execution System — Structural Validation")
    print("=" * 60)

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

    # 3. Structure summary
    print("\n3. MODULE STRUCTURE")
    print("-" * 40)
    for mod in MODULES:
        r = results.get(mod, {})
        classes = ", ".join(r.get("classes", [])) or "(none)"
        print(f"  Classes:   {classes}")
        funcs = [f for f in r.get("functions", []) if not f.startswith("_")]
        if funcs:
            print(f"  Public:    {', '.join(funcs)}")
        print()

    # 4. Key metrics
    print("4. KEY METRICS")
    print("-" * 40)
    totals = {
        "lines": 0,
        "classes": 0,
        "functions": 0,
        "imports": 0,
    }
    for mod in MODULES:
        path = PM_DIR / mod
        lines = len(path.read_text(encoding="utf-8").splitlines())
        totals["lines"] += lines
        totals["classes"] += len(results[mod]["classes"])
        totals["functions"] += len(results[mod]["functions"])
        totals["imports"] += len(results[mod]["imports"])

    for key, val in totals.items():
        print(f"  Total {key}: {val}")

    print()
    if errors:
        print(f"[FAIL] {len(errors)} validation issue(s) found")
    else:
        print("[PASS] All validations passed")
    print("=" * 60)

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(run_validation())
