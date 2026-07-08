"""Structural validation of all Email & Sales Pipeline modules.

Validates syntax, import relationships, and module structure
without running actual API calls.
"""

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent.parent.parent.parent  # back to Business-OS
PM_DIR = Path(__file__).resolve().parent.parent

MODULES = [
    "email_client.py",
    "sales_tracker.py",
    "email_sequences.py",
    "lead_manager.py",
    "email_log.py",
    "cli.py",
    "__init__.py",
]

# Module-external imports that are valid (stdlib, known packages)
EXTERNAL_ALLOWLIST = {
    "os", "sys", "json", "time", "logging",
    "__future__", "argparse",
    "pathlib.Path",
    "datetime.datetime", "datetime.timezone", "datetime.timedelta",
    "typing.Any", "typing.Optional", "typing.Literal",
    "collections.defaultdict",
    "urllib.request", "urllib.error", "urllib.parse",
    "urllib.request.Request", "urllib.request.urlopen",
    "urllib.error.HTTPError",
    "urllib.parse.urlencode",
    "email_client.EmailClient",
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
    """Verify that cross-module imports reference real classes."""
    errors = []
    all_classes = set()
    for name, r in results.items():
        for cls in r.get("classes", []):
            all_classes.add(cls)

    for mod, r in results.items():
        module_base = mod.replace(".py", "")
        for imp in r.get("imports", []):
            # Check if this imports from a sibling module
            for other_mod in MODULES:
                base = other_mod.replace(".py", "")
                if base in imp and "." in imp:
                    target_cls = imp.split(".")[-1]
                    other_results = results.get(other_mod, {})
                    if target_cls not in other_results.get("classes", []):
                        if target_cls not in all_classes and target_cls not in {
                            "EmailClient", "SalesTracker", "SequenceEngine",
                            "LeadManager", "EmailSalesLog",
                            "validate_email_config", "validate_gumroad_config",
                            "TEMPLATE_LABELS", "PRODUCTS", "PRODUCT_CATEGORIES",
                            "SEQUENCE_DEFINITIONS", "UPSELL_MAP",
                            "TEMPLATES", "TEMPLATE_LABELS",
                            "datetime", "Path", "Optional", "Any",
                            "defaultdict", "timedelta",
                            "json", "os",
                        }:
                            errors.append(
                                f"  {mod} -> {imp}: '{target_cls}' not found in {other_mod}"
                            )

    return errors


def run_validation() -> int:
    """Run all validations and return exit code."""
    results = {}
    errors = []
    line_width = 60

    print("=" * line_width)
    print("Email & Sales Pipeline -- Structural Validation")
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
    all_external: set = set()
    for mod, r in results.items():
        for ext in r.get("external_imports", []):
            all_external.add(f"  {mod} -> {ext}")
    if all_external:
        for imp in sorted(all_external):
            print(f"  {imp}")
    else:
        print("  No external imports (stdlib + package imports only)")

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
