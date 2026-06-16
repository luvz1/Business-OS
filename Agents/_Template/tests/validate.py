"""Agent validation tests for the _Template agent.
Run from repository root: python Scripts/validate_agents.py
"""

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


def validate(agent_path: str) -> list[str]:
    """Validate an agent directory against the template. Returns list of issues."""
    import os

    issues = []

    for f in REQUIRED_FILES:
        if not os.path.isfile(os.path.join(agent_path, f)):
            issues.append(f"Missing required file: {f}")

    for d in REQUIRED_DIRS:
        if not os.path.isdir(os.path.join(agent_path, d)):
            issues.append(f"Missing required directory: {d}")

    return issues
