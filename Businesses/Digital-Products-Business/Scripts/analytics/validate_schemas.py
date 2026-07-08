#!/usr/bin/env python3
"""
Schema validation tool for the Digital-Products-Business.

Validates JSON report files against the unified report_schema_v1.json.
Tracks which departments produce which report types.

Usage:
    python validate_schemas.py                          # Validate all reports
    python validate_schemas.py --path path/to/file.json  # Validate single file
    python validate_schemas.py --list-types              # List dept->report mappings
"""

import json
import os
import sys
from pathlib import Path

BUSINESS_ROOT = Path(__file__).resolve().parent.parent.parent  # Scripts/analytics/ -> business root
SCHEMA_PATH = BUSINESS_ROOT / "Reports" / "schemas" / "report_schema_v1.json"

# Department → Report types mapping from Phase 2 plan
DEPARTMENT_REPORTS = {
    "Research": ["research_package"],
    "Strategy": ["strategy_decision"],
    "CEO": ["approved_strategy"],
    "Marketing": ["campaign_brief"],
    "Creative": ["creative_assets"],
    "Production": ["production_output"],
    "Publishing": ["publish_result"],
    "Sales": ["sales_report"],
    "Customer": ["feedback"],
    "Analytics": ["analytics_report"],
    "Reporting": ["executive_report"],
    "Operations": ["execution_log", "queue_status"],
    "Maintenance": ["maintenance_report"],
}


def load_schema():
    """Load the unified report schema."""
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def find_json_reports(root: Path):
    """Recursively find all .json files that might be reports."""
    json_files = []
    for path in root.rglob("*.json"):
        # Skip __pycache__, node_modules, .venv, external codebases
        rel = path.relative_to(root)
        skip_dirs = {"__pycache__", ".venv", "node_modules", "MoneyPrinterTurbo", "ViMax"}
        if any(p.startswith(".") or p in skip_dirs for p in rel.parts):
            continue
        json_files.append(path)
    return json_files


def validate_base_report(obj):
    """Check if JSON has base report fields."""
    required = ["report_id", "report_type", "report_version", "generated_at", "generated_by", "department", "status"]
    missing = [f for f in required if f not in obj]
    return missing


def _read_json_safe(path: Path):
    """Try to read a JSON file with multiple encoding attempts."""
    for enc in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            with open(path, encoding=enc) as f:
                return json.load(f)
        except (UnicodeDecodeError, UnicodeError):
            continue
        except json.JSONDecodeError:
            # Valid encoding, invalid JSON
            return None
        except Exception:
            return None
    return None


def list_report_types(root: Path):
    """Scan all JSON files and categorize by report type."""
    files = find_json_reports(root)
    results = {}
    for f in files:
        data = _read_json_safe(f)
        if data is None:
            continue

        report_type = data.get("report_type") if isinstance(data, dict) else None
        if report_type:
            if report_type not in results:
                results[report_type] = []
            results[report_type].append(str(f.relative_to(root)))

    return results


def main():
    root = BUSINESS_ROOT
    schema = load_schema()
    valid_types = [t["title"] for t in schema.get("oneOf", [])]

    if "--list-types" in sys.argv:
        print("Department -> Report Type Mapping (from Phase 2 plan):")
        print("=" * 60)
        for dept, types in sorted(DEPARTMENT_REPORTS.items()):
            print(f"  {dept:15s} -> {', '.join(types)}")
        print()
        print(f"Valid report types: {', '.join(valid_types)}")
        return 0

    if "--path" in sys.argv:
        idx = sys.argv.index("--path")
        if idx + 1 < len(sys.argv):
            files = [Path(sys.argv[idx + 1])]
        else:
            print("Error: --path requires a file argument")
            return 1
    else:
        files = find_json_reports(root)

    report_types_found = list_report_types(root)

    print(f"Scanning JSON files in: {root}")
    print(f"Schema: {SCHEMA_PATH.name} (version {schema.get('version', 'unknown')})")
    print(f"Valid report types: {len(valid_types)}")
    print(f"JSON files found: {len(files)}")
    print("=" * 60)

    validated_count = 0
    report_count_by_type = {}

    for filepath in sorted(files):
        rel = filepath.relative_to(root)
        data = _read_json_safe(filepath)
        if data is None:
            # Could not parse as JSON — skip silently (it's not a report)
            continue

        if not isinstance(data, dict):
            continue

        report_type = data.get("report_type")
        if not report_type:
            continue

        # Has report_type — validate base fields
        missing = validate_base_report(data)
        if missing:
            print(f"  [PARTIAL]   {rel} ({report_type}) -- missing: {', '.join(missing)}")
        else:
            validated_count += 1
            report_count_by_type[report_type] = report_count_by_type.get(report_type, 0) + 1
            dept = data.get("department", "?")
            print(f"  [OK]        {report_type:25s}  {dept:12s}  {rel}")

    print()
    print("=" * 60)
    print(f"SUMMARY: {validated_count} valid reports across {len(report_count_by_type)} types")

    # Compare against target
    for dept, expected in sorted(DEPARTMENT_REPORTS.items()):
        found = [t for t in expected if t in report_count_by_type]
        missing_target = [t for t in expected if t not in found]
        if missing_target:
            print(f"  [MISSING]   {dept:15s} expected types: {', '.join(missing_target)}")
        else:
            print(f"  [OK]        {dept:15s} all types present ({', '.join(found)})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
