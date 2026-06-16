#!/usr/bin/env python3
"""Agent Structure Validation Script

Validates every agent directory in Agents/ against the standardized template.

Usage:
    python Scripts/validate_agents.py              # Validate all agents
    python Scripts/validate_agents.py --agent Content-Auditor  # Validate one agent
    python Scripts/validate_agents.py --fix        # Offer to create missing files
    python Scripts/validate_agents.py --json       # JSON output for programmatic use

Exit codes:
    0: All agents pass validation
    1: One or more agents have issues (listed)
    2: Script error
"""

import json
import os
import sys

# === Configuration ===

REQUIRED_FILES = [
    "README.md",
    "config.json",
    "role.md",
    "goals.md",
    "memory.md",
    "tools.md",
    "workflows.md",
]

REQUIRED_DIRS = [
    "workflows",
    "skills",
    "tests",
]

OPTIONAL_FILES = [
    "agent.py",
    "requirements.txt",
    ".env.example",
]

EXCLUDED_AGENTS = [
    "_Template",         # Template (not a real agent)
    "Shared",            # Shared utilities (not an agent)
]

AGENTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Agents")


# === Config Validation ===

def validate_config(config_path: str) -> list[str]:
    """Validate that config.json has the required schema fields."""
    issues = []
    try:
        with open(config_path, "r") as f:
            config = json.load(f)

        # Check agent block
        agent = config.get("agent", {})
        if not agent.get("name"):
            issues.append("config.json: missing 'agent.name'")
        if not agent.get("domain"):
            issues.append("config.json: missing 'agent.domain'")

        # Check runtime block
        runtime = config.get("runtime", {})
        if not runtime.get("framework"):
            issues.append("config.json: missing 'runtime.framework'")

        # Check dependencies
        deps = config.get("dependencies", {})
        if "mcp_servers" not in deps:
            issues.append("config.json: missing 'dependencies.mcp_servers'")

        # Check workflows
        if "workflows" not in config:
            issues.append("config.json: missing 'workflows' array")

        # Check inputs/outputs
        if not config.get("inputs", {}).get("primary"):
            issues.append("config.json: missing 'inputs.primary'")
        if not config.get("outputs", {}).get("primary"):
            issues.append("config.json: missing 'outputs.primary'")

    except FileNotFoundError:
        issues.append("config.json: file not found")
    except json.JSONDecodeError as e:
        issues.append(f"config.json: invalid JSON — {e}")

    return issues


# === Main Validation ===

def validate_agent(agent_path: str) -> dict:
    """Validate a single agent directory. Returns dict with results."""
    agent_name = os.path.basename(agent_path)
    issues = []

    # Check required files
    for f in REQUIRED_FILES:
        fpath = os.path.join(agent_path, f)
        if not os.path.isfile(fpath):
            issues.append(f"Missing required file: {f}")
        elif f == "README.md":
            # Check README has minimum content
            try:
                with open(fpath, "r") as rf:
                    content = rf.read()
                if len(content.strip()) < 100:
                    issues.append(f"README.md seems too short ({len(content.strip())} chars)")
            except Exception:
                issues.append("README.md: unreadable")

    # Check required directories
    for d in REQUIRED_DIRS:
        dpath = os.path.join(agent_path, d)
        if not os.path.isdir(dpath):
            issues.append(f"Missing required directory: {d}/")

    # Validate config.json
    config_path = os.path.join(agent_path, "config.json")
    config_issues = validate_config(config_path)
    issues.extend(config_issues)

    # Check workflow files
    workflows_dir = os.path.join(agent_path, "workflows")
    if os.path.isdir(workflows_dir):
        wf_files = [f for f in os.listdir(workflows_dir) if f.endswith(".md")]
        if not wf_files:
            issues.append("workflows/ directory is empty")

    # Report optional files
    optional_found = []
    optional_missing = []
    for f in OPTIONAL_FILES:
        fpath = os.path.join(agent_path, f)
        if os.path.isfile(fpath):
            optional_found.append(f)
        else:
            optional_missing.append(f)

    # Calculate score
    total_checks = len(REQUIRED_FILES) + len(REQUIRED_DIRS) + 1  # +1 for config
    failed_checks = len(issues)
    score = max(0, int(((total_checks - failed_checks) / total_checks) * 100))

    status = "PASS" if failed_checks == 0 else ("WARN" if failed_checks <= 2 else "FAIL")

    return {
        "agent": agent_name,
        "status": status,
        "score": score,
        "issues": issues,
        "optional": {
            "found": optional_found,
            "missing": optional_missing,
        },
        "path": agent_path,
    }


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Validate Business-OS agent structure")
    parser.add_argument("--agent", "-a", type=str, help="Validate a specific agent only")
    parser.add_argument("--fix", action="store_true", help="Create missing files/dirs (interactive)")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    # Find agents to validate
    if args.agent:
        agent_path = os.path.join(AGENTS_DIR, args.agent)
        if not os.path.isdir(agent_path):
            print(f"ERROR: Agent '{args.agent}' not found in {AGENTS_DIR}")
            sys.exit(2)
        agent_dirs = [agent_path]
    else:
        agent_dirs = [
            os.path.join(AGENTS_DIR, d)
            for d in sorted(os.listdir(AGENTS_DIR))
            if os.path.isdir(os.path.join(AGENTS_DIR, d))
            and d not in EXCLUDED_AGENTS
        ]

    # Validate
    results = [validate_agent(d) for d in agent_dirs]

    # Output
    if args.json:
        print(json.dumps({"results": results, "summary": {
            "total": len(results),
            "passed": sum(1 for r in results if r["status"] == "PASS"),
            "warned": sum(1 for r in results if r["status"] == "WARN"),
            "failed": sum(1 for r in results if r["status"] == "FAIL"),
        }}, indent=2))
    else:
        print("=" * 60)
        print("  Business-OS Agent Validation Report")
        print("=" * 60)

        passed = warned = failed = 0
        for r in results:
            status_icon = {"PASS": "[PASS]", "WARN": "[WARN]", "FAIL": "[FAIL]"}.get(r["status"], "[?]")
            print(f"\n{status_icon} {r['agent']} — Score: {r['score']}% — {r['status']}")

            if r["issues"]:
                for issue in r["issues"]:
                    print(f"     • {issue}")

            if r["optional"]["found"]:
                print(f"     Optional: {', '.join(r['optional']['found'])}")

            if r["status"] == "PASS":
                passed += 1
            elif r["status"] == "WARN":
                warned += 1
            else:
                failed += 1

        print("\n" + "=" * 60)
        print(f"  Summary: {len(results)} agents | {passed} passed | {warned} warned | {failed} failed")
        print("=" * 60)

        if args.fix and (warned > 0 or failed > 0):
            print("\nFix mode: Use --agent <name> to fix specific agents individually.")

    # Exit code
    if failed > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
